"""Run only in a separate Colab notebook/runtime after diagnostic smoke passes."""
import json
import subprocess
import sys
from pathlib import Path
from hiveflow.common import require_colab, atomic_json

require_colab()
# Separate environment: AppWorld's dependency pins can conflict with the inference stack.
# This script stops on dependency problems; it never reports an installation as a benchmark run.
APPWORLD_COMMIT = '42b5bcf3cd334fee33f0c37c02070a9f5807add5'
# AppWorld patches a private Pydantic method with the 2.12 signature. Newer
# Colab images inherit a changed signature; isolate a compatible declared version.
PYDANTIC_VERSION = '2.12.5'
subprocess.run([sys.executable, "-m", "pip", "install", 'pydantic=='+PYDANTIC_VERSION,
                'git+https://github.com/StonyBrookNLP/appworld.git@'+APPWORLD_COMMIT], check=True)
appworld_cli = str(Path(sys.executable).parent / 'appworld')
subprocess.run([appworld_cli, "install"], check=True)
subprocess.run([appworld_cli, "download", "data"], check=True)
from appworld import load_task_ids
import importlib.metadata
ids = sorted(load_task_ids("dev"))
atomic_json("/content/appworld-preflight-manifest.json", {
    "version": importlib.metadata.version("appworld"), "source_commit": APPWORLD_COMMIT,
    "pydantic": importlib.metadata.version("pydantic"), "split": "dev", "task_ids": ids,
    "status": "downloaded; run appworld-preflight on a frozen task before policy evaluation"})
print("AppWorld dev tasks:", len(ids), "First task:", ids[0])
subprocess.run([sys.executable, "-m", "hiveflow.cli", "appworld-preflight", "--task", ids[0],
                "--out", "/content/appworld-compatibility.json"], check=True)
