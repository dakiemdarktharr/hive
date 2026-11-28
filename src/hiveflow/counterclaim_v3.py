"""Development candidate: prospective, source-bound peer challenge.

The gate checks provenance and answer-set relations, not truth or entailment.
Each peer can play receiver, challenger, or independent respondent; there is
no leader role or privileged model. This module is not a novelty claim.
"""

from .common import canonical, digest
from .counterclaim import local_sources, normalized_answer, sources, valid_answers
from .counterclaim_v2 import binary_question, source_windows, validate_warrant_v2


ANSWER_FIELDS = ('answers', 'citations', 'source_conflict')
PLEDGE_FIELDS = ('falsifier',)
WARRANT_FIELDS = ('answers', 'span_id', 'stance')


def guidance(case):
    if binary_question(case):
        return ('This is a yes/no question. Every answer must be exactly "yes" '
                'or "no". Include both only when supplied original sources '
                'support both. ')
    return ('Use concise answer phrases. Include distinct supported answers; '
            'use [] when none can be established. ')


def conflict_guidance():
    return ('Set source_conflict=true only if the supplied original source '
            'texts support mutually incompatible answers to this question. '
            'Several compatible correct items or aliases are not a conflict. '
            'Source conflict is independent of answer count. ')


def answer_schema_v3(case, allowed_ids=None):
    ids = [s['source_id'] for s in sources(case)]
    if allowed_ids is not None:
        allowed = set(allowed_ids)
        if allowed - set(ids):
            raise ValueError('unknown allowed source')
        ids = [item for item in ids if item in allowed]
    return {'type': 'object', 'additionalProperties': False,
            'required': list(ANSWER_FIELDS),
            'properties': {
                'answers': {'type': 'array', 'maxItems': 6,
                            'items': {'type': 'string', 'maxLength': 160}},
                'citations': {'type': 'array', 'maxItems': 6,
                              'items': {'enum': ids}},
                'source_conflict': {'type': 'boolean'}}}


def validate_answer_v3(case, holder, response, admitted=()):
    if not isinstance(response, dict) or set(response) != set(ANSWER_FIELDS):
        raise ValueError('answer fields mismatch')
    answers = response['answers']
    if not valid_answers(answers) or type(response['source_conflict']) is not bool:
        raise ValueError('invalid answers or source-conflict flag')
    normalized = [normalized_answer(a) for a in answers]
    if any(not a for a in normalized) or len(set(normalized)) != len(normalized):
        raise ValueError('empty or duplicate normalized answers')
    if binary_question(case):
        converted = ['yes' if a in ('true', 'yes') else
                     'no' if a in ('false', 'no') else a for a in normalized]
        if any(a not in ('yes', 'no') for a in converted) or len(set(converted)) != len(converted):
            raise ValueError('binary answers must be yes/no and distinct')
        answers = converted
    citations = response['citations']
    if not isinstance(citations, list) or len(citations) > 6 or any(
            not isinstance(c, str) for c in citations):
        raise ValueError('invalid citations')
    allowed = {s['source_id'] for s in local_sources(case, holder)} | {
        w['source_id'] for w in admitted if w['stance'] != 'none'}
    if any(c not in allowed for c in citations):
        raise ValueError('citation unavailable to receiver')
    return {'answers': answers, 'citations': list(dict.fromkeys(citations)),
            'source_conflict': response['source_conflict']}


def local_prompt_v3(case, holder):
    return ('You are an equal-rank source holder. Answer from your own source '
            'texts only. '+guidance(case)+conflict_guidance()+
            'Cite supplied source IDs. Output only JSON. DATA: '+canonical({
                'question': case['question'], 'sources': local_sources(case, holder)})+'\nJSON:\n')


def full_prompt_v3(case):
    return ('Answer using all supplied original sources. '+guidance(case)+
            conflict_guidance()+'Cite supplied source IDs. Output only JSON. DATA: '+
            canonical({'question': case['question'], 'sources': sources(case)})+'\nJSON:\n')


def pledge_schema():
    return {'type': 'object', 'additionalProperties': False,
            'required': list(PLEDGE_FIELDS),
            'properties': {'falsifier': {'type': 'string', 'minLength': 1,
                                         'maxLength': 200}}}


def pledge_prompt(case, holder, initial):
    return ('Before seeing any peer message, record one specific observation '
            'in another original source that would add, remove, or qualify an '
            'answer. If you have no answer, state what source observation would '
            'establish one. Do not assume the observation exists. You cannot '
            'change this falsifier after seeing peers. Output JSON. DATA: '+
            canonical({'question': case['question'], 'initial': initial,
                       'local_sources': local_sources(case, holder)})+'\nJSON:\n')


def validate_pledge(response):
    if not isinstance(response, dict) or set(response) != set(PLEDGE_FIELDS):
        raise ValueError('pledge fields mismatch')
    value = response['falsifier']
    if not isinstance(value, str) or not value.strip() or len(value) > 200:
        raise ValueError('invalid falsifier')
    return {'falsifier': value.strip()}


def probe_prompt(case, donor, initial, pledge=None, first=None):
    windows = [{'span_id': w['span_id'], 'text': w['quote']}
               for w in source_windows(local_sources(case, donor))]
    task = ('Find one source window that directly addresses the receiver\'s '
            'recorded change condition. Prefer an alternative supported answer. '
            if pledge else
            'Find one source window that supplies a relevant answer or '
            'counterexample to the receiver. ')
    if first is not None:
        task = ('A first peer supplied a source window. Independently check '
                'your own original source for evidence supporting or refuting '
                'that peer\'s proposed answer and the receiver\'s answer. '
                'Report a window even when it supports the receiver. ')
    return ('You are an equal-rank source holder. '+task+
            'Select an exact span_id; do not copy source text. Use stance '
            'support/counter/none relative to the receiver. For none set '
            'answers=[] and span_id="". '+guidance(case)+
            'Output only JSON. DATA: '+canonical({
                'question': case['question'], 'receiver_answers': initial['answers'],
                'precommitted_falsifier': pledge, 'first_peer_warrant': first,
                'your_private_source_windows': windows})+'\nJSON:\n')


def donor_order(case, holder):
    peers = [f'peer-{j}' for j in range(case['peer_count'])
             if f'peer-{j}' != holder and local_sources(case, f'peer-{j}')]
    return sorted(peers, key=lambda peer: (digest(['v3-donor-order', case['case_id'], peer]), peer))


def select_pair(warrants, *, byte_budget, limit=2):
    if byte_budget < 0 or limit < 0:
        raise ValueError('invalid selection budget')
    if limit == 0:
        return [], {'candidate_count': sum(w['stance'] != 'none' for w in warrants),
                    'selected_count': 0, 'quote_bytes': 0,
                    'byte_budget': byte_budget, 'limit': limit,
                    'policy': 'chronological_distinct_roots'}
    chosen, roots, spent = [], set(), 0
    for warrant in warrants:
        if warrant['stance'] == 'none' or warrant['root'] in roots:
            continue
        cost = len(warrant['quote'].encode('utf-8'))
        if spent + cost > byte_budget:
            continue
        chosen.append(warrant)
        roots.add(warrant['root'])
        spent += cost
        if len(chosen) >= limit:
            break
    return chosen, {'candidate_count': sum(w['stance'] != 'none' for w in warrants),
                    'selected_count': len(chosen), 'quote_bytes': spent,
                    'byte_budget': byte_budget, 'limit': limit,
                    'policy': 'chronological_distinct_roots'}


def revision_gate(initial, selected):
    """Syntactic, two-root gate; it never certifies source entailment or truth."""
    initial_set = {normalized_answer(a) for a in initial['answers']}
    if not selected:
        return {'revise': False, 'reason': 'no_source_window'}
    if not initial_set:
        return {'revise': True, 'reason': 'no_initial_answer'}
    novel = set().union(*({normalized_answer(a) for a in w['answers']}
                          for w in selected)) - initial_set
    if not novel:
        return {'revise': False, 'reason': 'no_new_answer_claim'}
    if len({w['root'] for w in selected}) < 2:
        return {'revise': False, 'reason': 'single_evidence_root'}
    return {'revise': True, 'reason': 'two_independent_roots_with_new_claim'}


def revision_prompt_v3(case, holder, initial, pledge, selected):
    return ('You are the same equal-rank receiver. The evidence windows are '
            'verified original bytes, but their relevance and truth are not '
            'certified. Reconsider the recorded falsifier and both sides of '
            'the claim. Keep each initially cited answer unless the new '
            'independent evidence actually refutes it; do not resolve a real '
            'conflict by voting. '+guidance(case)+conflict_guidance()+
            'Cite supplied source IDs. Output only JSON. DATA: '+canonical({
                'question': case['question'], 'initial': initial,
                'precommitted_falsifier': pledge,
                'local_sources': local_sources(case, holder),
                'external_windows': selected})+'\nJSON:\n')


def enforce_protection(initial, revised, selected):
    """Retain an initially cited answer absent two independent opposing roots.

    This is a conservative development hypothesis; it can preserve errors.
    The raw model revision must be retained separately for audit.
    """
    if not initial['citations'] or not initial['answers']:
        return revised, []
    old = {normalized_answer(a): a for a in initial['answers']}
    new = {normalized_answer(a) for a in revised['answers']}
    missing = [answer for key, answer in old.items() if key not in new]
    if not missing:
        return revised, []
    opposing = [w for w in selected if set(normalized_answer(a) for a in w['answers']) - set(old)]
    if len({w['root'] for w in opposing}) >= 2:
        return revised, []
    merged = list(revised['answers']) + missing
    if len(merged) > 6:
        return revised, [{'answer': a, 'reason': 'answer_cap'} for a in missing]
    citations = list(dict.fromkeys(revised['citations'] + initial['citations']))[:6]
    return {**revised, 'answers': merged, 'citations': citations}, [
        {'answer': a, 'reason': 'protected_initial_citation'} for a in missing]


def validate_warrant_v3(case, holder, response):
    return validate_warrant_v2(case, holder, response)
