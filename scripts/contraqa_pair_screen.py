"""Screen ContraQA development conflict pairs for exact cross-peer hidden evidence.

This intentionally tests locator availability, not whether an annotation
semantically supports its answer. It never opens confirmation files.
"""

import argparse
from collections import Counter
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import subprocess

from hiveflow.common import atomic_json, digest, require_colab


SAMPLE_SALT = 'hiveflow-semantic-audit-v1'


def _sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def _locators(answer, evidences, sources, initial_chars):
    locators = []
    invalid = []
    for ref in answer['evidence_ids']:
        if not isinstance(ref, int) or isinstance(ref, bool) or not 0 <= ref < len(evidences):
            invalid.append(ref)
            continue
        evidence = evidences[ref]
        source = sources.get(evidence['paragraph_id'])
        if source is None or not isinstance(evidence['text'], str) or not evidence['text']:
            continue
        start = source['text'].find(evidence['text'])
        if start >= 0:
            locators.append({'evidence_id': ref, 'paragraph_id': evidence['paragraph_id'],
                             'holder': source['holder'], 'start': start,
                             'end': start + len(evidence['text']),
                             'hidden': start >= initial_chars,
                             'evidence_sha256': hashlib.sha256(
                                 evidence['text'].encode('utf-8')).hexdigest()})
    return locators, invalid


def screen_case(public, gold, initial_chars=1100):
    if public['case_id'] != gold['case_id']:
        raise ValueError('public/gold case mismatch')
    sources = {p['paragraph_id']: p for p in public['paragraphs']}
    if len(sources) != len(public['paragraphs']):
        raise ValueError('duplicate source paragraph ID')
    answer_locs, invalid = [], []
    for answer in gold['answers']:
        locs, bad = _locators(answer, gold['evidences'], sources, initial_chars)
        answer_locs.append(locs)
        invalid.extend(bad)
    pairs = []
    for pair in gold['conflicting_answer_pairs']:
        if (not isinstance(pair, list) or len(pair) != 2 or
                any(not isinstance(i, int) or isinstance(i, bool) or
                    not 0 <= i < len(answer_locs) for i in pair)):
            pairs.append({'answer_indices': pair, 'invalid_pair_indices': True})
            continue
        left, right = (answer_locs[i] for i in pair)
        cross = [(a, b) for a in left for b in right if a['holder'] != b['holder']]
        hidden_cross = [(a, b) for a, b in cross if a['hidden'] or b['hidden']]
        pairs.append({'answer_indices': pair, 'both_exact': bool(left and right),
                      'cross_holder': bool(cross), 'cross_holder_hidden': bool(hidden_cross),
                      'witness': {'left': hidden_cross[0][0], 'right': hidden_cross[0][1]}
                      if hidden_cross else None})
    return {'case_id': gold['case_id'], 'question_type': gold['question_type'],
            'answer_type': gold['answer_type'], 'conflict': bool(gold['conflicting_answer_pairs']),
            'invalid_answer_refs': invalid, 'pairs': pairs,
            'both_exact': any(p.get('both_exact') for p in pairs),
            'cross_holder': any(p.get('cross_holder') for p in pairs),
            'cross_holder_hidden': any(p.get('cross_holder_hidden') for p in pairs),
            'eligible': (not invalid and any(p.get('cross_holder_hidden') for p in pairs))}


def screen(root, prepared, out, initial_chars=1100):
    require_colab()
    root, prepared, out = Path(root), Path(prepared), Path(out)
    manifest = json.loads((prepared / 'manifest.json').read_text(encoding='utf-8'))
    if (manifest['config']['repository'] != 'EN555/ContraQA' or
            manifest['config']['confirmation_eligible']):
        raise ValueError('unexpected preparation')
    rows = []
    for index in manifest['split']['development']:
        key = f'development/{index:04d}'
        path = f'{index:04d}.json'
        public_path = prepared / 'public' / 'development' / path
        gold_path = prepared / 'gold_sealed_until_scoring' / 'development' / path
        if (_sha(public_path) != manifest['file_hashes']['public'][key] or
                _sha(gold_path) != manifest['file_hashes']['gold_sealed_until_scoring'][key]):
            raise ValueError('prepared file SHA mismatch: ' + path)
        row = screen_case(json.loads(public_path.read_text(encoding='utf-8')),
                          json.loads(gold_path.read_text(encoding='utf-8')), initial_chars)
        row['case_index'] = index
        rows.append(row)
    counts = Counter(cases=len(rows))
    for row in rows:
        if not row['conflict']:
            counts['ordinary_cases'] += 1
            continue
        counts['conflict_cases'] += 1
        for key in ('both_exact', 'cross_holder', 'cross_holder_hidden', 'eligible'):
            counts[key + '_cases'] += row[key]
        counts['broken_link_cases'] += bool(row['invalid_answer_refs'])
        counts['invalid_pair_records'] += sum(p.get('invalid_pair_indices', False) for p in row['pairs'])
    eligible = [r for r in rows if r['eligible']]
    selected = []
    for kind in ('boolean', 'wh-function'):
        group = [r for r in eligible if r['question_type'] == kind]
        selected.extend(sorted(group, key=lambda r: (
            hashlib.sha256((SAMPLE_SALT + '|' + f"{r['case_index']:04d}").encode('utf-8')).hexdigest(),
            r['case_index']))[:3])
    result = {'stage': 'contraqa_development_pair_screen',
              'scope': 'development_only_no_confirmation_no_model_inference',
              'source_commit': subprocess.check_output(['git', 'rev-parse', 'HEAD'],
                                                        cwd=root, text=True).strip(),
              'dataset_bytes_sha256': manifest['dataset_bytes_sha256'],
              'preparation_manifest_hash': manifest['hash'], 'initial_chars': initial_chars,
              'sample_salt': SAMPLE_SALT,
              'sample_selection_rule': 'three eligible boolean and three eligible wh-function cases, smallest SHA-256 of salt + vertical bar + zero-padded source index',
              'sample_indices': [r['case_index'] for r in selected],
              'counts': dict(counts), 'cases': rows,
              'locator_rule': 'first exact raw-source occurrence; distinct peer holders; at least one span after initial window; zero invalid answer links',
              'semantic_support_checked': False,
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
    result = screen(args.root, args.prepared, args.out, args.initial_chars)
    print(json.dumps({'out': args.out, 'hash': result['hash'], 'counts': result['counts'],
                      'sample_indices': result['sample_indices']}, sort_keys=True))


if __name__ == '__main__':
    main()
