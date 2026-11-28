"""Frozen Colab-only source-reader viability diagnostic; no confirmation access."""

import argparse
from datetime import datetime, timezone
import json
from pathlib import Path
import random
import shutil

from hiveflow.common import atomic_json, digest, require_colab, source_manifest
from hiveflow.confrag_reader_pilot import ARMS, episode as episode_v1
from hiveflow.confrag_reader_pilot_v2 import episode as episode_v2
from hiveflow.confrag_metrics import grade
from confrag_bounded_baselines import sha, _checked_manifest, _git_head


def prepare(root, dataset, out, config_path):
    require_colab()
    root, dataset, out = Path(root), Path(dataset), Path(out)
    if out.exists():
        raise FileExistsError(out)
    config = json.loads((root/config_path).read_text(encoding='utf-8'))
    expected_start = {
        'confrag_reader_viability_v1_development_diagnostic': 20,
        'confrag_reader_viability_v2_development_diagnostic': 22}
    if (config['stage'] not in expected_start or config['confirmation_eligible']
            or tuple(config['arms']) != ARMS
            or tuple(config['strata']) != ('conflict', 'ordinary')
            or config['start_per_stratum'] != expected_start[config['stage']]
            or config['cases_per_stratum'] != 2):
        raise ValueError('unexpected viability schedule')
    data = _checked_manifest(dataset)
    if data['status'] != 'preparation_only_no_inference':
        raise ValueError('unexpected dataset status')
    schedule = []
    for stratum in config['strata']:
        members = [row for row in data['split']['development']
                   if row['stratum'] == stratum]
        chosen = members[config['start_per_stratum']:
                         config['start_per_stratum']+config['cases_per_stratum']]
        if len(chosen) != 2:
            raise ValueError('too few development cases')
        for row in chosen:
            case_id = row['case_id']
            public = dataset/'public'/'development'/(case_id+'.json')
            gold = dataset/'gold_sealed_until_scoring'/'development'/(case_id+'.json')
            key = 'development/'+case_id
            if (sha(public) != data['file_hashes']['public'][key] or
                    sha(gold) != data['file_hashes']['gold_sealed_until_scoring'][key]):
                raise RuntimeError('prepared case changed')
            for arm in ARMS:
                schedule.append({'case_id': case_id, 'stratum': stratum,
                                 'arm': arm,
                                 'seed': 2027000+int(digest(case_id)[:8], 16)%1000000,
                                 'public_path': str(public.resolve()),
                                 'public_sha256': sha(public),
                                 'gold_path': str(gold.resolve()),
                                 'gold_sha256': sha(gold)})
    random.Random(config['schedule_seed']).shuffle(schedule)
    for i, item in enumerate(schedule):
        item['run_id'] = f'{i:03d}-'+digest(item)[:16]
    if len(schedule) != 8 or len({s['case_id'] for s in schedule}) != 4:
        raise RuntimeError('invalid schedule')
    manifest = {'config': config, 'source': _git_head(root),
                'source_hashes': source_manifest(root),
                'dataset_manifest_hash': data['hash'],
                'dataset_split_sha256': data['split_sha256'],
                'schedule': schedule,
                'created_utc': datetime.now(timezone.utc).isoformat(),
                'gold_boundary': 'Only score reads development gold, after all raw episodes.',
                'status': 'development_reader_viability_not_workflow_evidence'}
    manifest['hash'] = digest(manifest)
    out.mkdir(parents=True, exist_ok=False)
    atomic_json(out/'manifest.json', manifest)
    return {'source': manifest['source'], 'freeze_hash': manifest['hash'],
            'episodes': len(schedule)}


def run(root, out, readiness, mirror):
    require_colab()
    from hiveflow.model import TransformersModel
    root, out, mirror = Path(root), Path(out), Path(mirror)
    manifest = _checked_manifest(out)
    check = json.loads(Path(readiness).read_text(encoding='utf-8'))
    if (_git_head(root) != manifest['source'] or
            source_manifest(root) != manifest['source_hashes'] or
            check.get('status') != 'passed' or
            check.get('source') != manifest['source']):
        raise RuntimeError('passing same-source contracts and freeze required')
    schedule = manifest['schedule']
    if len(schedule) != 8 or (out/'driver.lock').exists() or mirror.exists() or \
            list((out/'results').glob('*.json')):
        raise RuntimeError('new complete attempt required')
    for item in schedule:
        if sha(item['public_path']) != item['public_sha256']:
            raise RuntimeError('public source changed')
    (out/'driver.lock').write_text(datetime.now(timezone.utc).isoformat(), encoding='utf-8')
    mirror.mkdir(parents=True, exist_ok=False)
    shutil.copy2(out/'manifest.json', mirror/'manifest.json')
    model = TransformersModel(manifest['config']['model'])
    episode = (episode_v2 if manifest['config']['stage'] ==
               'confrag_reader_viability_v2_development_diagnostic' else episode_v1)
    atomic_json(out/'model-runtime.json', model.metadata())
    shutil.copy2(out/'model-runtime.json', mirror/'model-runtime.json')
    sync_errors = []
    for item in schedule:
        case = json.loads(Path(item['public_path']).read_text(encoding='utf-8'))
        def progress(state, item=item):
            atomic_json(out/'progress'/(item['run_id']+'.json'),
                        {'run_id': item['run_id'], 'state': state})
        row = episode(model, case, item['arm'], item['seed'],
                      manifest['config'], progress)
        row.update(run_id=item['run_id'], stratum=item['stratum'],
                   freeze_hash=manifest['hash'])
        dest = out/'results'/(item['run_id']+'.json')
        atomic_json(dest, row)
        try:
            target = mirror/'results'/dest.name
            target.parent.mkdir(exist_ok=True)
            shutil.copy2(dest, target)
            if sha(dest) != sha(target):
                raise IOError('Drive mirror hash mismatch')
        except Exception as exc:
            sync_errors.append({'run_id': item['run_id'], 'error': str(exc)})
        atomic_json(out/'sync-status.json',
                    {'errors': sync_errors,
                     'raw_results': len(list((out/'results').glob('*.json'))),
                     'mirrored_results': len(list((mirror/'results').glob('*.json')))})
        print(json.dumps({'run_id': item['run_id'], 'arm': item['arm'],
                          'status': row['status'], 'ledger': row['ledger'],
                          'card_errors': len(row['card_errors']),
                          'error': row['error']}, sort_keys=True), flush=True)
    if sync_errors:
        raise RuntimeError('Drive mirror errors; local raw retained')
    return {'raw_results': len(list((out/'results').glob('*.json'))),
            'freeze_hash': manifest['hash']}


def score(out):
    require_colab()
    out = Path(out)
    if (out/'scoring.lock').exists():
        raise FileExistsError('score is one-shot')
    manifest = _checked_manifest(out)
    schedule = manifest['schedule']
    paths = sorted((out/'results').glob('*.json'))
    if len(schedule) != 8 or len(paths) != 8:
        raise RuntimeError('all raw episodes required before scoring')
    raw = {json.loads(p.read_text(encoding='utf-8'))['run_id']:
           json.loads(p.read_text(encoding='utf-8')) for p in paths}
    if set(raw) != {item['run_id'] for item in schedule}:
        raise RuntimeError('raw schedule mismatch')
    (out/'scoring.lock').write_text(datetime.now(timezone.utc).isoformat(), encoding='utf-8')
    rows = []
    for item in schedule:
        if sha(item['gold_path']) != item['gold_sha256']:
            raise RuntimeError('gold changed')
        gold = json.loads(Path(item['gold_path']).read_text(encoding='utf-8'))
        result = raw[item['run_id']]
        predicted = result['final']
        metric = grade(predicted, gold)
        truth = {frozenset(g['index']) for g in gold['answers']}
        got = {frozenset(g['index']) for g in predicted['answers']}
        row = {'run_id': item['run_id'], 'case_id': item['case_id'],
               'stratum': item['stratum'], 'arm': item['arm'],
               'partition_exact': int(got == truth),
               'NMI': metric['NMI'], 'answer': metric['answerScore'],
               'reason': metric['reasonScore'],
               'bad_partition': metric['badPartition'],
               'error': result['error'], 'ledger': result['ledger'],
               'supported_cards': sum(c.get('status') == 'supported' or
                                      c.get('support') == 'direct'
                                      for c in result['cards']),
               'partial_cards': sum(c.get('support') == 'partial'
                                    for c in result['cards']),
               'unknown_cards': sum(c.get('status') == 'unknown' or
                                    c.get('support') == 'none'
                                    for c in result['cards']),
               'card_errors': len(result['card_errors'])}
        atomic_json(out/'scores'/(item['run_id']+'.json'), row)
        rows.append(row)
    summary = {'source': manifest['source'], 'freeze_hash': manifest['hash'],
               'status': manifest['config']['stage']+'_not_paper_evidence',
               'metric_note': 'Local implementation of official ConfRAG formula; original scorer execution parity not established.',
               'arms': {}}
    for arm in ARMS:
        for stratum in ('all', 'conflict', 'ordinary'):
            subset = [r for r in rows if r['arm'] == arm and
                      (stratum == 'all' or r['stratum'] == stratum)]
            summary['arms'][arm+'/'+stratum] = {
                'n': len(subset),
                **{key: sum(r[key] for r in subset)/len(subset)
                   for key in ('partition_exact', 'NMI', 'answer', 'reason')},
                'errors': sum(r['error'] is not None for r in subset),
                'calls': sum(r['ledger']['calls'] for r in subset),
                'tokens': sum(r['ledger']['input_tokens']+r['ledger']['output_tokens']
                              for r in subset),
                'supported_cards': sum(r['supported_cards'] for r in subset),
                'partial_cards': sum(r['partial_cards'] for r in subset),
                'unknown_cards': sum(r['unknown_cards'] for r in subset),
                'card_errors': sum(r['card_errors'] for r in subset)}
    atomic_json(out/'summary.json', summary)
    return summary


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest='command', required=True)
    p = sub.add_parser('prepare')
    p.add_argument('--root', required=True)
    p.add_argument('--dataset', required=True)
    p.add_argument('--out', required=True)
    p.add_argument('--config', default='configs/confrag-reader-viability-v1.json')
    p = sub.add_parser('run')
    p.add_argument('--root', required=True)
    p.add_argument('--out', required=True)
    p.add_argument('--readiness', required=True)
    p.add_argument('--mirror', required=True)
    p = sub.add_parser('score')
    p.add_argument('--out', required=True)
    args = parser.parse_args()
    if args.command == 'prepare':
        result = prepare(args.root, args.dataset, args.out, args.config)
    elif args.command == 'run':
        result = run(args.root, args.out, args.readiness, args.mirror)
    else:
        result = score(args.out)
    print(json.dumps(result, sort_keys=True), flush=True)


if __name__ == '__main__':
    main()
