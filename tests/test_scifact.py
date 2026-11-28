import hashlib
import io
import json
import tarfile

import pytest

from hiveflow.model import ScriptedModel
from hiveflow.scifact import SciFactView, prepare_scifact, score_evidence, summarize_scores, validate_evidence
from hiveflow.scifact_preflight import run_case


@pytest.fixture
def view(tmp_path):
    docs=[{'doc_id':11,'title':'Alpha signal','abstract':['Alpha signal increases.','The study found an increase.']},
          {'doc_id':15,'title':'Beta control','abstract':['Beta has no bearing on alpha.']}]
    (tmp_path/'corpus.jsonl').write_text(''.join(json.dumps(d)+'\n' for d in docs))
    (tmp_path/'public.jsonl').write_text(json.dumps({'id':9,'claim':'Alpha signal increases.'})+'\n')
    return SciFactView(tmp_path/'corpus.jsonl',tmp_path/'public.jsonl')


def test_public_view_rejects_gold_and_citation_shortcuts(tmp_path):
    (tmp_path/'corpus.jsonl').write_text(json.dumps({'doc_id':11,'title':'A','abstract':['A.']})+'\n')
    (tmp_path/'claims.jsonl').write_text(json.dumps({'id':1,'claim':'A','cited_doc_ids':[11]})+'\n')
    with pytest.raises(ValueError,match='nonpublic'):
        SciFactView(tmp_path/'corpus.jsonl',tmp_path/'claims.jsonl')


def test_retrieval_uses_public_claim_and_returns_numbered_abstracts(view):
    assert view.retrieve(9,1)[0]['doc_id']=='11'
    assert view.document(11)['sentences'][0]=={'id':0,'text':'Alpha signal increases.'}
    assert set(view.claims['9'])=={'id','claim'}


def test_published_scorer_example_has_expected_counts_and_f1():
    gold={'evidence':{'11':[{'label':'SUPPORT','sentences':[0,1]}, {'label':'SUPPORT','sentences':[11]}],
                      '15':[{'label':'SUPPORT','sentences':[4]}]}}
    pred={'11':{'label':'SUPPORT','sentences':[1,11,13]},
          '16':{'label':'CONTRADICT','sentences':[18,20]}}
    counts=score_evidence(gold,pred,['11','16'])
    summary=summarize_scores([{'score':counts,'error':None}])
    assert summary['abstract_f1']==pytest.approx(.5)
    assert summary['sentence_f1']==pytest.approx(2/9)
    assert summary['correct_sentences']==1 and summary['gold_sentences']==4
    assert summary['exact_abstract_label_sets']==0


def test_complete_rationale_and_empty_evidence_are_separate_outcomes():
    gold={'evidence':{'11':[{'label':'SUPPORT','sentences':[0,1]}]}}
    wrong_rationale={'11':{'label':'SUPPORT','sentences':[0]}}
    score=score_evidence(gold,wrong_rationale,['11'])
    assert score['exact_abstract_label_set_match'] and not score['complete_abstract_success']
    empty=score_evidence({'evidence':{}},{},[])
    assert empty['empty_gold'] and empty['complete_abstract_success']
    summary=summarize_scores([{'score':empty,'error':{'type':'pipeline_failure'}}])
    assert summary['complete_abstract_successes']==0 and summary['correct_empty_outputs']==0


def test_prediction_contract_rejects_bad_references_instead_of_salvaging(view):
    docs=[view.document(11)]
    valid={'evidence':{'11':{'label':'SUPPORT','sentences':[0]}}}
    assert validate_evidence(valid,docs)==valid['evidence']
    for obj in ({'evidence':{'15':{'label':'SUPPORT','sentences':[0]}}},
                {'evidence':{'11':{'label':'REFUTES','sentences':[0]}}},
                {'evidence':{'11':{'label':'SUPPORT','sentences':[True]}}},
                {'evidence':{'11':{'label':'SUPPORT','sentences':[0,0]}}},
                {'evidence':{'11':{'label':'SUPPORT','sentences':[]}}}):
        with pytest.raises(ValueError): validate_evidence(obj,docs)


def test_direct_and_independent_worker_preflight_charge_every_call(view):
    budget={'max_calls':4,'max_tokens':24000,'max_tool_calls':8}
    direct=run_case(ScriptedModel([{'evidence':{'11':{'label':'SUPPORT','sentences':[0]}}}]),
                    view,9,'direct',197,budget,2)
    workers=run_case(ScriptedModel([{'label':'SUPPORT','sentences':[0]},
                                    {'label':'NOT_ENOUGH_INFO','sentences':[]}]),
                    view,9,'peer_union',197,budget,2)
    assert direct['error'] is None and workers['error'] is None
    assert direct['prediction']==workers['prediction']
    assert direct['ledger']['calls']==1 and workers['ledger']['calls']==2
    assert direct['tool_ledger']['online_calls']==workers['tool_ledger']['online_calls']==3
    assert all('cited_doc_ids' not in c['prompt'] for r in (direct,workers) for c in r['calls'])


def test_malformed_worker_output_retains_partial_trace_and_fails_the_episode(view):
    result=run_case(ScriptedModel([{'label':'SUPPORT','sentences':[0]},'not JSON']),view,9,'peer_union',197,
                    {'max_calls':4,'max_tokens':24000,'max_tool_calls':8},2)
    assert result['error'] and result['prediction']=={}
    assert len(result['reports'])==1 and result['ledger']['calls']==2
    assert result['calls'][-1]['text']=='not JSON'


def test_dataset_prepare_checks_archive_and_strips_labels(tmp_path,monkeypatch):
    files={'corpus.jsonl':json.dumps({'doc_id':11,'title':'A','abstract':['A.']})+'\n'}
    for split in ('train','dev','test'):
        files['claims_'+split+'.jsonl']=json.dumps({'id':9,'claim':'A','evidence':{'11':[{'label':'SUPPORT','sentences':[0]}]},
                                                 'cited_doc_ids':[11]})+'\n'
    buffer=io.BytesIO()
    with tarfile.open(fileobj=buffer,mode='w:gz') as archive:
        for name,text in files.items():
            data=text.encode(); member=tarfile.TarInfo('data/'+name);member.size=len(data)
            archive.addfile(member,io.BytesIO(data))
    raw=buffer.getvalue()
    monkeypatch.setattr('hiveflow.scifact.require_colab',lambda:None)
    monkeypatch.setattr('urllib.request.urlopen',lambda *a,**k:io.BytesIO(raw))
    manifest=prepare_scifact(tmp_path/'data','https://fixture.invalid',hashlib.sha256(raw).hexdigest(),len(raw))
    public=json.loads((tmp_path/'data/public_claims_train.jsonl').read_text())
    assert public=={'id':9,'claim':'A'} and manifest['counts']['corpus.jsonl']==1
    with pytest.raises(RuntimeError,match='mismatch'):
        prepare_scifact(tmp_path/'data','https://fixture.invalid','0'*64,len(raw))
