"""Hosted-only, gold-blind HotpotQA development pilot. Not a paper result."""
import argparse
from collections import Counter, defaultdict
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import random
import re
import string
import subprocess
import time
from urllib.parse import urlencode
from urllib.request import Request, urlopen

from hiveflow.common import atomic_json, canonical, digest, require_colab, source_manifest
from hiveflow.protocol import Ledger
from hiveflow.scifact_format import SchemaModel
from hiveflow.source_obligations import (
    admissible_revision, full_info_prompt, initial_prompt, local_documents,
    make_obligation, make_witness, parse_exact, public_case, response_schema,
    revision_prompt, route, source_text, valid_citations, verify_witness,
)


ARMS = ('no_message', 'self_reflect', 'source_blind', 'peer_obligation',
        'full_info', 'full_info_reflect')


def _sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def _dataset_row(config, offset):
    parameters = {'dataset': config['dataset'], 'config': config['dataset_config'],
                  'split': config['split'], 'offset': offset, 'length': 1}
    url = 'https://datasets-server.huggingface.co/rows?' + urlencode(parameters)
    with urlopen(Request(url, headers={'User-Agent': 'HiveFlow-research/0.1'}),
                 timeout=60) as response:
        packet = json.load(response)
    if packet['partial'] or packet['num_rows_total'] != config['dataset_rows'] or len(
            packet['rows']) != 1 or packet['rows'][0]['row_idx'] != offset:
        raise RuntimeError('dataset server returned incomplete or changed row')
    if packet['rows'][0].get('truncated_cells'):
        raise RuntimeError('dataset server truncated a source')
    return packet['rows'][0]['row']


def prepare(root, config_path, out):
    require_colab()
    root, out = Path(root), Path(out)
    config = json.loads((root / config_path).read_text(encoding='utf-8'))
    if (config['stage'] != 'development_source_obligation_pilot' or
            config['confirmation_eligible'] or config['split'] != 'train' or
            tuple(config['arms']) != ARMS or config['episodes'] != config['case_count'] * len(ARMS)):
        raise ValueError('unexpected development configuration')
    current = subprocess.check_output(['git', 'rev-parse', 'HEAD'], cwd=root, text=True).strip()
    dataset = subprocess.check_output(['git', 'ls-remote',
        'https://huggingface.co/datasets/'+config['dataset'], 'HEAD'],
        cwd=root, text=True, timeout=60).split()[0]
    if dataset != config['dataset_revision']:
        raise RuntimeError('dataset repository changed; freeze a new revision before run')
    offsets = sorted(random.Random(config['offset_seed']).sample(range(config['dataset_rows']),
                                                       config['case_count']))
    out.mkdir(parents=True, exist_ok=False)
    public_hashes, private_hashes, ids = {}, {}, []
    for offset in offsets:
        raw = _dataset_row(config, offset)
        case = public_case(raw, config['peer_count'])
        if len(case['documents']) != 10:
            raise RuntimeError('HotpotQA distractor case must have ten paragraphs')
        public = out / 'public' / f'{offset}.json'
        gold = out / 'gold_sealed_until_scoring' / f'{offset}.json'
        atomic_json(public, case)
        atomic_json(gold, {'id': case['id'], 'answer': raw['answer'],
                           'supporting_facts': raw['supporting_facts']})
        public_hashes[str(offset)] = _sha(public)
        private_hashes[str(offset)] = _sha(gold)
        ids.append(case['id'])
    if len(set(ids)) != len(ids):
        raise RuntimeError('duplicate sampled task ID')
    schedule = [{'offset': offset, 'arm': arm, 'seed': 127000 + offset % 100000}
                for offset in offsets for arm in ARMS]
    random.Random(config['schedule_seed']).shuffle(schedule)
    for j, item in enumerate(schedule):
        item['run_id'] = f'{j:03d}-' + digest(item)[:16]
    manifest = {'config': config, 'source': current, 'source_hashes': source_manifest(root),
                'dataset_revision_observed': dataset, 'offsets': offsets, 'case_ids': ids,
                'public_hashes': public_hashes, 'gold_hashes': private_hashes,
                'schedule': schedule, 'created_utc': datetime.now(timezone.utc).isoformat(),
                'gold_boundary': 'policy reads public/ only; gold files loaded after all scheduled raw results exist',
                'scope': config['scope']}
    manifest['hash'] = digest(manifest)
    atomic_json(out / 'manifest.json', manifest)
    return manifest


def _parse_initial(raw, case):
    initial = parse_exact(raw, ('answer', 'need', 'status', 'citations'))
    make_obligation(case, initial)
    return initial


def _parse_final(raw, documents):
    final = parse_exact(raw, ('answer', 'citations'))
    if not isinstance(final['answer'], str) or not valid_citations(final['citations'], documents):
        raise ValueError('invalid final answer or source citation')
    return final


def _reflection_prompt(case, initial, full):
    docs = case['documents'] if full else local_documents(case)
    return ('Independently reconsider the answer using only the supplied documents. The previous '
            'answer may be wrong. Cite at most six supplied sentence indices. Return only JSON with '
            'answer and citations.\nDATA: '+canonical({
                'question': case['question'], 'previous_answer': initial['answer'],
                'documents': [source_text(d) for d in docs]})+'\nJSON:\n')


def episode(model, case, arm, seed, budget, max_witnesses, progress=None):
    if arm not in ARMS:
        raise ValueError(arm)
    ledger = Ledger(budget['max_calls'], budget['max_tokens'])
    if progress:
        ledger.progress = lambda state: progress({'ledger': ledger.summary(),
            'calls': ledger.calls, 'attempts': ledger.attempts, **state})
    started = time.perf_counter()
    initial = final = None
    selected = witnesses = rejected = []
    error = None
    status = 'not_started'
    try:
        full = arm in ('full_info', 'full_info_reflect')
        if full:
            raw = ledger.call(SchemaModel(model, response_schema(case['documents'])),
                              full_info_prompt(case), seed, 'full_info')
            final = _parse_final(raw, case['documents'])
            initial = {'answer': final['answer'], 'citations': final['citations']}
            status = 'full_info_first'
        else:
            raw = ledger.call(SchemaModel(model, response_schema(local_documents(case), True)),
                              initial_prompt(case), seed, 'local_initial')
            initial = _parse_initial(raw, case)
            final = {'answer': initial['answer'], 'citations': initial['citations']}
            status = 'local_initial'
        if arm in ('self_reflect', 'full_info_reflect'):
            docs = case['documents'] if full else local_documents(case)
            raw = ledger.call(SchemaModel(model, response_schema(docs)),
                              _reflection_prompt(case, initial, full), seed+100003, 'self_reflection')
            final = _parse_final(raw, docs)
            status = 'self_reflected'
        elif arm in ('peer_obligation', 'source_blind'):
            obligation = make_obligation(case, initial)
            selected = route(case, obligation, source_aware=arm == 'peer_obligation',
                             limit=max_witnesses)
            admitted = []
            for choice in selected:
                witness = make_witness(case, obligation, choice)
                valid, reason = verify_witness(case, obligation, witness,
                    seen_roots=[w['root'] for w in admitted], selected=choice)
                if valid:
                    admitted.append(witness)
                else:
                    rejected.append({'root': choice['root'], 'reason': reason})
            witnesses = admitted
            if witnesses:
                docs = local_documents(case) + [d for d in case['documents'] if any(
                    d['title'] == w['title'] for w in witnesses)]
                raw = ledger.call(SchemaModel(model, response_schema(docs)),
                    revision_prompt(case, obligation, witnesses), seed+100003, 'witness_revision')
                proposed = _parse_final(raw, docs)
                valid, reason = admissible_revision(case, obligation, initial, proposed, witnesses)
                if valid:
                    final, status = proposed, reason
                else:
                    rejected.append({'reason': reason, 'stage': 'revision'})
                    status = 'revision_rejected'
            else:
                status = 'no_admitted_witness'
    except Exception as exc:
        error = {'type': type(exc).__name__, 'message': str(exc)}
        status = 'error_initial' if initial is None else 'error_after_initial_fallback'
    if final is None:
        final = {'answer': '', 'citations': []}
    return {'case_id': case['id'], 'receiver': case['receiver'], 'arm': arm,
            'seed': seed, 'initial': initial, 'final': final, 'selected': selected,
            'witnesses': witnesses, 'rejected': rejected, 'status': status, 'error': error,
            'ledger': ledger.summary(), 'calls': ledger.calls, 'attempts': ledger.attempts,
            'wall_seconds': time.perf_counter()-started,
            'scope': 'single Colab model process simulating four equal logical peers; development only'}


def _normalize(answer):
    answer = answer.lower().translate(str.maketrans('', '', string.punctuation))
    answer = re.sub(r'\b(a|an|the)\b', ' ', answer)
    return ' '.join(answer.split())


def _answer_score(prediction, gold):
    a, b = _normalize(prediction), _normalize(gold)
    if a in ('yes', 'no', 'noanswer') or b in ('yes', 'no', 'noanswer'):
        return (1.0 if a == b else 0.0, int(a == b))
    ca, cb = Counter(a.split()), Counter(b.split())
    overlap = sum((ca & cb).values())
    if not ca or not cb or not overlap:
        return (0.0, int(a == b))
    precision, recall = overlap/sum(ca.values()), overlap/sum(cb.values())
    return (2*precision*recall/(precision+recall), int(a == b))


def _sp_score(citations, gold):
    support = gold['supporting_facts']
    truth = set(zip(support['title'], support['sent_id'])) if isinstance(
        support, dict) else {(title, index) for title, index in support}
    predicted = {(c['title'], c['index']) for c in citations}
    if not predicted and not truth:
        return (1.0, 1)
    common = len(predicted & truth)
    if not common:
        return (0.0, int(predicted == truth))
    p, r = common/len(predicted), common/len(truth)
    return (2*p*r/(p+r), int(predicted == truth))


def score(row, gold):
    af1, aem = _answer_score(row['final']['answer'], gold['answer'])
    sf1, sem = _sp_score(row['final']['citations'], gold)
    initial_f1 = _answer_score((row['initial'] or {}).get('answer', ''), gold['answer'])[0]
    support = gold['supporting_facts']
    titles = set(support['title']) if isinstance(support, dict) else {x[0] for x in support}
    witnessed = {w['title'] for w in row['witnesses']}
    return {'answer_f1': af1, 'answer_em': aem, 'support_f1': sf1,
            'support_em': sem, 'joint_f1': af1*sf1, 'joint_em': aem*sem,
            'initial_answer_f1': initial_f1,
            'beneficial_change': int(af1 > initial_f1), 'harmful_change': int(af1 < initial_f1),
            'gold_title_coverage': len(titles & witnessed)/len(titles) if titles else 1.0}


def run(root, out, readiness):
    require_colab()
    from hiveflow.model import TransformersModel
    root, out = Path(root), Path(out)
    manifest = json.loads((out / 'manifest.json').read_text(encoding='utf-8'))
    expected = manifest.pop('hash')
    if digest(manifest) != expected:
        raise RuntimeError('pilot freeze mutated')
    manifest['hash'] = expected
    current = subprocess.check_output(['git', 'rev-parse', 'HEAD'], cwd=root, text=True).strip()
    check = json.loads(Path(readiness).read_text(encoding='utf-8'))
    if current != manifest['source'] or check.get('source') != current or check.get('status') != 'passed':
        raise RuntimeError('passing same-source hosted contracts required')
    if source_manifest(root) != manifest['source_hashes']:
        raise RuntimeError('source/config/notebook changed after freeze')
    for offset in manifest['offsets']:
        if _sha(out / 'public' / f'{offset}.json') != manifest['public_hashes'][str(offset)] or \
                _sha(out / 'gold_sealed_until_scoring' / f'{offset}.json') != manifest['gold_hashes'][str(offset)]:
            raise RuntimeError('dataset view changed after freeze')
    if (out / 'driver.lock').exists() or list((out / 'results').glob('*.json')):
        raise RuntimeError('new attempt required; do not overwrite or silently resume a run')
    (out / 'driver.lock').write_text(datetime.now(timezone.utc).isoformat(), encoding='utf-8')
    rows = []
    try:
        model = TransformersModel(manifest['config']['model'])
        atomic_json(out / 'model-runtime.json', model.metadata())
        for item in manifest['schedule']:
            case = json.loads((out / 'public' / f"{item['offset']}.json").read_text(encoding='utf-8'))
            def progress(state, item=item):
                atomic_json(out / 'progress' / f"{item['run_id']}.json", {**item, **state})
            row = episode(model, case, item['arm'], item['seed'],
                manifest['config']['budget'], manifest['config']['max_witnesses'], progress)
            row.update(run_id=item['run_id'], offset=item['offset'], freeze_hash=expected)
            atomic_json(out / 'results' / f"{item['run_id']}.json", row)
            rows.append(row)
        if len(rows) != len(manifest['schedule']) or len(list((out / 'results').glob('*.json'))) != len(rows):
            raise RuntimeError('incomplete raw schedule; gold remains sealed')
        groups = defaultdict(list)
        for row in rows:
            gold = json.loads((out / 'gold_sealed_until_scoring' /
                              f"{row['offset']}.json").read_text(encoding='utf-8'))
            if gold['id'] != row['case_id']:
                raise RuntimeError('gold/case ID mismatch')
            result = {**row, 'score': score(row, gold)}
            atomic_json(out / 'scored' / f"{row['run_id']}.json", result)
            groups[row['arm']].append(result)
        summary = {'freeze_hash': expected, 'source': current, 'scheduled': len(manifest['schedule']),
                   'completed': len(rows), 'status': 'development_pilot_not_paper_evidence',
                   'groups': {}}
        for arm, group in groups.items():
            summary['groups'][arm] = {
                **{metric: sum(r['score'][metric] for r in group)/len(group) for metric in (
                    'answer_f1', 'answer_em', 'support_f1', 'support_em', 'joint_f1',
                    'joint_em', 'initial_answer_f1', 'gold_title_coverage')},
                'beneficial_changes': sum(r['score']['beneficial_change'] for r in group),
                'harmful_changes': sum(r['score']['harmful_change'] for r in group),
                'errors': sum(r['error'] is not None for r in group),
                'calls': sum(r['ledger']['calls'] for r in group),
                'input_tokens': sum(r['ledger']['input_tokens'] for r in group),
                'output_tokens': sum(r['ledger']['output_tokens'] for r in group),
                'inference_seconds': sum(r['ledger']['inference_seconds'] for r in group),
                'witnesses': sum(len(r['witnesses']) for r in group),
                'rejected': sum(len(r['rejected']) for r in group),
                'cases': len(group)}
        atomic_json(out / 'summary.json', summary)
        return summary
    finally:
        atomic_json(out / 'driver-state.json', {'completed_raw': len(rows),
            'scheduled': len(manifest['schedule']), 'finished_utc': datetime.now(timezone.utc).isoformat()})


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('stage', choices=('prepare', 'run'))
    parser.add_argument('--root', default='.')
    parser.add_argument('--config', default='configs/hotpot-obligation-pilot.json')
    parser.add_argument('--out', required=True)
    parser.add_argument('--readiness')
    args = parser.parse_args()
    result = (prepare(args.root, args.config, args.out) if args.stage == 'prepare'
              else run(args.root, args.out, args.readiness))
    print(json.dumps({'freeze': result.get('hash', result.get('freeze_hash')),
                      'scheduled': len(result.get('schedule', [])) or result.get('scheduled'),
                      'completed': result.get('completed'), 'out': args.out}))


if __name__ == '__main__':
    main()
