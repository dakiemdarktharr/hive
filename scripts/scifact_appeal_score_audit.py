"""Hosted, evaluator-only rescue of complete frozen appeal predictions.

The original capture at 9437c3b leaves prediction_any null on inactive
repeat-review episodes. This script preserves those raw files, supplies the
unchanged primary prediction for that secondary *scoring* view, and records
every normalization. It does not run or resume model inference.
"""
import argparse
from collections import defaultdict
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import subprocess

from hiveflow.common import atomic_json, digest, require_colab
from hiveflow.scifact import read_jsonl, score_evidence, summarize_scores


def _sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def audit(capture, data, out, readiness, capture_source, capture_freeze):
    require_colab()
    capture, data, out = Path(capture), Path(data), Path(out)
    manifest = json.loads((capture / 'manifest.json').read_text(encoding='utf-8'))
    frozen = dict(manifest)
    freeze = frozen.pop('hash')
    if (digest(frozen) != freeze or freeze != capture_freeze or
            manifest['source'] != capture_source or
            manifest['config']['stage'] != 'development_contested_veto_replay' or
            manifest['config']['confirmation_eligible'] or
            manifest['config']['split'] != 'train'):
        raise RuntimeError('capture source, scope or freeze mismatch')
    audit_source = subprocess.check_output(['git', 'rev-parse', 'HEAD'], text=True).strip()
    ready = json.loads(Path(readiness).read_text(encoding='utf-8'))
    if ready.get('source') != audit_source or ready.get('status') != 'passed':
        raise RuntimeError('same-source hosted audit contracts required')
    for name, expected in manifest['data']['hashes'].items():
        if _sha(data / name) != expected:
            raise RuntimeError('SciFact file changed: ' + name)
    state = json.loads((capture / 'driver-state.json').read_text(encoding='utf-8'))
    schedule = manifest['schedule']
    paths = sorted((capture / 'results').glob('*.json'))
    IDs = {case['run_id'] for case in schedule}
    if (len(schedule) != 192 or len(IDs) != 192 or len(paths) != 192 or
            {path.stem for path in paths} != IDs or state['completed_results'] != 192):
        raise RuntimeError('all 192 raw predictions required before gold is loaded')
    raw_hashes = {path.name: _sha(path) for path in paths}
    rows = [json.loads(path.read_text(encoding='utf-8')) for path in paths]
    cases = {case['run_id']: case for case in schedule}
    for row in rows:
        case = cases[row['run_id']]
        if (row['freeze_hash'] != freeze or row['claim_id'] != case['claim_id'] or
                row['base_method'] != case['branch'] or row['arm'] != case['arm'] or
                row['seed'] != case['seed']):
            raise RuntimeError('raw prediction is inconsistent with frozen schedule')
    out.mkdir(parents=True, exist_ok=False)
    atomic_json(out / 'raw-sha256.json', raw_hashes)
    # This is the first point at which the audit process reads gold labels.
    gold = {str(item['id']): item for item in read_jsonl(data / 'claims_train.jsonl')}
    groups = defaultdict(list)
    packet_counts = defaultdict(lambda: {'correct_vetoes': 0, 'incorrect_vetoes': 0,
                                         'correct_restored': 0, 'incorrect_restored': 0})
    inactive_repeat_normalizations = 0
    for row in rows:
        scored = dict(row)
        scored['score'] = score_evidence(gold[str(row['claim_id'])], row['prediction'],
                                         [item['doc_id'] for item in row['retrieved']])
        if row['arm'] == 'repeat_review':
            secondary = row['prediction_any']
            if secondary is None:
                if row['target_doc_id'] is not None:
                    raise RuntimeError('active repeat has no secondary prediction')
                secondary = row['prediction']
                inactive_repeat_normalizations += 1
            scored['score_any'] = score_evidence(gold[str(row['claim_id'])], secondary,
                                                 [item['doc_id'] for item in row['retrieved']])
            scored['secondary_scoring_prediction'] = secondary
        target = row['target_doc_id']
        if target is None:
            scored['target_correct_offline'] = None
        else:
            proposal = row['initial_proposal'][target]
            correct = score_evidence(gold[str(row['claim_id'])], {target: proposal},
                                     [target])['correct_abstracts'] == 1
            scored['target_correct_offline'] = correct
            count = packet_counts[(row['base_method'], row['arm'])]
            count['correct_vetoes' if correct else 'incorrect_vetoes'] += 1
            if target in row['prediction']:
                count['correct_restored' if correct else 'incorrect_restored'] += 1
        atomic_json(out / 'scored' / (row['run_id'] + '.json'), scored)
        groups[(row['base_method'], row['arm'])].append(scored)
    summary = {'capture_source': capture_source, 'audit_source': audit_source,
               'capture_freeze_hash': freeze, 'stage': manifest['config']['stage'],
               'scheduled': 192, 'completed': len(rows), 'groups': {},
               'inactive_repeat_normalizations': inactive_repeat_normalizations,
               'raw_results_hash': digest(raw_hashes),
               'inference_status': 'reused-train isolated replay, not heldout or end-to-end',
               'audit_status': 'evaluator-only; no model weights or inference'}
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
    atomic_json(out / 'audit-manifest.json', {
        'capture_source': capture_source, 'audit_source': audit_source,
        'capture_freeze_hash': freeze, 'raw_results_hash': summary['raw_results_hash'],
        'readiness_source': ready['source'], 'gold_loaded_after_raw_validation': True,
        'scored_count': len(rows), 'inactive_repeat_normalizations': inactive_repeat_normalizations,
        'finished_utc': datetime.now(timezone.utc).isoformat()})
    return summary


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--capture', required=True)
    parser.add_argument('--data', required=True)
    parser.add_argument('--out', required=True)
    parser.add_argument('--readiness', required=True)
    parser.add_argument('--capture-source', required=True)
    parser.add_argument('--capture-freeze', required=True)
    args = parser.parse_args()
    result = audit(args.capture, args.data, args.out, args.readiness,
                   args.capture_source, args.capture_freeze)
    print(json.dumps({'capture_freeze_hash': result['capture_freeze_hash'],
                      'scored': result['completed'],
                      'inactive_repeat_normalizations': result['inactive_repeat_normalizations'],
                      'out': args.out}))


if __name__ == '__main__':
    main()
