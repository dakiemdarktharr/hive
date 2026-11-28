"""Score frozen no-LLM bridge-offer retrieval arms on MuSiQue train dev."""

import argparse
from collections import Counter
import hashlib
import json
from pathlib import Path
import subprocess

from hiveflow.common import atomic_json, digest, require_colab
from hiveflow.musique_bridge import global_topk, guided_selection
from hiveflow.musique_retrieval import initial_peer_top1


def _sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def score_selection(selected, gold):
    support = set(gold['support_idxs'])
    return {'surfaced_count': len(selected),
            'support_hits': len(set(selected) & support),
            'support_count': len(support),
            'all_annotated_supports': bool(support) and support <= set(selected)}


def screen(root, prepared, out, config_path):
    require_colab()
    root, prepared, out = Path(root), Path(prepared), Path(out)
    if out.exists():
        raise FileExistsError(out)
    config = json.loads((root / config_path).read_text(encoding='utf-8'))
    manifest = json.loads((prepared / 'manifest.json').read_text(encoding='utf-8'))
    if (config['stage'] != 'musique_train_development_bridge_retrieval_screen_v1' or
            config['confirmation_eligible'] or
            config['prepared_manifest_hash'] != manifest['hash'] or
            manifest['config']['confirmation_eligible'] or
            config['extra_surfaces'] != 2 or config['term_cap'] != 24 or
            config['beta_values'] != [0.0, 0.5, 1.0, 2.0, 4.0]):
        raise ValueError('unexpected bridge screen contract')
    expected = manifest['file_hashes']['public']
    if set(expected) != set(manifest['file_hashes']['gold_sealed_until_scoring']):
        raise RuntimeError('public/gold mismatch')
    cases = []
    totals = {}
    by_answerability = {}
    for case_id in sorted(expected):
        inputs = {}
        for boundary in ('public', 'gold_sealed_until_scoring'):
            path = prepared / boundary / 'development' / (case_id + '.json')
            if _sha(path) != manifest['file_hashes'][boundary][case_id]:
                raise RuntimeError('input hash mismatch: ' + case_id)
            inputs[boundary] = json.loads(path.read_text(encoding='utf-8'))
        public, gold = inputs['public'], inputs['gold_sealed_until_scoring']
        if public['case_id'] != case_id or gold['case_id'] != case_id:
            raise RuntimeError('case identity mismatch')
        initial = initial_peer_top1(public)
        count = len(initial)
        selected = {
            'peer_initial': sorted(initial),
            'global_same_k': global_topk(public, count),
            'global_plus_two': global_topk(public, count+config['extra_surfaces'])}
        traces = {}
        for beta in config['beta_values']:
            label = 'bridge_beta_' + str(beta)
            trace = guided_selection(public, config['extra_surfaces'], beta,
                                     config['term_cap'])
            if (len(trace['offers']) > public['peer_count']*config['extra_surfaces'] or
                    len(trace['selected']) > count+config['extra_surfaces'] or
                    not set(initial) <= set(trace['selected'])):
                raise RuntimeError('offer or surface budget violated')
            selected[label] = trace['selected']
            traces[label] = trace
            central_label = 'central_adaptive_beta_' + str(beta)
            central_trace = guided_selection(
                public, config['extra_surfaces'], beta, config['term_cap'],
                initial_indices=selected['global_same_k'])
            if (len(central_trace['offers']) > public['peer_count']*config['extra_surfaces'] or
                    len(central_trace['selected']) > count+config['extra_surfaces']):
                raise RuntimeError('central adaptive surface budget violated')
            selected[central_label] = central_trace['selected']
            traces[central_label] = central_trace
        scores = {label: score_selection(indices, gold)
                  for label, indices in selected.items()}
        row = {'case_id': case_id, 'group_id': gold['group_id'],
               'hop_kind': gold['hop_kind'], 'answerable': gold['answerable'],
               'selected': selected, 'scores': scores, 'traces': traces}
        cases.append(row)
        strata = [totals,
                  by_answerability.setdefault(str(gold['answerable']).lower(), {})]
        for store in strata:
            for label, score in scores.items():
                counter = store.setdefault(label, Counter())
                counter['cases'] += 1
                counter['surfaced_paragraphs'] += score['surfaced_count']
                counter['support_hits'] += score['support_hits']
                counter['support_paragraphs'] += score['support_count']
                counter['all_annotated_supports'] += score['all_annotated_supports']
    if len(cases) != manifest['selected_cases']:
        raise RuntimeError('case schedule count changed')
    source = subprocess.check_output(['git', 'rev-parse', 'HEAD'], cwd=root,
                                     text=True).strip()
    result = {'status': 'development_retrieval_only_no_model',
              'source': source, 'config': config,
              'prepared_manifest_hash': manifest['hash'],
              'cases': cases,
              'totals': {k: dict(v) for k, v in sorted(totals.items())},
              'by_answerability': {stratum: {k: dict(v) for k, v in sorted(arms.items())}
                                   for stratum, arms in sorted(by_answerability.items())},
              'interpretation': 'Annotated support retrieval only, not QA correctness. Central exact emulator of bridge routing has identical selected indices.'}
    result['hash'] = digest(result)
    atomic_json(out, result)
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--root', required=True)
    parser.add_argument('--prepared', required=True)
    parser.add_argument('--out', required=True)
    parser.add_argument('--config', default='configs/musique-bridge-screen.json')
    args = parser.parse_args()
    result = screen(args.root, args.prepared, args.out, args.config)
    print(json.dumps({'hash': result['hash'], 'source': result['source'],
                      'totals': result['totals'],
                      'by_answerability': result['by_answerability']},
                     sort_keys=True))


if __name__ == '__main__':
    main()
