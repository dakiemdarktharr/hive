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
    config = json.loads((output / 'manifest.json').read_text())['config']
    benchmark = config.get('benchmark')
    rows = [json.loads(p.read_text()) for p in sorted((output / "results").glob("*.json"))]
    groups = defaultdict(list)
    paired = defaultdict(dict)
    for row in rows:
        check_policy = json.dumps(row.get("public_check_policy", {}), sort_keys=True)
        memory = row.get('memory_policy',config.get('memory_policy','shared_history'))
        groups[(row["topology"], row["method"], check_policy,memory)].append(row)
        # A task/seed/condition episode is the unit; model calls and steps are not replicates.
        paired[(row["topology"], row["family"], row["seed"], row["condition"], check_policy,memory)][row["method"]] = row
    summary = []
    for (topology, method, check_policy,memory), values in sorted(groups.items()):
        summary.append({"topology": topology, "method": method,'memory_policy':memory, "public_check_policy": json.loads(check_policy), "n": len(values),
            "successes": sum(v["evaluation"]["success"] for v in values),
            "errors": sum(bool(v.get("error")) for v in values),
            "input_tokens": sum(v.get("ledger", {}).get("input_tokens", 0) for v in values),
            "output_tokens": sum(v.get("ledger", {}).get("output_tokens", 0) for v in values),
            "cost_incomplete": any("input_tokens" not in v.get("ledger", {}) or v.get("ledger", {}).get("cost_incomplete", False) for v in values),
            "wall_seconds": sum(v.get("wall_seconds", 0) for v in values),
            'known_online_api_attempts':sum(v.get('tool_ledger',{}).get('online_calls',0) for v in values),
            'known_evaluation_api_attempts':sum(v.get('tool_ledger',{}).get('evaluation_calls',0) for v in values),
            'tool_cost_incomplete':any('tool_ledger' not in v or v['tool_ledger'].get('started_but_unfinished',0)>0 for v in values),
            'contrast_switches':sum(d['status']=='contrast_supports_change' for v in values for d in v.get('decisions',[])),
            'contrast_abstentions':sum(d['status'] in {'contrast_abstains','contrast_plan_or_budget_abstention'}
                                      for v in values for d in v.get('decisions',[])),
            'unchanged_candidate_pairs':sum(d['status']=='no_action_change' for v in values for d in v.get('decisions',[])),
            'probe_attempts':sum(len(d.get('evidence',{}).get('probes',[])) for v in values for d in v.get('decisions',[]))})
    contrasts = []
    for topology, check_policy,memory in sorted({(r["topology"], json.dumps(r.get("public_check_policy", {}), sort_keys=True),
                                                r.get('memory_policy',config.get('memory_policy','shared_history'))) for r in rows}):
        comparisons = [('rice',c) for c in ('single_agent','no_message','blind_share','public_gate','self_check','self_refine')]
        comparisons += [('cmt',c) for c in ('single_agent','no_message','blind_share','public_gate','self_check','self_refine',
                                          'rice','single_refute','cmt_self_pair','cmt_random','cmt_full_scan')]
        for treatment,control in comparisons:
            pairs = [(key, cell) for key, cell in paired.items()
                     if key[0] == topology and key[4] == check_policy and key[5]==memory and treatment in cell and control in cell]
            diffs = [int(c[treatment]["evaluation"]["success"]) - int(c[control]["evaluation"]["success"]) for _, c in pairs]
            cluster_diffs = defaultdict(list)
            for (key, cell), difference in zip(pairs, diffs):
                cluster = key[1] if benchmark == "appworld" else (key[1], key[2])
                cluster_diffs[cluster].append(difference)
            cluster_means = [sum(v)/len(v) for v in cluster_diffs.values()]
            contrasts.append({"topology": topology,'memory_policy':memory, "public_check_policy": json.loads(check_policy), "contrast": treatment+" minus " + control,
                "paired_n": len(diffs), "clusters": len(cluster_means), "delta": sum(diffs) / len(diffs) if diffs else None,
                "interval95": paired_interval(cluster_means) if audited["complete"] else None,
                "inference_status": "descriptive pilot; not a confirmatory test"})
    strata = defaultdict(list)
    for row in rows:
        strata[(row["topology"], row["method"], row["family"], row["condition"], json.dumps(row.get("public_check_policy", {}), sort_keys=True),
                row.get('memory_policy',config.get('memory_policy','shared_history')))].append(row)
    stratum_results = [{"topology": k[0], "method": k[1], "family": k[2], "condition": k[3],
                        "public_check_policy": json.loads(k[4]),'memory_policy':k[5], "n": len(v),
                        "successes": sum(r["evaluation"]["success"] for r in v),
                        "errors": sum(bool(r.get("error")) for r in v)} for k, v in sorted(strata.items())]
    data = {"audit": audited, "groups": summary, "strata": stratum_results, "contrasts": contrasts,
            'design':{'memory_policy':config.get('memory_policy','shared_history'),
                      'memory_policies':config.get('memory_policies',[config.get('memory_policy','shared_history')]),
                      'message_source':config.get('message_source','legacy_authored_donor'),
                      'budget':config['budget'],'contrast':config.get('contrast',{})},
            "limits": ["Authored diagnostic is not independent benchmark evidence",
                       "One model/single Colab VM cannot establish generality or end-to-end HA",
                       "Whole-state lease is an integrity mechanism, not a novel algorithm result"]}
    atomic_json(output / "report.json", data)
    lines = ["# Campaign report", "", "Status: descriptive development evidence.", "",
             "| Topology | Method | Memory | Public check | Success / runs | Errors | Input tokens | Output tokens |", "|---|---|---|---|---:|---:|---:|---:|"]
    for row in summary:
        marker = '*' if row['cost_incomplete'] else ''
        lines.append(f"| {row['topology']} | {row['method']} | {row['memory_policy']} | {row['public_check_policy']} | {row['successes']}/{row['n']} | {row['errors']} | {row['input_tokens']}{marker} | {row['output_tokens']}{marker} |")
    lines += ["", f"Scheduled {audited['scheduled']}; finished {audited['finished']}; pending {audited['pending']}.",
              "", "* Partial known cost only; missing usage is unknown, not zero.",
              "", "Strength: raw prompts, outputs, source/config hashes, and failed runs retained.",
              "Weakness: public checks can approve wrong actions; CMT predicate grounding is fallible; extra tests can cost more than they help.",
              "Paper readiness: insufficient. Next: external benchmark preflight, solver quality and budget-matched controls."]
    (output / "report.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    return data
