"""Build a private, blinded development-only ConfRAG source-span audit pack.

This is a sampling and human-inspection aid, not a model or workflow scorer.
Neither this driver nor its packet opens confirmation examples.
"""

import argparse
import json
from pathlib import Path
import re

from hiveflow.common import atomic_json, digest, require_colab, source_manifest
from hiveflow.confrag_windows import bounded_windows, validate_windows
from scripts.confrag_bounded_baselines import _checked_manifest, _git_head, sha


SALT = 'hiveflow-confrag-semantic-audit-v0'
SCREEN_HASH = '43918ded7a1e1d42d127213c4ab2d364e17eadc4026138ea2e89d308011730fa'
PREPARED_HASH = '760c0a3cf09248489c7d4b6727dc23024323c693034e71a49f4c037ec6f1a502'
RETRIEVAL = {'width': 1100, 'overlap': 100, 'per_site': 3, 'ranking': 'prose'}


def _checked_result(path):
    result = json.loads(Path(path).read_text(encoding='utf-8'))
    stored = result.pop('hash')
    if digest(result) != stored or stored != SCREEN_HASH:
        raise RuntimeError('screen result digest mismatch')
    result['hash'] = stored
    if (result['prepared_manifest_hash'] != PREPARED_HASH or
            result['retrieval'] != RETRIEVAL or
            result['status'] != 'development_literal_retrieval_diagnostic_only'):
        raise RuntimeError('unexpected screen source or retrieval')
    return result


def select_cases(rows, count=4):
    if len(rows) != 200 or len({row['case_id'] for row in rows}) != 200:
        raise ValueError('expected 200 distinct development rows')
    selected = []
    for stratum in ('conflict', 'ordinary'):
        for full_only in (True, False):
            pool = [row for row in rows if row['stratum'] == stratum and
                    row['any_full_only_site'] is full_only]
            if len(pool) < count:
                raise ValueError('too few cases for frozen audit cell')
            selected.extend(sorted(pool, key=lambda row: (
                digest([SALT, row['case_id']]), row['case_id']))[:count])
    return selected


def _site(row):
    sites = [site for site in row['sites'] if site['full_only_site']]
    if not sites:
        sites = [site for site in row['sites'] if site['any_full_hit']]
    if not sites:
        sites = row['sites']
    return min(sites, key=lambda site: (
        digest([SALT, row['case_id'], site['source_index']]),
        site['source_index']))


def _entry(row, public, gold):
    site_row = _site(row)
    index = site_row['source_index']
    source = next(site for site in public['websites'] if site['index'] == index)
    group = next(group for group in gold['answers'] if index in group['index'])
    windows = [w for w in bounded_windows(public, **RETRIEVAL)
               if w['index'] == index]
    validate_windows(public, windows)
    full = source['content']
    terms = [term for term in group.get('answer_judge_keyword', [])
             if isinstance(term, str) and term.strip()]
    hits = []
    for term in terms:
        pattern = re.escape(term.strip()).replace(r'\ ', r'\s+')
        match = re.search(pattern, full, flags=re.IGNORECASE)
        if match is None:
            continue
        pos = match.start()
        visible = any(re.search(pattern, w['text'], flags=re.IGNORECASE)
                      for w in windows)
        hits.append((visible, -len(term), pos, term))
    # Prefer a keyword absent from the initial windows; otherwise use the
    # longest available exact hit. The excerpt is a cue, never a support label.
    hits.sort()
    pos, term = (hits[0][2], hits[0][3]) if hits else (-1, '')
    excerpt = full[max(0, pos-350):min(len(full), pos+len(term)+350)] if pos >= 0 else ''
    blind_id = digest([SALT, row['case_id'], index])[:16]
    review = {'blind_id': blind_id, 'case_id': row['case_id'],
              'source_index': index, 'question': public['question'],
              'website': source.get('website', ''),
              'gold_answer_group': {k: v for k, v in group.items() if k != 'index'},
              'source_chars': len(full),
              'initial_windows': [{'span_id': w['span_id'], 'start': w['start'],
                                   'end': w['end'], 'text': w['text']} for w in windows],
              'excerpt_offset': pos, 'excerpt_keyword': term,
              'outside_window_excerpt': excerpt,
              'human_labels': {'full_source_supports_gold': None,
                               'initial_windows_support_gold': None,
                               'excerpt_supports_gold': None,
                               'challenge_can_find_useful_span': None,
                               'ambiguity_note': ''}}
    reveal = {'blind_id': blind_id, 'case_id': row['case_id'],
              'source_index': index, 'stratum': row['stratum'],
              'full_only_case': row['any_full_only_site'],
              'full_only_site': site_row['full_only_site'],
              'any_full_hit': site_row['any_full_hit'],
              'any_visible_hit': site_row['any_visible_hit']}
    return review, reveal


def run(root, prepared, screen, out):
    require_colab()
    root, prepared, screen, out = map(Path, (root, prepared, screen, out))
    if out.exists():
        raise FileExistsError(out)
    manifest = _checked_manifest(prepared)
    if manifest['hash'] != PREPARED_HASH:
        raise RuntimeError('prepared manifest mismatch')
    result = _checked_result(screen)
    selected = select_cases(result['cases'])
    split = {row['case_id']: row for row in manifest['split']['development']}
    if len(split) != 200 or set(split) != {row['case_id'] for row in result['cases']}:
        raise RuntimeError('development split disagrees with screen')
    entries, reveal = [], []
    for row in selected:
        case_id = row['case_id']
        if split[case_id]['stratum'] != row['stratum']:
            raise RuntimeError('stratum mismatch')
        public_path = prepared/'public'/'development'/(case_id+'.json')
        gold_path = prepared/'gold_sealed_until_scoring'/'development'/(case_id+'.json')
        key = 'development/'+case_id
        if (sha(public_path) != manifest['file_hashes']['public'][key] or
                sha(gold_path) != manifest['file_hashes']['gold_sealed_until_scoring'][key]):
            raise RuntimeError('development case hash mismatch')
        public = json.loads(public_path.read_text(encoding='utf-8'))
        gold = json.loads(gold_path.read_text(encoding='utf-8'))
        entry, mapping = _entry(row, public, gold)
        entries.append(entry)
        reveal.append(mapping)
    entries.sort(key=lambda entry: (digest([SALT, 'blind', entry['blind_id']]),
                                    entry['blind_id']))
    reveal.sort(key=lambda item: item['blind_id'])
    provenance = {'status': 'development_human_audit_pack_only',
                  'source_commit': _git_head(root),
                  'source_hashes': source_manifest(root),
                  'screen_hash': result['hash'],
                  'screen_file_sha256': sha(screen),
                  'prepared_manifest_hash': manifest['hash'],
                  'salt': SALT, 'sample_count': len(entries),
                  'scope': 'ConfRAG development only; confirmation unopened'}
    packet = {'provenance': provenance, 'entries': entries}
    mapping = {'provenance': provenance, 'reveal': reveal}
    packet['hash'] = digest(packet)
    mapping['hash'] = digest(mapping)
    out.mkdir(parents=True, exist_ok=False)
    atomic_json(out/'review_blind.json', packet)
    atomic_json(out/'reveal.json', mapping)
    return {'out': str(out), 'sample_count': len(entries),
            'review_hash': packet['hash'], 'reveal_hash': mapping['hash']}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--root', required=True)
    parser.add_argument('--prepared', required=True)
    parser.add_argument('--screen', required=True)
    parser.add_argument('--out', required=True)
    args = parser.parse_args()
    print(json.dumps(run(args.root, args.prepared, args.screen, args.out),
                     sort_keys=True))


if __name__ == '__main__':
    main()
