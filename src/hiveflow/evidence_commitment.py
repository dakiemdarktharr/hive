"""Bounded persistent-model minimax control, a classical planning baseline.

The solver retains Pareto loss vectors, not a scalar worst-case value at each
future branch. Its contingent policy must be followed after a query: freely
replanning a local minimax action would lose the root's ex-ante interpretation.
No novelty or statistical calibration guarantee is implied.
"""
import copy
from functools import lru_cache

from .common import digest
from .evidence import EvidencePlanner, PlanningLimit, symbol


class FixedModelPlanner:
    def __init__(self,models,queries,*,budget,max_frontier=512,max_candidates=200000,**kwargs):
        if type(budget) is not int or budget<0:
            raise ValueError('nonnegative initial budget required')
        if len(models)>8 or len(queries)>6:
            raise ValueError('fixed-model control permits at most eight models and six queries')
        if type(max_frontier) is not int or not 1<=max_frontier<=4096:
            raise ValueError('frontier limit must be 1..4096')
        if type(max_candidates) is not int or not 1<=max_candidates<=1000000:
            raise ValueError('candidate limit must be 1..1000000')
        self.base=EvidencePlanner(models,queries,**kwargs)
        if self.base.max_depth>3:
            raise ValueError('fixed-model control permits depth at most three')
        self.queries=self.base.queries
        self.initial_budget=budget
        self.max_frontier,self.max_candidates=max_frontier,max_candidates
        self.pool_hash=digest({'base_pool':self.base.pool_hash,'policy':'persistent_model_minimax',
                               'budget':budget,'max_frontier':max_frontier,'max_candidates':max_candidates})
        self._root=None
        self._status=None
        self._stats={}

    def _solve(self):
        models=self.base.models
        dimensions=len(models)
        states,candidates,peak=0,0,0

        def frontier(values):
            nonlocal candidates,peak
            kept=[]
            for value in values:
                candidates+=1
                if candidates>self.max_candidates:
                    raise PlanningLimit('fixed_model_candidate_budget_exhausted')
                losses,tree=value
                # Keep the first policy on identical vectors. Dominance is
                # coordinatewise; no rounding or approximate truncation.
                if any(all(a<=b for a,b in zip(other[0],losses)) for other in kept):
                    continue
                kept=[other for other in kept if not all(a<=b for a,b in zip(losses,other[0]))]
                kept.append(value)
                peak=max(peak,len(kept))
                if len(kept)>self.max_frontier:
                    raise PlanningLimit('fixed_model_frontier_budget_exhausted')
            return tuple(kept)

        @lru_cache(None)
        def solve(history,remaining,horizon):
            nonlocal states
            states+=1
            if states>self.base.max_states:
                raise PlanningLimit('fixed_model_state_budget_exhausted')
            atoms=[tuple(a for a in records if all(a[2][i]==v for i,v in history)) for name,records in models]
            masses=[sum(a[1] for a in records) for records in atoms]
            p=[sum(a[0]*a[1] for a in records)/mass if mass else 0 for records,mass in zip(atoms,masses)]
            options=[]
            for action in ('abstain','label_0','label_1'):
                losses=tuple((self.base.abstain_loss if action=='abstain' else
                              p[k] if action=='label_0' else 1-p[k]) if mass else 0
                             for k,mass in enumerate(masses))
                options.append((losses,{'action':action,'losses':losses}))
            used={i for i,v in history}
            if horizon:
                for i,query in sorted(enumerate(self.queries),key=lambda x:x[1].name):
                    if i in used or query.cost>remaining:
                        continue
                    outcomes=sorted({a[2][i] for records in atoms for a in records})
                    partial=((tuple(self.base.cost_per_unit*query.cost if mass else 0 for mass in masses),{}),)
                    for outcome in outcomes:
                        children=solve(tuple(sorted(history+((i,outcome),))),remaining-query.cost,horizon-1)
                        probabilities=tuple(sum(a[1] for a in records if a[2][i]==outcome)/mass if mass else 0
                                            for records,mass in zip(atoms,masses))
                        def combinations(partial=partial,children=children,probabilities=probabilities,outcome=outcome):
                            for previous,branches in partial:
                                for child_losses,child in children:
                                    vector=tuple(previous[k]+probabilities[k]*child_losses[k] for k in range(dimensions))
                                    yield vector,{**branches,outcome:child}
                        partial=frontier(combinations())
                    options.extend((losses,{'action':'query:'+query.name,'losses':losses,'branches':branches})
                                   for losses,branches in partial)
            return frontier(options)

        try:
            choices=solve((),self.initial_budget,self.base.max_depth)
            self._root=min(choices,key=lambda v:max(v[0]))[1]
            self._status='ok'
        except PlanningLimit as exc:
            self._root={'action':'abstain','losses':tuple(self.base.abstain_loss for _ in models)}
            self._status='planning_budget_exhausted'
            self._stats['limit_reason']=str(exc)
        self._stats.update(planning_states=states,candidate_vectors=candidates,frontier_peak=peak)

    def plan(self,history=(),*,budget,policy='fixed_model',depth=None):
        if policy!='fixed_model':
            raise ValueError('fixed_model policy required')
        checked=self.base._history(history)
        spent=sum(self.queries[i].cost for i,v in checked)
        if type(budget) is not int or budget!=self.initial_budget-spent or budget<0:
            raise ValueError('budget inconsistent with the initial contingent-policy commitment')
        if depth not in (None,0):
            raise ValueError('contingent policy horizon cannot change mid-episode')
        certificate=self.base.plan(history,budget=budget,policy='robust',depth=0)
        certificate.update(pool_hash=self.pool_hash,policy='fixed_model')
        if depth==0:
            return certificate
        certificate.update(depth=self.base.max_depth-len(history),committed_horizon=self.base.max_depth)
        if self._root is None:
            self._solve()
        node=self._root
        for name,outcome in history:
            if node['action']!='query:'+name:
                raise ValueError('history does not follow the committed query policy')
            node=node['branches'].get(symbol(outcome))
            if node is None:
                # The actual unexpected observation remains in the board's
                # history. Do not prune it or fabricate a feasible branch.
                certificate.update(action='abstain',value=self.base.abstain_loss,
                                   status='model_misspecification',decision_stable=False,
                                   committed_policy=None,committed_root_value=max(self._root['losses']),**self._stats)
                return certificate
        live=set(certificate['model_probabilities'])
        losses={name:node['losses'][k] for k,(name,atoms) in enumerate(self.base.models) if name in live}
        action=node['action']
        certificate.update(action=action,value=max(losses.values()) if losses else self.base.abstain_loss,
                           status=self._status,committed_root_value=max(self._root['losses']),
                           conditional_policy_losses=losses,committed_policy=copy.deepcopy(node),
                           decision_stable=action in {'label_0','label_1'} and bool(live)
                            and all(a==action for a in certificate['preferred_terminal_actions'].values()),
                           **self._stats)
        return certificate
