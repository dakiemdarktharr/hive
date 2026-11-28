"""Prepare a leakage-separated RAMDocs development/confirmation split on Colab.

This script downloads and partitions data; it does not call a model or score an
episode. It refuses to run outside Colab or overwrite an existing attempt.
"""

import argparse
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import subprocess
from urllib.request import Request, urlopen

from hiveflow.common import atomic_json, digest, require_colab, source_manifest
from hiveflow.ramdocs_data import partition_row, split_indices


def _sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def prepare(root, config_path, out):
    require_colab()
    root, out = Path(root), Path(out)
    config = json.loads((root / config_path).read_text(encoding='utf-8'))
    if (config['stage'] != 'ramdocs_conflict_development_preparation' or
            config['confirmation_eligible'] or config['dataset'] != 'HanNight/RAMDocs' or
            config['dataset_file'] != 'RAMDocs_test.jsonl'):
        raise ValueError('unexpected preparation config')
    source = subprocess.check_output(['git', 'rev-parse', 'HEAD'], cwd=root, text=True).strip()
    url = ('https://huggingface.co/datasets/'+config['dataset']+'/resolve/' +
           config['dataset_revision']+'/'+config['dataset_file'])
    with urlopen(Request(url, headers={'User-Agent': 'HiveFlow-research/0.1'}), timeout=90) as response:
        payload = response.read(16_000_001)
    if len(payload) > 16_000_000:
        raise RuntimeError('dataset unexpectedly large')
    rows = [json.loads(line) for line in payload.decode('utf-8').splitlines() if line.strip()]
    if len(rows) != config['expected_rows']:
        raise RuntimeError('dataset row count changed')
    split = split_indices(len(rows), config['development_rows'], config['split_salt'])
    if out.exists():
        raise FileExistsError(out)
    out.mkdir(parents=True)
    file_hashes = {'public': {}, 'gold_sealed_until_scoring': {}}
    for subset, indices in split.items():
        for i in indices:
            public, gold = partition_row(rows[i], i, config['peer_count'])
            policy_path = out / 'public' / subset / f'{i:04d}.json'
            scorer_path = out / 'gold_sealed_until_scoring' / subset / f'{i:04d}.json'
            atomic_json(policy_path, public)
            atomic_json(scorer_path, gold)
            file_hashes['public'][f'{subset}/{i:04d}'] = _sha(policy_path)
            file_hashes['gold_sealed_until_scoring'][f'{subset}/{i:04d}'] = _sha(scorer_path)
    manifest = {'config': config, 'source': source, 'source_hashes': source_manifest(root),
                'dataset_url': url, 'dataset_bytes_sha256': hashlib.sha256(payload).hexdigest(),
                'split': split, 'split_sha256': digest(split), 'file_hashes': file_hashes,
                'created_utc': datetime.now(timezone.utc).isoformat(),
                'gold_boundary': 'Policies may load public/ only; gold_sealed_until_scoring/ is scorer-only.',
                'status': 'preparation_only_no_inference'}
    manifest['hash'] = digest(manifest)
    atomic_json(out / 'manifest.json', manifest)
    return manifest


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--root', required=True)
    parser.add_argument('--config', default='configs/ramdocs-conflict-development.json')
    parser.add_argument('--out', required=True)
    args = parser.parse_args()
    result = prepare(args.root, args.config, args.out)
    print(json.dumps({'manifest': str(Path(args.out) / 'manifest.json'),
                      'source': result['source'], 'split_sha256': result['split_sha256'],
                      'dataset_sha256': result['dataset_bytes_sha256'],
                      'development': len(result['split']['development']),
                      'confirmation': len(result['split']['confirmation'])}, sort_keys=True))


if __name__ == '__main__':
    main()
