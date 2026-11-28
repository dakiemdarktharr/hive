"""Hosted CPU audit of already frozen predictions against original SciFact.

Downloads only the pinned scorer modules, never the benchmark model pipeline.
Does not rerun inference. Gold is filtered to the old six audited claim IDs.
"""
import argparse
import hashlib
import io
import json
from pathlib import Path
import subprocess
import sys
import urllib.request
import zipfile

from hiveflow.common import atomic_json, require_colab
from hiveflow.scifact import prepare_scifact, read_jsonl


REPO_REF='68b98a56d93e0f9da0d2aab4e6c3294699a0f72e'
FILES={'lib/__init__.py':'e69de29bb2d1d6434b8b29ae775ad8c2e48c5391',
       'lib/data.py':'881a0e91eda3c853e35aa45c0d4dc76f404ccfa6',
       'lib/metrics.py':'e9b0b0ce40ff7a3ec4d43ffd3d302b6dd1acb6b5',
       'LICENSE.md':'18a738e109d7e3b28935a75d2134c5ccd602f403'}
PREDICTION_REF='d1fcc1ae5d201dae33140c58842696f0933a63dc'
PREDICTION_SHA='1693fb43b279d160df9fd15123924f5b0dc18b8e1559242554dcfb046bdd192b'


def main():
    require_colab()
    parser=argparse.ArgumentParser()
    parser.add_argument('--data',required=True)
    parser.add_argument('--out',required=True)
    parser.add_argument('--readiness',required=True)
    args=parser.parse_args()
    root=Path(__file__).resolve().parents[1]
    source=subprocess.check_output(['git','rev-parse','HEAD'],cwd=root,text=True).strip()
    readiness=json.loads(Path(args.readiness).read_text())
    if readiness.get('status')!='passed' or readiness.get('source')!=source:
        raise RuntimeError('same-source passing Colab contracts required')
    if subprocess.check_output(['git','status','--porcelain'],cwd=root,text=True).strip():
        raise RuntimeError('dirty audit source')
    out=Path(args.out)
    out.mkdir(parents=True,exist_ok=False)
    records={}
    for name,expected in FILES.items():
        path=name if name=='LICENSE.md' else 'verisci/evaluate/'+name
        url=f'https://raw.githubusercontent.com/allenai/scifact/{REPO_REF}/{path}'
        with urllib.request.urlopen(url,timeout=60) as response:
            raw=response.read(200001)
        blob=hashlib.sha1(b'blob '+str(len(raw)).encode()+b'\0'+raw).hexdigest()
        if len(raw)>200000 or blob!=expected:
            raise RuntimeError('official scorer source mismatch: '+name)
        target=out/'official'/name
        target.parent.mkdir(parents=True,exist_ok=True)
        target.write_bytes(raw)
        records[name]={'url':url,'git_blob_sha1':blob,'sha256':hashlib.sha256(raw).hexdigest(),'bytes':len(raw)}
    atomic_json(out/'official-source.json',{'repository_ref':REPO_REF,'files':records,
                'licences':'Claims/evidence CC BY 4.0; abstracts ODC-By 1.0; code Apache 2.0, per pinned LICENSE.md'})
    url=f'https://raw.githubusercontent.com/dakiemdarktharr/hive/{PREDICTION_REF}/evidence/scifact-2026-11-28/gpu-attempt2-numerical.zip'
    with urllib.request.urlopen(url,timeout=60) as response:
        raw=response.read(1000001)
    if hashlib.sha256(raw).hexdigest()!=PREDICTION_SHA:
        raise RuntimeError('frozen public predictions changed')
    (out/'original-numerical.zip').write_bytes(raw)
    with zipfile.ZipFile(io.BytesIO(raw)) as package:
        rows=[json.loads(package.read(n)) for n in package.namelist() if n.startswith('numerical/') and n.endswith('.json')]
    ids={int(r['claim_id']) for r in rows}
    if ids!={41,199,244,562,927,1386} or len(rows)!=18:
        raise RuntimeError('unexpected old development prediction set')
    config=json.loads((root/'configs/scifact-preflight.json').read_text())
    data=Path(args.data)
    data_manifest=prepare_scifact(data,config['data_url'],config['data_sha256'],config['data_bytes'])
    selected=[r for r in read_jsonl(data/'claims_train.jsonl') if int(r['id']) in ids]
    if len(selected)!=6:
        raise RuntimeError('old claim IDs missing')
    gold=out/'gold-old-six.jsonl'
    gold.write_text(''.join(json.dumps(r)+'\n' for r in selected),encoding='utf-8')
    if 'lib' in sys.modules:
        raise RuntimeError('reference scorer namespace already occupied')
    sys.path.insert(0,str(out/'official'))
    from lib.data import GoldDataset, PredictedDataset
    from lib.metrics import compute_metrics
    import pandas
    if pandas.__version__!='2.2.3':
        raise RuntimeError('expected pinned pandas 2.2.3')
    dataset=GoldDataset(data/'corpus.jsonl',gold)
    def original_score(items,name):
        target=out/(name+'.jsonl')
        target.write_text(''.join(json.dumps({'id':int(r['claim_id']),'evidence':r['prediction']})+'\n' for r in items),encoding='utf-8')
        result=compute_metrics(PredictedDataset(dataset,target)).to_dict()
        atomic_json(out/(name+'-official.json'),result)
        return result
    def counts(items):
        return {k:sum(r['score'][k] for r in items) for k in
                ('gold_abstracts','predicted_abstracts','correct_abstracts','gold_sentences','predicted_sentences','correct_sentences')}
    comparisons=[]
    def compare(items,name):
        actual=original_score(items,name)
        values=counts(items)
        for prefix,word,key in (('abstract','abstracts','abstract_rationalized'),('sentence','sentences','sentence_label')):
            correct,predicted,relevant=(values[k+'_'+word] for k in ('correct','predicted','gold'))
            precision=correct/predicted if predicted else 0
            recall=correct/relevant if relevant else 0
            expected={'precision':precision,'recall':recall,'f1':2*precision*recall/(precision+recall) if precision+recall else 0}
            for metric,value in expected.items():
                observed=actual[key][metric]
                comparisons.append({'group':name,'metric':key+'.'+metric,'hiveflow':value,'official':observed,
                                    'matches':abs(value-observed)<1e-12})
    for i,row in enumerate(sorted(rows,key=lambda r:r['run_id'])):
        compare([row],f'claim-{i:02d}')
    for method in ('direct','direct_refine','peer_union'):
        compare([r for r in rows if r['method']==method],'pooled-'+method)
    result={'source':source,'official_source_ref':REPO_REF,'prediction_source_ref':'ce6ec8e37d3f3c9ce11b82a9ca980bb8724bbdc1',
            'prediction_package_sha256':PREDICTION_SHA,'data_manifest':data_manifest,
            'claims':sorted(ids),'prediction_rows':len(rows),'pandas':pandas.__version__,
            'compared_metrics':len(comparisons),'mismatches':sum(not c['matches'] for c in comparisons),
            'comparisons':comparisons,'inference_rerun':False,
            'scope':'Old frozen six-task development preflight only; no native scorer parity claim for the running 32-task panel yet.'}
    atomic_json(out/'comparison.json',result)
    print(json.dumps({k:result[k] for k in ('prediction_rows','compared_metrics','mismatches','inference_rerun','scope')},indent=2))
    if result['mismatches']:
        raise RuntimeError('native scorer mismatch; retain outputs and investigate without regenerating predictions')


if __name__=='__main__':
    main()
