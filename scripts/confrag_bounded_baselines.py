"""Frozen Colab-only ConfRAG baseline diagnostic and separate official scoring.

The scorer opens development gold only after every scheduled raw result exists.
The untouched confirmation split is never read by this driver.
"""

import argparse
from datetime import datetime, timezone
import hashlib
import importlib.util
import json
from pathlib import Path
import random
import shutil
import subprocess
import sys
from urllib.request import Request, urlopen

from hiveflow.common import atomic_json, digest, require_colab, source_manifest
from hiveflow.confrag_baseline import ARMS, episode


OFFICIAL_COMMIT = 'bc6421f3f1d6dbb9c18182e34990b51276555c7a'
OFFICIAL_FILES = {
    'analysisResult/grade.py': '81e6299111d0f94bcd5e736a3351c5dbaf9b5d85d5df1a8c7aa27b2589569d5d',
    'config.py': '3bb6ddd4eef6d252c6d9d48eae23de9c675467c049644713f8188792f220e9ee',
}


def sha(path):
    h = hashlib.sha256()
    with Path(path).open('rb') as file:
        for chunk in iter(lambda: file.read(4*1024*1024), b''):
            h.update(chunk)
    return h.hexdigest()


def _checked_manifest(path):
    value = json.loads((Path(path)/'manifest.json').read_text(encoding='utf-8'))
    stored = value.pop('hash')
    if digest(value) != stored:
        raise RuntimeError('manifest digest mismatch: '+str(path))
    value['hash'] = stored
    return value


def _git_head(root):
    return subprocess.check_output(['git', 'rev-parse', 'HEAD'], cwd=root,
                                   text=True).strip()


def prepare(root, dataset, out, config_path):
    require_colab()
    root, dataset, out = Path(root), Path(dataset), Path(out)
    if out.exists():
        raise FileExistsError(out)
    config = json.loads((root/config_path).read_text(encoding='utf-8'))
    if (config['stage'] != 'confrag_bounded_baselines_v0_development_diagnostic' or
            config['confirmation_eligible'] or config['input_variant'] != 'public' or
            tuple(config['arms']) != ARMS or config['cases_per_stratum'] != 4):
        raise ValueError('unexpected diagnostic configuration')
    data = _checked_manifest(dataset)
    if data['status'] != 'preparation_only_no_inference':
        raise RuntimeError('unexpected dataset preparation status')
    source = _git_head(root)
    chosen = []
    for stratum in config['strata']:
        members = [row for row in data['split']['development']
                   if row['stratum'] == stratum][:config['cases_per_stratum']]
        if len(members) != config['cases_per_stratum']:
            raise RuntimeError('too few development cases in '+stratum)
        chosen.extend((stratum, member['case_id']) for member in members)
    schedule = []
    for stratum, case_id in chosen:
        public = dataset/config['input_variant']/'development'/(case_id+'.json')
        gold = dataset/'gold_sealed_until_scoring'/'development'/(case_id+'.json')
        key = 'development/'+case_id
        if sha(public) != data['file_hashes'][config['input_variant']][key] or \
                sha(gold) != data['file_hashes']['gold_sealed_until_scoring'][key]:
            raise RuntimeError('prepared case file hash changed')
        for arm in ARMS:
            schedule.append({'case_id': case_id, 'stratum': stratum, 'arm': arm,
                             'seed': 2027000+int(digest(case_id)[:8], 16) % 1000000,
                             'public_path': str(public.resolve()), 'public_sha256': sha(public),
                             'gold_path': str(gold.resolve()), 'gold_sha256': sha(gold)})
    random.Random(config['schedule_seed']).shuffle(schedule)
    for i, item in enumerate(schedule):
        item['run_id'] = f'{i:03d}-'+digest(item)[:16]
    out.mkdir(parents=True, exist_ok=False)
    manifest = {'config': config, 'source': source,
                'source_hashes': source_manifest(root),
                'dataset_manifest_hash': data['hash'],
                'dataset_bytes_sha256': data['dataset_bytes_sha256'],
                'dataset_split_sha256': data['split_sha256'],
                'schedule': schedule,
                'created_utc': datetime.now(timezone.utc).isoformat(),
                'gold_boundary': 'Only score reads development gold; run requires all raw episodes before score.',
                'status': 'development_diagnostic_not_paper_evidence'}
    manifest['hash'] = digest(manifest)
    atomic_json(out/'manifest.json', manifest)
    return manifest


def run(root, out, readiness, mirror=None):
    require_colab()
    from hiveflow.model import TransformersModel
    root, out = Path(root), Path(out)
    manifest = _checked_manifest(out)
    source = _git_head(root)
    check = json.loads(Path(readiness).read_text(encoding='utf-8'))
    if source != manifest['source'] or check.get('status') != 'passed' or \
            check.get('source') != source or source_manifest(root) != manifest['source_hashes']:
        raise RuntimeError('frozen source and same-source passing contracts required')
    if (out/'driver.lock').exists() or list((out/'results').glob('*.json')):
        raise RuntimeError('new attempt required; partial results cannot be overwritten')
    schedule = manifest['schedule']
    if len(schedule) != 16 or len({s['run_id'] for s in schedule}) != 16:
        raise RuntimeError('unexpected schedule')
    for item in schedule:
        if sha(item['public_path']) != item['public_sha256']:
            raise RuntimeError('public case changed after freeze')
    (out/'driver.lock').write_text(datetime.now(timezone.utc).isoformat(), encoding='utf-8')
    mirror_path = Path(mirror) if mirror else None
    if mirror_path:
        mirror_path.mkdir(parents=True, exist_ok=False)
        shutil.copy2(out/'manifest.json', mirror_path/'manifest.json')
    sync_errors = []
    model = TransformersModel(manifest['config']['model'])
    atomic_json(out/'model-runtime.json', model.metadata())
    for item in schedule:
        case = json.loads(Path(item['public_path']).read_text(encoding='utf-8'))
        def progress(state, item=item):
            atomic_json(out/'progress'/(item['run_id']+'.json'),
                        {'run_id': item['run_id'], 'state': state})
        row = episode(model, case, item['arm'], item['seed'], manifest['config'], progress)
        row.update(run_id=item['run_id'], stratum=item['stratum'],
                   freeze_hash=manifest['hash'])
        destination = out/'results'/(item['run_id']+'.json')
        atomic_json(destination, row)
        if mirror_path:
            try:
                (mirror_path/'results').mkdir(exist_ok=True)
                shutil.copy2(destination, mirror_path/'results'/destination.name)
                if sha(destination) != sha(mirror_path/'results'/destination.name):
                    raise IOError('mirror hash mismatch')
            except Exception as exc:
                sync_errors.append({'run_id': item['run_id'], 'error': str(exc)})
        atomic_json(out/'sync-status.json', {'errors': sync_errors,
                    'raw_results': len(list((out/'results').glob('*.json'))),
                    'mirrored_results': len(list((mirror_path/'results').glob('*.json')))
                    if mirror_path else None})
        print(json.dumps({'run_id': item['run_id'], 'arm': item['arm'],
                          'status': row['status'], 'calls': row['ledger']['calls'],
                          'error': row['error']}, sort_keys=True), flush=True)
    if sync_errors:
        raise RuntimeError('Drive mirror had errors; local raw retained')
    return {'raw_results': len(list((out/'results').glob('*.json'))),
            'freeze_hash': manifest['hash']}


def _official_grade(out):
    source_dir = out/'official_source'
    source_dir.mkdir(exist_ok=True)
    for name, expected in OFFICIAL_FILES.items():
        dest = source_dir/Path(name).name
        if not dest.exists():
            url = ('https://raw.githubusercontent.com/XaiverYuan/ConfRAG/' +
                   OFFICIAL_COMMIT+'/'+name)
            with urlopen(Request(url, headers={'User-Agent': 'HiveFlow-research/0.1'}),
                         timeout=60) as response:
                dest.write_bytes(response.read())
        if sha(dest) != expected:
            raise RuntimeError('official scorer source hash mismatch: '+name)
    config_spec = importlib.util.spec_from_file_location('config', source_dir/'config.py')
    config_module = importlib.util.module_from_spec(config_spec)
    config_spec.loader.exec_module(config_module)
    sys.modules['config'] = config_module
    spec = importlib.util.spec_from_file_location('confrag_official_grade', source_dir/'grade.py')
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def score(out):
    require_colab()
    out = Path(out)
    manifest = _checked_manifest(out)
    schedule = manifest['schedule']
    raw_paths = sorted((out/'results').glob('*.json'))
    if len(raw_paths) != len(schedule) or len(schedule) != 16:
        raise RuntimeError('all raw episodes must exist before scoring')
    raw = {json.loads(path.read_text(encoding='utf-8'))['run_id']:
           json.loads(path.read_text(encoding='utf-8')) for path in raw_paths}
    if set(raw) != {item['run_id'] for item in schedule}:
        raise RuntimeError('raw schedule mismatch')
    official = _official_grade(out)
    rows = []
    for item in schedule:
        if sha(item['gold_path']) != item['gold_sha256']:
            raise RuntimeError('development gold changed after freeze')
        gold = json.loads(Path(item['gold_path']).read_text(encoding='utf-8'))
        predicted = raw[item['run_id']]['final']
        data = {'id': item['case_id'], 'answers': gold['answers']}
        info = [group['index'] for group in gold['answers']]
        metric = official.test({'answer': predicted, 'info': info}, data)
        got = {frozenset(g['index']) for g in predicted['answers']}
        truth = {frozenset(g['index']) for g in gold['answers']}
        row = {'run_id': item['run_id'], 'case_id': item['case_id'],
               'stratum': item['stratum'], 'arm': item['arm'],
               'official_nmi': metric['NMI'],
               'official_answer_score': metric['answerScore'],
               'official_reason_score': metric['reasonScore'],
               'official_bad_partition': metric['badPartition'],
               'partition_exact': int(got == truth),
               'gold_groups': len(truth), 'predicted_groups': len(got),
               'error': raw[item['run_id']]['error'],
               'ledger': raw[item['run_id']]['ledger']}
        atomic_json(out/'scores'/(item['run_id']+'.json'), row)
        rows.append(row)
    groups = {}
    for arm in ARMS:
        for stratum in ('all', 'conflict', 'ordinary'):
            selected = [r for r in rows if r['arm'] == arm and
                        (stratum == 'all' or r['stratum'] == stratum)]
            groups[f'{arm}/{stratum}'] = {
                'n': len(selected),
                **{key: sum(r[key] for r in selected)/len(selected)
                   for key in ('official_nmi', 'official_answer_score',
                               'official_reason_score', 'partition_exact')},
                'calls': sum(r['ledger']['calls'] for r in selected),
                'input_tokens': sum(r['ledger']['input_tokens'] for r in selected),
                'output_tokens': sum(r['ledger']['output_tokens'] for r in selected),
                'inference_seconds': sum(r['ledger']['inference_seconds'] for r in selected),
                'errors': sum(r['error'] is not None for r in selected)}
    summary = {'freeze_hash': manifest['hash'], 'source': manifest['source'],
               'official_scorer_commit': OFFICIAL_COMMIT,
               'official_scorer_hashes': OFFICIAL_FILES,
               'groups': groups, 'status': 'development_diagnostic_not_paper_evidence',
               'note': 'Official NMI is degenerate at zero for one-cluster ordinary gold; use partition_exact and answer/reason scores there.'}
    atomic_json(out/'score-summary.json', summary)
    return summary


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest='command', required=True)
    p = sub.add_parser('prepare')
    p.add_argument('--root', required=True)
    p.add_argument('--dataset', required=True)
    p.add_argument('--out', required=True)
    p.add_argument('--config', default='configs/confrag-bounded-baselines-v0.json')
    p = sub.add_parser('run')
    p.add_argument('--root', required=True)
    p.add_argument('--out', required=True)
    p.add_argument('--readiness', required=True)
    p.add_argument('--mirror')
    p = sub.add_parser('score')
    p.add_argument('--out', required=True)
    args = parser.parse_args()
    if args.command == 'prepare':
        result = prepare(args.root, args.dataset, args.out, args.config)
        print(json.dumps({'freeze_hash': result['hash'],
                          'scheduled': len(result['schedule'])}, sort_keys=True))
    elif args.command == 'run':
        print(json.dumps(run(args.root, args.out, args.readiness, args.mirror),
                         sort_keys=True))
    else:
        print(json.dumps(score(args.out), sort_keys=True))


if __name__ == '__main__':
    main()
