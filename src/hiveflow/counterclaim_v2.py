"""Development-only repair: peer messages reference immutable source windows.

This changes the interface, not the novelty status. All peers and central arms
receive the same public question and task-output guidance.
"""

import re

from .common import canonical
from .counterclaim import local_sources, normalized_answer, sources


def source_windows(local, width=320, overlap=40):
    if not (40 <= width <= 600 and 0 <= overlap < width // 2):
        raise ValueError('invalid window size')
    windows = []
    for source in local:
        text = source['text']
        start, ordinal = 0, 0
        while start < len(text):
            end = min(start + width, len(text))
            windows.append({'span_id': f"{source['source_id']}@{ordinal:04d}",
                            'source_id': source['source_id'], 'holder': source['holder'],
                            'root': source['root'], 'start': start, 'end': end,
                            'quote': text[start:end]})
            if end == len(text):
                break
            start, ordinal = end - overlap, ordinal + 1
    return windows


def warrant_schema_v2(local):
    ids = [w['span_id'] for w in source_windows(local)]
    if not ids:
        raise ValueError('peer has no source windows')
    return {'type': 'object', 'additionalProperties': False,
            'required': ['answers', 'span_id', 'stance'],
            'properties': {
                'answers': {'type': 'array', 'maxItems': 6,
                            'items': {'type': 'string', 'maxLength': 160}},
                'span_id': {'enum': [''] + ids},
                'stance': {'enum': ['support', 'counter', 'none']}}}


def validate_warrant_v2(case, holder, response):
    if set(response) != {'answers', 'span_id', 'stance'}:
        raise ValueError('warrant fields mismatch')
    answers = response['answers']
    if not isinstance(answers, list) or len(answers) > 6 or any(
            not isinstance(a, str) or not a.strip() or len(a) > 160 for a in answers):
        raise ValueError('invalid warrant answers')
    if response['stance'] == 'none':
        if response['span_id'] != '' or answers:
            raise ValueError('none requires empty span ID and answers')
        return {'answers': [], 'source_id': '', 'quote': '', 'stance': 'none',
                'holder': holder, 'root': None, 'start': None, 'end': None,
                'span_id': ''}
    if response['stance'] not in ('support', 'counter') or not answers:
        raise ValueError('support/counter requires answers')
    windows = {w['span_id']: w for w in source_windows(local_sources(case, holder))}
    span = windows.get(response['span_id'])
    if span is None:
        raise ValueError('span ID unavailable to holder')
    source = next(s for s in local_sources(case, holder)
                  if s['source_id'] == span['source_id'])
    if source['text'][span['start']:span['end']] != span['quote']:
        raise ValueError('source window changed')
    return {'answers': answers, 'source_id': span['source_id'],
            'quote': span['quote'], 'stance': response['stance'],
            'holder': holder, 'root': span['root'], 'start': span['start'],
            'end': span['end'], 'span_id': span['span_id']}


def binary_question(case):
    return bool(re.match(r'^(is|are|was|were|do|does|did|can|could|will|would|'
                         r'has|have|had|should)\b', case['question'].strip(), re.I))


def answer_guidance(case):
    if binary_question(case):
        return ('This is a yes/no question. Use only the strings "yes" and "no" as '
                'answers. If original sources support both, include both and set '
                'resolution=multiple. If sources support neither, return []. ')
    return ('Give concise answer phrases, not source summaries. Include every '
            'distinct answer supported by the supplied sources. Use [] if unresolved. ')


def initial_prompt_v2(case, holder):
    return ('You are one of equal-rank peers. Answer only from your private '
            'sources. '+answer_guidance(case)+'Cite only supplied source IDs. '
            'Use resolution=single, multiple, or unresolved. Output only JSON. '
            'DATA: '+canonical({'question': case['question'],
                                'sources': local_sources(case, holder)})+'\nJSON:\n')


def donor_prompt_v2(case, holder, initial):
    windows = source_windows(local_sources(case, holder))
    visible = [{'span_id': w['span_id'], 'text': w['quote']} for w in windows]
    return ('You are an equal-rank peer. Find an original source window that '
            'changes, qualifies or independently supports a colleague answer. '
            'Prefer a counterexample if one exists. Choose its span_id exactly; '
            'do not copy text. '+answer_guidance(case)+'Give answers expressed '
            'by that window and stance counter/support/none. For none, return '
            'span_id="" and answers=[]. Output only JSON. DATA: '+canonical({
                'question': case['question'], 'colleague_answers': initial['answers'],
                'windows': visible})+'\nJSON:\n')


def revision_prompt_v2(case, holder, initial, selected):
    return ('You are the same equal-rank peer revising your answer. External '
            'windows were retrieved byte-for-byte from original sources; their '
            'truth and relevance have not been verified. '+answer_guidance(case)+
            'Keep unresolved alternatives visible. Cite only supplied source IDs. '
            'Output only JSON. DATA: '+canonical({
                'question': case['question'], 'initial': initial,
                'local_sources': local_sources(case, holder),
                'external_warrants': selected})+'\nJSON:\n')


def full_prompt_v2(case):
    return ('Answer from all supplied original sources. '+answer_guidance(case)+
            'Cite source IDs. Use resolution=single, multiple, or unresolved. '
            'Output only JSON. DATA: '+canonical({'question': case['question'],
                                                 'sources': sources(case)})+'\nJSON:\n')


def validate_answer_v2(case, holder, response, admitted=()):
    from .counterclaim import validate_answer
    if not isinstance(response, dict) or not isinstance(response.get('citations'), list):
        raise ValueError('invalid answer fields')
    # The decoder can repeat a valid citation. Preserve the raw model output in
    # the ledger, and apply this same harmless canonicalization to all arms.
    cleaned = {**response, 'citations': list(dict.fromkeys(response['citations']))}
    if binary_question(case):
        cleaned['answers'] = [
            'yes' if normalized_answer(a) in ('yes', 'true') else
            'no' if normalized_answer(a) in ('no', 'false') else a
            for a in cleaned['answers']]
    return validate_answer(case, holder, cleaned, admitted)
