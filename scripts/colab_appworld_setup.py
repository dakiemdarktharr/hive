"""Run only in a separate Colab notebook/runtime after diagnostic smoke passes."""
import json
import subprocess
import sys
import shutil
import hashlib
import importlib.util
import os
from pathlib import Path
from hiveflow.common import require_colab, atomic_json

require_colab()
# Separate environment: AppWorld's dependency pins can conflict with the inference stack.
# This script stops on dependency problems; it never reports an installation as a benchmark run.
APPWORLD_COMMIT = '42b5bcf3cd334fee33f0c37c02070a9f5807add5'
if not shutil.which('git-lfs'):
    subprocess.run(['apt-get', 'update', '-qq'], check=True)
    subprocess.run(['apt-get', 'install', '-y', '-qq', 'git-lfs'], check=True)
# Official source installation requires LFS; otherwise apps.bundle is a pointer.
subprocess.run(['git', 'lfs', 'install'], check=True)
# AppWorld patches a private Pydantic method with the 2.12 signature. Newer
# Colab images inherit a changed signature; isolate a compatible declared version.
PYDANTIC_VERSION = '2.12.5'
subprocess.run([sys.executable, "-m", "pip", "install", 'pydantic=='+PYDANTIC_VERSION,
                'git+https://github.com/StonyBrookNLP/appworld.git@'+APPWORLD_COMMIT], check=True)
source_dir = Path(next(iter(importlib.util.find_spec('appworld').submodule_search_locations)))
if any(p.read_bytes()[:80].startswith(b'version https://git-lfs.github.com/spec/v1')
       for p in (source_dir/'.source').glob('*.bundle')):
    subprocess.run([sys.executable, '-m', 'pip', 'install', '--force-reinstall', '--no-deps',
                    'git+https://github.com/StonyBrookNLP/appworld.git@'+APPWORLD_COMMIT], check=True)
appworld_cli = str(Path(sys.executable).parent / 'appworld')
subprocess.run([appworld_cli, "install"], check=True)
subprocess.run([appworld_cli, "download", "data", "--root", os.environ['APPWORLD_ROOT']], check=True)
from appworld import load_task_ids
import importlib.metadata
ids = sorted(load_task_ids("dev"))
data_root = Path(os.environ['APPWORLD_ROOT'])/'data'
data_files = {}
for path in sorted(data_root.rglob('*')):
    if path.is_file():
        hasher = hashlib.sha256()
        with path.open('rb') as stream:
            for chunk in iter(lambda: stream.read(1024*1024), b''): hasher.update(chunk)
        data_files[path.relative_to(data_root).as_posix()] = hasher.hexdigest()
atomic_json("/content/appworld-preflight-manifest.json", {
    "version": importlib.metadata.version("appworld"), "source_commit": APPWORLD_COMMIT,
    "pydantic": importlib.metadata.version("pydantic"), "split": "dev", "task_ids": ids,
    "data_file_sha256": data_files,
    "status": "downloaded; run appworld-preflight on a frozen task before policy evaluation"})
print("AppWorld dev tasks:", len(ids), "First task:", ids[0])
subprocess.run([sys.executable, "-m", "hiveflow.cli", "appworld-preflight", "--task", ids[0],
                "--out", "/content/appworld-compatibility.json"], check=True)
