"""Prepare a balanced MuSiQue-Full train development subset on Colab.

The official dev and test members of the zip are never opened. Gold fields are
stored separately from the policy input. This stage performs no model inference.
"""

import argparse
from collections import Counter, defaultdict
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import subprocess
import zipfile

from hiveflow.common import atomic_json, digest, require_colab, source_manifest
from hiveflow.musique_data import hop_kind, partition_row, select_groups


def _sha(path):
    value = hashlib.sha256()
    with Path(path).open('rb') as source:
        for chunk in iter(lambda: source.read(1024 * 1024), b''):
            value.update(chunk)
    return value.hexdigest()


def _rows(archive, member, hasher=None):
    with archive.open(member) as stream:
        for line in stream:
            if hasher is not None:
                hasher.update(line)
            if line.strip():
                yield json.loads(line)


def prepare(root, archive_path, out, config_path):
    require_colab()
    root, archive_path, out = Path(root), Path(archive_path), Path(out)
    config = json.loads((root / config_path).read_text(encoding='utf-8'))
    if (config['stage'] != 'musique_full_development_preparation' or
            config['confirmation_eligible'] or
            config['repository'] != 'StonyBrookNLP/musique' or
            config['train_member'] != 'data/musique_full_v1.0_train.jsonl'):
        raise ValueError('unexpected MuSiQue preparation config')
    zip_sha = _sha(archive_path)
    if zip_sha != config['zip_sha256']:
        raise ValueError('official MuSiQue zip SHA mismatch')
    source = subprocess.check_output(['git', 'rev-parse', 'HEAD'], cwd=root, text=True).strip()
    groups = defaultdict(Counter)
    counts = Counter()
    with zipfile.ZipFile(archive_path) as archive:
        if config['train_member'] not in archive.namelist():
            raise ValueError('official train member missing')
        train_hasher = hashlib.sha256()
        for row in _rows(archive, config['train_member'], train_hasher):
            group_id = row['id']
            kind = hop_kind(group_id)
            if not isinstance(row.get('answerable'), bool):
                raise ValueError('invalid answerability label')
            groups[group_id][row['answerable']] += 1
            counts['rows'] += 1
            counts['rows_' + kind] += 1
            counts['answerable_' + str(row['answerable']).lower()] += 1
            if row['answerable']:
                annotated = {p['idx'] for p in row['paragraphs'] if p['is_supporting']}
                decomposition = {d['paragraph_support_idx'] for d in row['question_decomposition']
                                 if d['paragraph_support_idx'] is not None}
                counts['decomposition_support_mismatch'] += annotated != decomposition
        train_sha = train_hasher.hexdigest()
        if (train_sha != config['train_sha256'] or
                counts['rows'] != config['expected_train_rows'] or
                len(groups) != config['expected_train_groups'] or
                counts['decomposition_support_mismatch']):
            raise RuntimeError('MuSiQue train checksum, count or support contract failed')
        if any(flags[True] != 1 or flags[False] != 1 for flags in groups.values()):
            raise RuntimeError('MuSiQue-Full answerable/unanswerable pairing changed')
        group_hops = {group_id: hop_kind(group_id) for group_id in groups}
        chosen = select_groups(group_hops, config['development_groups_per_hop'],
                               config['selection_salt'])
        chosen_set = set(chosen)
        if out.exists():
            raise FileExistsError(out)
        out.mkdir(parents=True)
        hashes = {'public': {}, 'gold_sealed_until_scoring': {}}
        seen = set()
        for row in _rows(archive, config['train_member']):
            if row['id'] not in chosen_set:
                continue
            public, gold = partition_row(row, config['peer_count'])
            case_id = public['case_id']
            if case_id in seen:
                raise RuntimeError('duplicate projected case identity')
            seen.add(case_id)
            for boundary, content in (('public', public), ('gold_sealed_until_scoring', gold)):
                target = out / boundary / 'development' / (case_id + '.json')
                atomic_json(target, content)
                hashes[boundary][case_id] = _sha(target)
    if len(seen) != 2 * len(chosen):
        raise RuntimeError('selected pair count mismatch')
    manifest = {'config': config, 'source': source, 'source_hashes': source_manifest(root),
                'dataset_zip_sha256': zip_sha, 'train_member_sha256': train_sha,
                'selected_groups': chosen, 'selected_groups_sha256': digest(chosen),
                'selected_cases': len(seen), 'full_train_counts': dict(counts),
                'file_hashes': hashes,
                'created_utc': datetime.now(timezone.utc).isoformat(),
                'gold_boundary': 'Policy may load public/development only. Gold and official dev/test are scorer-only; official dev/test zip members were not opened.',
                'status': 'preparation_only_no_model_inference'}
    manifest['hash'] = digest(manifest)
    atomic_json(out / 'manifest.json', manifest)
    return manifest


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--root', required=True)
    parser.add_argument('--zip', required=True)
    parser.add_argument('--out', required=True)
    parser.add_argument('--config', default='configs/musique-full-development.json')
    args = parser.parse_args()
    result = prepare(args.root, args.zip, args.out, args.config)
    print(json.dumps({'source': result['source'], 'manifest_hash': result['hash'],
                      'groups': len(result['selected_groups']), 'cases': result['selected_cases'],
                      'full_train_counts': result['full_train_counts']}, sort_keys=True))


if __name__ == '__main__':
    main()
