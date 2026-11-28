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
    process = sub.add_parser("process-smoke")
    process.add_argument("--config", default="configs/process-smoke.json")
    process.add_argument("--out", required=True)
    process.add_argument("--root", default=".")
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
        evaluation = env.evaluate()
        result = {"snapshot_replay": "passed", "evaluation": evaluation,
                  "status": "compatibility only; not solver quality or benchmark success"}
    print(json.dumps(result, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
