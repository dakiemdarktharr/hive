import json

import pytest

from hiveflow.model import ScriptedModel
from hiveflow.scifact import SciFactView
from hiveflow.scifact_format import CONTRACT, SchemaModel, compact_schema, decode_compact_text, encode_compact
from hiveflow.scifact_preflight import run_case


DOCS = [{'doc_id': '11', 'sentences': [{'id': 0, 'text': 'A.'}, {'id': 1, 'text': 'B.'}, {'id': 2, 'text': 'D.'}]},
        {'doc_id': '15', 'sentences': [{'id': 0, 'text': 'C.'}]}]


def test_compact_keeps_native_evidence_and_rejects_ambiguous_or_nonpublic_references():
    prediction = {'11': {'label': 'SUPPORT', 'sentences': [0, 2]}}
    assert decode_compact_text('{"11":"S:0,2","15":"N"}', DOCS) == prediction
    assert encode_compact(prediction, DOCS) == {'11': 'S:0,2', '15': 'N'}
    for text in ('{"11":"S:0","11":"C:0","15":"N"}',
                 '{"11":"S:3","15":"N"}', '{"11":"S:0,0","15":"N"}',
                 '{"11":"S:2,0","15":"N"}', '{"11":"N"}',
                 '{"11":"N","15":"N","999":"N"}'):
        with pytest.raises(ValueError):
            decode_compact_text(text, DOCS)


def test_public_schema_contains_all_legal_choices_and_no_content_dependent_filter():
    other = json.loads(json.dumps(DOCS))
    for doc in other:
        doc['gold_label'] = 'CONTRADICT'  # Must have no effect on the structural schema.
        for sent in doc['sentences']:
            sent['text'] = 'Different text.'
    assert compact_schema(DOCS) == compact_schema(other)
    values = compact_schema(DOCS)['properties']['11']['enum']
    assert len(values) == 15 and {'N', 'S:0,2', 'C:0,1,2'} <= set(values)
    with pytest.raises(ValueError):
        compact_schema([DOCS[0], DOCS[0]])
    with pytest.raises(ValueError, match='contiguous'):
        compact_schema([{'doc_id': '11', 'sentences': [{'id': 0}, {'id': 2}]}])
    with pytest.raises(ValueError, match='size limit'):
        compact_schema([{'doc_id': '11', 'sentences': [{'id': i} for i in range(100)]}])


def test_schema_binding_copies_request_and_preserves_budget_reservation():
    class Receiver:
        def reservation(self, prompt):
            return 731
        def generate(self, prompt, seed, *, json_schema):
            assert json_schema == compact_schema(DOCS)
            json_schema.clear()
            return 'recorded'
    schema = compact_schema(DOCS)
    bound = SchemaModel(Receiver(), schema)
    schema.clear()
    assert bound.reservation('x') == 731
    assert bound.generate('x', 1) == bound.generate('x', 1) == 'recorded'


@pytest.mark.parametrize('method,calls', [('direct', 1), ('direct_refine', 2), ('direct_vote', 3), ('peer_union', 2),
                                         ('direct_prune', 2), ('peer_prune', 3)])
def test_all_arms_receive_same_decoder_contract_and_charge_calls(tmp_path, method, calls):
    docs = [{'doc_id': 11, 'title': 'Alpha', 'abstract': ['Alpha increases.']},
            {'doc_id': 15, 'title': 'Other', 'abstract': ['Other fact.']}]
    (tmp_path/'corpus').write_text(''.join(json.dumps(d)+'\n' for d in docs))
    (tmp_path/'claims').write_text(json.dumps({'id': 9, 'claim': 'Alpha increases.'})+'\n')
    view = SciFactView(tmp_path/'corpus', tmp_path/'claims')
    packets = ([{'11': 'S:0'}, {'15': 'N'}] if method == 'peer_union' else
               [{'11': 'S:0', '15': 'N'}]*calls)
    if method=='direct_prune':
        packets=[{'11':'S:0','15':'N'},{'11':'K'}]
    if method=='peer_prune':
        packets=[{'11':'S:0'},{'15':'N'},{'11':'K'}]
    class Recording(ScriptedModel):
        def generate(self, prompt, seed, *, json_schema=None):
            assert json_schema and 'enum' in next(iter(json_schema['properties'].values()))
            return super().generate(prompt, seed, json_schema=json_schema)
    result = run_case(Recording(packets), view, 9, method, 197,
                      {'max_calls': 4, 'max_tokens': 24000, 'max_tool_calls': 8}, 2,
                      output_contract=CONTRACT)
    assert result['error'] is None
    assert result['prediction'] == {'11': {'label': 'SUPPORT', 'sentences': [0]}}
    assert result['ledger']['calls'] == calls


def test_real_decoder_schema_accepts_legal_output_and_blocks_invalid_reference():
    lmfe = pytest.importorskip('lmformatenforcer')
    def accepts(text):
        parser = lmfe.JsonSchemaParser(compact_schema(DOCS))
        for c in text:
            if c not in parser.get_allowed_characters():
                return False
            parser = parser.add_character(c)
        return parser.can_end()
    assert accepts('{"11":"S:0,2","15":"N"}')
    assert accepts('{"15":"C:0","11":"N"}')
    assert not accepts('{"11":"S:3","15":"N"}')
    assert not accepts('{"11":"N"}')
