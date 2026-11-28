"""Profile frozen MuSiQue-Full train development inputs on hosted Colab."""

import argparse
from collections import Counter
import hashlib
import json
from pathlib import Path

from hiveflow.common import atomic_json, digest, require_colab
from hiveflow.musique_retrieval import initial_peer_top1, paragraph_scores, ranked_indices


def _sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def profile_case(public, gold):
    if public['case_id'] != gold['case_id'] or public['group_id'] != gold['group_id']:
        raise ValueError('public/gold identity mismatch')
    paragraphs = public['paragraphs']
    supporting = set(gold['support_idxs'])
    holders = {p['idx']: p['holder'] for p in paragraphs}
    if not supporting <= holders.keys():
        raise ValueError('gold supporting paragraph outside public source')
    initial = set(initial_peer_top1(public))
    global_top = set(ranked_indices(paragraphs,
                                   paragraph_scores(public['question'], paragraphs))
                     [:len(initial)])
    return {'case_id': public['case_id'], 'group_id': public['group_id'],
            'hop_kind': public['hop_kind'], 'answerable': gold['answerable'],
            'support_count': len(supporting),
            'support_holder_count': len({holders[idx] for idx in supporting}),
            'initial_count': len(initial),
            'initial_support_recall': len(initial & supporting),
            'initial_complete': bool(supporting) and supporting <= initial,
            'global_topk_support_recall': len(global_top & supporting),
            'global_topk_complete': bool(supporting) and supporting <= global_top,
            'cross_peer_missing': bool(supporting) and
            len({holders[idx] for idx in supporting}) >= 2 and
            not supporting <= initial}


def profile(prepared, out):
    require_colab()
    prepared, out = Path(prepared), Path(out)
    manifest = json.loads((prepared / 'manifest.json').read_text(encoding='utf-8'))
    if manifest['status'] != 'preparation_only_no_model_inference':
        raise ValueError('unexpected preparation status')
    if manifest['config']['confirmation_eligible']:
        raise ValueError('confirmation data forbidden')
    if out.exists():
        raise FileExistsError(out)
    cases = []
    totals = Counter()
    by_hop = {}
    by_answerability = {}
    expected = set(manifest['file_hashes']['public'])
    if expected != set(manifest['file_hashes']['gold_sealed_until_scoring']):
        raise RuntimeError('public/gold case sets disagree')
    for case_id in sorted(expected):
        record = {}
        for boundary in ('public', 'gold_sealed_until_scoring'):
            path = prepared / boundary / 'development' / (case_id + '.json')
            if _sha(path) != manifest['file_hashes'][boundary][case_id]:
                raise RuntimeError('prepared file SHA mismatch: ' + case_id)
            record[boundary] = json.loads(path.read_text(encoding='utf-8'))
        case = profile_case(record['public'], record['gold_sealed_until_scoring'])
        cases.append(case)
        strata = [totals,
                  by_hop.setdefault(case['hop_kind'], Counter()),
                  by_answerability.setdefault(str(case['answerable']).lower(), Counter())]
        for counter in strata:
            counter['cases'] += 1
            counter['cross_peer_missing'] += case['cross_peer_missing']
            counter['initial_complete'] += case['initial_complete']
            counter['global_topk_complete'] += case['global_topk_complete']
            counter['support_paragraphs'] += case['support_count']
            counter['initial_support_hits'] += case['initial_support_recall']
            counter['global_topk_support_hits'] += case['global_topk_support_recall']
            counter['support_spans_multiple_peers'] += case['support_holder_count'] >= 2
            counter['unanswerable_with_partial_support'] += (
                not case['answerable'] and case['support_count'] > 0)
    if len(cases) != manifest['selected_cases']:
        raise RuntimeError('selected case count mismatch')
    result = {'status': 'retrieval_diagnostic_only_no_model_inference',
              'prepared_manifest_hash': manifest['hash'],
              'prepared_source_commit': manifest['source'],
              'ranker': 'case_local_BM25_title_plus_text_k1.2_b0.75_global_IDF',
              'initial_policy': 'one_question_only_top1_per_nonempty_peer_store',
              'global_control': 'question_only_topK_all_paragraphs_K_equals_initial_count',
              'counts': dict(totals),
              'by_hop': {k: dict(v) for k, v in sorted(by_hop.items())},
              'by_answerability': {k: dict(v) for k, v in sorted(by_answerability.items())},
              'cases': cases}
    result['hash'] = digest(result)
    atomic_json(out, result)
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--prepared', required=True)
    parser.add_argument('--out', required=True)
    args = parser.parse_args()
    result = profile(args.prepared, args.out)
    print(json.dumps({'hash': result['hash'], 'counts': result['counts'],
                      'by_hop': result['by_hop'],
                      'by_answerability': result['by_answerability']},
                     sort_keys=True))


if __name__ == '__main__':
    main()
