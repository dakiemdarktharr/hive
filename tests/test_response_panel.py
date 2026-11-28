import json
import pytest

from hiveflow.common import digest
from hiveflow.response_panel import METHODS, analyze_panel, encode_public_packet


def test_online_packet_features_do_not_accept_offline_quality_or_future_equalities():
    packet={'prediction':{},'error':None}
    assert encode_public_packet(packet)=={'category':'EMPTY','equal_to_observed':[]}
    assert encode_public_packet(packet,[packet])['equal_to_observed']==[0]
    failure={'prediction':{},'error':{'type':'ValueError'}}
    assert encode_public_packet(packet,[failure])['equal_to_observed']==[]
    assert encode_public_packet(failure,[packet])=={'category':'INVALID','equal_to_observed':[]}
    for hidden in ('quality_mask','score','full_panel_equality'):
        with pytest.raises(ValueError,match='public packet'):
            encode_public_packet({**packet,hidden:0})
    with pytest.raises(ValueError,match='native public prediction'):
        encode_public_packet({'prediction':{'11':{'label':'SUPPORT','sentences':[0],'quality':True}},'error':None})


@pytest.fixture
def capture(tmp_path):
    root=tmp_path/'raw'
    p=root/'scifact-plan'
    (p/'scored').mkdir(parents=True)
    config={'stage':'development_response_panel','split':'train','confirmation_eligible':False,
            'methods':list(METHODS),'seeds':[197],'case_count':2,'model':{'id':'fixture'}}
    schedule=[{'run_id':str(i)+'-'+m,'claim_id':i,'method':m,'seed':197} for i in (10,20) for m in METHODS]
    manifest={'config':config,'source':'a'*40,'schedule':schedule}
    manifest['hash']=digest(manifest)
    (p/'manifest.json').write_text(json.dumps(manifest))
    (p/'summary.json').write_text(json.dumps({'freeze_hash':manifest['hash'],'completed':8,'scheduled':8,'methods':{}}))
    for item in schedule:
        error={'type':'ValueError'} if item['claim_id']==10 and item['method']=='direct' else None
        # Failed direct's empty fallback deliberately has scorer success=True.
        complete=item['claim_id']==10 or item['method']=='peer_union'
        prediction={'11':{'label':'SUPPORT','sentences':[0]}} if item['claim_id']==20 and item['method']=='peer_union' else {}
        row={**item,'freeze_hash':manifest['hash'],'prediction':prediction,'error':error,
             'score':{'complete_abstract_success':complete,'empty_gold':item['claim_id']==10},'ledger':{'calls':1,'input_tokens':9,'output_tokens':1},
             'tool_ledger':{'online_calls':4}}
        (p/'scored'/(item['run_id']+'.json')).write_text(json.dumps(row))
    return root


def test_panel_quality_excludes_error_fallback_and_keeps_oracle_separate(capture,tmp_path):
    report=analyze_panel(capture,tmp_path/'analysis',analysis_source='b'*40)
    assert report['task_blocks']==2 and report['scheduled_episodes']==8
    assert report['complete_abstract_successes']=={'direct':0,'direct_refine':1,'direct_vote':1,'peer_union':2}
    assert report['oracle_successes']==2 and report['oracle_gap_to_best_fixed_count']==0
    panels=[json.loads(l) for l in (tmp_path/'analysis/offline-training-panels.jsonl').read_text().splitlines()]
    assert panels[0]['quality_mask']==14 and panels[1]['quality_mask']==8
    assert panels[0]['full_panel_equality'][0][1] is None
    assert all(p['scope']=='OFFLINE_CALIBRATION_ONLY' for p in panels)


def test_panel_analysis_rejects_partial_capture_instead_of_dropping_a_row(capture,tmp_path):
    rows=list((capture/'scifact-plan/scored').glob('*.json'))
    # Test fixture only; this does not touch retained research data.
    rows[0].rename(rows[0].with_suffix('.missing'))
    with pytest.raises(ValueError,match='all and only scheduled'):
        analyze_panel(capture,tmp_path/'analysis',analysis_source='b'*40)


def test_panel_analysis_rejects_inconsistent_scores_for_identical_valid_outputs(capture,tmp_path):
    p=capture/'scifact-plan/scored/20-direct.json'
    row=json.loads(p.read_text())
    row['prediction']={'11':{'label':'SUPPORT','sentences':[0]}}  # Same as successful peer, inconsistent score.
    p.write_text(json.dumps(row))
    with pytest.raises(ValueError,match='inconsistent recorded quality'):
        analyze_panel(capture,tmp_path/'analysis',analysis_source='b'*40)


def test_zero_call_empty_evidence_baseline_is_separate_from_failed_model_outputs(capture,tmp_path):
    for method in ('direct_refine','direct_vote','peer_union'):
        p=capture/('scifact-plan/scored/10-'+method+'.json')
        row=json.loads(p.read_text())
        row['prediction']={'11':{'label':'SUPPORT','sentences':[0]}}
        row['score']['complete_abstract_success']=False
        p.write_text(json.dumps(row))
    report=analyze_panel(capture,tmp_path/'analysis',analysis_source='b'*40)
    assert report['oracle_successes']==1 and report['no_correct_candidate_tasks']==1
    assert report['empty_evidence_zero_call_successes']==1 and report['empty_evidence_native_f1']==0
    assert report['oracle_with_empty_evidence_successes']==2
    assert report['best_fixed_including_empty_successes']==1 and report['oracle_gap_including_empty_count']==1
