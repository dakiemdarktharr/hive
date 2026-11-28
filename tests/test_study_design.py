import copy
import json
from pathlib import Path
import pytest
from hiveflow.common import digest
from hiveflow.study import validate_config
from hiveflow.analysis import report


def test_unused_natural_stale_labels_are_rejected_before_model_loading():
    config = json.loads((Path(__file__).parents[1]/'configs/solver-smoke.json').read_text())
    config.update(conditions=['stale'],message_source='observed_history')
    with pytest.raises(ValueError,match='no natural perturbation'):
        validate_config(config)


def test_memory_conditions_are_never_pooled_in_paired_contrasts(tmp_path):
    rows, results = [], []
    for memory in ('peer_local','shared_history'):
        for method in ('rice','cmt'):
            row = {'seed':17,'family':'inventory','condition':'ordinary','method':method,'topology':'peer_pull',
                   'memory_policy':memory,'public_check_policy':{'mode':'identity','rate':0}}
            row['run_id'] = digest(row)[:20]; rows.append(row)
            success = (method=='cmt') == (memory=='peer_local')
            results.append({**row,'evaluation':{'success':success},'error':None,
                            'ledger':{'input_tokens':1,'output_tokens':1}})
    config = {'benchmark':'diagnostic','budget':{'max_steps':4,'max_calls':18,'max_tokens':64000},
              'memory_policies':['peer_local','shared_history']}
    manifest = {'config':config,'schedule':rows,'sources':{}}
    manifest['freeze_hash'] = digest(manifest)
    (tmp_path/'manifest.json').write_text(json.dumps(manifest))
    (tmp_path/'results').mkdir()
    for result in results:
        result['freeze_hash']=manifest['freeze_hash']
        (tmp_path/'results'/f"{result['run_id']}.json").write_text(json.dumps(result))
    data = report(tmp_path)
    contrasts = {c['memory_policy']:c for c in data['contrasts'] if c['contrast']=='cmt minus rice'}
    assert contrasts['peer_local']['delta']==1
    assert contrasts['shared_history']['delta']==-1
    assert all(c['interval95'] is None for c in contrasts.values())
    assert len(data['groups'])==4 and all(g['tool_cost_incomplete'] for g in data['groups'])
