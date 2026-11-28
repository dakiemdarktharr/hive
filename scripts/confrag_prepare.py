"""Prepare a pinned, leakage-separated ConfRAG subset on Colab only.

The original ConfRAG data are research-use only. This script writes selected
source texts to the caller's private Colab path, never to the public repo.
It does not run a model or open confirmation gold for a policy.
"""

import argparse
from collections import Counter
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import re
import subprocess
from urllib.request import Request, urlopen

from hiveflow.common import atomic_json, digest, require_colab, source_manifest


def _sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def _norm_question(value):
    return ' '.join(re.findall(r'\w+', value.casefold()))


def _jsonl_rows(payload):
    # str.splitlines() also splits U+2028 inside a valid JSON string.
    return [json.loads(line) for line in payload.decode('utf-8').split('\n')
            if line.strip()]


def _eligible(row, config):
    """Select five source IDs without consulting answer labels; score eligibility later."""
    if not isinstance(row, dict) or type(row.get('id')) is not int or \
            not isinstance(row.get('question'), str) or not row['question'].strip() or \
            type(row.get('contradicts')) is not bool or \
            not isinstance(row.get('websites'), list) or \
            not isinstance(row.get('answers'), list):
        return None, 'malformed_row'
    websites = row['websites']
    by_index = {}
    for site in websites:
        if not isinstance(site, dict) or type(site.get('index')) is not int or \
                not isinstance(site.get('content'), str) or not site['content'].strip() or \
                site['index'] in by_index:
            return None, 'malformed_websites'
        by_index[site['index']] = site
    if len(by_index) < config['websites_per_case']:
        return None, 'too_few_websites'
    ranked = sorted(by_index, key=lambda idx: (
        digest([config['website_salt'], row['id'], idx]), idx))
    selected = ranked[:config['websites_per_case']]
    selected_set = set(selected)
    groups = []
    for answer in row['answers']:
        if not isinstance(answer, dict) or not isinstance(answer.get('index'), list) or \
                any(type(i) is not int for i in answer['index']):
            return None, 'malformed_answer_groups'
        kept = [i for i in answer['index'] if i in selected_set]
        if kept:
            groups.append({**answer, 'index': kept})
    assigned = [i for group in groups for i in group['index']]
    if set(assigned) != selected_set or len(assigned) != len(selected_set):
        return None, 'selected_sites_not_partitioned'
    if row['contradicts'] and len(groups) < 2:
        return None, 'conflict_not_visible_in_five_sites'
    if not groups:
        return None, 'no_answer_groups'
    return {'sites': [by_index[i] for i in selected], 'groups': groups}, None


def _records(row, selected):
    case_id = f"confrag-{row['id']:04d}"
    public = {'case_id': case_id, 'question': row['question'],
              'websites': [{'index': site['index'],
                            'content': site['content'],
                            'website': site.get('website', '')}
                           for site in selected['sites']]}
    official = {**public, 'target_clusters': len(selected['groups'])}
    gold = {'case_id': case_id, 'contradicts': row['contradicts'],
            'answers': selected['groups'],
            'selected_indices': [site['index'] for site in selected['sites']]}
    return public, official, gold


def prepare(root, out, config_path):
    require_colab()
    root, out = Path(root), Path(out)
    if out.exists():
        raise FileExistsError(out)
    config = json.loads((root/config_path).read_text(encoding='utf-8'))
    if (config['stage'] != 'confrag_bounded_research_preparation' or
            config['confirmation_eligible'] or config['dataset'] != 'OracleY/ConfRAG' or
            config['dataset_file'] != 'ConfRAG.jsonl' or
            config['websites_per_case'] != 5):
        raise ValueError('unexpected ConfRAG preparation configuration')
    source = subprocess.check_output(['git', 'rev-parse', 'HEAD'], cwd=root,
                                     text=True).strip()
    url = ('https://huggingface.co/datasets/'+config['dataset']+'/resolve/' +
           config['dataset_revision']+'/'+config['dataset_file'])
    out.mkdir(parents=True, exist_ok=False)
    with urlopen(Request(url, headers={'User-Agent': 'HiveFlow-research/0.1'}),
                 timeout=120) as response:
        payload = response.read(config['maximum_dataset_bytes']+1)
    if len(payload) > config['maximum_dataset_bytes']:
        raise RuntimeError('ConfRAG dataset exceeds frozen byte cap')
    raw_sha = hashlib.sha256(payload).hexdigest()
    raw_bytes = len(payload)
    rows = _jsonl_rows(payload)
    del payload
    if len(rows) != config['expected_rows'] or \
            len({row.get('id') for row in rows}) != len(rows):
        raise RuntimeError('ConfRAG row count or ID uniqueness changed')
    eligible = {'conflict': [], 'ordinary': []}
    excluded = Counter()
    seen_questions = set()
    for row in rows:
        selected, reason = _eligible(row, config)
        if reason:
            excluded[reason] += 1
            continue
        normalized_question = _norm_question(row['question'])
        if normalized_question in seen_questions:
            excluded['duplicate_normalized_question'] += 1
            continue
        seen_questions.add(normalized_question)
        stratum = 'conflict' if row['contradicts'] else 'ordinary'
        eligible[stratum].append((row, selected))
    needed = 2*config['cases_per_stratum_per_split']
    for stratum in eligible:
        eligible[stratum].sort(key=lambda pair: (
            digest([config['split_salt'], pair[0]['id']]), pair[0]['id']))
        if len(eligible[stratum]) < needed:
            raise RuntimeError('too few eligible ConfRAG '+stratum+' cases')
    split = {'development': [], 'confirmation': []}
    hashes = {'public': {}, 'public_official_style': {},
              'gold_sealed_until_scoring': {}}
    count = config['cases_per_stratum_per_split']
    for stratum, pairs in eligible.items():
        for subset, chosen in (('development', pairs[:count]),
                               ('confirmation', pairs[count:2*count])):
            for row, selected in chosen:
                case_id = f"confrag-{row['id']:04d}"
                public, official, gold = _records(row, selected)
                for part, value in (('public', public),
                                    ('public_official_style', official),
                                    ('gold_sealed_until_scoring', gold)):
                    path = out/part/subset/(case_id+'.json')
                    atomic_json(path, value)
                    hashes[part][f'{subset}/{case_id}'] = _sha(path)
                split[subset].append({'case_id': case_id, 'dataset_id': row['id'],
                                      'stratum': stratum})
    manifest = {'config': config, 'source': source,
                'source_hashes': source_manifest(root),
                'dataset_url': url, 'dataset_bytes_sha256': raw_sha,
                'dataset_bytes': raw_bytes,
                'eligible_counts': {k: len(v) for k,v in eligible.items()},
                'excluded_counts': dict(excluded), 'split': split,
                'split_sha256': digest(split), 'file_hashes': hashes,
                'created_utc': datetime.now(timezone.utc).isoformat(),
                'gold_boundary': 'Policy reads public/; official-style arms may read public_official_style/ with the gold cluster count exposed to every arm; only scorer reads gold_sealed_until_scoring/.',
                'status': 'preparation_only_no_inference'}
    manifest['hash'] = digest(manifest)
    atomic_json(out/'manifest.json', manifest)
    return manifest


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--root', required=True)
    parser.add_argument('--out', required=True)
    parser.add_argument('--config', default='configs/confrag-bounded-research-split.json')
    args = parser.parse_args()
    result = prepare(args.root, args.out, args.config)
    print(json.dumps({'status': result['status'], 'source': result['source'],
                      'split_sha256': result['split_sha256'],
                      'dataset_sha256': result['dataset_bytes_sha256'],
                      'eligible_counts': result['eligible_counts'],
                      'excluded_counts': result['excluded_counts'],
                      'development': len(result['split']['development']),
                      'confirmation': len(result['split']['confirmation'])}, sort_keys=True))


if __name__ == '__main__':
    main()
