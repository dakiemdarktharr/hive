"""Independent, case-paired audit of frozen v3 development raw outputs."""

import argparse
from collections import defaultdict
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import re
import subprocess

from hiveflow.common import atomic_json, digest, require_colab, source_manifest


ARMS = {'no_message', 'full_info', 'flat', 'safe_parallel',
        'adaptive_no_gate', 'adaptive_gate'}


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


def _answer_score(answers, gold, dataset):
    pred = {_norm(a) for a in answers}
    if dataset == 'ramdocs':
        truth = {_norm(a) for a in gold['gold_answers']}
        wrong = {_norm(a) for a in gold['wrong_answers']}
    else:
        truth = {_norm(a['answer']) for a in gold['answers']}
        wrong = set()
    tp = len(pred & truth)
    precision = tp/len(pred) if pred else (1.0 if not truth else 0.0)
    recall = tp/len(truth) if truth else (1.0 if not pred else 0.0)
    return {'set_exact': int(pred == truth and not pred & wrong),
            'answer_precision': precision, 'answer_recall': recall,
            'answer_f1': 2*precision*recall/(precision+recall) if precision+recall else 0.0,
            'unsupported_or_misinfo_count': len((pred-truth) | (pred & wrong)),
            'correct_omission_count': len(truth-pred)}


def _score(row, gold):
    result = _answer_score(row['final']['answers'], gold, row['dataset'])
    conflict_gold = (bool(gold['conflicting_answer_pairs'])
                     if row['dataset'] == 'contraqa' else None)
    result['source_conflict_gold'] = conflict_gold
    result['source_conflict_correct'] = (
        int(row['final']['source_conflict'] == conflict_gold)
        if conflict_gold is not None else None)
    return result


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
    run_ids = [item['run_id'] for item in schedule]
    if len(schedule) != 48 or len(set(run_ids)) != 48:
        raise RuntimeError('unexpected v3 schedule')
    available = {p.stem: p for p in (capture/'results').glob('*.json')}
    if set(available) != set(run_ids):
        out.mkdir(parents=True)
        receipt = {'status': 'incomplete_raw_capture', 'scheduled': 48,
                   'found': len(available), 'missing': sorted(set(run_ids)-set(available)),
                   'unexpected': sorted(set(available)-set(run_ids)),
                   'capture_freeze': expected}
        atomic_json(out/'receipt.json', receipt)
        return receipt
    groups = defaultdict(list)
    cases = defaultdict(dict)
    rows, disagreements = [], []
    for item in schedule:
        if _sha(item['public_path']) != item['public_sha256'] or \
                _sha(item['gold_path']) != item['gold_sha256']:
            raise RuntimeError('case input hash changed')
        row = json.loads(available[item['run_id']].read_text(encoding='utf-8'))
        gold = json.loads(Path(item['gold_path']).read_text(encoding='utf-8'))
        if any(row[key] != item[key] for key in ('run_id', 'case_id', 'dataset', 'arm')) or \
                row['freeze_hash'] != expected or gold['case_id'] != row['case_id']:
            raise RuntimeError('schedule/raw/gold identity mismatch')
        checked = _score(row, gold)
        captured = json.loads((capture/'scored'/(row['run_id']+'.json')).read_text())['score']
        for key, value in checked.items():
            if key in captured and isinstance(value, (float, int)) and \
                    abs(value-captured[key]) > 1e-9:
                disagreements.append({'run_id': row['run_id'], 'metric': key,
                                      'capture': captured[key], 'audit': value})
        initial = (_answer_score(row['initial']['answers'], gold, row['dataset'])
                   if row['initial'] is not None else None)
        record = {'run_id': row['run_id'], 'case_id': row['case_id'],
                  'dataset': row['dataset'], 'stratum': row['stratum'],
                  'arm': row['arm'], 'status': row['status'], 'error': row['error'],
                  'score': checked, 'initial_score': initial, 'ledger': row['ledger'],
                  'selected_windows': len(row['selected']),
                  'rejected_windows': len(row['rejected']),
                  'gate': row['gate'], 'protected_answers': len(row['protection']),
                  'beneficial_repair': (int(initial['set_exact'] == 0 and checked['set_exact'] == 1)
                                        if initial is not None else None),
                  'harmful_flip': (int(initial['set_exact'] == 1 and checked['set_exact'] == 0)
                                   if initial is not None else None)}
        if row['arm'] in cases[row['case_id']]:
            raise RuntimeError('duplicate case/arm')
        cases[row['case_id']][row['arm']] = record
        groups[row['arm']].append(record)
        rows.append(record)
    if len(cases) != 8 or any(set(arms) != ARMS for arms in cases.values()):
        raise RuntimeError('unpaired cases')
    out.mkdir(parents=True)
    for row in rows:
        atomic_json(out/'rows'/(row['run_id']+'.json'), row)

    def aggregate(items):
        contra = [r for r in items if r['dataset'] == 'contraqa']
        with_initial = [r for r in items if r['initial_score'] is not None]
        return {'n': len(items),
                'set_exact': sum(r['score']['set_exact'] for r in items)/len(items),
                'answer_f1': sum(r['score']['answer_f1'] for r in items)/len(items),
                'contraqa_source_conflict_correct': (
                    sum(r['score']['source_conflict_correct'] for r in contra)/len(contra)
                    if contra else None),
                'beneficial_repairs': sum(r['beneficial_repair'] for r in with_initial),
                'harmful_flips': sum(r['harmful_flip'] for r in with_initial),
                'errors': sum(r['error'] is not None for r in items),
                'cost_incomplete': sum(r['ledger']['cost_incomplete'] for r in items),
                'calls': sum(r['ledger']['calls'] for r in items),
                'input_tokens': sum(r['ledger']['input_tokens'] for r in items),
                'output_tokens': sum(r['ledger']['output_tokens'] for r in items),
                'inference_seconds': sum(r['ledger']['inference_seconds'] for r in items),
                'selected_windows': sum(r['selected_windows'] for r in items),
                'rejected_windows': sum(r['rejected_windows'] for r in items),
                'gate_closed': sum(r['gate'] is not None and not r['gate']['revise'] for r in items),
                'protected_answers': sum(r['protected_answers'] for r in items)}

    strata = defaultdict(list)
    for row in rows:
        strata[(row['dataset'], row['stratum'], row['arm'])].append(row)
    paired = {}
    for baseline in ('flat', 'safe_parallel', 'adaptive_no_gate',
                     'no_message', 'full_info'):
        pairs = [(arms['adaptive_gate'], arms[baseline])
                 for _, arms in sorted(cases.items())]
        paired['adaptive_gate_minus_'+baseline] = {
            'n_cases': len(pairs),
            'exact_mean_delta': sum(a['score']['set_exact']-b['score']['set_exact']
                                    for a,b in pairs)/len(pairs),
            'f1_mean_delta': sum(a['score']['answer_f1']-b['score']['answer_f1']
                                 for a,b in pairs)/len(pairs),
            'exact_wins': sum(a['score']['set_exact'] > b['score']['set_exact'] for a,b in pairs),
            'exact_losses': sum(a['score']['set_exact'] < b['score']['set_exact'] for a,b in pairs),
            'exact_ties': sum(a['score']['set_exact'] == b['score']['set_exact'] for a,b in pairs),
            'case_deltas': {a['case_id']: {
                'exact': a['score']['set_exact']-b['score']['set_exact'],
                'f1': a['score']['answer_f1']-b['score']['answer_f1']}
                for a,b in pairs}}
    summary = {'status': 'development_diagnostic_not_paper_evidence',
               'capture_source': manifest['source'], 'capture_freeze': expected,
               'audit_source': subprocess.check_output(['git','rev-parse','HEAD'],
                    cwd=root, text=True).strip(),
               'audit_source_hashes': source_manifest(root),
               'scheduled': len(schedule), 'completed': len(rows),
               'capture_score_disagreements': disagreements,
               'scorer': 'independent custom normalized answer-set match; ContraQA explicit conflict-pair label only; no semantic entailment',
               'groups': {arm: aggregate(items) for arm, items in groups.items()},
               'strata': {'/'.join(key): aggregate(items) for key,items in strata.items()},
               'paired': paired,
               'created_utc': datetime.now(timezone.utc).isoformat()}
    atomic_json(out/'summary.json', summary)
    return summary


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--root', required=True)
    parser.add_argument('--capture', required=True)
    parser.add_argument('--out', required=True)
    args = parser.parse_args()
    summary = audit(args.root, args.capture, args.out)
    print(json.dumps({'status': summary['status'],
                      'scheduled': summary['scheduled'],
                      'completed': summary.get('completed'),
                      'score_disagreements': len(summary.get('capture_score_disagreements', []))}))


if __name__ == '__main__':
    main()
