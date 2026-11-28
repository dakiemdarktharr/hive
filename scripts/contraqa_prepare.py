"""Prepare public ContraQA v1.0 on Colab with topic-disjoint sealed labels."""

import argparse
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import subprocess
from urllib.request import Request, urlopen

from hiveflow.common import atomic_json, digest, require_colab, source_manifest
from hiveflow.contraqa_data import partition_row, split_topics


def _sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def prepare(root, config_path, out):
    require_colab()
    root, out = Path(root), Path(out)
    config = json.loads((root / config_path).read_text(encoding='utf-8'))
    if (config['stage'] != 'contraqa_conflict_development_preparation' or
            config['confirmation_eligible'] or config['repository'] != 'EN555/ContraQA' or
            config['dataset_file'] != 'data/v1.0/ContraQA.json'):
        raise ValueError('unexpected preparation config')
    source = subprocess.check_output(['git', 'rev-parse', 'HEAD'], cwd=root, text=True).strip()
    url = ('https://raw.githubusercontent.com/'+config['repository']+'/' +
           config['revision']+'/'+config['dataset_file'])
    with urlopen(Request(url, headers={'User-Agent': 'HiveFlow-research/0.1'}), timeout=120) as response:
        payload = response.read(40_000_001)
    if len(payload) > 40_000_000:
        raise RuntimeError('dataset unexpectedly large')
    packet = json.loads(payload)
    if packet.get('version') != 'v1.0' or not isinstance(packet.get('ContraQA'), list):
        raise RuntimeError('unexpected dataset shape')
    rows = packet['ContraQA']
    if len(rows) != config['expected_rows'] or len({row['topic_id'] for row in rows}) != config['expected_topics']:
        raise RuntimeError('dataset counts changed')
    if len({row['question_id'] for row in rows}) != len(rows):
        raise RuntimeError('duplicate question id')
    split = split_topics(rows, config['development_topics'], config['split_salt'])
    if out.exists():
        raise FileExistsError(out)
    out.mkdir(parents=True)
    hashes = {'public': {}, 'gold_sealed_until_scoring': {}}
    for subset, indices in split.items():
        for index in indices:
            public, gold = partition_row(rows[index], config['peer_count'])
            policy_path = out / 'public' / subset / f'{index:04d}.json'
            scorer_path = out / 'gold_sealed_until_scoring' / subset / f'{index:04d}.json'
            atomic_json(policy_path, public)
            atomic_json(scorer_path, gold)
            hashes['public'][f'{subset}/{index:04d}'] = _sha(policy_path)
            hashes['gold_sealed_until_scoring'][f'{subset}/{index:04d}'] = _sha(scorer_path)
    manifest = {'config': config, 'source': source, 'source_hashes': source_manifest(root),
                'dataset_url': url, 'dataset_bytes_sha256': hashlib.sha256(payload).hexdigest(),
                'split': split, 'split_sha256': digest(split), 'file_hashes': hashes,
                'created_utc': datetime.now(timezone.utc).isoformat(),
                'gold_boundary': 'Policies may load public/ only; gold_sealed_until_scoring/ is scorer-only.',
                'status': 'preparation_only_no_inference'}
    manifest['hash'] = digest(manifest)
    atomic_json(out / 'manifest.json', manifest)
    return manifest


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--root', required=True)
    parser.add_argument('--config', default='configs/contraqa-conflict-development.json')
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
