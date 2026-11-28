"""Contracts only; fixture answers are not effectiveness evidence."""
from copy import deepcopy

import pytest

from hiveflow.source_obligations import (
    admissible_revision, catalog, make_obligation, make_witness, public_case,
    response_schema, route, verify_witness,
)


def fixture():
    return {'id': 'fixture-1', 'question': 'Where did Mira live when she wrote the novel?',
            'answer': 'Oslo', 'supporting_facts': [{'title': 'Mira', 'sent_id': 0}],
            'context': {'title': ['Mira', 'Oslo', 'Paris', 'Novel'],
                        'sentences': [['Mira lived in Oslo.'], ['Oslo is in Norway.'],
                                      ['Paris is in France.'], ['The novel was written in 1990.']]}}


def test_partition_excludes_gold_and_roles_are_equal():
    raw = fixture()
    case = public_case(raw, peer_count=4)
    altered = deepcopy(raw)
    altered['answer'] = 'Paris'
    altered['supporting_facts'] = []
    assert public_case(altered, peer_count=4) == case
    assert {d['holder'] for d in case['documents']} == {f'peer-{i}' for i in range(4)}
    assert len(catalog(case)) == 4


def test_bound_witness_rejects_mutation_and_replay():
    case = public_case(fixture())
    initial = {'answer': 'unknown', 'need': 'Where did Mira live?',
               'status': 'missing', 'citations': []}
    obligation = make_obligation(case, initial)
    selected = route(case, obligation, limit=1)[0]
    witness = make_witness(case, obligation, selected)
    assert verify_witness(case, obligation, witness, selected=selected)[0]
    changed = deepcopy(witness)
    changed['sentences'][0]['text'] += ' false'
    assert verify_witness(case, obligation, changed, selected=selected)[1] == 'false_citation'
    changed = deepcopy(witness)
    changed['receiver'] = 'peer-999'
    assert verify_witness(case, obligation, changed, selected=selected)[1] == 'wrong_obligation_or_receiver'
    assert verify_witness(case, obligation, witness, seen_roots=[witness['root']])[1] == 'repeated_root'


def test_revision_needs_a_cited_new_span():
    case = public_case(fixture())
    initial = {'answer': 'unknown', 'need': 'Where did Mira live?',
               'status': 'missing', 'citations': []}
    obligation = make_obligation(case, initial)
    selected = route(case, obligation, limit=1)[0]
    witness = make_witness(case, obligation, selected)
    final = {'answer': 'Oslo', 'citations': []}
    assert admissible_revision(case, obligation, initial, final, [witness])[1] == \
        'changed_without_new_witness_citation'
    final['citations'] = [{'title': witness['title'], 'index': witness['sentences'][0]['index']}]
    assert admissible_revision(case, obligation, initial, final, [witness])[0]
    assert admissible_revision(case, obligation, initial,
                              {'answer': 'unknown', 'citations': []}, [witness])[0]


def test_retitled_copy_shares_root_and_is_not_counted_twice():
    raw = fixture()
    raw['context']['title'].append('Mira copy')
    raw['context']['sentences'].append(['Mira lived in Oslo.'])
    case = public_case(raw, peer_count=5)
    originals = [d for d in case['documents'] if d['title'] in ('Mira', 'Mira copy')]
    assert originals[0]['root'] == originals[1]['root']
    initial = {'answer': 'unknown', 'need': 'Where did Mira live?',
               'status': 'missing', 'citations': []}
    obligation = make_obligation(case, initial)
    selected = route(case, obligation, limit=5)
    assert len([item for item in selected if item['root'] == originals[0]['root']]) <= 1


def test_invalid_local_citation_fails_before_route():
    case = public_case(fixture())
    initial = {'answer': 'Oslo', 'need': '', 'status': 'sufficient',
               'citations': [{'title': 'invented', 'index': 0}]}
    with pytest.raises(ValueError, match='citations'):
        make_obligation(case, initial)


def test_shared_schema_bounds_free_text_and_citations():
    case = public_case(fixture())
    local = [d for d in case['documents'] if d['holder'] == case['receiver']]
    initial = response_schema(local, initial=True)
    final = response_schema(local)
    assert initial['properties']['answer']['maxLength'] == 128
    assert initial['properties']['need']['maxLength'] == 160
    assert final['properties']['answer']['maxLength'] == 128
    assert initial['properties']['citations']['maxItems'] == 6
    assert final['properties']['citations']['maxItems'] == 6
