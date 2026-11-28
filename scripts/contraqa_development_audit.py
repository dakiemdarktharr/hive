"""Audit only ContraQA development annotations and raw-source span alignment on Colab.

This is a data-readiness audit, not a model experiment. Confirmation files are
never opened. Exact substrings are the only spans counted as raw-source locators.
"""

import argparse
from collections import Counter
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import subprocess

from hiveflow.common import atomic_json, digest, require_colab


def _sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def profile_case(public, gold, initial_chars=1100):
    """Count answer links and exact raw-source offsets for one prepared row."""
    if public['case_id'] != gold['case_id']:
        raise ValueError('public/gold case mismatch')
    sources = {p['paragraph_id']: p['text'] for p in public['paragraphs']}
    if len(sources) != len(public['paragraphs']):
        raise ValueError('duplicate paragraph ID')
    evidence = gold['evidences']
    counts = Counter(cases=1, paragraphs=len(sources), evidences=len(evidence),
                     answers=len(gold['answers']), conflict_cases=bool(gold['conflicting_answer_pairs']),
                     no_answer_cases=not gold['answers'])
    valid_link_ids = set()
    bad_refs = []
    for answer in gold['answers']:
        for ref in answer['evidence_ids']:
            counts['answer_refs'] += 1
            if not isinstance(ref, int) or isinstance(ref, bool) or not 0 <= ref < len(evidence):
                counts['invalid_answer_refs'] += 1
                bad_refs.append(ref)
            else:
                counts['valid_answer_refs'] += 1
                counts['answer_refs_to_' + evidence[ref]['label'].lower()] += 1
                valid_link_ids.add(ref)
                counts['zero_id_refs'] += ref == 0
    linked_exact = set()
    linked_hidden = set()
    exact_ids = set()
    hidden_ids = set()
    for index, item in enumerate(evidence):
        paragraph = sources.get(item['paragraph_id'])
        if paragraph is None:
            counts['invalid_paragraph_refs'] += 1
            continue
        position = paragraph.find(item['text'])
        if position < 0:
            counts['nonexact_evidence_texts'] += 1
            continue
        exact_ids.add(index)
        counts['exact_evidence_texts'] += 1
        if position >= initial_chars:
            hidden_ids.add(index)
            counts['exact_evidence_after_initial_window'] += 1
    linked_exact = valid_link_ids & exact_ids
    linked_hidden = valid_link_ids & hidden_ids
    counts['distinct_valid_linked_evidences'] = len(valid_link_ids)
    counts['linked_exact_evidences'] = len(linked_exact)
    counts['linked_hidden_evidences'] = len(linked_hidden)
    counts['cases_with_linked_exact_evidence'] = bool(linked_exact)
    counts['cases_with_linked_hidden_evidence'] = bool(linked_hidden)
    counts['cases_with_invalid_answer_refs'] = bool(bad_refs)
    return counts, bad_refs


def audit(root, prepared, out, initial_chars=1100):
    require_colab()
    root, prepared, out = Path(root), Path(prepared), Path(out)
    manifest = json.loads((prepared / 'manifest.json').read_text(encoding='utf-8'))
    if manifest['config']['repository'] != 'EN555/ContraQA' or manifest['config']['confirmation_eligible']:
        raise ValueError('unexpected dataset preparation')
    source = subprocess.check_output(['git', 'rev-parse', 'HEAD'], cwd=root, text=True).strip()
    counts = Counter()
    bad = []
    strata = {'conflict': Counter(), 'ordinary': Counter()}
    expected = manifest['split']['development']
    if len(expected) != len(set(expected)):
        raise ValueError('duplicate development index')
    for index in expected:
        name = f'{index:04d}.json'
        p = prepared / 'public' / 'development' / name
        g = prepared / 'gold_sealed_until_scoring' / 'development' / name
        key = f'development/{index:04d}'
        if _sha(p) != manifest['file_hashes']['public'][key]:
            raise ValueError('public SHA mismatch: ' + name)
        if _sha(g) != manifest['file_hashes']['gold_sealed_until_scoring'][key]:
            raise ValueError('gold SHA mismatch: ' + name)
        public = json.loads(p.read_text(encoding='utf-8'))
        gold = json.loads(g.read_text(encoding='utf-8'))
        case_counts, bad_refs = profile_case(public, gold, initial_chars)
        counts.update(case_counts)
        group = 'conflict' if gold['conflicting_answer_pairs'] else 'ordinary'
        strata[group].update(case_counts)
        if bad_refs:
            bad.append({'case_index': index, 'bad_refs': bad_refs,
                        'evidence_count': len(gold['evidences'])})
    if counts['cases'] != len(expected):
        raise RuntimeError('development count mismatch')
    result = {'stage': 'contraqa_development_annotation_audit',
              'scope': 'development_only_no_confirmation_no_model_inference',
              'source_commit': source, 'dataset_bytes_sha256': manifest['dataset_bytes_sha256'],
              'preparation_manifest_hash': manifest['hash'], 'initial_chars': initial_chars,
              'index_convention': 'zero_based_evidences_list_inferred_from_0_refs_and_support_alignment',
              'counts': dict(counts), 'strata': {name: dict(c) for name, c in strata.items()},
              'bad_ref_cases': bad,
              'locator_rule': 'evidence.text exact substring of raw paragraph; first occurrence starts at or after initial_chars',
              'created_utc': datetime.now(timezone.utc).isoformat()}
    result['hash'] = digest(result)
    atomic_json(out, result)
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--root', required=True)
    parser.add_argument('--prepared', required=True)
    parser.add_argument('--out', required=True)
    parser.add_argument('--initial-chars', type=int, default=1100)
    args = parser.parse_args()
    if args.initial_chars < 1:
        raise ValueError('initial-chars must be positive')
    result = audit(args.root, args.prepared, args.out, args.initial_chars)
    print(json.dumps({'out': args.out, 'hash': result['hash'], 'counts': result['counts'],
                      'strata': result['strata']}, sort_keys=True))


if __name__ == '__main__':
    main()
