"""Deterministic bridge-offer retrieval diagnostic, without LLM inference.

This is a mechanism screen only. It does not establish semantic support or
multi-agent reasoning; a central controller can exactly emulate its choices.
"""

import math
import re

from .musique_retrieval import initial_peer_top1, paragraph_scores, ranked_indices, tokens


_ENTITY = re.compile(r"\b(?:[A-Z][a-z]+|[A-Z]{2,}|[0-9]{4})\b")
_STOP = {'The', 'This', 'That', 'These', 'Those', 'Who', 'What', 'When', 'Where',
         'Which', 'In', 'On', 'For', 'Of', 'At', 'By', 'From', 'And', 'With',
         'As', 'His', 'Her', 'Its', 'He', 'She', 'It', 'A', 'An'}


def bridge_terms(question, paragraphs, selected, cap):
    if not isinstance(cap, int) or cap < 1:
        raise ValueError('positive term cap required')
    question_terms = set(tokens(question))
    terms = set()
    for paragraph in paragraphs:
        if paragraph['idx'] not in selected:
            continue
        for term in _ENTITY.findall(paragraph['title'] + '. ' + paragraph['text']):
            if term not in _STOP and term.lower() not in question_terms:
                terms.add(term.lower())
    return sorted(terms, key=lambda term: (-len(term), term))[:cap]


def guided_selection(public, extra_reads, beta, term_cap, initial_indices=None):
    """All holders offer unseen local candidates; bounded shared rule admits K."""
    if not isinstance(extra_reads, int) or extra_reads < 0 or beta < 0:
        raise ValueError('invalid read budget or bridge weight')
    paragraphs = public['paragraphs']
    scores = paragraph_scores(public['question'], paragraphs)
    initial = set(initial_peer_top1(public) if initial_indices is None else initial_indices)
    valid_indices = {p['idx'] for p in paragraphs}
    if not initial <= valid_indices or len(initial) != len(
            initial_peer_top1(public) if initial_indices is None else initial_indices):
        raise ValueError('invalid initial paragraph IDs')
    query_terms = bridge_terms(public['question'], paragraphs, initial, term_cap)
    offers = []
    for owner in sorted({p['holder'] for p in paragraphs}):
        local = [p for p in paragraphs if p['holder'] == owner and p['idx'] not in initial]
        local_offers = []
        for paragraph in local:
            title = set(tokens(paragraph['title']))
            body = set(tokens(paragraph['text']))
            bridge = sum(math.log1p(len(term)) * (1.5 if term in title else 1.0)
                         for term in query_terms if term in body or term in title)
            local_offers.append({'idx': paragraph['idx'], 'holder': owner,
                                 'score': scores[paragraph['idx']] + beta * bridge,
                                 'question_score': scores[paragraph['idx']],
                                 'bridge_score': bridge})
        local_offers.sort(key=lambda row: (-row['score'], row['idx']))
        offers.extend(local_offers[:extra_reads])
    offers.sort(key=lambda row: (-row['score'], row['idx']))
    admitted = offers[:extra_reads]
    return {'initial': sorted(initial), 'admitted': [row['idx'] for row in admitted],
            'selected': sorted(initial | {row['idx'] for row in admitted}),
            'terms': query_terms,
            'offers': offers,
            'extra_reads_requested': extra_reads,
            'extra_reads_realized': len(admitted)}


def global_topk(public, count):
    scores = paragraph_scores(public['question'], public['paragraphs'])
    return ranked_indices(public['paragraphs'], scores)[:count]
