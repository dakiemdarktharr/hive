"""Colab-only diagnostic of prospective peer challenge and a two-root gate.

This is a development study on the already-open eight-case pilot set. It is
not a confirmation run, an official dataset score, or an IJCAI result.
"""

import argparse
from collections import defaultdict
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import random
import subprocess
import time

from hiveflow.common import atomic_json, digest, require_colab, source_manifest
from hiveflow.counterclaim import local_sources, normalized_answer, parse_exact, receiver, sources
from hiveflow.counterclaim_v2 import warrant_schema_v2
from hiveflow.counterclaim_v3 import (
    ANSWER_FIELDS, PLEDGE_FIELDS, WARRANT_FIELDS, answer_schema_v3,
    donor_order, enforce_protection, full_prompt_v3, local_prompt_v3,
    pledge_prompt, pledge_schema, probe_prompt, revision_gate,
    revision_prompt_v3, select_pair, validate_answer_v3, validate_pledge,
    validate_warrant_v3,
)
from hiveflow.protocol import Ledger
from hiveflow.scifact_format import SchemaModel


ARMS = ('no_message', 'full_info', 'flat', 'safe_parallel',
        'adaptive_no_gate', 'adaptive_gate')
MESSAGING = set(ARMS) - {'no_message', 'full_info'}
ADAPTIVE = {'adaptive_no_gate', 'adaptive_gate'}
GATED = {'safe_parallel', 'adaptive_gate'}


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def _validated_preparation(path, expected_source):
    manifest = json.loads((path/'manifest.json').read_text(encoding='utf-8'))
    stored = manifest.pop('hash')
    if digest(manifest) != stored or manifest['source'] != expected_source:
        raise RuntimeError('prepared dataset manifest/source mismatch')
    manifest['hash'] = stored
    for part, records in manifest['file_hashes'].items():
        for name, expected in records.items():
            candidate = path/part/(name+'.json')
            if sha(candidate) != expected:
                raise RuntimeError('prepared dataset file changed: '+str(candidate))
    return manifest


def _rank(paths, salt):
    return sorted(paths, key=lambda p: (digest([salt, p.stem]), p.stem))


def _within_length(path, limit):
    case = json.loads(path.read_text(encoding='utf-8'))
    return sum(len(source['text']) for source in sources(case)) <= limit


def prepare(root, ramdocs, contraqa, out, config_path):
    require_colab()
    root, ramdocs, contraqa, out = map(Path, (root, ramdocs, contraqa, out))
    config = json.loads((root/config_path).read_text(encoding='utf-8'))
    if (config['stage'] != 'development_prospective_challenge_v3' or
            config['confirmation_eligible'] or tuple(config['arms']) != ARMS or
            config['max_warrants'] != 2):
        raise ValueError('unexpected v3 configuration')
    source = subprocess.check_output(['git', 'rev-parse', 'HEAD'], cwd=root,
                                     text=True).strip()
    datasets = {'ramdocs': _validated_preparation(ramdocs, source),
                'contraqa': _validated_preparation(contraqa, source)}
    cap = config['max_public_source_characters']
    ram_paths = _rank([p for p in (ramdocs/'public'/'development').glob('*.json')
                       if len(json.loads(p.read_text(encoding='utf-8'))['documents']) >= 4
                       and _within_length(p, cap)],
                      config['selection_salt']+'-ramdocs')
    chosen = [('ramdocs', p, 'mixed') for p in ram_paths[:config['ramdocs_cases']]]
    if len(chosen) != config['ramdocs_cases']:
        raise RuntimeError('too few RAMDocs development cases')
    groups = {'conflict': [], 'ordinary': []}
    for p in (contraqa/'public'/'development').glob('*.json'):
        if not _within_length(p, cap):
            continue
        gold = json.loads((contraqa/'gold_sealed_until_scoring'/'development'/p.name).read_text())
        groups['conflict' if gold['conflicting_answer_pairs'] else 'ordinary'].append(p)
    for group, count in (('conflict', config['contraqa_conflict_cases']),
                         ('ordinary', config['contraqa_ordinary_cases'])):
        ranked = _rank(groups[group], config['selection_salt']+'-contraqa-'+group)
        if len(ranked) < count:
            raise RuntimeError('too few ContraQA '+group+' cases')
        chosen.extend(('contraqa', p, group) for p in ranked[:count])
    schedule = []
    for dataset, public, stratum in chosen:
        gold = (ramdocs if dataset == 'ramdocs' else contraqa)/\
            'gold_sealed_until_scoring'/'development'/public.name
        case = json.loads(public.read_text(encoding='utf-8'))
        sources(case)
        for arm in ARMS:
            schedule.append({'dataset': dataset, 'case_id': case['case_id'],
                             'stratum': stratum, 'public_path': str(public.resolve()),
                             'public_sha256': sha(public), 'gold_path': str(gold.resolve()),
                             'gold_sha256': sha(gold), 'arm': arm,
                             'seed': 2027000+int(digest(case['case_id'])[:7], 16) % 1000000})
    random.Random(config['schedule_seed']).shuffle(schedule)
    for j, item in enumerate(schedule):
        item['run_id'] = f'{j:03d}-'+digest(item)[:16]
    out.mkdir(parents=True, exist_ok=False)
    manifest = {'config': config, 'source': source, 'source_hashes': source_manifest(root),
                'data': {name: {'source': value['source'], 'hash': value['hash'],
                                'split_sha256': value['split_sha256'],
                                'dataset_bytes_sha256': value['dataset_bytes_sha256']}
                         for name, value in datasets.items()},
                'schedule': schedule, 'created_utc': datetime.now(timezone.utc).isoformat(),
                'gold_boundary': 'run reads public paths only until all 48 raw episodes exist',
                'status': 'development_diagnostic_not_paper_evidence'}
    manifest['hash'] = digest(manifest)
    atomic_json(out/'manifest.json', manifest)
    return manifest


def _json(model, ledger, prompt, schema, seed, label, fields):
    raw = ledger.call(SchemaModel(model, schema), prompt, seed, label)
    return parse_exact(raw, fields)


def episode(model, case, arm, seed, config, progress=None):
    if arm not in ARMS:
        raise ValueError(arm)
    ledger = Ledger(**config['budget'])
    if progress:
        ledger.progress = lambda state: progress({'calls': ledger.calls,
            'attempts': ledger.attempts, 'ledger': ledger.summary(), **state})
    holder = receiver(case)
    peers = donor_order(case, holder)[:2]
    initial = final = raw_revision = pledge = None
    warrants, rejected, selected, selection = [], [], [], None
    protection, gate = [], None
    status, error = 'not_started', None
    started = time.perf_counter()
    try:
        if arm == 'full_info':
            raw = _json(model, ledger, full_prompt_v3(case), answer_schema_v3(case),
                        seed, 'central_all_documents', ANSWER_FIELDS)
            final = validate_answer_v3(case, holder, raw, admitted=[
                {'source_id': s['source_id'], 'stance': 'support'} for s in sources(case)])
            status = 'all_documents'
        else:
            local_ids = [s['source_id'] for s in local_sources(case, holder)]
            raw = _json(model, ledger, local_prompt_v3(case, holder),
                        answer_schema_v3(case, local_ids), seed,
                        'receiver_local', ANSWER_FIELDS)
            initial = validate_answer_v3(case, holder, raw)
            final, status = initial, 'local_only'
            if arm in MESSAGING:
                if arm != 'flat':
                    raw = _json(model, ledger, pledge_prompt(case, holder, initial),
                                pledge_schema(), seed+100, 'prospective_pledge', PLEDGE_FIELDS)
                    pledge = validate_pledge(raw)
                for j, donor in enumerate(peers):
                    first = warrants[0] if j == 1 and arm in ADAPTIVE and warrants else None
                    try:
                        raw = _json(model, ledger,
                                    probe_prompt(case, donor, initial, pledge, first),
                                    warrant_schema_v2(local_sources(case, donor)),
                                    seed+1000+j, 'donor_probe_'+donor, WARRANT_FIELDS)
                        warrants.append(validate_warrant_v3(case, donor, raw))
                    except (ValueError, RuntimeError) as exc:
                        rejected.append({'holder': donor, 'type': type(exc).__name__,
                                         'message': str(exc)})
                selected, selection = select_pair(warrants,
                    byte_budget=config['message_byte_budget'], limit=config['max_warrants'])
                gate = revision_gate(initial, selected) if arm in GATED else {
                    'revise': bool(selected), 'reason': 'ungated_baseline'}
                if gate['revise']:
                    raw = _json(model, ledger,
                        revision_prompt_v3(case, holder, initial, pledge, selected),
                        answer_schema_v3(case, local_ids+[w['source_id'] for w in selected]),
                        seed+100003, 'receiver_revision', ANSWER_FIELDS)
                    raw_revision = validate_answer_v3(case, holder, raw, selected)
                    final = raw_revision
                    if arm in GATED:
                        final, protection = enforce_protection(initial, raw_revision, selected)
                    status = 'revised_with_peer_windows'
                else:
                    status = 'revision_gate_closed'
    except Exception as exc:
        error = {'type': type(exc).__name__, 'message': str(exc)}
        status = 'error_after_local_fallback' if initial else 'error_without_answer'
    if final is None:
        final = {'answers': [], 'citations': [], 'source_conflict': False}
    return {'case_id': case['case_id'], 'arm': arm, 'receiver': holder,
            'donor_order': peers, 'seed': seed, 'initial': initial, 'pledge': pledge,
            'warrants': warrants, 'rejected': rejected, 'selected': selected,
            'selection': selection, 'gate': gate, 'raw_revision': raw_revision,
            'protection': protection, 'final': final, 'status': status, 'error': error,
            'ledger': ledger.summary(), 'calls': ledger.calls, 'attempts': ledger.attempts,
            'wall_seconds': time.perf_counter()-started,
            'scope': 'one Colab GPU process simulating four equal logical peers',
            'protocol_version': 'prospective_two_root_v3_dev'}


def score(row, gold, dataset):
    prediction = {normalized_answer(a) for a in row['final']['answers']}
    if dataset == 'ramdocs':
        truth = {normalized_answer(a) for a in gold['gold_answers']}
        wrong = {normalized_answer(a) for a in gold['wrong_answers']}
        source_conflict_gold = None  # RAMDocs aliases/answer count are not a conflict label.
    else:
        truth = {normalized_answer(a['answer']) for a in gold['answers']}
        wrong = set()
        source_conflict_gold = bool(gold['conflicting_answer_pairs'])
    common = prediction & truth
    precision = len(common)/len(prediction) if prediction else (1.0 if not truth else 0.0)
    recall = len(common)/len(truth) if truth else (1.0 if not prediction else 0.0)
    f1 = 2*precision*recall/(precision+recall) if precision+recall else 0.0
    return {'set_exact': int(prediction == truth and not prediction & wrong),
            'answer_precision': precision, 'answer_recall': recall, 'answer_f1': f1,
            'unsupported_or_misinfo_count': len((prediction-truth) | (prediction & wrong)),
            'correct_omission_count': len(truth-prediction),
            'source_conflict_gold': source_conflict_gold,
            'source_conflict_correct': (int(row['final']['source_conflict'] == source_conflict_gold)
                                        if source_conflict_gold is not None else None),
            'scorer': 'custom normalized answer-set match; ContraQA explicit conflict-pair label only'}


def run(root, out, readiness):
    require_colab()
    from hiveflow.model import TransformersModel

    root, out = Path(root), Path(out)
    manifest = json.loads((out/'manifest.json').read_text(encoding='utf-8'))
    stored = manifest.pop('hash')
    if digest(manifest) != stored:
        raise RuntimeError('pilot manifest changed')
    manifest['hash'] = stored
    source = subprocess.check_output(['git', 'rev-parse', 'HEAD'], cwd=root,
                                     text=True).strip()
    check = json.loads(Path(readiness).read_text(encoding='utf-8'))
    if source != manifest['source'] or check.get('source') != source or check.get('status') != 'passed':
        raise RuntimeError('same-source passing Colab contracts required')
    if source_manifest(root) != manifest['source_hashes']:
        raise RuntimeError('source changed after freeze')
    if (out/'driver.lock').exists() or list((out/'results').glob('*.json')):
        raise RuntimeError('new attempt required; do not overwrite partial results')
    schedule = manifest['schedule']
    if len(schedule) != 48 or len({i['run_id'] for i in schedule}) != len(schedule):
        raise RuntimeError('unexpected schedule')
    for item in schedule:
        if sha(item['public_path']) != item['public_sha256'] or sha(item['gold_path']) != item['gold_sha256']:
            raise RuntimeError('case input changed after freeze')
    (out/'driver.lock').write_text(datetime.now(timezone.utc).isoformat(), encoding='utf-8')
    rows = []
    try:
        model = TransformersModel(manifest['config']['model'])
        atomic_json(out/'model-runtime.json', model.metadata())
        for item in schedule:
            case = json.loads(Path(item['public_path']).read_text(encoding='utf-8'))
            def progress(state, item=item):
                atomic_json(out/'progress'/(item['run_id']+'.json'), {**item, **state})
            row = episode(model, case, item['arm'], item['seed'], manifest['config'], progress)
            row.update(run_id=item['run_id'], dataset=item['dataset'],
                       stratum=item['stratum'], freeze_hash=stored)
            atomic_json(out/'results'/(item['run_id']+'.json'), row)
            rows.append(row)
        if len(rows) != len(schedule) or len(list((out/'results').glob('*.json'))) != len(rows):
            raise RuntimeError('raw schedule incomplete; gold stays sealed')
        groups = defaultdict(list)
        for row in rows:
            item = next(i for i in schedule if i['run_id'] == row['run_id'])
            gold = json.loads(Path(item['gold_path']).read_text(encoding='utf-8'))
            if gold['case_id'] != row['case_id']:
                raise RuntimeError('gold/case mismatch')
            scored = {**row, 'score': score(row, gold, row['dataset'])}
            atomic_json(out/'scored'/(row['run_id']+'.json'), scored)
            groups[row['arm']].append(scored)
        summary = {'source': source, 'freeze_hash': stored, 'scheduled': len(schedule),
                   'completed': len(rows), 'status': 'development_diagnostic_not_paper_evidence',
                   'groups': {}}
        for arm, group in groups.items():
            contra = [r for r in group if r['dataset'] == 'contraqa']
            summary['groups'][arm] = {'n': len(group),
                'set_exact': sum(r['score']['set_exact'] for r in group)/len(group),
                'answer_f1': sum(r['score']['answer_f1'] for r in group)/len(group),
                'contraqa_source_conflict_correct': (
                    sum(r['score']['source_conflict_correct'] for r in contra)/len(contra)
                    if contra else None),
                'errors': sum(r['error'] is not None for r in group),
                'calls': sum(r['ledger']['calls'] for r in group),
                'input_tokens': sum(r['ledger']['input_tokens'] for r in group),
                'output_tokens': sum(r['ledger']['output_tokens'] for r in group),
                'inference_seconds': sum(r['ledger']['inference_seconds'] for r in group),
                'selected_windows': sum(len(r['selected']) for r in group),
                'rejected_windows': sum(len(r['rejected']) for r in group),
                'gate_closed': sum(r['gate'] is not None and not r['gate']['revise'] for r in group),
                'protected_answers': sum(len(r['protection']) for r in group)}
        atomic_json(out/'summary.json', summary)
        return summary
    finally:
        atomic_json(out/'driver-state.json', {'completed_raw': len(rows),
            'scheduled': len(schedule), 'finished_utc': datetime.now(timezone.utc).isoformat()})


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('stage', choices=('prepare', 'run'))
    parser.add_argument('--root', required=True)
    parser.add_argument('--ramdocs')
    parser.add_argument('--contraqa')
    parser.add_argument('--config', default='configs/counterclaim-prospective-v3.json')
    parser.add_argument('--readiness')
    parser.add_argument('--out', required=True)
    args = parser.parse_args()
    if args.stage == 'prepare':
        if not args.ramdocs or not args.contraqa:
            parser.error('prepare requires both dataset directories')
        result = prepare(args.root, args.ramdocs, args.contraqa, args.out, args.config)
        print(json.dumps({'freeze_hash': result['hash'], 'scheduled': len(result['schedule'])}))
    else:
        if not args.readiness:
            parser.error('run requires same-source readiness manifest')
        result = run(args.root, args.out, args.readiness)
        print(json.dumps(result))


if __name__ == '__main__':
    main()
