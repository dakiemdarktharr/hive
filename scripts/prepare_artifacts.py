"""Build upload notebooks and an exact source bundle. Does not execute experiments."""
import json
from pathlib import Path
from zipfile import ZipFile, ZIP_DEFLATED

ROOT = Path(__file__).resolve().parents[1]


def markdown(source):
    return {"cell_type": "markdown", "metadata": {}, "source": source.splitlines(True)}


def code(source):
    return {"cell_type": "code", "metadata": {}, "execution_count": None, "outputs": [],
            "source": source.splitlines(True)}


BOOTSTRAP = '''from google.colab import files
import os, sys, pathlib, subprocess, zipfile, json
assert pathlib.Path('/content').exists(), 'Use a Colab hosted runtime'
workspace = pathlib.Path('/content/HiveFlow')
SOURCE_REF = ''  # For an exact rerun, paste the recorded 40-character Git commit here.
if not (workspace / '.git').exists():
    subprocess.run(['git', 'clone', 'https://github.com/dakiemdarktharr/hive.git', str(workspace)], check=True)
os.chdir(workspace)
if SOURCE_REF:
    assert len(SOURCE_REF) == 40
    subprocess.run(['git', 'checkout', '--detach', SOURCE_REF], check=True)
print('Source commit:', subprocess.check_output(['git','rev-parse','HEAD'], text=True).strip())
subprocess.run([sys.executable, '-m', 'pip', 'install', '-q', '-e', '.', '-r', 'requirements-colab.txt'], check=True)
sys.path.insert(0, str(workspace / 'src'))  # Editable .pth files are not re-read by a live notebook kernel.
print('Source unpacked:', workspace)
'''

TESTS = '''import time, platform
READINESS_PASSED = False
run_dir = pathlib.Path('/content/hiveflow-evidence')
run_dir.mkdir(exist_ok=True)
test = subprocess.run([sys.executable, '-m', 'pytest', '-q', 'tests',
                       '--junitxml=' + str(run_dir / 'tests.xml')], capture_output=True, text=True)
(run_dir / 'tests.txt').write_text(test.stdout + test.stderr)
print(test.stdout, test.stderr)
assert test.returncode == 0, 'Fix failures; do not continue to model experiments'
subprocess.run([sys.executable, '-m', 'hiveflow.cli', 'process-smoke',
               '--out', str(run_dir / ('process-' + str(time.time_ns())))], check=True)
from hiveflow.experiments import revalidation_cells
(run_dir / 'revalidation-smoke.json').write_text(json.dumps(revalidation_cells(), indent=2))
process_reports = [json.loads(p.read_text()) for p in run_dir.glob('process-*/report.json')]
print('Process readiness:', json.dumps(process_reports[-1], indent=2))
assert all(g['runs'] == g['successes'] for g in process_reports[-1]['groups']), 'Process readiness failed'
READINESS_PASSED = True
'''

SMOKE = '''import torch
assert globals().get('READINESS_PASSED', False), 'Run and pass the readiness cell first'
assert torch.cuda.is_available(), 'Runtime > Change runtime type > GPU'
print('GPU:', torch.cuda.get_device_name())
campaign = run_dir / 'smoke'
freeze = run_dir / 'smoke-freeze.json'
if not freeze.exists():
    subprocess.run([sys.executable, '-m', 'hiveflow.cli', 'freeze', '--config', 'configs/smoke.json', '--out', str(freeze)], check=True)
subprocess.run([sys.executable, '-m', 'hiveflow.cli', 'run', '--freeze', str(freeze), '--out', str(campaign)], check=True)
subprocess.run([sys.executable, '-m', 'hiveflow.cli', 'report', '--out', str(campaign)], check=True)
print((campaign / 'report.md').read_text())
audit = json.loads((campaign / 'audit.json').read_text())
assert audit['complete'] and audit['errors'] == 0, 'Pipeline failure: retain evidence and fix before larger runs'
'''

DOWNLOAD = '''import shutil
shutil.make_archive('/content/hiveflow-evidence', 'zip', run_dir)
files.download('/content/hiveflow-evidence.zip')
print('Download the notebook with outputs as a separate execution record.')
'''


def build():
    cells = [markdown("# HiveFlow — Colab Pro+ smoke\nSelect a hosted T4 GPU runtime. This is development evidence, not an IJCAI result.\nSource comes from the public repository. Tests and process readiness run before model inference. No paid APIs.\n"),
             code(BOOTSTRAP), code(TESTS), code(SMOKE), code(DOWNLOAD)]
    notebook = {"nbformat": 4, "nbformat_minor": 5,
        "metadata": {"colab": {"provenance": []}, "kernelspec": {"name": "python3", "display_name": "Python 3"},
                     "accelerator": "GPU"}, "cells": cells}
    for index, cell in enumerate(cells):
        cell["id"] = f"hiveflow-{index}"
    directory = ROOT / "notebooks"
    directory.mkdir(exist_ok=True)
    (directory / "Colab_Smoke.ipynb").write_text(json.dumps(notebook, indent=2), encoding="utf-8")
    # Main campaign intentionally requires a fresh development/confirmation decision.
    study = json.loads(json.dumps(notebook))
    study["cells"][0] = {**markdown("# HiveFlow — development campaign\nRun the smoke notebook first. This diagnostic campaign is NOT external validation.\nPersist /content/hiveflow-evidence to your own mounted Drive for long runs. Never share OAuth tokens in notebooks.\nAppWorld preflight and frozen official task IDs are required before an AppWorld campaign.\n"), "id": "hiveflow-0"}
    study["cells"][3]["source"] = SMOKE.replace("smoke", "development").splitlines(True)
    (directory / "Colab_Study.ipynb").write_text(json.dumps(study, indent=2), encoding="utf-8")
    output = ROOT / "dist"
    output.mkdir(exist_ok=True)
    with ZipFile(output / "hiveflow-source.zip", "w", ZIP_DEFLATED) as bundle:
        for path in sorted(ROOT.rglob("*")):
            relative = path.relative_to(ROOT)
            if path.is_file() and not any(p in {".git", "dist", "runs", "build", "__pycache__", ".pytest_cache"}
                                          for p in relative.parts) and not path.name.endswith(".reference"):
                bundle.write(path, relative.as_posix())
    print(output / "hiveflow-source.zip")


if __name__ == "__main__":
    build()
