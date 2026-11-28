"""Hosted, evaluator-only fragment ceilings and native parity. No inference.

Oracle choices use gold and are NEVER an operational workflow or online input.
Compares whole-method costs as captured, including failures and shared repairs.
"""
import argparse
from collections import defaultdict
import hashlib
import io
import itertools
import json
from pathlib import Path
import re
import subprocess
import sys
import urllib.request
import zipfile

from hiveflow.common import atomic_json, digest, require_colab
from hiveflow.scifact import prepare_scifact, read_jsonl, score_evidence, validate_evidence
from scifact_reference_parity import FILES, REPO_REF


PACKAGE_REF='32b93c86973cac2a6c3d8692c5a7b26245bfc246'
PACKAGE_SHA='b998d460d98e1945cc580196dca692cf01d657ad00e844a92944f6f1f48ec0bf'
PACKAGE_PATH='evidence/response-panel-2026-11-28/capture-attempt1-numerical.zip'
FREEZE='95db716afe4ee76b951ab76e043238261cd536a349ce163963018d97670173e0'
METHODS=('direct','direct_refine','direct_vote','peer_union')


def main():
    require_colab()
    parser=argparse.ArgumentParser()
    parser.add_argument('--data',required=True)
    parser.add_argument('--out',required=True)
    parser.add_argument('--readiness',required=True)
    parser.add_argument('--package-ref',default=PACKAGE_REF)
    parser.add_argument('--package-sha256',default=PACKAGE_SHA)
    parser.add_argument('--package-path',default=PACKAGE_PATH)
    parser.add_argument('--freeze-hash',default=FREEZE)
    args=parser.parse_args()
    root=Path(__file__).resolve().parents[1]
    source=subprocess.check_output(['git','rev-parse','HEAD'],cwd=root,text=True).strip()
    ready=json.loads(Path(args.readiness).read_text(encoding='utf-8'))
    if ready.get('status')!='passed' or ready.get('source')!=source:
        raise RuntimeError('same-source hosted contracts required')
    if subprocess.check_output(['git','status','--porcelain'],cwd=root,text=True).strip():
        raise RuntimeError('dirty audit source')
    if (not re.fullmatch('[0-9a-f]{40}',args.package_ref) or
        not re.fullmatch('[0-9a-f]{64}',args.package_sha256) or
        not re.fullmatch('[0-9a-f]{64}',args.freeze_hash) or
        not re.fullmatch(r'evidence/[A-Za-z0-9_/-]+[.]zip',args.package_path)):
        raise ValueError('immutable own-repository numerical artifact required')
    out=Path(args.out);out.mkdir(parents=True,exist_ok=False)
    url=f'https://raw.githubusercontent.com/dakiemdarktharr/hive/{args.package_ref}/{args.package_path}'
    with urllib.request.urlopen(url,timeout=60) as f:
        raw=f.read(1000001)
    if hashlib.sha256(raw).hexdigest()!=args.package_sha256:
        raise RuntimeError('frozen response package mismatch')
    (out/'input-numerical.zip').write_bytes(raw)
    with zipfile.ZipFile(io.BytesIO(raw)) as z:
        manifest=json.loads(z.read('scifact-plan/manifest.json'))
        rows=[json.loads(z.read(n)) for n in z.namelist() if n.startswith('numerical/') and n.endswith('.json')]
    unsigned={k:v for k,v in manifest.items() if k!='hash'}
    if manifest['hash']!=args.freeze_hash or digest(unsigned)!=manifest['hash']:
        raise RuntimeError('unexpected capture identity')
    config=manifest['config']
    methods=tuple(config['methods'])
    permitted=set(METHODS)|{'direct_prune','peer_prune'}
    if (config['split']!='train' or config['confirmation_eligible'] or len(config['seeds'])!=1 or
        set(methods) not in (set(METHODS),permitted) or len(methods)!=len(set(methods)) or
        len(rows)!=32*len(methods) or len(rows)!=len(manifest['schedule'])):
        raise RuntimeError('complete matched four/six-arm development capture required')
    groups=defaultdict(dict)
    for row in rows:
        if row['method'] in groups[int(row['claim_id'])]:
            raise RuntimeError('duplicate capture row')
        groups[int(row['claim_id'])][row['method']]=row
    if len(groups)!=32 or any(set(g)!=set(methods) for g in groups.values()):
        raise RuntimeError('incomplete capture blocks')
    official={}
    for name,expected in FILES.items():
        path=name if name=='LICENSE.md' else 'verisci/evaluate/'+name
        url=f'https://raw.githubusercontent.com/allenai/scifact/{REPO_REF}/{path}'
        with urllib.request.urlopen(url,timeout=60) as f:
            data=f.read(200001)
        if len(data)>200000 or hashlib.sha1(b'blob '+str(len(data)).encode()+b'\0'+data).hexdigest()!=expected:
            raise RuntimeError('official scorer changed: '+name)
        target=out/'official'/name;target.parent.mkdir(parents=True,exist_ok=True);target.write_bytes(data)
        official[name]={'git_blob_sha1':expected,'sha256':hashlib.sha256(data).hexdigest(),'url':url}
    atomic_json(out/'official-source.json',{'ref':REPO_REF,'files':official})
    data=Path(args.data)
    data_manifest=prepare_scifact(data,config['data_url'],config['data_sha256'],config['data_bytes'])
    gold_rows={int(r['id']):r for r in read_jsonl(data/'claims_train.jsonl') if int(r['id']) in groups}
    if set(gold_rows)!=set(groups):
        raise RuntimeError('gold block mismatch')
    gold=out/'gold-panel.jsonl';gold.write_text(''.join(json.dumps(r)+'\n' for r in gold_rows.values()),encoding='utf-8')
    if 'lib' in sys.modules:
        raise RuntimeError('scorer namespace occupied')
    sys.path.insert(0,str(out/'official'))
    from lib.data import GoldDataset, PredictedDataset, PredictedAbstract, make_label
    from lib.metrics import compute_metrics, is_correct
    import pandas
    if pandas.__version__!='2.2.3':
        raise RuntimeError('pandas 2.2.3 required')
    dataset=GoldDataset(data/'corpus.jsonl',gold)
    comparisons=[]
    def parity(items,name):
        path=out/(name+'.jsonl')
        path.write_text(''.join(json.dumps({'id':int(r['claim_id']),'evidence':r['prediction']})+'\n' for r in items),encoding='utf-8')
        scores=compute_metrics(PredictedDataset(dataset,path)).to_dict()
        atomic_json(out/(name+'-official.json'),scores)
        for word,metric in (('abstracts','abstract_rationalized'),('sentences','sentence_label')):
            correct,predicted,relevant=(sum(r['score'][prefix+'_'+word] for r in items) for prefix in ('correct','predicted','gold'))
            p=correct/predicted if predicted else 0.;r=correct/relevant if relevant else 0.
            for key,value in {'precision':p,'recall':r,'f1':2*p*r/(p+r) if p+r else 0.}.items():
                comparisons.append({'group':name,'metric':metric+'.'+key,'hiveflow':value,'official':scores[metric][key],
                                    'matches':abs(value-scores[metric][key])<1e-12})
    for i,row in enumerate(sorted(rows,key=lambda r:r['run_id'])):
        parity([row],f'claim-{i:03d}')
    for method in methods:
        parity([r for r in rows if r['method']==method],'pooled-'+method)
    atomic_json(out/'parity.json',{'source':source,'capture_source':manifest['source'],'comparisons':comparisons,
                'compared_metrics':len(comparisons),'mismatches':sum(not c['matches'] for c in comparisons)})
    if any(not c['matches'] for c in comparisons):
        raise RuntimeError('native scorer mismatch; preserve predictions and investigate')
    final_metric_comparisons=len(comparisons)
    def complete(row):
        return row['error'] is None and row['score']['complete_abstract_success'] is True
    def row_f1(row):
        score=row['score'];correct=score['correct_abstracts']
        precision=correct/score['predicted_abstracts'] if score['predicted_abstracts'] else 0.
        recall=correct/score['gold_abstracts'] if score['gold_abstracts'] else 0.
        return 2*precision*recall/(precision+recall) if precision+recall else 0.
    paired={}
    for left,right in (('direct','direct_prune'),('peer_union','peer_prune'),
                       ('direct_prune','peer_prune'),('direct','direct_refine'),
                       ('direct','direct_vote'),('direct','peer_union')):
        if left not in methods or right not in methods:
            continue
        counts={'both_complete':0,'left_only_complete':0,'right_only_complete':0,'neither_complete':0}
        token_delta=[];f1_delta=[]
        for group in groups.values():
            a,b=group[left],group[right]
            key=('both_complete' if complete(a) and complete(b) else
                 'left_only_complete' if complete(a) else
                 'right_only_complete' if complete(b) else 'neither_complete')
            counts[key]+=1
            token_delta.append((b['ledger']['input_tokens']+b['ledger']['output_tokens'])-
                               (a['ledger']['input_tokens']+a['ledger']['output_tokens']))
            f1_delta.append(row_f1(b)-row_f1(a))
        paired[left+'__vs__'+right]={**counts,'originating_tasks':len(groups),
            'right_minus_left_complete':counts['right_only_complete']-counts['left_only_complete'],
            'right_minus_left_total_tokens':sum(token_delta),
            'mean_paired_claim_abstract_f1_delta':sum(f1_delta)/len(f1_delta),
            'scope':'descriptive paired development comparison; no independent-call or confidence claim'}
    corpus={str(d.id):d for d in dataset.corpus.documents}
    budget=config['budget'];maximum_new=config['model']['max_new_tokens']
    def feasible(items):
        if any(r['ledger']['cost_incomplete'] for r in items):
            return None
        calls=sum(r['ledger']['calls'] for r in items)
        tools=sum(r['tool_ledger']['online_calls'] for r in items)
        if calls>budget['max_calls'] or tools>budget['max_tool_calls']:
            return None
        for order in itertools.permutations(items):
            spent=0;okay=True
            for row in order:
                if len(row['call_costs'])!=row['ledger']['calls']:
                    raise RuntimeError('incomplete cost projection')
                for call in row['call_costs']:
                    if spent+call['input_tokens']+maximum_new>budget['max_tokens']:
                        okay=False;break
                    spent+=call['input_tokens']+call['output_tokens']
                if not okay:break
            if okay:
                return {'model_calls':calls,'model_tokens':spent,'tool_attempts':tools,'method_order':[r['method'] for r in order]}
        return None
    details=[]
    pruning_counts=defaultdict(lambda:defaultdict(int))
    pruning_packet_details=[]
    before_rows=defaultdict(list)
    variants=('completed_packets','accepted_partial_packets','same_label_sentence_union')
    for claim_id,group in sorted(groups.items()):
        claim=dataset.get_claim(claim_id)
        retrievals={tuple(r['doc_id'] for r in row['retrieved']) for row in group.values()}
        if len(retrievals)!=1:
            raise RuntimeError('different retrieval views among methods')
        retrieved=set(next(iter(retrievals)))
        documents=[{'doc_id':key,'sentences':[None]*len(corpus[key].sentences)} for key in retrieved]
        for method in ('direct_prune','peer_prune'):
            if method not in group:
                continue
            row=group[method];counts=pruning_counts[method]
            proposal=row.get('before_pruning')
            if proposal is None:
                if row['error'] is None:
                    raise RuntimeError('successful pruning arm lacks its pre-review packet')
                counts['missing_proposal_after_extraction_error']+=1
                proposal={}
            else:
                validate_evidence({'evidence':proposal},documents)
                counts['available_proposals']+=1
            pre_score=score_evidence(gold_rows[claim_id],proposal,list(retrieved))
            before_rows[method].append({**row,'prediction':proposal,'score':pre_score})
            counts['before_complete_with_valid_proposal']+=int(row.get('before_pruning') is not None and
                                                               pre_score['complete_abstract_success'])
            counts['after_complete']+=int(complete(row))
            counts['proposal_packets']+=len(proposal)
            if row['error'] is not None:
                counts['review_or_extraction_error']+=1
                counts['unresolved_packets_due_error']+=len(proposal)
                for doc_id,packet in proposal.items():
                    official_doc_id=int(doc_id)
                    predicted=PredictedAbstract(official_doc_id,make_label(packet['label'],allow_NEI=False),packet['sentences'])
                    pruning_packet_details.append({'claim_id':claim_id,'method':method,'doc_id':doc_id,
                                                   'label':packet['label'],'verdict':None,
                                                   'original_correct':is_correct(official_doc_id,predicted,claim)[1],
                                                   'error':row['error']})
                continue
            if not proposal:
                if row['prediction'] or row.get('pruning_review')!={}:
                    raise RuntimeError('empty proposal changed during pruning')
                counts['empty_proposal_review_skipped']+=1
                continue
            review=row.get('pruning_review')
            if not isinstance(review,dict) or set(review.get('verdict',{}))!=set(proposal):
                raise RuntimeError('pruning verdict does not match proposal')
            verdict=review['verdict']
            if any(v not in ('K','N') for v in verdict.values()) or row['prediction']!={
                    key:value for key,value in proposal.items() if verdict[key]=='K'}:
                raise RuntimeError('final pruning output is not the reviewed subset')
            for doc_id,packet in proposal.items():
                official_doc_id=int(doc_id)
                predicted=PredictedAbstract(official_doc_id,make_label(packet['label'],allow_NEI=False),packet['sentences'])
                correct=is_correct(official_doc_id,predicted,claim)[1]
                action='kept' if verdict[doc_id]=='K' else 'removed'
                quality='correct' if correct else 'incorrect'
                counts[action+'_'+quality]+=1
                counts[action+'_'+packet['label'].lower()+'_'+quality]+=1
                pruning_packet_details.append({'claim_id':claim_id,'method':method,'doc_id':doc_id,
                                               'label':packet['label'],'verdict':verdict[doc_id],
                                               'original_correct':correct,'error':None})
        def pool(items,partials):
            result=defaultdict(list)
            def add(packet):
                packet=validate_evidence({'evidence':packet},documents)
                for key,value in packet.items():
                    if value not in result[key]:result[key].append(value)
            for row in items:
                if row['error'] is None:add(row['prediction'])
                if partials:
                    if row.get('before_pruning') is not None:add(row['before_pruning'])
                    for packet in row['worker_reports']:
                        if packet['evidence'] is not None:add({packet['doc_id']:packet['evidence']})
                    for packet in row.get('voter_predictions',[]):add(packet['evidence'])
            return result
        def compose(items,variant):
            offered=pool(items,variant!='completed_packets')
            chosen={}
            for doc_id,truth in claim.evidence.items():
                options=offered[str(doc_id)]
                if variant=='same_label_sentence_union':
                    matching=[p for p in options if make_label(p['label'],allow_NEI=False)==truth.label]
                    union={s for p in matching for s in p['sentences']}
                    possible=[s for s in truth.rationales if 1<=len(s)<=3 and set(s)<=union]
                    if possible:
                        label='SUPPORT' if truth.label.name=='SUPPORTS' else 'CONTRADICT'
                        chosen[str(doc_id)]={'label':label,'sentences':list(min(possible,key=lambda s:(len(s),s)))}
                else:
                    for packet in options:
                        predicted=PredictedAbstract(doc_id,make_label(packet['label'],allow_NEI=False),packet['sentences'])
                        if is_correct(doc_id,predicted,claim)[1]:
                            chosen[str(doc_id)]=packet;break
            return {'complete':len(chosen)==len(claim.evidence),'covered_gold_abstracts':len(chosen),
                    'oracle_prediction':chosen}
        items=[group[m] for m in methods]
        record={'claim_id':claim_id,'scope':'OFFLINE_ORACLE_ONLY','empty_gold':not bool(claim.evidence),
                'gold_abstracts':len(claim.evidence),'retrieved_gold_abstracts':len({str(k) for k in claim.evidence}&retrieved),
                'variants':{},'singleton_oracles':{}}
        for variant in variants:
            unlimited=compose(items,variant)
            best=None
            for mask in range(1<<len(methods)):
                subset=[items[i] for i in range(len(methods)) if mask&(1<<i)]
                cost=feasible(subset)
                if cost is None:continue
                candidate={**compose(subset,variant),'cost':cost}
                rank=(candidate['complete'],candidate['covered_gold_abstracts'],-cost['model_calls'],-cost['model_tokens'])
                if best is None or rank>best[0]:best=(rank,candidate)
            record['variants'][variant]={'unlimited':unlimited,'within_captured_envelope':best[1]}
            record['singleton_oracles'][variant]={}
            for row in items:
                cost=feasible([row])
                value=compose([row],variant)
                record['singleton_oracles'][variant][row['method']]={
                    **value,'cost':cost,
                    'feasible_complete':not claim.evidence or cost is not None and value['complete']}
        fixed_feasible=not claim.evidence or any(row['error'] is None and row['score']['complete_abstract_success']
                                              and feasible([row]) is not None for row in items)
        if fixed_feasible and not record['variants']['completed_packets']['within_captured_envelope']['complete']:
            raise RuntimeError('recomposition lost a feasible correct whole candidate')
        for scope in ('unlimited','within_captured_envelope'):
            values=[record['variants'][v][scope]['complete'] for v in variants]
            if values!=sorted(values):
                raise RuntimeError('oracle granularity monotonicity failed')
        for variant in variants:
            value=record['variants'][variant]
            if value['within_captured_envelope']['complete'] and not value['unlimited']['complete']:
                raise RuntimeError('budgeted oracle exceeds its unlimited pool')
        details.append(record)
    pruning_summary={}
    if before_rows:
        before_start=len(comparisons)
        for method,items in before_rows.items():
            if len(items)!=len(groups):
                raise RuntimeError('incomplete pre-pruning task blocks')
            parity(items,'pooled-before-'+method)
        before_comparisons=comparisons[before_start:]
        atomic_json(out/'pruning-before-parity.json',{'source':source,'capture_source':manifest['source'],
            'comparisons':before_comparisons,'compared_metrics':len(before_comparisons),
            'mismatches':sum(not c['matches'] for c in before_comparisons)})
        if any(not c['matches'] for c in before_comparisons):
            raise RuntimeError('pre-pruning scorer mismatch')
        for method,counts in pruning_counts.items():
            pre=json.loads((out/('pooled-before-'+method+'-official.json')).read_text(encoding='utf-8'))
            post=json.loads((out/('pooled-'+method+'-official.json')).read_text(encoding='utf-8'))
            pruning_summary[method]={'decision_counts':dict(counts),
                'before_abstract_rationalized_f1':pre['abstract_rationalized']['f1'],
                'after_abstract_rationalized_f1':post['abstract_rationalized']['f1'],
                'before_sentence_label_f1':pre['sentence_label']['f1'],
                'after_sentence_label_f1':post['sentence_label']['f1']}
        atomic_json(out/'pruning-transitions.json',{'source':source,'capture_source':manifest['source'],
            'capture_freeze_hash':manifest['hash'],'task_blocks':len(groups),
            'pre_pruning_native_metric_comparisons':len(before_comparisons),
            'pre_pruning_native_mismatches':0,'methods':pruning_summary,
            'limits':['Official gold is accessed only after the complete prediction package is frozen.',
                      'Correct means original rationalized abstract correctness, not all scientific truth.',
                      'Review failures and missing proposals are not reclassified as deliberate drops.']})
        atomic_json(out/'pruning-packets-private.json',{'scope':'OFFLINE_GOLD_DIAGNOSTIC_ONLY',
                    'capture_freeze_hash':manifest['hash'],'packets':pruning_packet_details})
    result={'source':source,'capture_source':manifest['source'],'capture_freeze_hash':manifest['hash'],
            'input_package_ref':args.package_ref,'input_package_path':args.package_path,
            'input_package_sha256':args.package_sha256,'tasks':32,'methods':list(methods),
            'native_metric_comparisons':final_metric_comparisons,'native_mismatches':0,
            'pre_pruning_metric_comparisons':len(comparisons)-final_metric_comparisons,
            'inference_rerun':False,'data_manifest':data_manifest,'budget':budget,
            'empty_gold_tasks':sum(r['empty_gold'] for r in details),
            'nonempty_tasks_with_all_gold_retrieved':sum(not r['empty_gold'] and r['gold_abstracts']==r['retrieved_gold_abstracts'] for r in details),
            'oracle_complete_counts':{v:{scope:sum(r['variants'][v][scope]['complete'] for r in details)
                                        for scope in ('unlimited','within_captured_envelope')} for v in variants},
            'singleton_pruning_oracle_counts':{v:{m:sum(r['singleton_oracles'][v][m]['feasible_complete']
                                                        for r in details) for m in methods} for v in variants},
            'tasks_requiring_multiple_captured_methods':{
                v:sum(r['variants'][v]['within_captured_envelope']['complete'] and
                      not any(x['feasible_complete'] for x in r['singleton_oracles'][v].values()) for r in details)
                for v in variants},
            'components_with_incomplete_cost':sum(r['ledger']['cost_incomplete'] for r in rows),
            'paired_development_comparisons':paired,
            'pruning_transition_summary':pruning_summary,
            'limits':['Evaluator-only gold-guided choices, not a method or an online feature.',
                      'Every oracle includes the explicit free valid empty-evidence answer.',
                      'Budgeted ceilings buy whole captured method runs and charge actual costs/reservations, including failures.',
                      'They do not bound arbitrary cheaper per-document actions, caching, new synthesis or new evidence queries.',
                      'Unlimited ceilings ignore the common budget and cannot be reported as feasible workflow performance.']}
    atomic_json(out/'oracle-summary.json',result)
    atomic_json(out/'oracle-details-private.json',{'scope':'OFFLINE_ORACLE_ONLY','tasks':details})
    print(json.dumps({k:result[k] for k in ('tasks','native_metric_comparisons','native_mismatches','oracle_complete_counts',
                                         'empty_gold_tasks','nonempty_tasks_with_all_gold_retrieved','inference_rerun')},indent=2))


if __name__=='__main__':
    main()
