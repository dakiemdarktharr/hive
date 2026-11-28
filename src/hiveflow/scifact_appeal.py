"""Development-only source-bound veto appeal. No semantic or novelty guarantee."""
import json
import time

from .common import canonical, digest
from .protocol import Ledger
from .scifact import validate_evidence
from .scifact_format import SchemaModel


ARMS = ('peer_typed', 'self_typed', 'repeat_review')


def target_veto(row):
    """Choose one eligible packet using only the frozen public reviewer output."""
    if row['method'] not in ('direct_prune', 'peer_prune') or row['error'] is not None:
        return None
    proposal, review = row.get('before_pruning'), row.get('pruning_review')
    if not isinstance(proposal, dict) or not isinstance(review, dict):
        raise ValueError('incomplete successful pruning record')
    verdict = review.get('verdict', {})
    if set(verdict) != set(proposal):
        if proposal or verdict:
            raise ValueError('review keys differ from proposal')
    eligible = [key for key, packet in proposal.items()
                if packet['label'] == 'CONTRADICT' and verdict.get(key) == 'N']
    return min(eligible, key=int) if eligible else None


def actor_ids(row, target):
    """Prefer the source worker; choose another equal peer if it vetoed itself."""
    reviewer = row['pruning_review']['reviewer']
    reports = row.get('worker_reports', [])
    proposer = next((r['peer'] for r in reports if r['doc_id'] == target), 'peer-0')
    if proposer == reviewer:
        proposer = 'peer-' + str((int(reviewer.split('-')[-1]) + 1) % 3)
    if proposer == reviewer:
        raise ValueError('appeal actor must differ from veto reviewer')
    return proposer, reviewer


def appeal_schema(target, allowed):
    return {'type': 'object', 'required': ['doc_id', 'sentence_ids', 'claim_facet',
            'contradiction_explanation', 'plausible_veto_reason'], 'additionalProperties': False,
            'properties': {'doc_id': {'enum': [target]},
                           'sentence_ids': {'type': 'array', 'items': {'type': 'integer', 'enum': allowed}},
                           'claim_facet': {'type': 'string'},
                           'contradiction_explanation': {'type': 'string'},
                           'plausible_veto_reason': {'type': 'string'}}}


def response_schema(target, allowed):
    return {'type': 'object', 'required': ['doc_id', 'decision', 'sentence_ids', 'reason_code', 'explanation'],
            'additionalProperties': False,
            'properties': {'doc_id': {'enum': [target]},
                           'decision': {'type': 'string', 'enum': ['K', 'N', 'U']},
                           'sentence_ids': {'type': 'array', 'items': {'type': 'integer', 'enum': allowed}},
                           'reason_code': {'type': 'string', 'enum': ['explicit_refutation',
                               'scope_mismatch', 'rationale_incomplete', 'no_refutation', 'uncertain']},
                           'explanation': {'type': 'string'}}}


def _parse_exact(raw, keys):
    def unique(pairs):
        obj = {}
        for key, value in pairs:
            if key in obj:
                raise ValueError('duplicate JSON key')
            obj[key] = value
        return obj
    obj = json.loads(raw, object_pairs_hook=unique)
    if not isinstance(obj, dict) or set(obj) != set(keys):
        raise ValueError('invalid appeal response fields')
    return obj


def validate_appeal(raw, target, allowed):
    item = _parse_exact(raw, appeal_schema(target, allowed)['required'])
    ids = item['sentence_ids']
    if (type(item['doc_id']) is not str or item['doc_id'] != target or
            not isinstance(ids, list) or not 1 <= len(ids) <= 3 or
            any(type(i) is not int or i not in allowed for i in ids) or len(set(ids)) != len(ids) or
            any(not isinstance(item[k], str) or not item[k].strip() for k in
                ('claim_facet', 'contradiction_explanation', 'plausible_veto_reason'))):
        raise ValueError('appeal lacks a bounded source reference or explicit alternatives')
    return item


def validate_response(raw, target, allowed):
    item = _parse_exact(raw, response_schema(target, allowed)['required'])
    ids = item['sentence_ids']
    if (type(item['doc_id']) is not str or item['doc_id'] != target or
            type(item['decision']) is not str or item['decision'] not in ('K', 'N', 'U') or
            item['reason_code'] not in response_schema(target, allowed)['properties']['reason_code']['enum'] or
            not isinstance(ids, list) or len(ids) > 3 or
            any(type(i) is not int or i not in allowed for i in ids) or len(set(ids)) != len(ids) or
            (item['decision'] == 'K' and not ids) or
            not isinstance(item['explanation'], str) or not item['explanation'].strip()):
        raise ValueError('invalid source-bound appeal response')
    return item


def repeat_schema(target):
    return {'type': 'object', 'required': [target], 'additionalProperties': False,
            'properties': {target: {'type': 'string', 'enum': ['K', 'N']}}}


def validate_repeat(raw, target):
    item = _parse_exact(raw, [target])
    if type(item[target]) is not str or item[target] not in ('K', 'N'):
        raise ValueError('repeat review must return K or N')
    return item[target]


def run_replay_case(model, view, base, arm, seed, extra_budget, progress=None):
    if arm not in ARMS:
        raise ValueError(arm)
    if extra_budget != {'max_calls': 2, 'max_tokens': 12000}:
        raise ValueError('frozen two-call replay budget required')
    target = target_veto(base)
    ledger = Ledger(2, 12000)
    def report(event):
        if progress:
            progress({'extra_ledger': ledger.summary(), 'extra_calls': ledger.calls,
                      'extra_attempts': ledger.attempts, **event})
    ledger.progress = report
    started = time.perf_counter()
    prediction = dict(base['prediction'])
    prediction_any = dict(prediction) if arm == 'repeat_review' else None
    appeal = response = None
    repeat_votes = []
    error = base['error']
    actor = reviewer = None
    if target is not None:
        proposal = base['before_pruning'][target]
        document = view.document(target)
        validate_evidence({'evidence': {target: proposal}}, [document])
        claim = view.claims[str(base['claim_id'])]['claim']
        allowed = list(proposal['sentences'])
        actor, reviewer = actor_ids(base, target)
        common = {'claim': claim, 'document': document, 'source_hash': digest(document),
                  'vetoed_packet': {'doc_id': target, **proposal}, 'initial_verdict': 'N',
                  'appeal_from': actor if arm == 'peer_typed' else reviewer,
                  'appeal_to': reviewer}
        try:
            if arm == 'repeat_review':
                prompt = ('Independently check this rejected scientific evidence packet using ONLY the '
                          'given full source. K means the original CONTRADICT label AND one-to-three '
                          'sentences are a sufficient rationale; N means they are not. Missing evidence '
                          'is not contradiction. Return exactly one JSON mapping from the document ID '
                          'to K or N. No explanation.\nPUBLIC DATA: ' + canonical(common) + '\nJSON:\n')
                for turn in range(2):
                    raw = ledger.call(SchemaModel(model, repeat_schema(target)), prompt,
                                      seed + 400000 + 100000 * turn, 'repeat:'+str(turn))
                    repeat_votes.append(validate_repeat(raw, target))
                prediction_any = dict(prediction)
                if repeat_votes == ['K', 'K']:
                    prediction[target] = proposal
                if 'K' in repeat_votes:
                    prediction_any[target] = proposal
            else:
                identity = ('another equal peer' if arm == 'peer_typed' else 'your earlier review')
                appeal_prompt = ('A reviewer vetoed a proposed CONTRADICT packet. Inspect the original '
                    'claim and source yourself. Do not defend an invalid packet. Identify one to three '
                    'sentences from its ORIGINAL rationale, the exact claim facet they oppose, how the '
                    'source opposes it, and a plausible reason the veto might still be correct. Your '
                    'answer is an appeal, not a final verdict. Return only the required JSON.\n'
                    'The veto came from '+identity+'.\nPUBLIC DATA: '+canonical(common)+'\nJSON:\n')
                raw = ledger.call(SchemaModel(model, appeal_schema(target, allowed)), appeal_prompt,
                                  seed + 400000, arm+':appeal')
                appeal = validate_appeal(raw, target, allowed)
                appeal['source_hash'] = digest(document)
                response_prompt = ('Reconsider the original N verdict after a source-bound appeal. '
                    'The appeal may be wrong and source IDs alone do not prove entailment. K only if the '
                    'ORIGINAL CONTRADICT label and ORIGINAL rationale jointly refute the claim; N if '
                    'not; U if unresolved. Cite sentence IDs from the original rationale when returning '
                    'K. Do not change the original packet. Return only the required JSON.\n'
                    'The appeal was sent by '+('another equal peer' if arm == 'peer_typed' else
                                               'your own reconsideration')+'.\nPUBLIC DATA: '
                    +canonical({**common, 'appeal': appeal})+'\nJSON:\n')
                raw = ledger.call(SchemaModel(model, response_schema(target, allowed)), response_prompt,
                                  seed + 500000, arm+':response')
                response = validate_response(raw, target, allowed)
                if response['decision'] == 'K':
                    prediction[target] = proposal
        except Exception as exc:
            error = {'type': type(exc).__name__, 'message': str(exc)}
            prediction = dict(base['prediction'])
            if arm == 'repeat_review':
                prediction_any = dict(base['prediction'])
    return {'claim_id': base['claim_id'], 'base_method': base['method'], 'arm': arm, 'seed': seed,
            'target_doc_id': target, 'appeal_actor': actor, 'reviewer': reviewer,
            'appeal': appeal, 'response': response, 'repeat_votes': repeat_votes,
            'prediction': prediction, 'prediction_any': prediction_any, 'error': error,
            'retrieved': base['retrieved'], 'initial_error': base['error'],
            'initial_prediction': base['prediction'], 'initial_proposal': base.get('before_pruning'),
            'initial_review': base.get('pruning_review'), 'initial_ledger': base['ledger'],
            'extra_ledger': ledger.summary(), 'extra_calls': ledger.calls,
            'extra_attempts': ledger.attempts, 'wall_seconds': time.perf_counter()-started,
            'scope': 'isolated development replay of frozen initial proposals; no end-to-end or novelty claim'}
