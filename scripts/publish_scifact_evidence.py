"""Package already executed numerical evidence; never run a model or scorer.

Full SciFact prompts/documents remain in the author's private raw archive.
Only explicit field allowlists are copied into the public package.
"""
import argparse
import hashlib
import json
from pathlib import Path
import xml.etree.ElementTree as ET
import zipfile


def json_bytes(value):
    return (json.dumps(value,ensure_ascii=False,sort_keys=True,indent=2)+'\n').encode('utf-8')


def package(raw_dir,raw_archive,destination,stem):
    raw_dir,raw_archive,destination=Path(raw_dir),Path(raw_archive),Path(destination)
    destination.mkdir(parents=True,exist_ok=True)
    plan=raw_dir/'scifact-plan'
    manifest=json.loads((plan/'manifest.json').read_text(encoding='utf-8'))
    summary=json.loads((plan/'summary.json').read_text(encoding='utf-8'))
    if summary['completed']!=summary['scheduled']:
        raise ValueError('partial schedule requires a separately labelled failure package')
    target=destination/(stem+'-numerical.zip')
    if target.exists() or (destination/(stem+'-receipt.json')).exists():
        raise FileExistsError('refusing to replace a published receipt')
    entries={}
    for name in ('manifest.json','summary.json','model-runtime.json','driver-state.json'):
        entries['scifact-plan/'+name]=(plan/name).read_bytes()
    for name in ('manifest.json','tests.xml','tests.txt','source.txt','worktree.txt','packages.txt'):
        entries['contracts/'+name]=(raw_dir/'contracts'/name).read_bytes()
    for name in ('bootstrap-commands.json','gpu-gate.txt','fetch.txt','checkout.txt','install.txt'):
        entries[name]=(raw_dir/name).read_bytes()
    call_fields={'label','seed','input_tokens','output_tokens','inference_seconds','prompt_hash','text_hash',
                 'seconds','cpu_seconds','peak_vram_bytes','prompt_sha256','decoding'}
    attempt_fields={'label','seed','status','error','input_tokens','reserved_tokens','started_utc','finished_utc'}
    for p in sorted((plan/'scored').glob('*.json')):
        row=json.loads(p.read_text(encoding='utf-8'))
        keep={k:row[k] for k in ('run_id','freeze_hash','claim_id','method','seed','error','prediction',
                                 'retrieved','ledger','protocol_events','tool_ledger','score','wall_seconds','scope')}
        keep['retrieved']=[{k:c[k] for k in ('doc_id','score')} for c in row['retrieved']]
        keep['call_costs']=[{k:v for k,v in c.items() if k in call_fields} for c in row['calls']]
        keep['call_attempts']=[{k:v for k,v in c.items() if k in attempt_fields} for c in row['attempts']]
        keep['worker_reports']=[{k:c[k] for k in ('peer','doc_id','document_hash','evidence')}
                                for c in row['reports']]
        keep['voter_predictions']=row.get('voter_predictions',[])
        keep['before_pruning']=row.get('before_pruning')
        keep['pruning_review']=row.get('pruning_review')
        entries['numerical/'+p.name]=json_bytes(keep)
    entries['README.txt']=(
        'Numerical subset of a private Colab experiment archive. Full task text, abstracts, '
        'prompts, generated text and tool outputs are deliberately omitted. Results include '
        'all scheduled development claims and failures. This is not confirmation or '
        'evidence of a novel adaptive peer policy. See the accompanying receipt.\n').encode()
    with zipfile.ZipFile(target,'x',compression=zipfile.ZIP_DEFLATED) as z:
        for name,data in sorted(entries.items()):
            info=zipfile.ZipInfo(name,date_time=(2026,11,28,0,0,0))
            info.compress_type=zipfile.ZIP_DEFLATED
            z.writestr(info,data)
    xml=ET.fromstring((raw_dir/'contracts'/'tests.xml').read_text(encoding='utf-8'))
    receipt={'source':manifest['source'],'freeze_hash':summary['freeze_hash'],
             'scheduled':summary['scheduled'],'completed':summary['completed'],
             'archive_raw_bytes':raw_archive.stat().st_size,
             'archive_raw_sha256':hashlib.sha256(raw_archive.read_bytes()).hexdigest(),
             'archive_raw_distribution':'private author workspace and private executed notebook; contains SciFact source text',
             'public_numerical_bytes':target.stat().st_size,
             'public_numerical_sha256':hashlib.sha256(target.read_bytes()).hexdigest(),
             'tests':[e.attrib for e in xml.iter('testsuite')],
             'methods':summary['methods'],
             'unique_task_blocks':len({r['claim_id'] for r in manifest['schedule']}),
             'stage':manifest['config']['stage'],
             'scope':'complete frozen development training capture; baseline arms only; no proposed-policy or confirmation claim'}
    (destination/(stem+'-receipt.json')).write_bytes(json_bytes(receipt))
    return receipt


if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('--raw-dir',required=True)
    parser.add_argument('--raw-archive',required=True)
    parser.add_argument('--destination',required=True)
    parser.add_argument('--stem',required=True)
    args=parser.parse_args()
    print(json.dumps(package(args.raw_dir,args.raw_archive,args.destination,args.stem),indent=2))
