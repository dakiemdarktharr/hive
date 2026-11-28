"""Frozen, hosted-only development replay of veto appeal on public pilot states."""
import argparse
from collections import defaultdict
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import random
import subprocess
import zipfile

from hiveflow.common import atomic_json, digest, require_colab, source_manifest
from hiveflow.scifact import SciFactView, prepare_scifact, read_jsonl, score_evidence, summarize_scores
from hiveflow.scifact_appeal import ARMS, run_replay_case, target_veto


FIELDS = ('claim_id', 'method', 'seed', 'freeze_hash', 'run_id', 'prediction',
          'before_pruning', 'pruning_review', 'worker_reports', 'retrieved',
          'ledger', 'error')
BRANCHES = ('direct_prune', 'peer_prune')


def _sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def public_pilot_rows(path, config):
    """Strip prior gold-derived scores before any replay prompt or schedule exists."""
    if _sha(path) != config['pilot_public_zip_sha256']:
        raise RuntimeError('public pilot archive checksum mismatch')
    rows = {}
    with zipfile.ZipFile(path) as package:
        names = sorted(n for n in package.namelist()
                       if n.startswith('numerical/') and n.endswith('.json'))
        if len(names) != 192:
            raise RuntimeError('expected complete 192-row public pilot capture')
        for name in names:
            original = json.loads(package.read(name))
            if original['freeze_hash'] != config['pilot_freeze']:
                raise RuntimeError('pilot freeze mismatch')
            if original['method'] not in BRANCHES:
                continue
            row = {key: original[key] for key in FIELDS}
            if set(row) != set(FIELDS) or 'score' in row:
                raise RuntimeError('pilot projection is not public-only')
            key = (row['claim_id'], row['method'])
            if key in rows:
                raise RuntimeError('duplicate pilot branch')
            rows[key] = row
    ids = {k[0] for k in rows}
    if len(ids) != config['case_count'] or len(rows) != 2 * len(ids):
        raise RuntimeError('missing pilot branch or claim')
    if any({method for claim, method in rows if claim == claim_id} != set(BRANCHES)
           for claim_id in ids):
        raise RuntimeError('branch asymmetry')
    if any(row['seed'] != 197 for row in rows.values()):
        raise RuntimeError('pilot seed mismatch')
    return rows


def prepare(root, config_path, pilot_zip, data_path, out):
    require_colab()
    root, out = Path(root), Path(out)
    config = json.loads((root / config_path).read_text(encoding='utf-8'))
    if (config['stage'] != 'development_contested_veto_replay' or
            config['split'] != 'train' or config['confirmation_eligible'] or
            tuple(config['arms']) != ARMS or tuple(config['branches']) != BRANCHES or
            config['extra_budget'] != {'max_calls': 2, 'max_tokens': 12000} or
            config['episodes'] != 192 or config['case_count'] != 32):
        raise ValueError('unexpected replay configuration')
    rows = public_pilot_rows(pilot_zip, config)
    out.mkdir(parents=True, exist_ok=False)
    source = prepare_scifact(data_path, config['data_url'], config['data_sha256'],
                             config['data_bytes'])
    view = SciFactView(Path(data_path) / 'corpus.jsonl',
                       Path(data_path) / 'public_claims_train.jsonl')
    for (claim_id, method), row in rows.items():
        if str(claim_id) not in view.claims:
            raise RuntimeError('pilot claim absent in public view')
        if [x['doc_id'] for x in view.retrieve(claim_id, 3)] != [x['doc_id'] for x in row['retrieved']]:
            raise RuntimeError('retrieval changed for '+str((claim_id, method)))
        target = target_veto(row)
        if target is not None and target not in view.docs:
            raise RuntimeError('veto target source absent')
    for (claim_id, method), row in rows.items():
        atomic_json(out / 'inputs' / f'{claim_id}-{method}.json', row)
    schedule = [{'claim_id': claim_id, 'branch': method, 'arm': arm, 'seed': rows[(claim_id, method)]['seed']}
                for claim_id, method in sorted(rows) for arm in ARMS]
    random.Random(config['schedule_seed']).shuffle(schedule)
    for i, case in enumerate(schedule):
        case['run_id'] = f'{i:03d}-' + digest(case)[:16]
    manifest = {'config': config, 'source': subprocess.check_output(
        ['git', 'rev-parse', 'HEAD'], cwd=root, text=True).strip(),
        'source_hashes': source_manifest(root), 'pilot_zip_sha256': _sha(pilot_zip),
        'data': source, 'inputs_hash': digest([rows[key] for key in sorted(rows)]), 'schedule': schedule,
        'created_utc': datetime.now(timezone.utc).isoformat(),
        'policy_input_contract': 'SciFact id, claim, retrieved full abstract, frozen proposal and veto; no gold',
        'evaluation_contract': 'gold file loaded only after all 192 raw predictions are saved',
        'scope': config['scope']}
    manifest['hash'] = digest(manifest)
    atomic_json(out / 'manifest.json', manifest)
    return manifest


def run(root, out, data_path, readiness_path):
    require_colab()
    from hiveflow.model import TransformersModel
    root, out, data_path = Path(root), Path(out), Path(data_path)
    manifest = json.loads((out / 'manifest.json').read_text(encoding='utf-8'))
    expected = manifest.pop('hash')
    if digest(manifest) != expected:
        raise RuntimeError('replay freeze mutated')
    manifest['hash'] = expected
    current = subprocess.check_output(['git', 'rev-parse', 'HEAD'], cwd=root, text=True).strip()
    readiness = json.loads(Path(readiness_path).read_text(encoding='utf-8'))
    if current != manifest['source'] or readiness.get('source') != current or readiness.get('status') != 'passed':
        raise RuntimeError('passing same-source hosted contracts required')
    if source_manifest(root) != manifest['source_hashes']:
        raise RuntimeError('source/config/notebook changed after freeze')
    if any(_sha(data_path / name) != sha for name, sha in manifest['data']['hashes'].items()):
        raise RuntimeError('dataset changed after freeze')
    inputs = {(row['claim_id'], row['method']): row for path in sorted((out / 'inputs').glob('*.json'))
              for row in [json.loads(path.read_text(encoding='utf-8'))]}
    if len(inputs) != 64 or digest([inputs[key] for key in sorted(inputs)]) != manifest['inputs_hash']:
        raise RuntimeError('public pilot inputs changed after freeze')
    if len(manifest['schedule']) != 192 or (out / 'driver.lock').exists():
        raise RuntimeError('invalid schedule or prior run attempt')
    view = SciFactView(data_path / 'corpus.jsonl', data_path / 'public_claims_train.jsonl')
    (out / 'driver.lock').write_text(datetime.now(timezone.utc).isoformat(), encoding='utf-8')
    rows = []
    try:
        model = TransformersModel(manifest['config']['model'])
        atomic_json(out / 'model-runtime.json', model.metadata())
        for case in manifest['schedule']:
            target = out / 'results' / (case['run_id'] + '.json')
            if target.exists():
                raise RuntimeError('refusing to overwrite replay result')
            base = inputs[(case['claim_id'], case['branch'])]
            def progress(event, case=case):
                atomic_json(out / 'progress' / (case['run_id'] + '.json'), {**case, **event})
            result = run_replay_case(model, view, base, case['arm'], case['seed'],
                                     manifest['config']['extra_budget'], progress)
            result.update(run_id=case['run_id'], freeze_hash=expected)
            atomic_json(target, result)
            rows.append(result)
        # Complete schedule is materialized before any gold labels enter this process.
        if len(rows) != 192 or len(list((out / 'results').glob('*.json'))) != 192:
            raise RuntimeError('incomplete replay prediction schedule')
        gold = {str(x['id']): x for x in read_jsonl(data_path / 'claims_train.jsonl')}
        groups = defaultdict(list)
        packet_counts = defaultdict(lambda: {'correct_vetoes': 0, 'incorrect_vetoes': 0,
                                             'correct_restored': 0, 'incorrect_restored': 0})
        for row in rows:
            row['score'] = score_evidence(gold[str(row['claim_id'])], row['prediction'],
                                          [r['doc_id'] for r in row['retrieved']])
            if row['arm'] == 'repeat_review':
                row['score_any'] = score_evidence(gold[str(row['claim_id'])], row['prediction_any'],
                                                  [r['doc_id'] for r in row['retrieved']])
            target = row['target_doc_id']
            if target is not None:
                proposal = row['initial_proposal'][target]
                correct = score_evidence(gold[str(row['claim_id'])], {target: proposal},
                                         [target])['correct_abstracts'] == 1
                row['target_correct_offline'] = correct
                count = packet_counts[(row['base_method'], row['arm'])]
                count['correct_vetoes' if correct else 'incorrect_vetoes'] += 1
                if target in row['prediction']:
                    count['correct_restored' if correct else 'incorrect_restored'] += 1
            else:
                row['target_correct_offline'] = None
            atomic_json(out / 'scored' / (row['run_id'] + '.json'), row)
            groups[(row['base_method'], row['arm'])].append(row)
        summary = {'freeze_hash': expected, 'stage': manifest['config']['stage'],
                   'scheduled': 192, 'completed': len(rows), 'groups': {},
                   'inference_status': 'reused-train isolated replay, not heldout or end-to-end'}
        for key, values in groups.items():
            name = '/'.join(key)
            summary['groups'][name] = {**summarize_scores(values), **packet_counts[key],
                'active_targets': sum(r['target_doc_id'] is not None for r in values),
                'extra_calls': sum(r['extra_ledger']['calls'] for r in values),
                'extra_attempted_calls': sum(r['extra_ledger']['attempted_calls'] for r in values),
                'extra_input_tokens': sum(r['extra_ledger']['input_tokens'] for r in values),
                'extra_output_tokens': sum(r['extra_ledger']['output_tokens'] for r in values),
                'extra_inference_seconds': sum(r['extra_ledger']['inference_seconds'] for r in values),
                'wall_seconds': sum(r['wall_seconds'] for r in values)}
            if key[1] == 'repeat_review':
                summary['groups'][name]['either_K_secondary'] = summarize_scores(
                    [{**r, 'score': r['score_any']} for r in values])
        atomic_json(out / 'summary.json', summary)
        return summary
    finally:
        atomic_json(out / 'driver-state.json', {'completed_results': len(rows),
                    'scheduled': 192, 'finished_utc': datetime.now(timezone.utc).isoformat()})


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('stage', choices=('prepare', 'run'))
    parser.add_argument('--root', default='.')
    parser.add_argument('--config', default='configs/scifact-appeal-replay.json')
    parser.add_argument('--pilot-zip')
    parser.add_argument('--data', required=True)
    parser.add_argument('--out', required=True)
    parser.add_argument('--readiness')
    args = parser.parse_args()
    result = (prepare(args.root, args.config, args.pilot_zip, args.data, args.out)
              if args.stage == 'prepare' else run(args.root, args.out, args.data, args.readiness))
    print(json.dumps({'hash': result.get('hash', result.get('freeze_hash')),
                      'scheduled': len(result.get('schedule', [])) or result.get('scheduled'),
                      'completed': result.get('completed'), 'out': args.out}))


if __name__ == '__main__':
    main()
