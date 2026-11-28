import hashlib
import json
from pathlib import Path
from .common import atomic_json, digest, require_colab, source_manifest
from .experiments import paired_handoff, revalidation_cells
from .model import TransformersModel
from .study import verify_freeze
from .tasks import Diagnostic


def run_handoff(root, campaign, output, max_cases=1, altered_file=None):
    require_colab()
    campaign, output = Path(campaign), Path(output)
    if output.exists():
        raise FileExistsError("Keep every attempt; choose a fresh output directory")
    manifest = json.loads((campaign / "manifest.json").read_text())
    verify_freeze(manifest)
    alterations = json.loads(Path(altered_file).read_text()) if altered_file else {}
    # Choose by frozen schedule order, never by success/failure or estimated effect.
    selected = manifest["schedule"][:max_cases]
    frozen = {"source_manifest": manifest["freeze_hash"], "sources": source_manifest(root),
              "selected": selected, "alterations": alterations, "stage": "development",
              "config": manifest["config"], "source_results": {}}
    for row in selected:
        path = campaign / "results" / f"{row['run_id']}.json"
        frozen["source_results"][row["run_id"]] = hashlib.sha256(path.read_bytes()).hexdigest()
    frozen["hash"] = digest(frozen)
    atomic_json(output / "manifest.json", frozen)
    model = TransformersModel(manifest["config"]["model"])
    atomic_json(output / "model.json", model.metadata())
    for row in selected:
        source = json.loads((campaign / "results" / f"{row['run_id']}.json").read_text())
        try:
            # No valid capsule means a retained integration failure, not a replacement case.
            capsule = source["decisions"][0]
            if manifest["config"].get("benchmark") == "appworld":
                from .appworld import AppWorldEnvironment
                factory = lambda: AppWorldEnvironment(row["family"], row["seed"])
            else:
                factory = lambda: Diagnostic(row["family"], row["seed"], row["condition"])
            result = paired_handoff(model, factory, capsule, row["seed"], manifest["config"]["budget"],
                altered_message=alterations.get(row["run_id"]),
                progress=lambda event: atomic_json(output / "active" / f"{row['run_id']}.json", event))
        except Exception as exc:
            result = {"error": {"type": type(exc).__name__, "message": str(exc)}, "results": []}
        atomic_json(output / "results" / f"{row['run_id']}.json", {**result, "source_run_id": row["run_id"], "freeze_hash": frozen["hash"]})
    return {"selected": len(selected), "saved": len(list((output / "results").glob('*.json'))),
            "status": "development handoff evidence; inspect failures and every variant before analysis"}


def run_revalidation(output, seed=17, count=12):
    require_colab()
    output = Path(output)
    if output.exists():
        raise FileExistsError("Keep previous revalidation evidence")
    data = revalidation_cells(seed, count)
    data["seed"], data["count"] = seed, count
    atomic_json(output, data)
    return {"cells": len(data["cells"]), "false_allows": sum(c["false_allow"] for c in data["cells"]),
            "note": "Aggregate includes intentionally unchecked/abort controls; report per strategy"}
