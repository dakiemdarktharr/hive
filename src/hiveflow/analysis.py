"""Run-level descriptive reports; incomplete campaigns never get confirmatory CIs."""
import json
import random
from collections import defaultdict
from pathlib import Path
from .study import audit
from .common import atomic_json


def paired_interval(differences, seed=712, samples=4000):
    if len(differences) < 20:
        return None
    rng = random.Random(seed)
    means = sorted(sum(rng.choices(differences, k=len(differences))) / len(differences)
                   for _ in range(samples))
    return [means[int(samples * .025)], means[int(samples * .975)]]


def report(output):
    output = Path(output)
    audited = audit(output)
    benchmark = json.loads((output / 'manifest.json').read_text())['config'].get('benchmark')
    rows = [json.loads(p.read_text()) for p in sorted((output / "results").glob("*.json"))]
    groups = defaultdict(list)
    paired = defaultdict(dict)
    for row in rows:
        check_policy = json.dumps(row.get("public_check_policy", {}), sort_keys=True)
        groups[(row["topology"], row["method"], check_policy)].append(row)
        # A task/seed/condition episode is the unit; model calls and steps are not replicates.
        paired[(row["topology"], row["family"], row["seed"], row["condition"], check_policy)][row["method"]] = row
    summary = []
    for (topology, method, check_policy), values in sorted(groups.items()):
        summary.append({"topology": topology, "method": method, "public_check_policy": json.loads(check_policy), "n": len(values),
            "successes": sum(v["evaluation"]["success"] for v in values),
            "errors": sum(bool(v.get("error")) for v in values),
            "input_tokens": sum(v.get("ledger", {}).get("input_tokens", 0) for v in values),
            "output_tokens": sum(v.get("ledger", {}).get("output_tokens", 0) for v in values),
            "cost_incomplete": any("input_tokens" not in v.get("ledger", {}) or v.get("ledger", {}).get("cost_incomplete", False) for v in values),
            "wall_seconds": sum(v.get("wall_seconds", 0) for v in values)})
    contrasts = []
    for topology, check_policy in sorted({(r["topology"], json.dumps(r.get("public_check_policy", {}), sort_keys=True)) for r in rows}):
        for control in ("single_agent", "no_message", "blind_share", "public_gate", "self_check", "self_refine"):
            pairs = [(key, cell) for key, cell in paired.items()
                     if key[0] == topology and key[4] == check_policy and "rice" in cell and control in cell]
            diffs = [int(c["rice"]["evaluation"]["success"]) - int(c[control]["evaluation"]["success"]) for _, c in pairs]
            cluster_diffs = defaultdict(list)
            for (key, cell), difference in zip(pairs, diffs):
                cluster = key[1] if benchmark == "appworld" else (key[1], key[2])
                cluster_diffs[cluster].append(difference)
            cluster_means = [sum(v)/len(v) for v in cluster_diffs.values()]
            contrasts.append({"topology": topology, "public_check_policy": json.loads(check_policy), "contrast": "rice minus " + control,
                "paired_n": len(diffs), "clusters": len(cluster_means), "delta": sum(diffs) / len(diffs) if diffs else None,
                "interval95": paired_interval(cluster_means) if audited["complete"] else None,
                "inference_status": "descriptive pilot; not a confirmatory test"})
    strata = defaultdict(list)
    for row in rows:
        strata[(row["topology"], row["method"], row["family"], row["condition"], json.dumps(row.get("public_check_policy", {}), sort_keys=True))].append(row)
    stratum_results = [{"topology": k[0], "method": k[1], "family": k[2], "condition": k[3],
                        "public_check_policy": json.loads(k[4]), "n": len(v),
                        "successes": sum(r["evaluation"]["success"] for r in v),
                        "errors": sum(bool(r.get("error")) for r in v)} for k, v in sorted(strata.items())]
    data = {"audit": audited, "groups": summary, "strata": stratum_results, "contrasts": contrasts,
            "limits": ["Authored diagnostic is not independent benchmark evidence",
                       "One model/single Colab VM cannot establish generality or end-to-end HA",
                       "Whole-state lease is an integrity mechanism, not a novel algorithm result"]}
    atomic_json(output / "report.json", data)
    lines = ["# Campaign report", "", "Status: descriptive development evidence.", "",
             "| Topology | Method | Public check | Success / runs | Errors | Input tokens | Output tokens |", "|---|---|---|---:|---:|---:|---:|"]
    for row in summary:
        marker = '*' if row['cost_incomplete'] else ''
        lines.append(f"| {row['topology']} | {row['method']} | {row['public_check_policy']} | {row['successes']}/{row['n']} | {row['errors']} | {row['input_tokens']}{marker} | {row['output_tokens']}{marker} |")
    lines += ["", f"Scheduled {audited['scheduled']}; finished {audited['finished']}; pending {audited['pending']}.",
              "", "* Partial known cost only; missing usage is unknown, not zero.",
              "", "Strength: raw prompts, outputs, source/config hashes, and failed runs retained.",
              "Weakness: public checks can approve semantically wrong actions; RICE can discard useful messages on ties.",
              "Paper readiness: insufficient. Next: external benchmark preflight, solver quality and budget-matched controls."]
    (output / "report.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    return data
