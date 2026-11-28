"""Hosted CPU contract runner. Never runs inference or a research benchmark."""
import argparse
import hashlib
import json
from pathlib import Path
import subprocess
import sys
import time
import traceback
from datetime import datetime, timezone

from hiveflow.common import require_colab


def main():
    require_colab()
    parser=argparse.ArgumentParser()
    parser.add_argument('--out',required=True)
    parser.add_argument('--source-ref',required=True)
    args=parser.parse_args()
    root=Path(__file__).resolve().parents[1]
    out=Path(args.out)
    out.mkdir(parents=True,exist_ok=False)
    start=time.perf_counter()
    manifest={'started_utc':datetime.now(timezone.utc).isoformat(),
              'runtime':'hosted Colab CPU','scope':'contract tests only; no effectiveness or novelty evidence',
              'python':sys.version,'expected_source':args.source_ref,'commands':[]}
    def run(command,name):
        before=time.perf_counter()
        result=subprocess.run(command,cwd=root,text=True,capture_output=True)
        (out/(name+'.txt')).write_text(result.stdout+'\n'+result.stderr,encoding='utf-8')
        manifest['commands'].append({'name':name,'command':command,'returncode':result.returncode,
                                     'seconds':time.perf_counter()-before})
        return result
    try:
        ref=run(['git','rev-parse','HEAD'],'source').stdout.strip()
        manifest['source']=ref
        if ref!=args.source_ref:
            raise RuntimeError('source ref mismatch')
        dirty=run(['git','status','--porcelain'],'worktree').stdout.strip()
        if dirty:
            raise RuntimeError('source worktree is dirty')
        manifest['source_hashes']={str(p.relative_to(root)):hashlib.sha256(p.read_bytes()).hexdigest()
                                  for folder in ('src','tests') for p in sorted((root/folder).rglob('*.py'))}
        result=run([sys.executable,'-m','pytest','-q','--junitxml',str(out/'tests.xml')],'tests')
        manifest['status']='passed' if result.returncode==0 else 'failed'
        print(result.stdout[-8000:])
        run([sys.executable,'-m','pip','freeze'],'packages')
    except Exception as exc:
        manifest['status']='failed'
        manifest['error']={'type':type(exc).__name__,'message':str(exc)}
        (out/'failure.txt').write_text(traceback.format_exc(),encoding='utf-8')
        raise
    finally:
        manifest['finished_utc']=datetime.now(timezone.utc).isoformat()
        manifest['wall_seconds']=time.perf_counter()-start
        (out/'manifest.json').write_text(json.dumps(manifest,indent=2)+'\n',encoding='utf-8')
    return 0 if manifest['status']=='passed' else 1


if __name__=='__main__':
    raise SystemExit(main())
