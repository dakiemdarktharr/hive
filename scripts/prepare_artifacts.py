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
    subprocess.run(['git', 'fetch', 'origin', SOURCE_REF], check=True)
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

DOWNLOAD = '''from hiveflow.colab_artifacts import embed_evidence
embed_evidence(run_dir)
print('Save the executed notebook. It contains the complete evidence ZIP and its checksum.')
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
    solver = json.loads(json.dumps(notebook))
    solver['cells'][0] = {**markdown('# HiveFlow — bounded 7B workflow smoke\nSix development episodes: single-agent, self-refine and binary RICE at two logical schedulers, one authored ordinary task/seed. Not external benchmark evidence.\n'), 'id':'hiveflow-0'}
    solver['cells'][3]['source'] = SMOKE.replace('smoke','solver-smoke').splitlines(True)
    (directory/'Colab_Solver_Smoke.ipynb').write_text(json.dumps(solver,indent=2),encoding='utf-8')
    # Main campaign intentionally requires a fresh development/confirmation decision.
    study = json.loads(json.dumps(notebook))
    study["cells"][0] = {**markdown("# HiveFlow — development campaign\nRun the smoke notebook first. This diagnostic campaign is NOT external validation.\nPersist /content/hiveflow-evidence to your own mounted Drive for long runs. Never share OAuth tokens in notebooks.\nAppWorld preflight and frozen official task IDs are required before an AppWorld campaign.\n"), "id": "hiveflow-0"}
    study["cells"][3]["source"] = SMOKE.replace("smoke", "development").splitlines(True)
    (directory / "Colab_Study.ipynb").write_text(json.dumps(study, indent=2), encoding="utf-8")
    appworld_source = '''from google.colab import files
import os, sys, pathlib, subprocess, json, time, traceback, shutil
assert pathlib.Path('/content').exists()
workspace=pathlib.Path('/content/HiveFlowAppWorld')
evidence=pathlib.Path('/content/hiveflow-appworld-evidence')/time.strftime('%Y%m%d-%H%M%S')
evidence.mkdir(parents=True,exist_ok=False)
SOURCE_REF='689d07ac576c24376262481a70071ec7c6b4b702'
sys.path.insert(0,str(workspace/'src'))
venv=pathlib.Path('/content/hiveflow-appworld-venv')
env={**os.environ,'APPWORLD_ROOT':'/content/hiveflow-appworld-data'}
pathlib.Path(env['APPWORLD_ROOT']).mkdir(exist_ok=True)
records=[]
def command(args,label,timeout=900):
    started=time.monotonic()
    try:
        result=subprocess.run(args,cwd=workspace if workspace.exists() else '/content',env=env,capture_output=True,text=True,timeout=timeout)
    except subprocess.TimeoutExpired as exc:
        out=exc.stdout.decode(errors='replace') if isinstance(exc.stdout,bytes) else (exc.stdout or '')
        err=exc.stderr.decode(errors='replace') if isinstance(exc.stderr,bytes) else (exc.stderr or '')
        (evidence/(label+'.txt')).write_text(out+err)
        records.append({'command':args,'label':label,'returncode':None,'seconds':time.monotonic()-started,'status':'timeout'})
        raise
    (evidence/(label+'.txt')).write_text(result.stdout+result.stderr)
    records.append({'command':args,'label':label,'returncode':result.returncode,'seconds':time.monotonic()-started})
    print(label,result.returncode,result.stdout[-1200:],result.stderr[-1200:])
    if result.returncode: raise RuntimeError(label+' failed; see retained console')
try:
    print('Colab Python:',sys.version)
    if not (workspace/'.git').exists():
        command(['git','clone','https://github.com/dakiemdarktharr/hive.git',str(workspace)],'source-clone')
    command(['git','fetch','origin',SOURCE_REF],'source-fetch')
    command(['git','checkout','--detach',SOURCE_REF],'source-checkout')
    os.chdir(workspace)
    command([sys.executable,'-m','venv','--without-pip','--system-site-packages',str(venv)],'venv')
    py=str(venv/'bin/python')
    command([sys.executable,'-m','pip','--python',str(venv),'install','-e',str(workspace)],'hiveflow-install')
    command([sys.executable,'-m','pip','--python',str(venv),'install','pytest==8.4.2'],'test-dependencies')
    command([py,'-m','pytest','-q','tests','--junitxml='+str(evidence/'tests.xml')],'tests')
    command([py,'scripts/colab_appworld_setup.py'],'appworld-setup')
    command([py,'-m','hiveflow.cli','process-smoke','--out',str(evidence/'process')],'process-readiness')
    command([py,'-m','pip','freeze'],'packages')
except Exception as exc:
    (evidence/'failure.json').write_text(json.dumps({'type':type(exc).__name__,'message':str(exc),'traceback':traceback.format_exc()},indent=2))
    print('Preflight failed; no LLM campaign started:',str(exc))
finally:
    try:
        if (venv/'bin/python').exists(): command([str(venv/'bin/python'),'-m','pip','freeze'],'packages-final')
    except Exception:
        pass  # Retain the primary failure even if package inventory also fails.
    for name in ('appworld-preflight-manifest.json','appworld-compatibility.json'):
        if (pathlib.Path('/content')/name).exists(): shutil.copy2(pathlib.Path('/content')/name,evidence/name)
    (evidence/'commands.json').write_text(json.dumps(records,indent=2))
    (evidence/'source.json').write_text(json.dumps({'hiveflow_source':SOURCE_REF,'appworld_source':'42b5bcf3cd334fee33f0c37c02070a9f5807add5','runtime':'Colab hosted CPU','python':sys.version,'scope':'compatibility preflight only'},indent=2))
    from hiveflow.colab_artifacts import embed_evidence
    embed_evidence(evidence)
'''
    appworld = {"nbformat": 4, "nbformat_minor": 5,
        "metadata": {"colab": {"provenance": []}, "kernelspec": {"name": "python3", "display_name": "Python 3"}},
        "cells": [{**markdown('# HiveFlow — AppWorld CPU compatibility\nSelect a hosted CPU runtime. This notebook installs the pinned official SDK in a separate venv and tests one dev task. No model inference or paid API. Failure logs and a lossless evidence ZIP are saved in notebook outputs.\n'), 'id': 'appworld-0'},
                  {**code(appworld_source), 'id': 'appworld-1'}]}
    (directory / 'Colab_AppWorld_Preflight.ipynb').write_text(json.dumps(appworld,indent=2),encoding='utf-8')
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
