"""Serial logical peer harness for the evidence kernel; no physical HA claim."""
import copy
from dataclasses import dataclass, field
from datetime import datetime, timezone
import time

from .common import digest


@dataclass
class EvidencePeer:
    identity: str
    local_receipts: list = field(default_factory=list)

    def propose(self, board):
        return board.propose(self.identity)


class EvidenceBoard:
    """Neutral in-process storage, identical rights for all registered peers.

    A revision check prevents a stale proposal from spending tool budget. This
    is a serial harness, not a cross-host atomic commit implementation.
    Gateway results are public observations; evaluator truth is not an input.
    """
    def __init__(self, planner, peer_ids, *, budget, policy='robust'):
        ids = tuple(peer_ids)
        if not ids or len(ids)!=len(set(ids)) or any(not isinstance(x,str) or not x for x in ids):
            raise ValueError('peer identities must be unique nonempty strings')
        planner.plan(budget=budget,policy=policy,depth=0)
        self.planner,self.peer_ids,self.budget,self.policy = planner,ids,budget,policy
        self.history,self.events,self.tool_attempts = [],[],[]
        self.spent,self.revision = 0,0
        self.done,self.final,self.error = False,None,None

    def _event(self,kind,actor,payload):
        self.revision += 1
        event = {'revision':self.revision,'kind':kind,'actor':actor,
                 'utc':datetime.now(timezone.utc).isoformat(),'payload':copy.deepcopy(payload),
                 'previous_hash':self.events[-1]['hash'] if self.events else None}
        event['hash'] = digest(event)
        self.events.append(event)

    def propose(self,actor):
        if actor not in self.peer_ids:
            raise ValueError('unregistered peer')
        if self.done:
            raise RuntimeError('episode finished')
        decision = self.planner.plan(self.history,budget=self.budget-self.spent,policy=self.policy)
        return {'revision':self.revision,'actor':actor,'decision':decision}

    def apply(self,proposal,gateway):
        if self.done:
            raise RuntimeError('episode finished')
        if proposal['actor'] not in self.peer_ids:
            raise ValueError('unregistered peer')
        if proposal['revision']!=self.revision:
            raise RuntimeError('stale_evidence_proposal')
        expected = self.propose(proposal['actor'])
        if digest(proposal)!=digest(expected):
            raise ValueError('proposal differs from registered policy')
        decision = proposal['decision']
        actor = proposal['actor']
        self._event('QUERY_PROPOSAL' if decision['action'].startswith('query:') else 'DECISION',actor,decision)
        if not decision['action'].startswith('query:'):
            self.done,self.final = True,copy.deepcopy(decision)
            return None
        name = decision['action'][len('query:'):]
        query = next(q for q in self.planner.queries if q.name==name)
        if self.spent+query.cost > self.budget:
            raise RuntimeError('evidence_budget_exhausted')
        self.spent += query.cost
        attempt = {'query':query.name,'kind':query.kind,'cost_units':query.cost,
                   'actor':actor,'status':'started','started_utc':datetime.now(timezone.utc).isoformat()}
        self.tool_attempts.append(attempt)
        self._event('QUERY_STARTED',actor,attempt)
        start = time.perf_counter()
        try:
            result = gateway(query)
            # Validate result format before admitting it to the history.
            from .evidence import symbol
            symbol(result)
        except Exception as exc:
            attempt.update(status='failed',seconds=time.perf_counter()-start,
                           error={'type':type(exc).__name__,'message':str(exc)},
                           finished_utc=datetime.now(timezone.utc).isoformat())
            self.error = copy.deepcopy(attempt['error'])
            self.done = True
            self.final = {'action':'abstain','status':'tool_failure','decision_stable':False}
            self._event('QUERY_FAILED',actor,attempt)
            return None
        attempt.update(status='completed',seconds=time.perf_counter()-start,
                       result=result,result_hash=digest(result),finished_utc=datetime.now(timezone.utc).isoformat())
        self.history.append((query.name,copy.deepcopy(result)))
        self._event('QUERY_RESULT',actor,attempt)
        return copy.deepcopy(attempt)

    def trace(self):
        return copy.deepcopy({'policy':self.policy,'pool_hash':self.planner.pool_hash,
                 'history':self.history,'events':self.events,'tool_attempts':self.tool_attempts,
                 'weighted_cost_units':self.spent,'tool_attempt_count':len(self.tool_attempts),
                 'budget':self.budget,'final':self.final,'error':self.error,'done':self.done})


def evidence_episode(planner,gateway,*,budget,policy='robust',topology='peer_pull',peer_count=3):
    if topology not in {'peer_pull','centralized_emulator'}:
        raise ValueError(topology)
    if type(peer_count) is not int or peer_count < 1:
        raise ValueError('positive peer_count required')
    peers = [EvidencePeer(f'peer-{i}') for i in range(peer_count)]
    board = EvidenceBoard(planner,[p.identity for p in peers],budget=budget,policy=policy)
    # Both schedulers implement this serial order. Equality is an expected
    # policy-control result, not evidence of a topology advantage.
    for turn in range(len(planner.queries)+1):
        peer = peers[turn % peer_count]
        receipt = board.apply(peer.propose(board),gateway)
        if receipt is not None:
            peer.local_receipts.append(receipt)
        if board.done:
            break
    if not board.done:
        raise RuntimeError('finite evidence episode failed to terminate')
    return {**board.trace(),'topology':topology,
            'peers':[{'identity':p.identity,'local_receipts':p.local_receipts} for p in peers]}
