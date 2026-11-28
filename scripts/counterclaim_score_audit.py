"""Independent, case-paired audit of a frozen counterclaim development capture."""

import argparse
from collections import defaultdict
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import re
import subprocess

from hiveflow.common import atomic_json, digest, require_colab, source_manifest


def _sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def _norm(value):
    if value is True:
        return 'yes'
    if value is False:
        return 'no'
    if not isinstance(value, str):
        raise ValueError('unsupported answer type')
    return ' '.join(re.findall(r'[a-z0-9]+', value.casefold()))


def _score(row, gold, dataset):
    pred = {_norm(x) for x in row['final']['answers']}
    if dataset == 'ramdocs':
        truth = {_norm(x) for x in gold['gold_answers']}
        wrong = {_norm(x) for x in gold['wrong_answers']}
        conflict = len(truth) > 1
    else:
        truth = {_norm(x['answer']) for x in gold['answers']}
        wrong = set()
        conflict = bool(gold['conflicting_answer_pairs'])
    tp = len(pred & truth)
    precision = tp/len(pred) if pred else (1.0 if not truth else 0.0)
    recall = tp/len(truth) if truth else (1.0 if not pred else 0.0)
    return {'set_exact': int(pred == truth and not pred & wrong),
            'answer_precision': precision, 'answer_recall': recall,
            'answer_f1': 2*precision*recall/(precision+recall) if precision+recall else 0.,
            'unsupported_or_misinfo_count': len((pred-truth) | (pred & wrong)),
            'correct_omission_count': len(truth-pred),
            'conflict_present': conflict, 'misinfo_present': bool(wrong),
            'multiple_predicted': row['final']['resolution'] == 'multiple',
            'conflict_detection_correct': int((row['final']['resolution'] == 'multiple') == conflict)}


def audit(root, capture, out):
    require_colab()
    root, capture, out = Path(root), Path(capture), Path(out)
    if out.exists():
        raise FileExistsError(out)
    manifest = json.loads((capture/'manifest.json').read_text(encoding='utf-8'))
    expected = manifest.pop('hash')
    if digest(manifest) != expected:
        raise RuntimeError('capture freeze changed')
    manifest['hash'] = expected
    schedule = manifest['schedule']
    ids = [item['run_id'] for item in schedule]
    if len(set(ids)) != len(ids) or len(schedule) != 32:
        raise RuntimeError('schedule IDs or size changed')
    available = {p.stem: p for p in (capture/'results').glob('*.json')}
    if set(available) != set(ids):
        out.mkdir(parents=True)
        receipt = {'status': 'incomplete_raw_capture', 'scheduled': len(ids),
                   'found': len(available), 'missing': sorted(set(ids)-set(available)),
                   'unexpected': sorted(set(available)-set(ids)), 'capture_freeze': expected}
        atomic_json(out/'receipt.json', receipt)
        return receipt
    grouped = defaultdict(list)
    scored_rows = []
    disagreements = []
    for item in schedule:
        if _sha(item['public_path']) != item['public_sha256'] or \
                _sha(item['gold_path']) != item['gold_sha256']:
            raise RuntimeError('case input hash mismatch')
        row = json.loads(available[item['run_id']].read_text(encoding='utf-8'))
        gold = json.loads(Path(item['gold_path']).read_text(encoding='utf-8'))
        if (row['run_id'] != item['run_id'] or row['case_id'] != item['case_id'] or
                row['dataset'] != item['dataset'] or row['arm'] != item['arm'] or
                row['freeze_hash'] != expected or gold['case_id'] != item['case_id']):
            raise RuntimeError('scheduled/raw/gold identity mismatch')
        audit_score = _score(row, gold, row['dataset'])
        captured_path = capture/'scored'/(row['run_id']+'.json')
        if captured_path.exists():
            captured = json.loads(captured_path.read_text(encoding='utf-8'))['score']
            for key, value in audit_score.items():
                if key in captured and isinstance(value, (int, float)) and \
                        abs(value-captured[key]) > 1e-9:
                    disagreements.append({'run_id': row['run_id'], 'metric': key,
                                          'capture': captured[key], 'audit': value})
        record = {'run_id': row['run_id'], 'case_id': row['case_id'],
                  'dataset': row['dataset'], 'stratum': row['stratum'], 'arm': row['arm'],
                  'status': row['status'], 'error': row['error'],
                  'score': audit_score, 'ledger': row['ledger'],
                  'selected_warrants': len(row['selected']),
                  'rejected_warrants': len(row['rejected'])}
        scored_rows.append(record)
        grouped[row['arm']].append(record)
    case_arms = defaultdict(dict)
    for row in scored_rows:
        if row['arm'] in case_arms[row['case_id']]:
            raise RuntimeError('duplicate case/arm')
        case_arms[row['case_id']][row['arm']] = row
    if any(set(arms) != {'no_message', 'full_info', 'flat', 'contrast'} for arms in case_arms.values()):
        raise RuntimeError('unpaired case')
    out.mkdir(parents=True)
    for row in scored_rows:
        atomic_json(out/'rows'/(row['run_id']+'.json'), row)
    metrics = ('set_exact', 'answer_f1', 'answer_precision', 'answer_recall',
               'conflict_detection_correct')
    def aggregate(rows):
        return {'n': len(rows), **{key: sum(r['score'][key] for r in rows)/len(rows)
                                   for key in metrics},
                'errors': sum(r['error'] is not None for r in rows),
                'cost_incomplete': sum(r['ledger']['cost_incomplete'] for r in rows),
                'calls': sum(r['ledger']['calls'] for r in rows),
                'input_tokens': sum(r['ledger']['input_tokens'] for r in rows),
                'output_tokens': sum(r['ledger']['output_tokens'] for r in rows),
                'inference_seconds': sum(r['ledger']['inference_seconds'] for r in rows),
                'selected_warrants': sum(r['selected_warrants'] for r in rows),
                'rejected_warrants': sum(r['rejected_warrants'] for r in rows)}
    arm_summary = {arm: aggregate(rows) for arm, rows in grouped.items()}
    strata = defaultdict(list)
    for row in scored_rows:
        strata[(row['dataset'], row['stratum'], row['arm'])].append(row)
    contrasts = {}
    for baseline in ('flat', 'full_info', 'no_message'):
        paired = [(arms['contrast'], arms[baseline]) for _, arms in sorted(case_arms.items())]
        contrasts['contrast_minus_'+baseline] = {
            'n_cases': len(paired),
            **{key+'_mean_delta': sum(a['score'][key]-b['score'][key]
                                     for a,b in paired)/len(paired) for key in metrics},
            'exact_wins': sum(a['score']['set_exact'] > b['score']['set_exact'] for a,b in paired),
            'exact_losses': sum(a['score']['set_exact'] < b['score']['set_exact'] for a,b in paired),
            'exact_ties': sum(a['score']['set_exact'] == b['score']['set_exact'] for a,b in paired),
            'case_deltas': {a['case_id']: {key: a['score'][key]-b['score'][key]
                                           for key in metrics} for a,b in paired}}
    summary = {'status': 'development_diagnostic_not_paper_evidence',
               'capture_source': manifest['source'], 'capture_freeze': expected,
               'audit_source': subprocess.check_output(['git','rev-parse','HEAD'],cwd=root,
                                                       text=True).strip(),
               'audit_source_hashes': source_manifest(root),
               'scheduled': len(schedule), 'completed': len(scored_rows),
               'capture_score_disagreements': disagreements,
               'scorer': 'independent deterministic normalized answer-set match; not semantic entailment or author judge',
               'groups': arm_summary,
               'strata': {'/'.join(key): aggregate(rows) for key,rows in strata.items()},
               'paired': contrasts, 'created_utc': datetime.now(timezone.utc).isoformat()}
    atomic_json(out/'summary.json', summary)
    return summary


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--root', required=True)
    parser.add_argument('--capture', required=True)
    parser.add_argument('--out', required=True)
    args = parser.parse_args()
    summary = audit(args.root, args.capture, args.out)
    print(json.dumps({'status': summary['status'], 'scheduled': summary['scheduled'],
                      'completed': summary.get('completed'),
                      'score_disagreements': len(summary.get('capture_score_disagreements', []))}))


if __name__ == '__main__':
    main()
