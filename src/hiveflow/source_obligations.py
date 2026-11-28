"""Development candidate: receiver-bound requests for source witnesses.

This module contains public routing and byte-level admission only. A source
digest establishes record identity, not truth, relevance, or independence.
"""

import hashlib
import json
import math
import re

from .common import canonical, digest


STOP = frozenset('a an and are as at be by did do does for from how in is it of on or the to was were what when where which who why with'.split())


def terms(value):
    return [word for word in re.findall(r"[a-z0-9]+", value.lower()) if word not in STOP]


def _context(raw):
    context = raw['context']
    if isinstance(context, dict):
        return list(zip(context['title'], context['sentences']))
    if isinstance(context, list):
        if context and isinstance(context[0], dict):
            return [(item['title'], item['sentences']) for item in context]
        return [(title, sentences) for title, sentences in context]
    raise ValueError('unsupported HotpotQA context format')


def public_case(raw, peer_count=4):
    """Partition without inspecting answer/support labels or document text."""
    if peer_count < 2:
        raise ValueError('at least two equal peers required')
    case_id = str(raw.get('_id', raw.get('id', '')))
    if not case_id or not isinstance(raw['question'], str):
        raise ValueError('HotpotQA case id/question missing')
    source = _context(raw)
    if not source or len({title for title, _ in source}) != len(source):
        raise ValueError('empty or duplicate document titles')
    order = sorted(range(len(source)), key=lambda j: digest([case_id, source[j][0]]))
    owner = {j: position % peer_count for position, j in enumerate(order)}
    docs = []
    for j, (title, sentences) in enumerate(source):
        if not isinstance(title, str) or not isinstance(sentences, list) or not all(
                isinstance(sentence, str) for sentence in sentences):
            raise ValueError('invalid source paragraph')
        # Hash content rather than title so a retitled copy has the same root.
        root = hashlib.sha256(canonical(sentences).encode('utf-8')).hexdigest()
        docs.append({'title': title, 'sentences': sentences, 'root': root,
                     'holder': 'peer-'+str(owner[j])})
    receiver = 'peer-'+str(int(digest(case_id)[:8], 16) % peer_count)
    return {'id': case_id, 'question': raw['question'], 'receiver': receiver,
            'peer_count': peer_count, 'documents': docs}


def catalog(case):
    return [{'title': d['title'], 'root': d['root'], 'holder': d['holder'],
             'characters': sum(len(s) for s in d['sentences'])} for d in case['documents']]


def local_documents(case):
    return [d for d in case['documents'] if d['holder'] == case['receiver']]


def source_text(document):
    return {'title': document['title'], 'sentences': [
        {'index': j, 'text': sentence} for j, sentence in enumerate(document['sentences'])]}


def make_obligation(case, initial):
    if not isinstance(initial, dict) or set(initial) != {'answer', 'need', 'status', 'citations'}:
        raise ValueError('initial response requires answer, need, status, citations')
    if initial['status'] not in ('sufficient', 'missing') or any(
            not isinstance(initial[key], str) for key in ('answer', 'need')):
        raise ValueError('invalid initial response')
    if initial['status'] == 'missing' and not initial['need'].strip():
        raise ValueError('missing evidence requires a concrete subquestion')
    if not valid_citations(initial['citations'], local_documents(case)):
        raise ValueError('initial citations are not local source spans')
    known_roots = sorted({d['root'] for d in local_documents(case)})
    state = {'case_id': case['id'], 'receiver': case['receiver'],
             'question': case['question'], 'initial_answer': initial['answer'],
             'need': initial['need'], 'status': initial['status'],
             'known_roots': known_roots}
    return {**state, 'obligation_hash': digest(state)}


def _idf(catalogue, token):
    n = len(catalogue)
    df = sum(token in set(terms(item['title'])) for item in catalogue)
    return math.log1p((n - df + .5) / (df + .5))


def route(case, obligation, *, source_aware=True, previously_seen=(), limit=2):
    """Public deterministic title routing; no support annotations or gold."""
    if obligation['obligation_hash'] != digest({k: v for k, v in obligation.items()
                                                if k != 'obligation_hash'}):
        raise ValueError('obligation changed after issue')
    if obligation['case_id'] != case['id'] or obligation['receiver'] != case['receiver']:
        raise ValueError('obligation bound to another receiver')
    if obligation['status'] == 'sufficient':
        return []
    catalogue = catalog(case)
    query = set(terms(case['question']+' '+obligation['need']))
    known = set(obligation['known_roots']) | set(previously_seen)
    candidates = []
    for item in catalogue:
        if item['holder'] == case['receiver']:
            continue
        if source_aware and item['root'] in known:
            continue
        overlap = query & set(terms(item['title']))
        lexical = sum(_idf(catalogue, word) for word in overlap)
        novelty = int(item['root'] not in known) if source_aware else 0
        # The small length term is fixed before outcomes; it never uses labels.
        score = lexical + .35 * novelty - .00001 * item['characters']
        candidates.append((score, item['title'], item))
    candidates.sort(key=lambda entry: (-entry[0], entry[1]))
    selected = []
    used_roots = set()
    for _, _, item in candidates:
        if source_aware and item['root'] in used_roots:
            continue
        selected.append(item)
        used_roots.add(item['root'])
        if len(selected) == limit:
            break
    return selected


def make_witness(case, obligation, selected, max_sentences=3):
    """A peer uses its own local source; no LLM claim is trusted as a quote."""
    matches = [d for d in case['documents'] if d['title'] == selected['title']
               and d['holder'] == selected['holder'] and d['root'] == selected['root']]
    if len(matches) != 1 or selected['holder'] == case['receiver']:
        raise ValueError('selected holder/source mismatch')
    doc = matches[0]
    query = set(terms(obligation['need']+' '+case['question']))
    ranked = sorted(range(len(doc['sentences'])),
                    key=lambda j: (-len(query & set(terms(doc['sentences'][j]))), j))
    indices = sorted(ranked[:max_sentences])
    return {'obligation_hash': obligation['obligation_hash'], 'sender': doc['holder'],
            'receiver': case['receiver'], 'title': doc['title'], 'root': doc['root'],
            'sentences': [{'index': j, 'text': doc['sentences'][j]} for j in indices]}


def verify_witness(case, obligation, witness, *, seen_roots=(), selected=None):
    """Checks identity, exact text, receiver binding, and unseen root only."""
    if witness.get('obligation_hash') != obligation['obligation_hash'] or witness.get(
            'receiver') != case['receiver']:
        return False, 'wrong_obligation_or_receiver'
    if selected is not None and any(witness.get(key) != selected[key] for key in (
            'title', 'root')):
        return False, 'wrong_selected_source'
    if selected is not None and witness.get('sender') != selected['holder']:
        return False, 'wrong_selected_holder'
    matches = [d for d in case['documents'] if d['title'] == witness.get('title')
               and d['root'] == witness.get('root') and d['holder'] == witness.get('sender')]
    if len(matches) != 1 or witness['sender'] == case['receiver']:
        return False, 'unknown_source_or_holder'
    if witness['root'] in set(obligation['known_roots']) | set(seen_roots):
        return False, 'repeated_root'
    spans = witness.get('sentences')
    if not isinstance(spans, list) or not 1 <= len(spans) <= 3:
        return False, 'invalid_span_count'
    doc = matches[0]
    indices = []
    for item in spans:
        if not isinstance(item, dict) or set(item) != {'index', 'text'}:
            return False, 'invalid_span_record'
        j = item['index']
        if type(j) is not int or j < 0 or j >= len(doc['sentences']):
            return False, 'invalid_span_index'
        if item['text'] != doc['sentences'][j]:
            return False, 'false_citation'
        indices.append(j)
    if indices != sorted(set(indices)):
        return False, 'duplicate_or_unsorted_spans'
    return True, 'admitted_byte_exact_only'


def valid_citations(citations, documents):
    if not isinstance(citations, list) or len(citations) > 6:
        return False
    index = {d['title']: d for d in documents}
    seen = set()
    for citation in citations:
        if not isinstance(citation, dict) or set(citation) != {'title', 'index'}:
            return False
        title, j = citation['title'], citation['index']
        if title not in index or type(j) is not int or not 0 <= j < len(index[title]['sentences']):
            return False
        if (title, j) in seen:
            return False
        seen.add((title, j))
    return True


def admissible_revision(case, obligation, initial, final, witnesses):
    """A changed answer needs at least one admitted, cited new source span."""
    if not isinstance(final, dict) or set(final) != {'answer', 'citations'} or not isinstance(
            final['answer'], str):
        return False, 'invalid_final_format'
    available = local_documents(case) + [d for d in case['documents'] if any(
        d['title'] == w['title'] and d['root'] == w['root'] for w in witnesses)]
    if not valid_citations(final['citations'], available):
        return False, 'invalid_final_citation'
    if final['answer'].strip().lower() == initial['answer'].strip().lower():
        return True, 'unchanged_answer'
    external_spans = {(w['title'], s['index']) for w in witnesses for s in w['sentences']}
    cited = {(c['title'], c['index']) for c in final['citations']}
    if not cited & external_spans:
        return False, 'changed_without_new_witness_citation'
    return True, 'changed_with_admitted_witness_citation'


CITATION = {'type': 'object', 'required': ['title', 'index'],
            'additionalProperties': False, 'properties': {
                'title': {'type': 'string'}, 'index': {'type': 'integer'}}}
INITIAL_SCHEMA = {'type': 'object', 'required': ['answer', 'need', 'status', 'citations'],
                  'additionalProperties': False, 'properties': {
                      'answer': {'type': 'string', 'maxLength': 128},
                      'need': {'type': 'string', 'maxLength': 160},
                      'status': {'enum': ['sufficient', 'missing']},
                      'citations': {'type': 'array', 'maxItems': 6, 'items': CITATION}}}
FINAL_SCHEMA = {'type': 'object', 'required': ['answer', 'citations'],
                'additionalProperties': False, 'properties': {
                    'answer': {'type': 'string', 'maxLength': 128},
                    'citations': {'type': 'array', 'maxItems': 6, 'items': CITATION}}}


def response_schema(documents, initial=False):
    titles = [d['title'] for d in documents]
    if not titles or len(set(titles)) != len(titles):
        raise ValueError('response source titles must be unique')
    schema = json.loads(json.dumps(INITIAL_SCHEMA if initial else FINAL_SCHEMA))
    citation = schema['properties']['citations']['items']
    citation['properties']['title'] = {'enum': titles}
    citation['properties']['index'] = {'type': 'integer', 'minimum': 0,
                                       'maximum': max(len(d['sentences']) for d in documents)-1}
    return schema


def initial_prompt(case):
    return ('You are one of four equal peers. Answer the question using only your local documents. '
            'If a specific missing fact could change your answer, set status=missing and write a short '
            'subquestion in need. Otherwise set status=sufficient and need="". An uncertain answer is '
            'allowed. Keep answer below 128 characters and need below 160 characters. '
            'Cite up to six local sentence indices that support the answer. Return only JSON '
            'with answer, need, status, citations.\nPUBLIC QUESTION AND PRIVATE LOCAL '
            'DOCUMENTS: '+canonical({'question': case['question'],
                                      'documents': [source_text(d) for d in local_documents(case)]})+'\nJSON:\n')


def revision_prompt(case, obligation, witnesses):
    return ('You are the same peer revising your local answer. The quoted external sentences were '
            'checked byte-for-byte against the recorded sources, but their relevance and truth are '
            'not guaranteed. Use only local documents and admitted witnesses. Keep your initial answer '
            'if they do not resolve the missing fact. Cite up to six supplied sentences by title and '
            'index. Keep answer below 128 characters. Return JSON with answer and citations.\nSTATE: '+canonical({
                'question': case['question'], 'initial_answer': obligation['initial_answer'],
                'need': obligation['need'], 'local_documents': [source_text(d) for d in local_documents(case)],
                'witnesses': witnesses})+'\nJSON:\n')


def full_info_prompt(case):
    return ('Answer the question from these ten supplied paragraphs. Cite up to six supporting '
            'sentences by title and index. Keep answer below 128 characters. '
            'Return only JSON with answer and citations.\nDATA: '+canonical({
                'question': case['question'],
                'documents': [{'root': d['root'], **source_text(d)} for d in case['documents']]})+'\nJSON:\n')


def parse_exact(raw, required):
    def unique(pairs):
        out = {}
        for key, value in pairs:
            if key in out:
                raise ValueError('duplicate JSON key')
            out[key] = value
        return out
    item = json.loads(raw, object_pairs_hook=unique)
    if not isinstance(item, dict) or set(item) != set(required):
        raise ValueError('wrong response fields')
    return item
