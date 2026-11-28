"""Analyze already scored evidence, never run inference or an evaluator."""
import argparse
import json
from pathlib import Path
import subprocess

from hiveflow.response_panel import analyze_panel


if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('--raw-dir',required=True)
    parser.add_argument('--out',required=True)
    args=parser.parse_args()
    source=subprocess.check_output(['git','rev-parse','HEAD'],cwd=Path(__file__).resolve().parents[1],text=True).strip()
    result=analyze_panel(args.raw_dir,args.out,analysis_source=source)
    print(json.dumps({k:result[k] for k in ('task_blocks','scheduled_episodes','complete_abstract_successes',
                                          'oracle_successes','oracle_gap_to_best_fixed_count','no_correct_candidate_tasks',
                                          'empty_evidence_zero_call_successes','oracle_with_empty_evidence_successes',
                                          'oracle_gap_including_empty_count')},indent=2))
