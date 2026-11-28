"""Analyze completed response capture; no model, gold loading or new scoring.

Quality masks and full-panel equivalences are offline training/evaluation data.
Only encode_public_packet is an online observation interface. It never receives
gold, quality masks or the outputs of candidates not yet queried.
"""
from collections import Counter
import itertools
import hashlib
import json
import math
from pathlib import Path

from .common import atomic_json, canonical, digest


METHODS=('direct','direct_refine','direct_vote','peer_union')


def _packet(packet):
    if not isinstance(packet,dict) or set(packet)!={'prediction','error'}:
        raise ValueError('public packet permits only prediction and public error')
    if not isinstance(packet['prediction'],dict):
        raise ValueError('public prediction must be a mapping')
    if packet['error'] is not None and not isinstance(packet['error'],dict):
        raise ValueError('public error must be absent or an error record')
    for record in packet['prediction'].values():
        if not isinstance(record,dict) or set(record)!={'label','sentences'} or record['label'] not in {'SUPPORT','CONTRADICT'}:
            raise ValueError('native public prediction record required')
        values=record['sentences']
        if not isinstance(values,list) or not 1<=len(values)<=3 or any(type(v) is not int or v<0 for v in values) or len(values)!=len(set(values)):
            raise ValueError('valid native public sentence references required')
    return packet


def encode_public_packet(packet,observed=()):
    """Equality is relative to already observed packets, never future IDs."""
    packet=_packet(packet)
    observed=[_packet(p) for p in observed]
    if packet['error'] is not None:
        return {'category':'INVALID','equal_to_observed':[]}
    labels={r['label'] for r in packet['prediction'].values()}
    if not labels<= {'SUPPORT','CONTRADICT'}:
        raise ValueError('unexpected native prediction label')
    category=('EMPTY' if not labels else 'SUPPORT' if labels=={'SUPPORT'} else
              'CONTRADICT' if labels=={'CONTRADICT'} else 'MIXED')
    def normalized(prediction):
        return {str(k):{'label':v['label'],'sentences':sorted(v['sentences'])} for k,v in prediction.items()}
    value=canonical(normalized(packet['prediction']))
    return {'category':category,'equal_to_observed':[i for i,p in enumerate(observed)
            if p['error'] is None and canonical(normalized(p['prediction']))==value]}


def _quality(row):
    # An error's empty fallback can match empty gold in the scorer. It is
    # nevertheless a protocol failure, never a successful candidate.
    return row['error'] is None and row['score']['complete_abstract_success'] is True


def analyze_panel(raw_directory,out,*,analysis_source):
    """Integrate already saved scored rows. Do not read gold/corpus files."""
    raw_directory,out=Path(raw_directory),Path(out)
    plan=raw_directory/'scifact-plan'
    manifest=json.loads((plan/'manifest.json').read_text(encoding='utf-8'))
    supplied=manifest.pop('hash')
    if digest(manifest)!=supplied:
        raise ValueError('capture manifest changed')
    manifest['hash']=supplied
    config=manifest['config']
    if config['stage']!='development_response_panel' or config['split']!='train' or config['confirmation_eligible']:
        raise ValueError('offline development response panel required')
    if set(config['methods'])!=set(METHODS) or len(config['methods'])!=4 or len(config['seeds'])!=1:
        raise ValueError('four methods and one seed required')
    summary=json.loads((plan/'summary.json').read_text(encoding='utf-8'))
    scheduled=manifest['schedule']
    if summary['freeze_hash']!=supplied or summary['completed']!=len(scheduled) or summary['scheduled']!=len(scheduled):
        raise ValueError('complete frozen capture required before analysis')
    if len(scheduled)!=4*config['case_count'] or len({r['run_id'] for r in scheduled})!=len(scheduled):
        raise ValueError('capture schedule is incomplete or duplicated')
    expected={row['run_id']+'.json' for row in scheduled}
    actual={p.name for p in (plan/'scored').glob('*.json')}
    if actual!=expected:
        raise ValueError('all and only scheduled scored rows required')
    grouped={}
    for item in scheduled:
        row=json.loads((plan/'scored'/(item['run_id']+'.json')).read_text(encoding='utf-8'))
        if any(row.get(k)!=item[k] for k in ('run_id','claim_id','method','seed')) or row['freeze_hash']!=supplied:
            raise ValueError('scored row identity/freeze mismatch')
        if item['seed']!=config['seeds'][0]:
            raise ValueError('unexpected seed')
        group=grouped.setdefault(str(item['claim_id']),{})
        if row['method'] in group:
            raise ValueError('duplicate method within originating task')
        group[row['method']]=row
    if len(grouped)!=config['case_count'] or any(set(g)!=set(METHODS) for g in grouped.values()):
        raise ValueError('incomplete originating task blocks')
    panels=[]
    for claim_id,group in sorted(grouped.items(),key=lambda x:int(x[0])):
        packets=[{k:group[method][k] for k in ('prediction','error')} for method in METHODS]
        quality=[_quality(group[method]) for method in METHODS]
        empty_values=[group[method]['score']['empty_gold'] for method in METHODS]
        if any(type(v) is not bool for v in empty_values) or len(set(empty_values))!=1:
            raise ValueError('inconsistent native gold-emptiness records')
        empty_correct=empty_values[0]
        for packet,correct in zip(packets,quality):
            if packet['error'] is None and ((not packet['prediction'] and correct!=empty_correct)
                                           or (packet['prediction'] and empty_correct and correct)):
                raise ValueError('native output quality inconsistent with recorded gold emptiness')
        candidates=[]
        for i,method in enumerate(METHODS):
            row=group[method]
            candidates.append({'method':method,'quality':quality[i],
                    'public_category':encode_public_packet(packets[i])['category'],
                    'model_calls':row['ledger']['calls'],
                    'model_tokens':row['ledger']['input_tokens']+row['ledger']['output_tokens'],
                    'tool_attempts':row['tool_ledger']['online_calls'],
                    'error':row['error'] is not None})
        equality=[[None if a['error'] is not None or b['error'] is not None else
                    bool(encode_public_packet(a,[b])['equal_to_observed']) for b in packets] for a in packets]
        if any(equality[a][b] is True and quality[a]!=quality[b] for a,b in itertools.combinations(range(4),2)):
            raise ValueError('identical valid native outputs have inconsistent recorded quality')
        panels.append({'claim_id':claim_id,'scope':'OFFLINE_CALIBRATION_ONLY',
                       'quality_mask':sum(int(q)<<i for i,q in enumerate(quality)),
                       'empty_evidence_correct':empty_correct,
                       'candidates':candidates,'full_panel_equality':equality})
    successes={method:sum(p['candidates'][i]['quality'] for p in panels) for i,method in enumerate(METHODS)}
    pairs=[]
    for a,b in itertools.combinations(range(4),2):
        counts=Counter((not p['candidates'][a]['quality'],not p['candidates'][b]['quality']) for p in panels)
        n00,n01,n10,n11=(counts[False,False],counts[False,True],counts[True,False],counts[True,True])
        denominator=math.sqrt((n10+n11)*(n00+n01)*(n01+n11)*(n00+n10))
        valid=sum(p['full_panel_equality'][a][b] is not None for p in panels)
        pairs.append({'a':METHODS[a],'b':METHODS[b],'both_failed':n11,'a_failed_only':n10,
                      'b_failed_only':n01,'neither_failed':n00,
                      'empirical_error_phi':(n11*n00-n10*n01)/denominator if denominator else None,
                      'valid_packet_pairs':valid,
                      'equal_valid_packets':sum(p['full_panel_equality'][a][b] is True for p in panels)})
    oracle=sum(p['quality_mask']!=0 for p in panels)
    empty_successes=sum(p['empty_evidence_correct'] for p in panels)
    oracle_with_empty=sum(p['quality_mask']!=0 or p['empty_evidence_correct'] for p in panels)
    best=max(successes.values())
    report={'capture_source':manifest['source'],'analysis_source':analysis_source,'capture_freeze_hash':supplied,
            'model':config['model'],'task_blocks':len(panels),'scheduled_episodes':len(scheduled),
            'complete_abstract_successes':successes,'oracle_successes':oracle,
            'oracle_gap_to_best_fixed_count':oracle-best,
            'empty_evidence_zero_call_successes':empty_successes,
            'empty_evidence_native_f1':0.0,
            'oracle_with_empty_evidence_successes':oracle_with_empty,
            'best_fixed_including_empty_successes':max(best,empty_successes),
            'oracle_gap_including_empty_count':oracle_with_empty-max(best,empty_successes),
            'no_correct_candidate_tasks':len(panels)-oracle,
            'quality_count_histogram':dict(sorted(Counter(p['quality_mask'].bit_count() for p in panels).items())),
            'pairs':pairs,'capture_metrics':summary['methods'],
            'limits':['Oracle is an unattainable diagnostic upper bound, never an online method.',
                      'Empirical task-block associations do not prove source or error independence.',
                      'Coarsened packet observation sufficiency and live replay assumptions remain unvalidated.',
                      'Native complete-abstract success is a declared quality event; sentence/F1 metrics remain separate.',
                      'A valid empty-evidence baseline is a task answer, distinct from abstention or invalid-output fallback.',
                      'No confidence interval, learned-controller or confirmation claim from this development analysis.']}
    out.mkdir(parents=True,exist_ok=False)
    atomic_json(out/'summary.json',report)
    (out/'offline-training-panels.jsonl').write_text(''.join(canonical(p)+'\n' for p in panels),encoding='utf-8')
    atomic_json(out/'analysis-manifest.json',{'capture_freeze_hash':supplied,'analysis_source':analysis_source,
                'analyzed_row_hashes':{p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in sorted((plan/'scored').glob('*.json'))},
                'output_sha256':{name:hashlib.sha256((out/name).read_bytes()).hexdigest()
                                 for name in ('summary.json','offline-training-panels.jsonl')},
                'scope':'Already-scored development data analysis; no model calls or gold file loading.'})
    return report
