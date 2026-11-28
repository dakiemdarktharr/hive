"""Finite-model evidence allocation. Conditional risk is not a truth guarantee.

The robust recursion is rectangular: the adversary can select a different
retained model at each future branch. This is an explicit conservative control,
not a claim to solve every fixed-model robust POMDP optimally.
"""
from dataclasses import dataclass
from functools import lru_cache
import math

from .common import canonical, digest


def symbol(value):
    if not (value is None or type(value) in (str, int, bool, float)):
        raise ValueError('query results must be finite JSON scalars')
    if type(value) is float and not math.isfinite(value):
        raise ValueError('nonfinite query result')
    return canonical(value)


@dataclass(frozen=True)
class Atom:
    truth: int
    probability: float
    observations: dict


@dataclass(frozen=True)
class EvidenceModel:
    name: str
    atoms: tuple[Atom, ...]


@dataclass(frozen=True)
class Query:
    name: str
    kind: str
    cost: int


class PlanningLimit(RuntimeError):
    pass


class EvidencePlanner:
    """One public pool, action space and costs for robust and Bayesian controls.

    Model atoms specify joint outcome distributions, never an evaluator's
    realized world. External adapters must construct this pool without gold.
    Inputs are copied to immutable internal records before planning.
    """
    def __init__(self, models, queries, *, abstain_loss=.25,
                 cost_per_unit=.01, model_priors=None, max_depth=3, max_states=10000):
        if not models or len(models) > 64:
            raise ValueError('expected 1..64 models')
        if not queries or len(queries) > 12:
            raise ValueError('expected 1..12 queries')
        if not (0 < abstain_loss < .5) or not math.isfinite(abstain_loss):
            raise ValueError('abstain loss must be between zero and one half')
        if not math.isfinite(cost_per_unit) or cost_per_unit < 0:
            raise ValueError('invalid query cost multiplier')
        if type(max_depth) is not int or not 0 <= max_depth <= 4:
            raise ValueError('max_depth must be 0..4')
        if type(max_states) is not int or not 1 <= max_states <= 100000:
            raise ValueError('max_states must be 1..100000')
        self.queries = tuple(queries)
        names = [q.name for q in self.queries]
        if len(set(names)) != len(names) or any(not isinstance(n,str) or not n for n in names):
            raise ValueError('query names must be unique nonempty strings')
        for q in self.queries:
            if q.kind not in {'provenance', 'observation'} or type(q.cost) is not int or q.cost <= 0:
                raise ValueError('invalid query kind or cost')
        model_names = [m.name for m in models]
        if len(set(model_names)) != len(model_names) or any(not isinstance(n,str) or not n for n in model_names):
            raise ValueError('model names must be unique nonempty strings')
        records = []
        for model in models:
            if not model.atoms or len(model.atoms) > 10000:
                raise ValueError('expected 1..10000 atoms per model')
            atoms = []
            for a in model.atoms:
                if type(a.truth) is not int or a.truth not in (0,1):
                    raise ValueError('truth must be binary')
                if isinstance(a.probability,bool) or not math.isfinite(a.probability) or a.probability <= 0:
                    raise ValueError('atom probability must be positive finite')
                if set(a.observations) != set(names):
                    raise ValueError('each atom must predict every query')
                atoms.append((a.truth, float(a.probability), tuple(symbol(a.observations[n]) for n in names)))
            if not math.isclose(sum(a[1] for a in atoms),1.,rel_tol=0,abs_tol=1e-9):
                raise ValueError('model probabilities must sum to one')
            records.append((model.name,tuple(atoms)))
        self.models = tuple(records)
        for i in range(len(names)):
            if len({a[2][i] for name,atoms in self.models for a in atoms}) > 8:
                raise ValueError('query alphabet exceeds eight outcomes')
        self.abstain_loss = float(abstain_loss)
        self.cost_per_unit = float(cost_per_unit)
        self.max_depth = max_depth
        self.max_states = max_states
        if model_priors is None:
            model_priors = {n:1/len(models) for n in model_names}
        if set(model_priors) != set(model_names):
            raise ValueError('priors must cover exactly the model pool')
        if any(isinstance(v,bool) or not math.isfinite(v) or v <= 0 for v in model_priors.values()):
            raise ValueError('model priors must be positive finite')
        total = sum(model_priors.values())
        if not math.isfinite(total):
            raise ValueError('nonfinite total prior mass')
        self.priors = tuple(float(model_priors[n])/total for n in model_names)
        self.log_priors = tuple(math.log(model_priors[n])-math.log(total) for n in model_names)
        self.pool_hash = digest({'models':self.models,'queries':[(q.name,q.kind,q.cost) for q in self.queries],
                                 'log_priors':self.log_priors,'abstain_loss':abstain_loss,
                                 'cost_per_unit':cost_per_unit,'max_depth':max_depth,'max_states':max_states})

    def _history(self, history):
        indices = {q.name:i for i,q in enumerate(self.queries)}
        observed = {}
        for name,value in history:
            if name not in indices or indices[name] in observed:
                raise ValueError('unknown or repeated observed query')
            observed[indices[name]] = symbol(value)
        return tuple(sorted(observed.items()))

    def plan(self, history=(), *, budget, policy='robust', depth=None):
        if type(budget) is not int or budget < 0:
            raise ValueError('budget must be a nonnegative integer')
        if policy not in {'robust','bayesian'}:
            raise ValueError(policy)
        if depth is None:
            depth = self.max_depth
        if type(depth) is not int or not 0 <= depth <= self.max_depth:
            raise ValueError('depth outside configured bound')
        observed = self._history(history)
        visited_states = 0

        @lru_cache(None)
        def beliefs(h):
            retained = []
            for k,(name,atoms) in enumerate(self.models):
                valid = tuple(a for a in atoms if all(a[2][i]==v for i,v in h))
                mass = sum(a[1] for a in valid)
                if mass > 0:
                    posterior = sum(a[1]*a[0] for a in valid)/mass
                    retained.append((k,posterior,mass,valid))
            return tuple(retained)

        def weights(b):
            logs = [(k,self.log_priors[k]+math.log(mass)) for k,p,mass,atoms in b]
            largest = max(v for k,v in logs)
            values = [(k,math.exp(v-largest)) for k,v in logs]
            denominator = sum(v for k,v in values)
            return {k:v/denominator for k,v in values}

        def terminal(b):
            actions = [('abstain',self.abstain_loss),('label_0',None),('label_1',None)]
            model_weights = weights(b)
            risks = {}
            for name,fixed in actions:
                if fixed is not None:
                    risks[name] = fixed
                elif policy=='robust':
                    risks[name] = max(p if name=='label_0' else 1-p for k,p,mass,atoms in b)
                else:
                    risks[name] = sum(model_weights[k]*(p if name=='label_0' else 1-p)
                                      for k,p,mass,atoms in b)
            # Abstain wins exact ties; queries only win strictly lower loss.
            best = min(risks,key=risks.get)
            return risks[best],best,risks

        @lru_cache(None)
        def solve(h,remaining,horizon):
            nonlocal visited_states
            visited_states += 1
            if visited_states > self.max_states:
                raise PlanningLimit('planning_state_budget_exhausted')
            b = beliefs(h)
            if not b:
                return self.abstain_loss,'abstain',()
            best_value,best_action,risks = terminal(b)
            options = []
            used = {i for i,v in h}
            if horizon:
                for i,q in sorted(enumerate(self.queries),key=lambda x:x[1].name):
                    if i in used or q.cost > remaining:
                        continue
                    outcomes = sorted({a[2][i] for k,p,mass,atoms in b for a in atoms})
                    children = {v:solve(tuple(sorted(h+((i,v),))),remaining-q.cost,horizon-1)[0]
                                for v in outcomes}
                    model_future = []
                    for k,p,mass,atoms in b:
                        value = sum(sum(a[1] for a in atoms if a[2][i]==v)/mass*children[v]
                                    for v in outcomes)
                        model_future.append((k,mass,value))
                    if policy=='robust':
                        continuation = max(v for k,mass,v in model_future)
                    else:
                        model_weights = weights(b)
                        continuation = sum(model_weights[k]*v for k,mass,v in model_future)
                    value = self.cost_per_unit*q.cost+continuation
                    options.append((q.name,value))
                    if value < best_value-1e-12:
                        best_value,best_action = value,'query:'+q.name
            return best_value,best_action,tuple(options)

        b = beliefs(observed)
        status = 'ok' if b else 'model_misspecification'
        try:
            value,action,options = solve(observed,budget,depth)
        except PlanningLimit:
            value,action,options = self.abstain_loss,'abstain',()
            status = 'planning_budget_exhausted'
        model_weights = weights(b) if b else {}
        probabilities = {self.models[k][0]:p for k,p,mass,atoms in b}
        selected = int(action[-1]) if action in {'label_0','label_1'} else None
        preferred = {}
        for name,p in probabilities.items():
            risks = {'abstain':self.abstain_loss,'label_0':p,'label_1':1-p}
            preferred[name] = min(risks,key=risks.get)
        return {'action':action,'value':value,'policy':policy,'pool_hash':self.pool_hash,
                'status':status,
                'model_probabilities':probabilities,'preferred_terminal_actions':preferred,
                'model_weights':{self.models[k][0]:model_weights[k] for k,p,mass,atoms in b},
                'excluded_models':[name for name,atoms in self.models if name not in probabilities],
                'posterior_interval':[min(probabilities.values()),max(probabilities.values())] if b else None,
                'decision_stable':selected is not None and all(v==action for v in preferred.values()),
                'query_values':dict(options),'terminal_risks':terminal(b)[2] if b else {'abstain':self.abstain_loss},
                'budget_remaining':budget,'depth':depth,'planning_states':visited_states}
