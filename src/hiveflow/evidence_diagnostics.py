"""Exact authored mechanism diagnostics, not an external or LLM benchmark.

Every atom is integrated with its generating probability. Atoms, repeated
policies and cost settings are not independent experimental replications.
The evaluator's generating model is never passed to a policy.
"""
from dataclasses import asdict, dataclass
from datetime import datetime, timezone
import itertools
import json
from pathlib import Path
import random
import subprocess
import time

from .common import atomic_json, digest, require_colab, source_manifest
from .evidence import Atom, EvidenceModel, EvidencePlanner, Query
from .evidence_commitment import FixedModelPlanner
from .evidence_runtime import evidence_episode


@dataclass(frozen=True)
class Diagnostic:
    name: str
    pool: tuple
    queries: tuple
    generators: tuple
    limitation: str
    failed_query: str | None = None


def reports(name, *, prior=.5, accuracy=.9, copied=False, trace='unknown'):
    atoms=[]
    for truth in (0,1):
        mass=prior if truth else 1-prior
        for a,b in itertools.product((0,1),repeat=2):
            if copied:
                p=(accuracy if a==truth else 1-accuracy) if a==b else 0
            else:
                p=(accuracy if a==truth else 1-accuracy)*(accuracy if b==truth else 1-accuracy)
            if p:
                atoms.append(Atom(truth,mass*p,{'trace':trace,'read_a':a,'read_b':b}))
    return EvidenceModel(name,tuple(atoms))


def diagnostics():
    q=(Query('trace','provenance',1),Query('read_a','observation',1),Query('read_b','observation',1))
    ordinary=reports('ordinary')
    copies=reports('copied',accuracy=.75,copied=True,trace='same_root')
    distinct=reports('distinct',accuracy=.75,trace='different_roots')
    ambiguous=tuple(EvidenceModel(name,tuple(Atom(t,p,{'trace':tag,'read_a':'unknown','read_b':'unknown'})
                            for t,p in ((0,1-prior),(1,prior))))
                    for name,tag,prior in (('low','shared',.1),('high','distinct',.9)))
    unhelpful=(reports('low',prior=.2),reports('high',prior=.8))
    xor=EvidenceModel('complementary',tuple(Atom(t,.25,{'trace':'unknown','read_a':a,'read_b':a^t})
                                          for t,a in itertools.product((0,1),repeat=2)))
    unexpected=EvidenceModel('off_support',tuple(Atom(t,.5,{'trace':'unknown','read_a':2,'read_b':2})
                                                for t in (0,1)))
    confident=reports('assumed_reliable',accuracy=.95,copied=True)
    reversed_report=reports('silent_channel_reversal',accuracy=.05,copied=True)
    return (
        Diagnostic('ordinary',(ordinary,),q,(ordinary,),'One known independent channel; no special regime.'),
        Diagnostic('copy_uncertainty',(copies,distinct),q,(copies,distinct),
                   'Perfect ancestry observation is an authored structural channel, not a production API.'),
        Diagnostic('resolving_metadata',ambiguous,q,ambiguous,
                   'Ideal metadata distinguishes the two assumed models; deliberately favorable diagnostic.'),
        Diagnostic('expensive_metadata',ambiguous,(Query('trace','provenance',4),*q[1:]),ambiguous,
                   'Same favorable structure, but metadata exceeds both scheduled budgets.'),
        Diagnostic('uninformative_metadata',unhelpful,q,unhelpful,
                   'Source metadata is identical across models and cannot resolve their disagreement.'),
        Diagnostic('complementary',(xor,),q,(xor,),
                   'Authored XOR tests lookahead; no one-query information gain.'),
        Diagnostic('off_support',(ordinary,),q,(unexpected,),
                   'Observable zero-likelihood misspecification must be retained and reported.'),
        Diagnostic('silent_misspecification',(confident,),q,(reversed_report,),
                   'Truth is reversed without an impossible observation; a stability record can be wrong.'),
        Diagnostic('tool_failure',(ordinary,),q,(ordinary,),
                   'A read_a failure consumes its attempted query cost.',failed_query='read_a'),
    )


def policy_names(case):
    return ['robust','bayesian','robust_myopic','centralized_robust','fixed_model','centralized_fixed_model',
            *['point:'+m.name for m in case.pool],
            'metadata_first','observation_first','random_scan','full_scan']


def terminal_loss(action,truth,abstain_loss):
    if action=='abstain':
        return abstain_loss
    if action not in {'label_0','label_1'}:
        raise ValueError('invalid terminal action')
    return float(int(action[-1])!=truth)


def simulate(case,atom,method,*,budget,cost_per_unit,abstain_loss,seed):
    """Policy sees the declared pool and gateway answers, not atom truth/model."""
    pool=case.pool
    if method.startswith('point:'):
        pool=tuple(m for m in pool if m.name==method.split(':',1)[1])
        if not pool:
            raise ValueError('unknown point model')
    fixed_model=method in {'fixed_model','centralized_fixed_model'}
    adaptive=method in {'robust','bayesian','robust_myopic','centralized_robust','fixed_model','centralized_fixed_model'} or method.startswith('point:')
    planner=(FixedModelPlanner(pool,case.queries,budget=budget,abstain_loss=abstain_loss,cost_per_unit=cost_per_unit)
             if fixed_model else EvidencePlanner(pool,case.queries,abstain_loss=abstain_loss,cost_per_unit=cost_per_unit,
                                                  max_depth=1 if method=='robust_myopic' else 3))
    def gateway(query):
        if query.name==case.failed_query:
            raise OSError('authored diagnostic tool failure')
        return atom.observations[query.name]
    if adaptive:
        trace=evidence_episode(planner,gateway,budget=budget,
                              policy='fixed_model' if fixed_model else 'bayesian' if method=='bayesian' else 'robust',
                              topology='centralized_emulator' if method in {'centralized_robust','centralized_fixed_model'} else 'peer_pull')
        return trace
    names=[q.name for q in case.queries]
    if method=='metadata_first':
        names.sort(key=lambda n:(next(q.kind for q in case.queries if q.name==n)!='provenance',n))
    elif method=='observation_first':
        names.sort(key=lambda n:(next(q.kind for q in case.queries if q.name==n)!='observation',n))
    elif method=='random_scan':
        random.Random(seed).shuffle(names)
    elif method!='full_scan':
        raise ValueError(method)
    history,attempts,spent,error=[],[],0,None
    final=planner.plan(history,budget=0,policy='bayesian')
    for name in names:
        query=next(q for q in case.queries if q.name==name)
        if spent+query.cost>budget:
            continue
        spent+=query.cost
        attempt={'query':name,'kind':query.kind,'cost_units':query.cost,'status':'started'}
        attempts.append(attempt)
        try:
            value=gateway(query)
        except Exception as exc:
            attempt['status']='failed'
            error={'type':type(exc).__name__,'message':str(exc)}
            final={'action':'abstain','status':'tool_failure','decision_stable':False}
            break
        attempt.update(status='completed',result=value)
        history.append((name,value))
        final=planner.plan(history,budget=0,policy='bayesian')
        # Fixed-order policies stop at a non-abstaining posterior; full_scan
        # always buys its affordable prefix. Same Bayesian terminal control.
        if method!='full_scan' and final['action']!='abstain':
            break
    return {'history':history,'tool_attempts':attempts,'weighted_cost_units':spent,
            'tool_attempt_count':len(attempts),'final':final,'error':error,'done':True,
            'topology':'fixed_order_control','pool_hash':planner.pool_hash}


def weighted_summary(rows,abstain_loss,cost_per_unit):
    total=sum(r['probability'] for r in rows)
    if abs(total-1)>1e-9:
        raise ValueError('expected one full generating distribution per cell')
    def expectation(fn):
        return sum(r['probability']*fn(r) for r in rows)
    return {'support_atoms':len(rows),'probability_mass':total,
            'expected_terminal_loss':expectation(lambda r:r['terminal_loss']),
            'expected_query_units':expectation(lambda r:r['trace']['weighted_cost_units']),
            'expected_total_loss':expectation(lambda r:r['total_loss']),
            'answer_probability':expectation(lambda r:r['trace']['final']['action']!='abstain'),
            'wrong_answer_probability':expectation(lambda r:r['trace']['final']['action'] in {'label_0','label_1'}
                                                  and r['terminal_loss']==1),
            'stable_wrong_probability':expectation(lambda r:r['trace']['final'].get('decision_stable',False)
                                                  and r['terminal_loss']==1),
            'misspecification_probability':expectation(lambda r:r['trace']['final'].get('status')=='model_misspecification'),
            'tool_failure_probability':expectation(lambda r:r['trace']['error'] is not None),
            'planning_failure_probability':expectation(lambda r:r['trace']['final'].get('status')=='planning_budget_exhausted'),
            'metadata_attempts':expectation(lambda r:sum(a['kind']=='provenance' for a in r['trace']['tool_attempts'])),
            'observation_attempts':expectation(lambda r:sum(a['kind']=='observation' for a in r['trace']['tool_attempts'])),
            'abstain_loss':abstain_loss,'query_loss_per_unit':cost_per_unit}


def run_diagnostics(root,config_path,out,readiness_path):
    require_colab()
    root,out=Path(root),Path(out)
    config=json.loads((root/config_path).read_text())
    if config['stage']!='authored_mechanism_diagnostic' or config['confirmation_eligible']:
        raise ValueError('authored diagnostic cannot be confirmation')
    if config.get('control_version')!='persistent_model_v2':
        raise ValueError('expected persistent-model control version')
    if config['budgets']!=[1,3] or config['query_loss_per_unit']!=[.01,.1] or config['abstain_loss']!=.25:
        raise ValueError('unexpected diagnostic envelope; change the source contract explicitly')
    source=subprocess.check_output(['git','rev-parse','HEAD'],cwd=root,text=True).strip()
    readiness=json.loads(Path(readiness_path).read_text())
    if readiness.get('status')!='passed' or readiness.get('source')!=source:
        raise ValueError('passing same-source Colab contracts required')
    if subprocess.check_output(['git','status','--porcelain'],cwd=root,text=True).strip():
        raise ValueError('dirty source')
    cases=diagnostics()
    schedule=[]
    for case in cases:
        for generator,budget,price,method in itertools.product(case.generators,config['budgets'],
                                                             config['query_loss_per_unit'],policy_names(case)):
            for i,atom in enumerate(generator.atoms):
                row={'case':case.name,'generator':generator.name,'atom_index':i,'budget':budget,
                     'query_loss_per_unit':price,'method':method,'order_seed':config['order_seed']}
                row['run_id']=digest(row)[:24]
                schedule.append(row)
    random.Random(config['schedule_seed']).shuffle(schedule)
    manifest={'source':source,'source_hashes':source_manifest(root),'config':config,
              'cases':[asdict(c) for c in cases],'schedule':schedule,
              'created_utc':datetime.now(timezone.utc).isoformat(),
              'statistical_unit':'Exact probability integration, not independent atom replications.',
              'scope':'Authored joint distributions; idealized metadata; no LLM/external effectiveness inference.'}
    manifest['hash']=digest(manifest)
    out.mkdir(parents=True,exist_ok=False)
    atomic_json(out/'manifest.json',manifest)
    grouped={}
    observed={}
    started=time.perf_counter()
    for row in schedule:
        case=next(c for c in cases if c.name==row['case'])
        generator=next(g for g in case.generators if g.name==row['generator'])
        atom=generator.atoms[row['atom_index']]
        before=time.perf_counter()
        trace=simulate(case,atom,row['method'],budget=row['budget'],cost_per_unit=row['query_loss_per_unit'],
                       abstain_loss=config['abstain_loss'],seed=row['order_seed'])
        loss=terminal_loss(trace['final']['action'],atom.truth,config['abstain_loss'])
        result={**row,'probability':atom.probability,'truth':atom.truth,'trace':trace,'terminal_loss':loss,
                'total_loss':loss+row['query_loss_per_unit']*trace['weighted_cost_units'],
                'seconds':time.perf_counter()-before,'freeze_hash':manifest['hash']}
        atomic_json(out/'results'/(row['run_id']+'.json'),result)
        key=(case.name,generator.name,row['budget'],row['query_loss_per_unit'],row['method'])
        grouped.setdefault(key,[]).append(result)
        if row['method'] in {'robust','centralized_robust','fixed_model','centralized_fixed_model'}:
            transcript={k:trace[k] for k in ('history','weighted_cost_units','tool_attempt_count','final','pool_hash')}
            family='fixed_model' if row['method'] in {'fixed_model','centralized_fixed_model'} else 'rectangular'
            pair=(case.name,generator.name,row['atom_index'],row['budget'],row['query_loss_per_unit'],family)
            previous=observed.setdefault(pair,transcript)
            if previous!=transcript:
                raise RuntimeError('peer/emulator policy mismatch')
        atomic_json(out/'progress.json',{'completed':sum(len(v) for v in grouped.values()),'scheduled':len(schedule)})
    cells=[]
    for key,rows in sorted(grouped.items()):
        name,generator,budget,price,method=key
        cells.append({'case':name,'generator':generator,'budget':budget,'query_loss_per_unit':price,'method':method,
                      **weighted_summary(rows,config['abstain_loss'],price)})
    summary={'freeze_hash':manifest['hash'],'scheduled_atoms':len(schedule),'completed_atoms':sum(len(v) for v in grouped.values()),
             'cells':cells,'peer_emulator_comparisons':len(observed),'peer_emulator_mismatches':0,
             'wall_seconds':time.perf_counter()-started,
             'inference':'Exact authored expectations; no confidence intervals, natural-task, LLM or novelty claim.'}
    atomic_json(out/'summary.json',summary)
    return {k:v for k,v in summary.items() if k!='cells'}
