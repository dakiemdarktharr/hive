"""Evaluator-only audit of a frozen HotpotQA pilot capture on Colab.

Follows the published HotpotQA answer/support/joint formulas. No new model calls.
Source: https://github.com/hotpotqa/hotpot/blob/3635853403a8735609ee997664e1528f4480762a/hotpot_evaluate_v1.py
"""
import argparse
from collections import Counter, defaultdict
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import re
import string
import subprocess

from hiveflow.common import atomic_json, digest, require_colab, source_manifest


OFFICIAL_SCORER_COMMIT = '3635853403a8735609ee997664e1528f4480762a'


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def normalize(value):
    text = value.lower()
    text = ''.join(c for c in text if c not in set(string.punctuation))
    return ' '.join(re.sub(r'\b(a|an|the)\b', ' ', text).split())


def answer(prediction, truth):
    p, g = normalize(prediction), normalize(truth)
    em = float(p == g)
    if (p in ('yes', 'no', 'noanswer') or g in ('yes', 'no', 'noanswer')) and p != g:
        return em, 0., 0., 0.
    overlap = sum((Counter(p.split()) & Counter(g.split())).values())
    if not overlap:
        return em, 0., 0., 0.
    precision, recall = overlap / len(p.split()), overlap / len(g.split())
    return em, 2*precision*recall/(precision+recall), precision, recall


def supporting(prediction, truth):
    p = {(c['title'], c['index']) for c in prediction}
    g = set(zip(truth['title'], truth['sent_id'])) if isinstance(truth, dict) else {
        (title, index) for title, index in truth}
    tp, fp, fn = len(p & g), len(p - g), len(g - p)
    precision = tp/(tp+fp) if tp+fp else 0.
    recall = tp/(tp+fn) if tp+fn else 0.
    f1 = 2*precision*recall/(precision+recall) if precision+recall else 0.
    return float(fp+fn == 0), f1, precision, recall


def metrics(prediction, gold):
    aem, af1, ap, ar = answer(prediction['answer'], gold['answer'])
    sem, sf1, sp, sr = supporting(prediction['citations'], gold['supporting_facts'])
    jp, jr = ap*sp, ar*sr
    jf1 = 2*jp*jr/(jp+jr) if jp+jr else 0.
    return {'answer_em': aem, 'answer_f1': af1, 'answer_precision': ap,
            'answer_recall': ar, 'support_em': sem, 'support_f1': sf1,
            'support_precision': sp, 'support_recall': sr, 'joint_em': aem*sem,
            'joint_f1': jf1, 'joint_precision': jp, 'joint_recall': jr}


def audit(root, capture, out):
    require_colab()
    root, capture, out = Path(root), Path(capture), Path(out)
    manifest = json.loads((capture / 'manifest.json').read_text(encoding='utf-8'))
    frozen_hash = manifest.pop('hash')
    if digest(manifest) != frozen_hash:
        raise RuntimeError('capture manifest changed')
    manifest['hash'] = frozen_hash
    expected = manifest['schedule']
    files = list((capture / 'results').glob('*.json'))
    if len(files) != len(expected) or len(expected) != 48:
        raise RuntimeError('raw capture incomplete; gold remains sealed')
    for offset in manifest['offsets']:
        if (sha(capture / 'public' / f'{offset}.json') != manifest['public_hashes'][str(offset)] or
                sha(capture / 'gold_sealed_until_scoring' / f'{offset}.json') != manifest['gold_hashes'][str(offset)]):
            raise RuntimeError('dataset view changed')
    out.mkdir(parents=True, exist_ok=False)
    source = subprocess.check_output(['git', 'rev-parse', 'HEAD'], cwd=root, text=True).strip()
    seen, groups, disagreements = set(), defaultdict(list), []
    for planned in expected:
        path = capture / 'results' / (planned['run_id'] + '.json')
        if not path.exists():
            raise RuntimeError('missing planned run '+planned['run_id'])
        row = json.loads(path.read_text(encoding='utf-8'))
        if (row['run_id'] != planned['run_id'] or row['offset'] != planned['offset'] or
                row['arm'] != planned['arm'] or row['seed'] != planned['seed'] or
                row['freeze_hash'] != frozen_hash or row['run_id'] in seen):
            raise RuntimeError('run mismatch or duplicate')
        seen.add(row['run_id'])
        gold = json.loads((capture / 'gold_sealed_until_scoring' /
                           f"{row['offset']}.json").read_text(encoding='utf-8'))
        if gold['id'] != row['case_id']:
            raise RuntimeError('gold/case mismatch')
        final = metrics(row['final'], gold)
        initial = metrics(row['initial'] or {'answer': '', 'citations': []}, gold)
        truth = gold['supporting_facts']
        titles = set(truth['title']) if isinstance(truth, dict) else {x[0] for x in truth}
        witnessed = {w['title'] for w in row['witnesses']}
        result = {**final, 'initial_answer_f1': initial['answer_f1'],
                  'beneficial_change': int(final['answer_f1'] > initial['answer_f1']),
                  'harmful_change': int(final['answer_f1'] < initial['answer_f1']),
                  'gold_title_coverage': len(titles & witnessed)/len(titles) if titles else 1.}
        original = capture / 'scored' / (row['run_id']+'.json')
        if original.exists():
            old = json.loads(original.read_text(encoding='utf-8'))['score']
            for key in ('answer_f1', 'answer_em', 'support_f1', 'support_em', 'joint_em'):
                if abs(old[key] - result[key]) > 1e-9:
                    disagreements.append({'run_id': row['run_id'], 'metric': key,
                                          'capture': old[key], 'audit': result[key]})
            if abs(old['joint_f1']-result['joint_f1']) > 1e-9:
                disagreements.append({'run_id': row['run_id'], 'metric': 'joint_f1',
                                      'capture': old['joint_f1'], 'audit': result['joint_f1']})
        scored = {'run_id': row['run_id'], 'offset': row['offset'], 'case_id': row['case_id'],
                  'arm': row['arm'], 'status': row['status'], 'error': row['error'],
                  'ledger': row['ledger'], 'initial': row['initial'], 'final': row['final'],
                  'selected': row['selected'], 'witnesses': row['witnesses'],
                  'rejected': row['rejected'], 'score': result}
        atomic_json(out / 'scored' / (row['run_id']+'.json'), scored)
        groups[row['arm']].append(scored)
    summary = {'capture_source': manifest['source'], 'capture_freeze': frozen_hash,
               'audit_source': source, 'audit_source_hashes': source_manifest(root),
               'official_scorer_commit': OFFICIAL_SCORER_COMMIT,
               'completed': len(seen), 'scheduled': len(expected),
               'scorer': 'HotpotQA official answer/support/joint formulas; original capture joint_f1 product repaired',
               'original_score_disagreements': disagreements, 'groups': {},
               'status': 'one development run, not heldout or paper evidence'}
    for arm, rows in groups.items():
        keys = ('answer_em', 'answer_f1', 'answer_precision', 'answer_recall',
                'support_em', 'support_f1', 'support_precision', 'support_recall',
                'joint_em', 'joint_f1', 'joint_precision', 'joint_recall',
                'initial_answer_f1', 'gold_title_coverage')
        summary['groups'][arm] = {
            **{key: sum(row['score'][key] for row in rows)/len(rows) for key in keys},
            'beneficial_changes': sum(row['score']['beneficial_change'] for row in rows),
            'harmful_changes': sum(row['score']['harmful_change'] for row in rows),
            'errors': sum(row['error'] is not None for row in rows),
            'calls': sum(row['ledger']['calls'] for row in rows),
            'input_tokens': sum(row['ledger']['input_tokens'] for row in rows),
            'output_tokens': sum(row['ledger']['output_tokens'] for row in rows),
            'inference_seconds': sum(row['ledger']['inference_seconds'] for row in rows),
            'witnesses': sum(len(row['witnesses']) for row in rows),
            'rejected': sum(len(row['rejected']) for row in rows), 'cases': len(rows)}
    atomic_json(out / 'summary.json', summary)
    atomic_json(out / 'receipt.json', {'capture_freeze': frozen_hash, 'audit_source': source,
        'completed': len(seen), 'scorer_disagreement_count': len(disagreements),
        'created_utc': datetime.now(timezone.utc).isoformat()})
    return summary


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--root', default='.')
    parser.add_argument('--capture', required=True)
    parser.add_argument('--out', required=True)
    args = parser.parse_args()
    result = audit(args.root, args.capture, args.out)
    print(json.dumps({'capture_freeze': result['capture_freeze'],
                      'scheduled': result['scheduled'], 'completed': result['completed'],
                      'score_disagreements': len(result['original_score_disagreements'])}))


if __name__ == '__main__':
    main()
