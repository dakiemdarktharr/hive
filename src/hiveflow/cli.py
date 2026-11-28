import argparse
import json
from pathlib import Path
from .common import require_colab


def main():
    parser = argparse.ArgumentParser()
    sub = parser.add_subparsers(dest="command", required=True)
    frozen = sub.add_parser("freeze")
    frozen.add_argument("--config", required=True)
    frozen.add_argument("--out", required=True)
    frozen.add_argument("--root", default=".")
    run = sub.add_parser("run")
    run.add_argument("--freeze", required=True)
    run.add_argument("--out", required=True)
    run.add_argument("--root", default=".")
    run.add_argument("--limit", type=int)
    for name in ("audit", "report"):
        item = sub.add_parser(name)
        item.add_argument("--out", required=True)
    preflight = sub.add_parser("appworld-preflight")
    preflight.add_argument("--task", required=True)
    preflight.add_argument("--out")
    process = sub.add_parser("process-smoke")
    process.add_argument("--config", default="configs/process-smoke.json")
    process.add_argument("--out", required=True)
    process.add_argument("--root", default=".")
    handoff = sub.add_parser("handoff")
    handoff.add_argument("--campaign", required=True)
    handoff.add_argument("--out", required=True)
    handoff.add_argument("--root", default=".")
    handoff.add_argument("--max-cases", type=int, default=1)
    handoff.add_argument("--alterations")
    revalidation = sub.add_parser("revalidation")
    revalidation.add_argument("--out", required=True)
    revalidation.add_argument("--seed", type=int, default=17)
    revalidation.add_argument("--count", type=int, default=12)
    sanity = sub.add_parser('contrast-sanity')
    sanity.add_argument('--config',default='configs/cmt-smoke.json')
    sanity.add_argument('--out',required=True)
    sanity.add_argument('--root',default='.')
    scifact_prepare=sub.add_parser('scifact-prepare')
    scifact_prepare.add_argument('--config',default='configs/scifact-preflight.json')
    scifact_prepare.add_argument('--data',required=True)
    scifact_prepare.add_argument('--out',required=True)
    scifact_prepare.add_argument('--root',default='.')
    scifact_panel=sub.add_parser('scifact-panel-prepare')
    scifact_panel.add_argument('--config',default='configs/scifact-response-panel.json')
    scifact_panel.add_argument('--data',required=True)
    scifact_panel.add_argument('--out',required=True)
    scifact_panel.add_argument('--root',default='.')
    scifact_pruning=sub.add_parser('scifact-pruning-prepare')
    scifact_pruning.add_argument('--config',default='configs/scifact-pruning-native-pilot.json')
    scifact_pruning.add_argument('--data',required=True)
    scifact_pruning.add_argument('--out',required=True)
    scifact_pruning.add_argument('--root',default='.')
    scifact_run=sub.add_parser('scifact-preflight')
    scifact_run.add_argument('--data',required=True)
    scifact_run.add_argument('--out',required=True)
    scifact_run.add_argument('--readiness',required=True)
    scifact_run.add_argument('--root',default='.')
    diagnostics_run=sub.add_parser('evidence-diagnose')
    diagnostics_run.add_argument('--config',default='configs/evidence-diagnostics.json')
    diagnostics_run.add_argument('--out',required=True)
    diagnostics_run.add_argument('--readiness',required=True)
    diagnostics_run.add_argument('--root',default='.')
    args = parser.parse_args()
    if args.command == "freeze":
        from .study import freeze
        result = freeze(args.root, args.config, args.out)
    elif args.command == "run":
        from .study import run as run_study
        result = run_study(args.root, args.freeze, args.out, args.limit)
    elif args.command == "audit":
        from .study import audit
        result = audit(args.out)
    elif args.command == "report":
        from .analysis import report
        result = report(args.out)
    elif args.command == "process-smoke":
        from .process_lab import run_process_smoke
        result = run_process_smoke(args.root, args.out, args.config)
    elif args.command == "handoff":
        from .secondary_studies import run_handoff
        result = run_handoff(args.root, args.campaign, args.out, args.max_cases, args.alterations)
    elif args.command == "revalidation":
        from .secondary_studies import run_revalidation
        result = run_revalidation(args.out, args.seed, args.count)
    elif args.command == 'contrast-sanity':
        from .sanity import contrast_sanity
        result = contrast_sanity(args.root,args.config,args.out)
    elif args.command in {'scifact-prepare','scifact-panel-prepare','scifact-pruning-prepare'}:
        from .scifact_preflight import prepare_plan
        manifest=prepare_plan(args.root,args.config,args.data,args.out,panel=args.command=='scifact-panel-prepare',
                              pruning=args.command=='scifact-pruning-prepare')
        result={'hash':manifest['hash'],'source':manifest['source'],
                'scheduled':len(manifest['schedule']),'data_counts':manifest['data']['counts'],
                'scope':manifest['scope']}
    elif args.command == 'scifact-preflight':
        from .scifact_preflight import run_preflight
        result=run_preflight(args.root,args.out,args.data,args.readiness)
    elif args.command == 'evidence-diagnose':
        from .evidence_diagnostics import run_diagnostics
        result=run_diagnostics(args.root,args.config,args.out,args.readiness)
    else:
        require_colab()
        from .appworld import AppWorldEnvironment
        env = AppWorldEnvironment(args.task, 17)
        state = env.snapshot()
        action = {"app": "api_docs", "api": "show_app_descriptions", "arguments": {}}
        preview = env.preview(state, action)
        live = env.step(action, state)
        if preview != live or not preview["valid"]:
            raise RuntimeError("AppWorld replay/public-check preflight failed")
        state = env.snapshot()
        get_probe = env.probe(state,action)
        if get_probe.get('valid') is not True or get_probe.get('data_available') is not True:
            raise RuntimeError('AppWorld documented-GET probe failed')
        if env.snapshot()!=state: raise RuntimeError('AppWorld probe changed live state')
        write_probe = env.probe(state,{'app':'supervisor','api':'complete_task','arguments':{}})
        if write_probe.get('valid') is not False or env.snapshot()!=state:
            raise RuntimeError('AppWorld mutating probe was not rejected')
        # Exercise error handling and a completion marker through the same adapter.
        # This still does not validate arbitrary app mutations or solve the task.
        state = env.snapshot()
        bad = env.preview(state, {'app':'hiveflow_missing_app','api':'missing_api','arguments':{}})
        if bad['valid'] is not False or env.snapshot() != state:
            raise RuntimeError('AppWorld error/isolation contract failed')
        complete = {'app':'supervisor','api':'complete_task','arguments':{}}
        preview_complete = env.preview(state, complete)
        if env.snapshot() != state:
            raise RuntimeError('AppWorld completion preview mutated live state')
        live_complete = env.step(complete, state)
        if preview_complete != live_complete or not live_complete['valid'] or not env.done:
            raise RuntimeError('AppWorld completion replay contract failed')
        evaluation = env.evaluate()
        result = {"snapshot_replay": "passed", "evaluation": evaluation,
                  "adapter": "AppWorld", "task_id": args.task,
                  "capabilities": {'discovery_replay':True, 'error_isolation':True,
                                   'completion_marker_replay':True,'structured_tool_output':True,
                                   'documented_get_probe':True,'mutating_probe_rejected':True},
                  "unvalidated": ['arbitrary app writes', 'long trajectories', 'LLM solver quality'],
                  "status": "compatibility only; not solver quality or benchmark success"}
        if args.out:
            from .common import atomic_json, digest
            import hashlib, inspect
            result['adapter_sha256'] = hashlib.sha256(Path(inspect.getfile(AppWorldEnvironment)).read_bytes()).hexdigest()
            result['hash'] = digest(result)
            atomic_json(args.out, result)
    print(json.dumps(result, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
