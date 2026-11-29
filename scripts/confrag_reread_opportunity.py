"""Colab-only, development-gold diagnostic for original-source reread headroom.

Literal keyword occurrence is a retrieval diagnostic, never an entailment or
answer-correctness label. This driver never opens confirmation files.
"""

import argparse
from collections import Counter
from datetime import datetime, timezone
import json
from pathlib import Path
import re

from hiveflow.common import atomic_json, digest, require_colab, source_manifest
from hiveflow.confrag_windows import bounded_windows, validate_windows
from scripts.confrag_bounded_baselines import _checked_manifest, _git_head, sha


RETRIEVAL = {'width': 1100, 'overlap': 100, 'per_site': 3, 'ranking': 'prose'}


def _normal(text):
    return re.sub(r'\s+', ' ', text).strip().casefold()


def _keywords(group):
    raw = group.get('answer_judge_keyword', [])
    if not isinstance(raw, list) or any(not isinstance(x, str) for x in raw):
        raise ValueError('malformed gold answer keywords')
    return sorted({_normal(x) for x in raw if _normal(x)})


def analyze_case(public, gold):
    if public['case_id'] != gold['case_id']:
        raise ValueError('case ID mismatch')
    windows = bounded_windows(public, **RETRIEVAL)
    validate_windows(public, windows)
    owners = {}
    for group in gold['answers']:
        for index in group['index']:
            if index in owners:
                raise ValueError('gold source occurs in multiple groups')
            owners[index] = _keywords(group)
    sites = []
    for source in public['websites']:
        index = source['index']
        if index not in owners:
            raise ValueError('public source missing from gold partition')
        own = [w for w in windows if w['index'] == index]
        full = _normal(source['content'])
        visible = [_normal(w['text']) for w in own]
        keywords = owners[index]
        full_hits = [term for term in keywords if term in full]
        visible_hits = [term for term in keywords
                        if any(term in text for text in visible)]
        # Exact substring matching can overstate semantic support, especially
        # for short or generic keywords. Keep its length distribution visible.
        sites.append({'source_index': index,
                      'source_chars': len(source['content']),
                      'window_chars': sum(len(w['text']) for w in own),
                      'keywords': len(keywords),
                      'short_keywords': sum(len(term) < 4 for term in keywords),
                      'full_keyword_hits': len(full_hits),
                      'visible_keyword_hits': len(visible_hits),
                      'full_only_keywords': len(set(full_hits)-set(visible_hits)),
                      'full_only_site': bool(full_hits) and not bool(visible_hits),
                      'any_full_hit': bool(full_hits),
                      'any_visible_hit': bool(visible_hits)})
    if set(owners) != {site['source_index'] for site in sites}:
        raise ValueError('gold/public source set mismatch')
    return {'case_id': public['case_id'], 'sites': sites,
            'groups': len(gold['answers']), 'contradicts': gold['contradicts'],
            'any_full_only_site': any(site['full_only_site'] for site in sites)}


def run(root, prepared, out):
    require_colab()
    root, prepared, out = Path(root), Path(prepared), Path(out)
    if out.exists():
        raise FileExistsError(out)
    manifest = _checked_manifest(prepared)
    if manifest['status'] != 'preparation_only_no_inference':
        raise ValueError('unexpected preparation status')
    records = []
    for entry in manifest['split']['development']:
        case_id, stratum = entry['case_id'], entry['stratum']
        if stratum not in ('conflict', 'ordinary'):
            raise ValueError('unexpected stratum')
        key = 'development/'+case_id
        public_path = prepared/'public'/'development'/(case_id+'.json')
        gold_path = prepared/'gold_sealed_until_scoring'/'development'/(case_id+'.json')
        if (sha(public_path) != manifest['file_hashes']['public'][key] or
                sha(gold_path) != manifest['file_hashes']['gold_sealed_until_scoring'][key]):
            raise RuntimeError('development source hash mismatch')
        public = json.loads(public_path.read_text(encoding='utf-8'))
        gold = json.loads(gold_path.read_text(encoding='utf-8'))
        row = analyze_case(public, gold)
        if row['contradicts'] != (stratum == 'conflict'):
            raise ValueError('stratum disagrees with gold flag')
        row['stratum'] = stratum
        records.append(row)
    if len(records) != 200 or len({r['case_id'] for r in records}) != 200:
        raise RuntimeError('expected frozen 200-case development split')
    totals = {}
    for stratum in ('conflict', 'ordinary', 'all'):
        subset = [r for r in records if stratum == 'all' or r['stratum'] == stratum]
        sites = [site for row in subset for site in row['sites']]
        count = Counter()
        count['cases'] = len(subset)
        count['sites'] = len(sites)
        count['groups'] = sum(row['groups'] for row in subset)
        count['cases_with_full_only_site'] = sum(row['any_full_only_site'] for row in subset)
        for site in sites:
            for field in ('source_chars', 'window_chars', 'keywords',
                          'short_keywords', 'full_keyword_hits',
                          'visible_keyword_hits', 'full_only_keywords',
                          'full_only_site', 'any_full_hit', 'any_visible_hit'):
                count[field] += site[field]
        totals[stratum] = dict(count)
    result = {'status': 'development_literal_retrieval_diagnostic_only',
              'not_semantic_support': True,
              'not_model_or_workflow_evidence': True,
              'source_commit': _git_head(root),
              'source_hashes': source_manifest(root),
              'prepared_manifest_hash': manifest['hash'],
              'prepared_split_sha256': manifest['split_sha256'],
              'retrieval': RETRIEVAL,
              'scope': 'ConfRAG prepared development only; confirmation unopened',
              'created_utc': datetime.now(timezone.utc).isoformat(),
              'totals': totals, 'cases': records}
    result['hash'] = digest(result)
    out.parent.mkdir(parents=True, exist_ok=True)
    atomic_json(out, result)
    return {'out': str(out), 'hash': result['hash'], 'totals': totals}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--root', required=True)
    parser.add_argument('--prepared', required=True)
    parser.add_argument('--out', required=True)
    args = parser.parse_args()
    print(json.dumps(run(args.root, args.prepared, args.out), sort_keys=True))


if __name__ == '__main__':
    main()
