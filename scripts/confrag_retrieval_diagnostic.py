"""Colab-only, frozen, label-free selection followed by lexical diagnostics.

This evaluates retrieval infrastructure, not model quality or a HiveFlow method.
It never reads a confirmation file. Every selected original-source span is saved
privately before development gold is opened by the separate `assess` command.
"""

import argparse
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import re
import subprocess

from hiveflow.common import atomic_json, digest, require_colab, source_manifest
from hiveflow.confrag_windows import bounded_windows, validate_windows


STOP = frozenset('the and for with that this from when where which because about '
                 'into their than more most have been also does were would could '
                 'only both what they them its are not but can due'.split())


def sha(path):
    h = hashlib.sha256()
    with Path(path).open('rb') as file:
        for chunk in iter(lambda: file.read(4 * 1024 * 1024), b''):
            h.update(chunk)
    return h.hexdigest()


def checked_manifest(path):
    value = json.loads(Path(path).read_text(encoding='utf-8'))
    saved = value.pop('hash')
    if digest(value) != saved:
        raise RuntimeError('manifest digest mismatch')
    value['hash'] = saved
    return value


def terms(text):
    return {word for word in re.findall(r'[a-z0-9]+', text.casefold())
            if len(word) >= 3 and word not in STOP}


def _head(root):
    return subprocess.check_output(['git', 'rev-parse', 'HEAD'], cwd=root,
                                   text=True).strip()


def prepare(root, dataset, out, config_path='configs/confrag-retrieval-v1.json'):
    require_colab()
    root, dataset, out = Path(root), Path(dataset), Path(out)
    if out.exists():
        raise FileExistsError(out)
    config = json.loads((root / config_path).read_text(encoding='utf-8'))
    if (config['stage'] != 'confrag_retrieval_v1_development_diagnostic' or
            config['confirmation_eligible'] or config['cases_per_stratum'] != 16 or
            config['start_per_stratum'] != 4 or
            tuple(config['strata']) != ('conflict', 'ordinary') or
            set(config['profiles']) != {'bm25_720x2', 'prose_720x2',
                                        'prose_960x2', 'prose_1100x3'}):
        raise ValueError('unexpected frozen retrieval configuration')
    data = checked_manifest(dataset / 'manifest.json')
    if data['status'] != 'preparation_only_no_inference':
        raise ValueError('unexpected dataset status')
    selected = []
    for stratum in config['strata']:
        members = [row for row in data['split']['development']
                   if row['stratum'] == stratum]
        chosen = members[config['start_per_stratum']:
                         config['start_per_stratum'] + config['cases_per_stratum']]
        if len(chosen) != config['cases_per_stratum']:
            raise ValueError('not enough development cases')
        for row in chosen:
            case_id = row['case_id']
            public = dataset / 'public' / 'development' / (case_id + '.json')
            gold = dataset / 'gold_sealed_until_scoring' / 'development' / (case_id + '.json')
            key = 'development/' + case_id
            if sha(public) != data['file_hashes']['public'][key] or \
                    sha(gold) != data['file_hashes']['gold_sealed_until_scoring'][key]:
                raise RuntimeError('prepared case changed')
            selected.append({'case_id': case_id, 'stratum': stratum,
                             'public_path': str(public.resolve()),
                             'public_sha256': sha(public),
                             'gold_path': str(gold.resolve()),
                             'gold_sha256': sha(gold)})
    if len(selected) != 32 or len({row['case_id'] for row in selected}) != 32:
        raise RuntimeError('retrieval schedule invalid')
    manifest = {'config': config, 'source': _head(root),
                'source_hashes': source_manifest(root),
                'dataset_manifest_hash': data['hash'],
                'dataset_split_sha256': data['split_sha256'],
                'schedule': selected,
                'created_utc': datetime.now(timezone.utc).isoformat(),
                'status': 'public_windows_prepared_no_gold_scores'}
    manifest['hash'] = digest(manifest)
    out.mkdir(parents=True, exist_ok=False)
    atomic_json(out / 'manifest.json', manifest)
    for item in selected:
        case = json.loads(Path(item['public_path']).read_text(encoding='utf-8'))
        if sha(item['public_path']) != item['public_sha256']:
            raise RuntimeError('public source changed after schedule freeze')
        profiles = {}
        for name, parameters in config['profiles'].items():
            windows = bounded_windows(case, **parameters)
            validate_windows(case, windows)
            profiles[name] = windows
        atomic_json(out / 'windows' / (item['case_id'] + '.json'),
                    {'case_id': item['case_id'], 'stratum': item['stratum'],
                     'profiles': profiles})
    return {'source': manifest['source'], 'freeze_hash': manifest['hash'],
            'cases': len(selected), 'window_files': len(list((out / 'windows').glob('*.json')))}


def assess(out):
    require_colab()
    out = Path(out)
    if (out / 'assessment.json').exists() or (out / 'assessment.lock').exists():
        raise FileExistsError('assessment already started')
    manifest = checked_manifest(out / 'manifest.json')
    root = Path(__file__).resolve().parent.parent
    if _head(root) != manifest['source'] or source_manifest(root) != manifest['source_hashes']:
        raise RuntimeError('frozen retrieval source required for assessment')
    selected = manifest['schedule']
    if len(selected) != 32 or len(list((out / 'windows').glob('*.json'))) != 32:
        raise RuntimeError('all public windows must be frozen before gold opens')
    (out / 'assessment.lock').write_text(datetime.now(timezone.utc).isoformat(), encoding='utf-8')
    profiles = manifest['config']['profiles']
    rows = []
    for item in selected:
        if sha(item['public_path']) != item['public_sha256'] or \
                sha(item['gold_path']) != item['gold_sha256']:
            raise RuntimeError('case changed')
        case = json.loads(Path(item['public_path']).read_text(encoding='utf-8'))
        packet = json.loads((out / 'windows' / (item['case_id'] + '.json')).read_text(encoding='utf-8'))
        if packet['case_id'] != item['case_id'] or set(packet['profiles']) != set(profiles):
            raise RuntimeError('window packet mismatch')
        for name, params in profiles.items():
            if packet['profiles'][name] != bounded_windows(case, **params):
                raise RuntimeError('frozen windows differ from public-only selection')
            validate_windows(case, packet['profiles'][name])
        gold = json.loads(Path(item['gold_path']).read_text(encoding='utf-8'))
        answers = {idx: group['answer'] for group in gold['answers']
                   for idx in group['index']}
        question_terms = terms(case['question'])
        for site in case['websites']:
            index = site['index']
            key = terms(answers[index]) - question_terms
            whole = terms(site['content'])
            entry = {'case_id': item['case_id'], 'stratum': item['stratum'],
                     'index': index, 'answer_terms': len(key),
                     'full': len(key & whole) / len(key) if key else None,
                     'profiles': {}}
            for name in profiles:
                windows = [window for window in packet['profiles'][name]
                           if window['index'] == index]
                found = terms(' '.join(window['text'] for window in windows))
                entry['profiles'][name] = {
                    'answer_term_overlap': len(key & found) / len(key) if key else None,
                    'chars': sum(len(window['text']) for window in windows),
                    'windows': len(windows)}
            rows.append(entry)
    if len(rows) != 160:
        raise RuntimeError('unexpected source count')
    summary = {'cases': len(selected), 'sources': len(rows),
               'source': manifest['source'], 'freeze_hash': manifest['hash'],
               'status': 'development_lexical_proxy_not_semantic_evidence',
               'note': 'Gold answer terms absent from the question; keyword overlap is neither semantic support nor model quality.',
               'strata': {}}
    for stratum in ('all', 'conflict', 'ordinary'):
        subset = [row for row in rows if stratum == 'all' or row['stratum'] == stratum]
        valid = [row for row in subset if row['full'] is not None]
        result = {'sources': len(subset), 'valid_answer_term_rows': len(valid),
                  'full_mean': sum(row['full'] for row in valid) / len(valid) if valid else None,
                  'profiles': {}}
        for name in profiles:
            result['profiles'][name] = {
                'mean': sum(row['profiles'][name]['answer_term_overlap'] for row in valid) / len(valid) if valid else None,
                'high_coverage': sum(row['profiles'][name]['answer_term_overlap'] >= .8 for row in valid),
                'chars': sum(row['profiles'][name]['chars'] for row in subset),
                'window_count': sum(row['profiles'][name]['windows'] for row in subset)}
        summary['strata'][stratum] = result
    atomic_json(out / 'assessment.json', {'summary': summary, 'rows': rows})
    return summary


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest='command', required=True)
    prep = sub.add_parser('prepare')
    prep.add_argument('--root', required=True)
    prep.add_argument('--dataset', required=True)
    prep.add_argument('--out', required=True)
    prep.add_argument('--config', default='configs/confrag-retrieval-v1.json')
    score = sub.add_parser('assess')
    score.add_argument('--out', required=True)
    args = parser.parse_args()
    if args.command == 'prepare':
        result = prepare(args.root, args.dataset, args.out, args.config)
    else:
        result = assess(args.out)
    print(json.dumps(result, sort_keys=True), flush=True)


if __name__ == '__main__':
    main()
