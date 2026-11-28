import hashlib
import io
import json
import tarfile

import pytest

from hiveflow.model import ScriptedModel
from hiveflow.scifact import SciFactView, prepare_scifact, score_evidence, summarize_scores, validate_evidence, validate_predictions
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
    first={'doc_id':'11','label':'SUPPORT','sentences':[0]}
    second={'doc_id':'15','label':'NOT_ENOUGH_INFO','sentences':[]}
    direct=run_case(ScriptedModel([{'predictions':[first,second]}]),
                    view,9,'direct',197,budget,2)
    workers=run_case(ScriptedModel([{'predictions':[first]}, {'predictions':[second]}]),
                    view,9,'peer_union',197,budget,2)
    assert direct['error'] is None and workers['error'] is None
    assert direct['prediction']==workers['prediction']
    assert direct['ledger']['calls']==1 and workers['ledger']['calls']==2
    assert direct['tool_ledger']['online_calls']==workers['tool_ledger']['online_calls']==3
    assert all('cited_doc_ids' not in c['prompt'] for r in (direct,workers) for c in r['calls'])


def test_malformed_worker_output_retains_partial_trace_and_fails_the_episode(view):
    result=run_case(ScriptedModel([{'predictions':[{'doc_id':'11','label':'SUPPORT','sentences':[0]}]},'not JSON']),view,9,'peer_union',197,
                    {'max_calls':2,'max_tokens':24000,'max_tool_calls':8},2)
    assert result['error'] and result['prediction']=={}
    assert len(result['reports'])==1 and result['ledger']['calls']==2
    assert result['calls'][-1]['text']=='not JSON'
    assert result['protocol_events'][0]['kind']=='schema_repair'


def test_shared_output_contract_covers_each_document_once(view):
    docs=[view.document(11),view.document(15)]
    first={'doc_id':11,'label':'SUPPORT','sentences':[0]}
    second={'doc_id':'15','label':'NOT_ENOUGH_INFO','sentences':[]}
    assert validate_predictions({'predictions':[first,second]},docs)=={'11':{'label':'SUPPORT','sentences':[0]}}
    for obj in ({}, {'predictions':[first]}, {'predictions':[first,first]},
                {'predictions':[first,{**second,'sentences':[0]}]}):
        with pytest.raises(ValueError): validate_predictions(obj,docs)


def test_format_repair_is_shared_and_charged_without_gold(view):
    first={'doc_id':'11','label':'SUPPORT','sentences':[0]}
    second={'doc_id':'15','label':'NOT_ENOUGH_INFO','sentences':[]}
    budget={'max_calls':4,'max_tokens':24000,'max_tool_calls':8}
    direct=run_case(ScriptedModel([{}, {'predictions':[first,second]}]),view,9,'direct',197,budget,2)
    workers=run_case(ScriptedModel([{}, {'predictions':[first]}, {'predictions':[second]}]),
                      view,9,'peer_union',197,budget,2)
    assert direct['prediction']==workers['prediction']
    assert direct['error'] is None and workers['error'] is None
    assert direct['ledger']['calls']==2 and workers['ledger']['calls']==3
    assert len(direct['protocol_events'])==len(workers['protocol_events'])==1
    assert 'CONTRACT ERROR' in direct['calls'][1]['prompt']


def test_direct_self_refinement_is_charged_and_can_revise_a_valid_prediction(view):
    first={'doc_id':'11','label':'CONTRADICT','sentences':[0]}
    second={'doc_id':'15','label':'NOT_ENOUGH_INFO','sentences':[]}
    result=run_case(ScriptedModel([{'predictions':[first,second]},
                                   {'predictions':[{**first,'label':'SUPPORT'},second]}]),
                    view,9,'direct_refine',197,{'max_calls':4,'max_tokens':24000,'max_tool_calls':8},2)
    assert result['error'] is None and result['prediction']['11']['label']=='SUPPORT'
    assert result['ledger']['calls']==2
    assert 'PREVIOUS PREDICTIONS' in result['calls'][1]['prompt']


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


def test_full_context_vote_is_charged_and_does_not_salvage_a_budget_cutoff(view):
    support={'doc_id':'11','label':'SUPPORT','sentences':[0]}
    irrelevant={'doc_id':'15','label':'NOT_ENOUGH_INFO','sentences':[]}
    samples=[{'predictions':[{**support,'label':'CONTRADICT'},irrelevant]},
             {'predictions':[support,irrelevant]},{'predictions':[support,irrelevant]}]
    result=run_case(ScriptedModel(samples),view,9,'direct_vote',197,
                    {'max_calls':4,'max_tokens':24000,'max_tool_calls':8},2)
    assert result['error'] is None and result['prediction']=={'11':{'label':'SUPPORT','sentences':[0]}}
    assert result['ledger']['calls']==3 and len(result['voter_predictions'])==3
    assert len({c['prompt'] for c in result['calls']})==1
    cutoff=run_case(ScriptedModel(samples),view,9,'direct_vote',197,
                    {'max_calls':2,'max_tokens':24000,'max_tool_calls':8},2)
    assert cutoff['error'] and cutoff['prediction']=={} and len(cutoff['voter_predictions'])==2
    assert cutoff['ledger']['calls']==2


def test_response_panel_freezes_training_ids_and_rejects_confirmation_or_excess(tmp_path,monkeypatch):
    import hiveflow.scifact_preflight as module
    config={'stage':'development_response_panel','split':'train','confirmation_eligible':False,
            'methods':['direct','direct_refine','direct_vote','peer_union'],'case_count':32,
            'output_contract':'per_document_predictions_v2','schema_repair_attempts':1,
            'seeds':[197],'exclude_public_example_ids':[3,52,84,123,263],
            'exclude_prior_development_ids':[41,199,244,562,927,1386],
            'selection_seed':20261129,'schedule_seed':20261130,
            'data_url':'https://fixture.invalid','data_sha256':'0'*64,'data_bytes':1}
    path=tmp_path/'config.json'
    monkeypatch.setattr(module,'require_colab',lambda:None)
    monkeypatch.setattr(module,'prepare_scifact',lambda *a:{'hashes':{},'counts':{'claims_train.jsonl':100}})
    class PublicView:
        def __init__(self,*a):
            self.claims={str(i):{'id':i,'claim':'Public fixture'} for i in range(1,101)}
    monkeypatch.setattr(module,'SciFactView',PublicView)
    monkeypatch.setattr(module,'source_manifest',lambda *a:{'config.json':'fixture'})
    monkeypatch.setattr(module.subprocess,'check_output',lambda *a,**k:'b'*40)
    path.write_text(json.dumps(config))
    plan=module.prepare_plan(tmp_path,'config.json',tmp_path/'data',tmp_path/'plan',panel=True)
    assert len(plan['schedule'])==128
    ids={r['claim_id'] for r in plan['schedule']}
    assert len(ids)==32 and not ids&set(config['exclude_public_example_ids']+config['exclude_prior_development_ids'])
    assert plan['source']=='b'*40 and plan['hash']
    for mutation in ({'confirmation_eligible':True},{'case_count':33},{'split':'dev'},{'seeds':[197,198]}):
        path.write_text(json.dumps({**config,**mutation}))
        with pytest.raises(ValueError):
            module.prepare_plan(tmp_path,'config.json',tmp_path/'data',tmp_path/'unused',panel=True)
