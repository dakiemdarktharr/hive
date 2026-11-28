"""Development protocol for receiver-conditioned, exact-span peer challenges.

All peers run the same donor/receiver code. A case rotates the receiver; the
runtime only checks source identity, ordering and budget. Span provenance is
not evidence of truth or entailment. This candidate is not a novelty claim.
"""

import hashlib
import json
import re

from .common import canonical, digest


def sources(case):
    raw = case.get('documents', case.get('paragraphs'))
    if not isinstance(raw, list) or not raw:
        raise ValueError('case has no public sources')
    result = []
    for item in raw:
        source_id = item.get('doc_id', item.get('paragraph_id'))
        if isinstance(source_id, int):
            source_id = f'p{source_id}'
        if not isinstance(source_id, str) or not source_id:
            raise ValueError('invalid source id')
        text = item.get('text')
        root = item.get('root')
        holder = item.get('holder')
        if not isinstance(text, str) or not text.strip() or not isinstance(holder, str):
            raise ValueError('invalid source text or holder')
        if hashlib.sha256(text.encode('utf-8')).hexdigest() != root:
            raise ValueError('source root does not match text')
        result.append({'source_id': source_id, 'holder': holder, 'root': root, 'text': text})
    if len({s['source_id'] for s in result}) != len(result):
        raise ValueError('duplicate source id')
    peers = {f'peer-{j}' for j in range(case['peer_count'])}
    if {s['holder'] for s in result} - peers:
        raise ValueError('unknown source holder')
    return result


def receiver(case):
    peers = case['peer_count']
    if type(peers) is not int or peers < 2:
        raise ValueError('invalid peer count')
    holders = sorted({s['holder'] for s in sources(case)})
    return holders[int(digest(case['case_id'])[:8], 16) % len(holders)]


def other_peers(case, selected_receiver):
    if selected_receiver not in {f'peer-{j}' for j in range(case['peer_count'])}:
        raise ValueError('invalid receiver')
    return [f'peer-{j}' for j in range(case['peer_count']) if f'peer-{j}' != selected_receiver]


def local_sources(case, holder):
    return [s for s in sources(case) if s['holder'] == holder]


def parse_exact(raw, fields):
    def unique(pairs):
        result = {}
        for key, value in pairs:
            if key in result:
                raise ValueError('duplicate JSON key')
            result[key] = value
        return result
    value = json.loads(raw, object_pairs_hook=unique)
    if not isinstance(value, dict) or set(value) != set(fields):
        raise ValueError('response fields mismatch')
    return value


def normalized_answer(value):
    if isinstance(value, bool):
        return 'yes' if value else 'no'
    if not isinstance(value, str):
        raise ValueError('answer must be text or boolean')
    return ' '.join(re.findall(r'[a-z0-9]+', value.casefold()))


def valid_answers(answers):
    return isinstance(answers, list) and len(answers) <= 6 and all(
        isinstance(value, str) and value.strip() and len(value) <= 160 for value in answers)


def validate_warrant(case, holder, response):
    """Verify exact source bytes and ownership, never the semantic relation."""
    if set(response) != {'answers', 'source_id', 'quote', 'stance'}:
        raise ValueError('warrant fields mismatch')
    if not valid_answers(response['answers']) or response['stance'] not in (
            'support', 'counter', 'none'):
        raise ValueError('invalid warrant answer or stance')
    if response['stance'] == 'none':
        if response['source_id'] != '' or response['quote'] != '':
            raise ValueError('none stance requires empty source and quote')
        return {**response, 'holder': holder, 'root': None, 'start': None, 'end': None}
    matches = [s for s in local_sources(case, holder) if s['source_id'] == response['source_id']]
    if len(matches) != 1 or not isinstance(response['quote'], str) or not response['quote']:
        raise ValueError('unowned source or empty quote')
    source = matches[0]
    start = source['text'].find(response['quote'])
    if start < 0 or len(response['quote']) > 600:
        raise ValueError('quote is not an exact bounded source span')
    return {**response, 'holder': holder, 'root': source['root'],
            'start': start, 'end': start+len(response['quote'])}


def warrant_schema(local):
    ids = [s['source_id'] for s in local]
    if not ids:
        raise ValueError('peer has no local sources')
    return {'type': 'object', 'additionalProperties': False,
            'required': ['answers', 'source_id', 'quote', 'stance'],
            'properties': {
                'answers': {'type': 'array', 'maxItems': 6,
                            'items': {'type': 'string', 'maxLength': 160}},
                'source_id': {'enum': ['']+ids},
                'quote': {'type': 'string', 'maxLength': 600},
                'stance': {'enum': ['support', 'counter', 'none']}}}


def answer_schema(case, allowed_ids=None):
    ids = [s['source_id'] for s in sources(case)]
    if allowed_ids is not None:
        allowed = set(allowed_ids)
        if allowed - set(ids):
            raise ValueError('unknown allowed source')
        ids = [item for item in ids if item in allowed]
    return {'type': 'object', 'additionalProperties': False,
            'required': ['answers', 'citations', 'resolution'],
            'properties': {
                'answers': {'type': 'array', 'maxItems': 6,
                            'items': {'type': 'string', 'maxLength': 160}},
                'citations': {'type': 'array', 'maxItems': 6,
                              'items': {'enum': ids}},
                'resolution': {'enum': ['single', 'multiple', 'unresolved']}}}


def validate_answer(case, holder, response, admitted=()):
    if set(response) != {'answers', 'citations', 'resolution'} or not valid_answers(response['answers']):
        raise ValueError('invalid answer fields')
    allowed = {s['source_id'] for s in local_sources(case, holder)} | {
        w['source_id'] for w in admitted if w['stance'] != 'none'}
    citations = response['citations']
    if (not isinstance(citations, list) or len(citations) > 6 or
            len(set(citations)) != len(citations) or any(c not in allowed for c in citations)):
        raise ValueError('citation unavailable to receiver')
    if response['resolution'] not in ('single', 'multiple', 'unresolved'):
        raise ValueError('invalid resolution')
    return response


def initial_prompt(case, holder):
    return ('You are one of equal-rank peers. Answer only from your private local sources. '
            'Give all distinct answers supported by them, or [] if unresolved. Cite source IDs. '
            'Use resolution=single, multiple, or unresolved. Output only JSON. '
            'DATA: '+canonical({'question': case['question'],
                                 'sources': local_sources(case, holder)})+'\nJSON:\n')


def donor_prompt(case, holder, initial):
    return ('You are an equal-rank peer asked to challenge a colleague before the final answer. '
            'Search only your local original sources for the strongest passage that would change, '
            'qualify, or independently support the colleague answer. Prefer a counterexample when '
            'one exists. Return an exact contiguous quote copied from the local text, source_id, '
            'the answer(s) expressed by that passage, and stance counter/support/none relative to '
            'the colleague. If no relevant passage exists use stance=none, empty source_id/quote '
            'and answers=[]. Truth and relevance are not guaranteed by this interface. Output only JSON. '
            'DATA: '+canonical({'question': case['question'],
                                'colleague_answers': initial['answers'],
                                'sources': local_sources(case, holder)})+'\nJSON:\n')


def _answer_set(answers):
    return {normalized_answer(value) for value in answers if normalized_answer(value)}


def contrast_score(initial, warrant):
    if warrant['stance'] == 'none':
        return -1.0
    a, b = _answer_set(initial['answers']), _answer_set(warrant['answers'])
    divergence = (1.0-len(a & b)/len(a | b)) if a | b else 0.0
    # Claimed counter stance is only a tie break; it is not treated as truth.
    return 2.0*divergence + 0.1*(warrant['stance'] == 'counter') - \
        0.0001*len(warrant['quote'])


def select_warrants(initial, warrants, *, byte_budget, limit, policy='contrast'):
    """Fixed-menu selection; flat and random controls receive identical scouts."""
    if policy not in ('contrast', 'flat', 'random') or byte_budget < 0 or limit < 0:
        raise ValueError('invalid selector')
    candidates = [w for w in warrants if w['stance'] != 'none']
    if limit == 0:
        return [], {'candidate_count': len(candidates), 'selected_count': 0,
                    'quote_bytes': 0, 'byte_budget': byte_budget, 'limit': limit,
                    'policy': policy}
    if policy == 'contrast':
        candidates.sort(key=lambda w: (-contrast_score(initial, w), w['holder'], w['source_id']))
    elif policy == 'flat':
        candidates.sort(key=lambda w: (w['holder'], w['source_id']))
    else:
        candidates.sort(key=lambda w: (digest(['random-control-v1', w['holder'], w['source_id']]),
                                       w['holder']))
    selected, roots, spent = [], set(), 0
    for warrant in candidates:
        if warrant['root'] in roots:
            continue
        cost = len(warrant['quote'].encode('utf-8'))
        if spent + cost > byte_budget:
            continue
        selected.append(warrant)
        roots.add(warrant['root'])
        spent += cost
        if len(selected) == limit:
            break
    return selected, {'candidate_count': len(candidates), 'selected_count': len(selected),
                      'quote_bytes': spent, 'byte_budget': byte_budget, 'limit': limit,
                      'policy': policy}


def revision_prompt(case, holder, initial, selected):
    return ('You are the same equal-rank peer revising your answer. The external quotes were '
            'checked byte-for-byte against original texts, but their truth and relevance were not '
            'verified. Preserve distinct supported answers when sources genuinely conflict; '
            'use resolution=multiple or unresolved rather than silently voting. Cite only source '
            'IDs shown below. Return only JSON. DATA: '+canonical({
                'question': case['question'], 'initial': initial,
                'local_sources': local_sources(case, holder),
                'external_warrants': selected})+'\nJSON:\n')


def full_prompt(case):
    return ('Answer the question from all supplied sources. Preserve distinct supported answers '
            'if sources conflict. Return only JSON with answers, source-ID citations, and resolution '
            'single/multiple/unresolved. DATA: '+canonical({'question': case['question'],
                                                              'sources': sources(case)})+'\nJSON:\n')
