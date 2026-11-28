"""Audit every prepared MuSiQue initial peer view on hosted Colab."""

import argparse
from collections import Counter
import hashlib
import json
from pathlib import Path
import subprocess

from hiveflow.common import atomic_json, digest, require_colab
from hiveflow.musique_retrieval import initial_peer_prompt_view, initial_peer_top1


def _sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def audit(root, prepared, out):
    require_colab()
    root, prepared, out = Path(root), Path(prepared), Path(out)
    if out.exists():
        raise FileExistsError(out)
    manifest = json.loads((prepared / 'manifest.json').read_text(encoding='utf-8'))
    expected = manifest['file_hashes']['public']
    if (manifest['status'] != 'preparation_only_no_model_inference' or
            manifest['config']['confirmation_eligible'] or
            len(expected) != manifest['selected_cases']):
        raise ValueError('unexpected prepared source contract')
    counts = Counter()
    for case_id in sorted(expected):
        path = prepared / 'public' / 'development' / (case_id + '.json')
        if _sha(path) != expected[case_id]:
            raise RuntimeError('public source hash mismatch: ' + case_id)
        public = json.loads(path.read_text(encoding='utf-8'))
        if set(public) != {'case_id', 'question', 'peer_count', 'paragraphs'}:
            raise RuntimeError('unexpected policy-visible fields')
        if public['case_id'] != case_id:
            raise RuntimeError('case identity mismatch')
        surfaced = []
        for peer_id in range(public['peer_count']):
            view = initial_peer_prompt_view(public, peer_id)
            if (set(view) != {'case_id', 'question', 'peer_id', 'paragraphs'} or
                    view['case_id'] != case_id or
                    view['question'] != public['question'] or
                    len(view['paragraphs']) > 1 or
                    any(p['holder'] != view['peer_id'] for p in view['paragraphs'])):
                raise RuntimeError('peer view contract failed: ' + case_id)
            surfaced.extend(p['idx'] for p in view['paragraphs'])
            counts['peer_views'] += 1
            counts['initial_paragraphs'] += len(view['paragraphs'])
            counts['empty_peer_views'] += not view['paragraphs']
        if set(surfaced) != set(initial_peer_top1(public)):
            raise RuntimeError('initial retrieval mismatch: ' + case_id)
        counts['cases'] += 1
    source = subprocess.check_output(['git', 'rev-parse', 'HEAD'], cwd=root,
                                     text=True).strip()
    result = {'status': 'passed', 'source': source,
              'prepared_manifest_hash': manifest['hash'], 'counts': dict(counts),
              'scope': 'MuSiQue-Full train development public files; no gold/model/official dev/test'}
    result['hash'] = digest(result)
    atomic_json(out, result)
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--root', required=True)
    parser.add_argument('--prepared', required=True)
    parser.add_argument('--out', required=True)
    args = parser.parse_args()
    print(json.dumps(audit(args.root, args.prepared, args.out), sort_keys=True))


if __name__ == '__main__':
    main()
