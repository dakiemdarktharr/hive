"""Colab-only, frozen development diagnostic for peer counter-warrant elicitation."""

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
from hiveflow.counterclaim import (
    answer_schema, donor_prompt, full_prompt, initial_prompt, local_sources,
    normalized_answer, other_peers, parse_exact, receiver, revision_prompt,
    select_warrants, sources, validate_answer, validate_warrant, warrant_schema,
)
from hiveflow.counterclaim_v2 import (
    donor_prompt_v2, full_prompt_v2, initial_prompt_v2, revision_prompt_v2,
    validate_answer_v2, validate_warrant_v2, warrant_schema_v2,
)
from hiveflow.protocol import Ledger
from hiveflow.scifact_format import SchemaModel


ARMS = ('no_message', 'full_info', 'flat', 'contrast')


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
    if (config['stage'] not in ('development_counterclaim_diagnostic',
                                'development_span_id_repair') or
            config['confirmation_eligible'] or tuple(config['arms']) != ARMS):
        raise ValueError('unexpected pilot configuration')
    source = subprocess.check_output(['git', 'rev-parse', 'HEAD'], cwd=root, text=True).strip()
    data_manifests = {'ramdocs': _validated_preparation(ramdocs, source),
                      'contraqa': _validated_preparation(contraqa, source)}
    cap = config['max_public_source_characters']
    ram_paths = _rank([p for p in (ramdocs/'public'/'development').glob('*.json')
                       if len(json.loads(p.read_text(encoding='utf-8'))['documents']) >= 4
                       and _within_length(p, cap)],
                      config['selection_salt']+'-ramdocs')
    selected = [('ramdocs', p, 'mixed') for p in ram_paths[:config['ramdocs_cases']]]
    if len(selected) != config['ramdocs_cases']:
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
            raise RuntimeError('too few ContraQA '+group+' development cases')
        selected.extend(('contraqa', p, group) for p in ranked[:count])
    schedule = []
    for dataset, public, stratum in selected:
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
                'data': {name: {'source': data['source'], 'hash': data['hash'],
                                'split_sha256': data['split_sha256'],
                                'dataset_bytes_sha256': data['dataset_bytes_sha256']}
                         for name, data in data_manifests.items()},
                'schedule': schedule, 'created_utc': datetime.now(timezone.utc).isoformat(),
                'gold_boundary': 'run reads only public paths; score reads sealed gold after all 32 raw results exist',
                'status': 'development_not_paper_evidence'}
    manifest['hash'] = digest(manifest)
    atomic_json(out/'manifest.json', manifest)
    return manifest


def _model_json(model, ledger, prompt, schema, seed, label, fields):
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
    v2 = config.get('stage') == 'development_span_id_repair'
    prompt_initial = initial_prompt_v2 if v2 else initial_prompt
    prompt_donor = donor_prompt_v2 if v2 else donor_prompt
    prompt_revision = revision_prompt_v2 if v2 else revision_prompt
    prompt_full = full_prompt_v2 if v2 else full_prompt
    check_answer = validate_answer_v2 if v2 else validate_answer
    check_warrant = validate_warrant_v2 if v2 else validate_warrant
    schema_warrant = warrant_schema_v2 if v2 else warrant_schema
    initial = final = None
    warrants, rejected, selected, selection = [], [], [], None
    status, error = 'not_started', None
    started = time.perf_counter()
    try:
        if arm == 'full_info':
            raw = _model_json(model, ledger, prompt_full(case), answer_schema(case),
                              seed, 'central_all_documents', ('answers', 'citations', 'resolution'))
            final = check_answer(case, holder, raw, admitted=[
                {'source_id': s['source_id'], 'stance': 'support'} for s in sources(case)])
            status = 'all_documents'
        else:
            raw = _model_json(model, ledger, prompt_initial(case, holder),
                              answer_schema(case, [s['source_id'] for s in local_sources(case, holder)]),
                              seed, 'receiver_local', ('answers', 'citations', 'resolution'))
            initial = check_answer(case, holder, raw)
            final, status = initial, 'local_only'
            if arm in ('flat', 'contrast'):
                for j, donor in enumerate(other_peers(case, holder)):
                    if not local_sources(case, donor):
                        warrants.append({'holder': donor, 'stance': 'none',
                                         'answers': [], 'source_id': '', 'quote': '',
                                         'root': None, 'start': None, 'end': None})
                        continue
                    try:
                        raw = _model_json(model, ledger, prompt_donor(case, donor, initial),
                                          schema_warrant(local_sources(case, donor)),
                                          seed+1000+j, 'donor_probe_'+donor,
                                          ('answers', 'span_id', 'stance') if v2 else
                                          ('answers', 'source_id', 'quote', 'stance'))
                        warrants.append(check_warrant(case, donor, raw))
                    except (ValueError, RuntimeError) as exc:
                        rejected.append({'holder': donor, 'type': type(exc).__name__,
                                         'message': str(exc)})
                selected, selection = select_warrants(initial, warrants,
                    byte_budget=config['message_byte_budget'],
                    limit=config['max_warrants'], policy=arm)
                if selected:
                    raw = _model_json(model, ledger,
                        prompt_revision(case, holder, initial, selected),
                        answer_schema(case, [s['source_id'] for s in local_sources(case, holder)] +
                                      [w['source_id'] for w in selected]),
                        seed+100003, 'receiver_revision',
                        ('answers', 'citations', 'resolution'))
                    final = check_answer(case, holder, raw, selected)
                    status = 'revised_with_peer_warrants'
                else:
                    status = 'no_admitted_warrant'
    except Exception as exc:
        error = {'type': type(exc).__name__, 'message': str(exc)}
        status = 'error_after_local_fallback' if initial else 'error_without_answer'
    if final is None:
        final = {'answers': [], 'citations': [], 'resolution': 'unresolved'}
    return {'case_id': case['case_id'], 'arm': arm, 'receiver': holder, 'seed': seed,
            'initial': initial, 'final': final, 'warrants': warrants, 'rejected': rejected,
            'selected': selected, 'selection': selection, 'status': status, 'error': error,
            'ledger': ledger.summary(), 'calls': ledger.calls, 'attempts': ledger.attempts,
            'wall_seconds': time.perf_counter()-started,
            'scope': 'one Colab GPU process simulating four equal logical peers',
            'protocol_version': 'span_id_repair' if v2 else 'quote_copy_v1'}


def score(row, gold, dataset):
    predicted = {normalized_answer(x) for x in row['final']['answers']}
    if dataset == 'ramdocs':
        truth = {normalized_answer(x) for x in gold['gold_answers']}
        wrong = {normalized_answer(x) for x in gold['wrong_answers']}
        conflicting = len(truth) > 1
    else:
        truth = {normalized_answer(item['answer']) for item in gold['answers']}
        wrong = set()
        conflicting = bool(gold['conflicting_answer_pairs'])
    common = predicted & truth
    precision = len(common)/len(predicted) if predicted else (1.0 if not truth else 0.0)
    recall = len(common)/len(truth) if truth else (1.0 if not predicted else 0.0)
    f1 = 2*precision*recall/(precision+recall) if precision+recall else 0.0
    return {'set_exact': int(predicted == truth and not (predicted & wrong)),
            'answer_precision': precision, 'answer_recall': recall, 'answer_f1': f1,
            'unsupported_or_misinfo_count': len((predicted-truth) | (predicted & wrong)),
            'correct_omission_count': len(truth-predicted),
            'conflict_present': conflicting, 'misinfo_present': bool(wrong),
            'multiple_predicted': row['final']['resolution'] == 'multiple',
            'conflict_detection_correct': int((row['final']['resolution'] == 'multiple') == conflicting),
            'scorer': 'deterministic normalized answer-set match; not source entailment or paid author judge'}


def run(root, out, readiness):
    require_colab()
    from hiveflow.model import TransformersModel
    root, out = Path(root), Path(out)
    manifest = json.loads((out/'manifest.json').read_text(encoding='utf-8'))
    stored = manifest.pop('hash')
    if digest(manifest) != stored:
        raise RuntimeError('pilot manifest changed')
    manifest['hash'] = stored
    source = subprocess.check_output(['git', 'rev-parse', 'HEAD'], cwd=root, text=True).strip()
    check = json.loads(Path(readiness).read_text(encoding='utf-8'))
    if source != manifest['source'] or check.get('source') != source or check.get('status') != 'passed':
        raise RuntimeError('same-source passing Colab contracts required')
    if source_manifest(root) != manifest['source_hashes']:
        raise RuntimeError('source changed after freeze')
    if (out/'driver.lock').exists() or list((out/'results').glob('*.json')):
        raise RuntimeError('new attempt required; do not overwrite partial results')
    for item in manifest['schedule']:
        if sha(item['public_path']) != item['public_sha256'] or sha(item['gold_path']) != item['gold_sha256']:
            raise RuntimeError('case file changed after freeze')
    (out/'driver.lock').write_text(datetime.now(timezone.utc).isoformat(), encoding='utf-8')
    rows = []
    try:
        model = TransformersModel(manifest['config']['model'])
        atomic_json(out/'model-runtime.json', model.metadata())
        for item in manifest['schedule']:
            case = json.loads(Path(item['public_path']).read_text(encoding='utf-8'))
            def progress(state, item=item):
                atomic_json(out/'progress'/(item['run_id']+'.json'), {**item, **state})
            row = episode(model, case, item['arm'], item['seed'], manifest['config'], progress)
            row.update(run_id=item['run_id'], dataset=item['dataset'], stratum=item['stratum'],
                       freeze_hash=stored)
            atomic_json(out/'results'/(item['run_id']+'.json'), row)
            rows.append(row)
        if len(rows) != len(manifest['schedule']) or len(list((out/'results').glob('*.json'))) != len(rows):
            raise RuntimeError('raw schedule incomplete; gold stays sealed')
        groups = defaultdict(list)
        for row in rows:
            item = next(i for i in manifest['schedule'] if i['run_id'] == row['run_id'])
            gold = json.loads(Path(item['gold_path']).read_text(encoding='utf-8'))
            if gold['case_id'] != row['case_id']:
                raise RuntimeError('gold/case mismatch')
            scored = {**row, 'score': score(row, gold, row['dataset'])}
            atomic_json(out/'scored'/(row['run_id']+'.json'), scored)
            groups[row['arm']].append(scored)
        summary = {'source': source, 'freeze_hash': stored,
                   'scheduled': len(manifest['schedule']), 'completed': len(rows),
                   'status': 'development_diagnostic_not_paper_evidence', 'groups': {}}
        for arm, group in groups.items():
            summary['groups'][arm] = {'cases': len(group),
                **{metric: sum(r['score'][metric] for r in group)/len(group)
                   for metric in ('set_exact', 'answer_f1', 'answer_precision',
                                  'answer_recall', 'conflict_detection_correct')},
                'errors': sum(r['error'] is not None for r in group),
                'calls': sum(r['ledger']['calls'] for r in group),
                'input_tokens': sum(r['ledger']['input_tokens'] for r in group),
                'output_tokens': sum(r['ledger']['output_tokens'] for r in group),
                'inference_seconds': sum(r['ledger']['inference_seconds'] for r in group),
                'selected_warrants': sum(len(r['selected']) for r in group),
                'rejected_warrants': sum(len(r['rejected']) for r in group)}
        atomic_json(out/'summary.json', summary)
        return summary
    finally:
        atomic_json(out/'driver-state.json', {'completed_raw': len(rows),
            'scheduled': len(manifest['schedule']), 'finished_utc': datetime.now(timezone.utc).isoformat()})


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('stage', choices=('prepare', 'run'))
    parser.add_argument('--root', required=True)
    parser.add_argument('--ramdocs')
    parser.add_argument('--contraqa')
    parser.add_argument('--config', default='configs/counterclaim-development-pilot.json')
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
