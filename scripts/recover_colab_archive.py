"""Recover a lossless private evidence archive from an executed Colab notebook."""
import argparse
import base64
import hashlib
import io
import json
from pathlib import Path
import tarfile


def recover(notebook_path, archive_path, extract_dir, expected_artifact):
    notebook_path, archive_path, extract_dir = map(Path, (notebook_path, archive_path, extract_dir))
    if archive_path.exists() or extract_dir.exists():
        raise FileExistsError('refusing to overwrite recovered evidence')
    notebook = json.loads(notebook_path.read_text(encoding='utf-8'))
    found = []
    for cell in notebook['cells']:
        for output in cell.get('outputs', []):
            obj = output.get('data', {}).get('application/json')
            if isinstance(obj, dict) and obj.get('artifact') == expected_artifact:
                found.append(obj)
    if len(found) != 1:
        raise ValueError(f'expected exactly one {expected_artifact} output; found {len(found)}')
    obj = found[0]
    if obj.get('encoding') != 'base64' or not isinstance(obj.get('payload'), str):
        raise ValueError('unexpected archive encoding')
    payload = base64.b64decode(obj['payload'], validate=True)
    digest = hashlib.sha256(payload).hexdigest()
    if len(payload) != obj.get('bytes') or digest != obj.get('sha256'):
        raise ValueError('notebook archive size or SHA-256 mismatch')
    extract_dir.mkdir(parents=True, exist_ok=False)
    with tarfile.open(fileobj=io.BytesIO(payload), mode='r:xz') as tar:
        members = tar.getmembers()
        for member in members:
            target = (extract_dir / member.name).resolve()
            if not target.is_relative_to(extract_dir.resolve()) or member.issym() or member.islnk():
                raise ValueError('unsafe archive member')
        tar.extractall(extract_dir, filter='data')
    archive_path.write_bytes(payload)
    return {'archive': str(archive_path), 'bytes': len(payload), 'sha256': digest,
            'extracted': str(extract_dir), 'members': len(members)}


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--notebook', required=True)
    parser.add_argument('--archive', required=True)
    parser.add_argument('--extract-dir', required=True)
    parser.add_argument('--artifact', required=True)
    args = parser.parse_args()
    print(json.dumps(recover(args.notebook, args.archive, args.extract_dir, args.artifact), indent=2))
