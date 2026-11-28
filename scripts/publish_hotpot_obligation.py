"""Create a source-text-free numerical package from the hosted audit.

The private capture contains full HotpotQA paragraphs and model prompts. Only
explicitly allowlisted numeric fields enter the public ZIP.
"""
import argparse
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import zipfile

from hiveflow.common import atomic_json, canonical, digest


NUMERIC_SCORE = ('answer_em', 'answer_f1', 'answer_precision', 'answer_recall',
                 'support_em', 'support_f1', 'support_precision', 'support_recall',
                 'joint_em', 'joint_f1', 'joint_precision', 'joint_recall',
                 'initial_answer_f1', 'beneficial_change', 'harmful_change',
                 'gold_title_coverage')
NUMERIC_COST = ('calls', 'attempted_calls', 'input_tokens', 'output_tokens',
                'inference_seconds')
ARMS = ('no_message', 'self_reflect', 'source_blind', 'peer_obligation',
        'full_info', 'full_info_reflect')
GROUP_METRICS = ('answer_em', 'answer_f1', 'answer_precision', 'answer_recall',
                 'beneficial_changes', 'calls', 'cases', 'errors',
                 'gold_title_coverage', 'harmful_changes', 'inference_seconds',
                 'initial_answer_f1', 'input_tokens', 'joint_em', 'joint_f1',
                 'joint_precision', 'joint_recall', 'output_tokens', 'rejected',
                 'support_em', 'support_f1', 'support_precision',
                 'support_recall', 'witnesses')


def _sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def _safe_tree(value):
    if isinstance(value, dict):
        for key, item in value.items():
            if key in {'answer', 'question', 'prompt', 'text', 'sentences', 'title',
                       'initial', 'final', 'witnesses', 'calls_raw', 'attempts', 'gold'}:
                raise ValueError('private field in public projection: '+key)
            _safe_tree(item)
    elif isinstance(value, list):
        for item in value:
            _safe_tree(item)
    elif isinstance(value, str):
        if len(value) > 128:
            raise ValueError('unexpected long string in public projection')
    elif value is not None and not isinstance(value, (int, float, bool)):
        raise ValueError('unexpected public projection type')


def project(row):
    if row['arm'] not in ARMS or row['score'].keys() != set(NUMERIC_SCORE):
        raise ValueError('unexpected arm or score fields')
    score = {key: row['score'][key] for key in NUMERIC_SCORE}
    ledger = {key: row['ledger'][key] for key in NUMERIC_COST}
    if not all(isinstance(value, (int, float)) and not isinstance(value, bool)
               for value in [*score.values(), *ledger.values()]):
        raise ValueError('missing or invalid numeric metric')
    error = row['error']
    if type(row['ledger'].get('cost_incomplete')) is not bool:
        raise ValueError('missing cost completeness flag')
    ledger['cost_incomplete'] = row['ledger']['cost_incomplete']
    result = {'run_id': row['run_id'], 'case_hash': digest(row['case_id']),
              'arm': row['arm'], 'status': row['status'],
              'error_type': error['type'] if error else None,
              'ledger': ledger, 'score': score,
              'selected_count': len(row['selected']),
              'admitted_witness_count': len(row['witnesses']),
              'rejected_count': len(row['rejected'])}
    _safe_tree(result)
    return result


def public_groups(groups):
    if set(groups) != set(ARMS):
        raise ValueError('unexpected group arms')
    projected = {}
    for arm in ARMS:
        metrics = groups[arm]
        if set(metrics) != set(GROUP_METRICS):
            raise ValueError('unexpected group metrics')
        projected[arm] = {('admitted_witnesses' if key == 'witnesses' else key):
                          metrics[key] for key in GROUP_METRICS}
    _safe_tree(projected)
    return projected


def publish(capture, audit, out_zip, receipt):
    capture, audit, out_zip, receipt = map(Path, (capture, audit, out_zip, receipt))
    manifest = json.loads((capture / 'manifest.json').read_text(encoding='utf-8'))
    expected = manifest.pop('hash')
    if digest(manifest) != expected:
        raise RuntimeError('capture freeze changed')
    manifest['hash'] = expected
    summary = json.loads((audit / 'summary.json').read_text(encoding='utf-8'))
    if (summary['capture_freeze'] != expected or summary['capture_source'] != manifest['source'] or
            summary['completed'] != summary['scheduled'] or summary['scheduled'] != 48):
        raise RuntimeError('complete matching hosted audit required')
    rows = []
    for planned in manifest['schedule']:
        path = audit / 'scored' / (planned['run_id']+'.json')
        if not path.exists():
            raise RuntimeError('audit row missing')
        raw = json.loads(path.read_text(encoding='utf-8'))
        if raw['run_id'] != planned['run_id'] or raw['arm'] != planned['arm'] or raw[
                'offset'] != planned['offset']:
            raise RuntimeError('audit schedule mismatch')
        rows.append(project(raw))
    if len(rows) != 48 or len({r['run_id'] for r in rows}) != 48:
        raise RuntimeError('incomplete numerical projection')
    public_summary = {'capture_freeze': expected, 'capture_source': manifest['source'],
        'audit_source': summary['audit_source'], 'scheduled': 48, 'completed': 48,
        'scope': 'eight HotpotQA train cases, one seeded run; no confirmation or novelty claim',
        'dataset': manifest['config']['dataset'],
        'dataset_revision': manifest['config']['dataset_revision'],
        'model': manifest['config']['model'], 'groups': public_groups(summary['groups']),
        'scorer_disagreement_count': len(summary['original_score_disagreements'])}
    _safe_tree(public_summary)
    out_zip.parent.mkdir(parents=True, exist_ok=True)
    if out_zip.exists() or receipt.exists():
        raise FileExistsError('refusing to replace published package')
    with zipfile.ZipFile(out_zip, 'x', compression=zipfile.ZIP_DEFLATED,
                         compresslevel=9) as package:
        package.writestr('numerical/summary.json', canonical(public_summary))
        for row in rows:
            package.writestr('numerical/rows/'+row['run_id']+'.json', canonical(row))
    with zipfile.ZipFile(out_zip) as package:
        for name in package.namelist():
            _safe_tree(json.loads(package.read(name)))
    record = {'capture_freeze': expected, 'capture_source': manifest['source'],
              'audit_source': summary['audit_source'], 'scheduled': 48,
              'published_rows': len(rows), 'zip_sha256': _sha(out_zip),
              'zip_bytes': out_zip.stat().st_size,
              'created_utc': datetime.now(timezone.utc).isoformat(),
              'content_contract': 'allowlisted numeric metrics/costs and hashed case IDs only; no source or model text'}
    atomic_json(receipt, record)
    return record


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--capture', required=True)
    parser.add_argument('--audit', required=True)
    parser.add_argument('--zip', required=True)
    parser.add_argument('--receipt', required=True)
    args = parser.parse_args()
    print(json.dumps(publish(args.capture, args.audit, args.zip, args.receipt)))


if __name__ == '__main__':
    main()
