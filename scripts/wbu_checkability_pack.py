"""Make a blind, development-only checkability packet from pinned WBU data.

This is a feasibility audit, not a HiveFlow model evaluation or training set.
The released leave-one-out outcomes are used only to stratify the audit packet.
"""

from __future__ import annotations

import argparse
import hashlib
import io
import json
import urllib.request
from pathlib import Path

import pandas as pd


DATASET = "AgentsSci/AAAI_Wrong-but-Useful"
REVISION = "04a8aa45d4f77bef5bb9b7f4f19a2d42f04ae783"
SALT = "hiveflow-wbu-checkability-v0-20261129"
FILES = {
    "hypotheses": (
        "data/hypotheses/benchmark_id=jeebench/actor_model_id=gemma_4_31b/"
        "protocol_id=dhd/part-00000.parquet",
        "a04ce78acbbd540e650727880afc94594f4b122ef51068fb296e47f50e9057f6",
    ),
    "problems": (
        "data/problems/benchmark_id=jeebench/part-00000.parquet",
        "70d59b8a53f7db08e3c54141bb3c632c2cc76bfed37dd71ed6fd788fb0667cf8",
    ),
    "credit": (
        "data/labels/interventional_credit/benchmark_id=jeebench/"
        "actor_model_id=gemma_4_31b/protocol_id=dhd/part-00000.parquet",
        "71f03fd08103372a0cb1399566e1f1523c4f973052ad64d909d9f3b8ad286e15",
    ),
}


def digest(value: str) -> str:
    return hashlib.sha256((SALT + "|" + value).encode()).hexdigest()


def load_table(name: str) -> pd.DataFrame:
    relpath, expected = FILES[name]
    url = f"https://huggingface.co/datasets/{DATASET}/resolve/{REVISION}/{relpath}"
    with urllib.request.urlopen(url, timeout=90) as response:
        raw = response.read()
    actual = hashlib.sha256(raw).hexdigest()
    if actual != expected:
        raise ValueError(f"{name}: source hash changed: {actual}")
    return pd.read_parquet(io.BytesIO(raw))


def write_json(path: Path, data: dict) -> str:
    raw = (json.dumps(data, ensure_ascii=False, sort_keys=True, indent=2) + "\n").encode()
    path.write_bytes(raw)
    return hashlib.sha256(raw).hexdigest()


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args()
    out = args.out
    if out.exists():
        raise FileExistsError(out)

    hypotheses = load_table("hypotheses")
    problems = load_table("problems")
    credit = load_table("credit")
    assert len(hypotheses) == 2575 and len(problems) == 515
    assert hypotheses.hypothesis_uid.is_unique and problems.problem_uid.is_unique

    loo = credit.loc[
        (credit.credit_method == "leave_one_out_marginal_effect")
        & (credit.paper_analysis_eligible == True)  # noqa: E712
    ]
    useful = loo.loc[loo.wrong_but_useful == True]  # noqa: E712
    useful_hypotheses = set(useful.hypothesis_uid)
    useful_problems = set(useful.problem_uid)
    wrong = hypotheses.loc[
        (hypotheses.proposal_correctness == 0)
        & (hypotheses.paper_analysis_eligible == True)  # noqa: E712
    ].copy()
    wrong = wrong.merge(problems[["problem_uid", "subset", "problem_text"]], on="problem_uid", validate="many_to_one")
    assert set(useful_hypotheses).issubset(set(wrong.hypothesis_uid))

    selected = []
    for subset in ("math", "chem", "phy"):
        for group in ("wbu", "no_wbu"):
            pool = wrong.loc[wrong.subset == subset]
            if group == "wbu":
                pool = pool.loc[pool.hypothesis_uid.isin(useful_hypotheses)]
            else:
                # Exclude the whole problem to prevent a WBU sibling in this control.
                pool = pool.loc[~pool.problem_uid.isin(useful_problems)]
            pool = pool.assign(sort_key=pool.apply(lambda row: digest(row.problem_uid + "|" + row.hypothesis_uid), axis=1))
            pool = pool.sort_values("sort_key")
            picked = pool.drop_duplicates("problem_uid").head(2)
            if len(picked) != 2:
                raise ValueError(f"insufficient {subset}/{group} candidates")
            for row in picked.to_dict(orient="records"):
                selected.append((group, row))
    assert len(selected) == 12
    assert len({row["problem_uid"] for _, row in selected}) == 12

    entries = []
    reveal = []
    for group, row in selected:
        blind_id = digest(row["hypothesis_uid"])[:16]
        entries.append({
            "blind_id": blind_id,
            "problem_text": row["problem_text"],
            "key_idea": row["key_idea"],
            "critical_assumption": row["critical_assumption"],
            "reasoning_direction": row["reasoning_direction"],
            "what_to_check": row["what_to_check"],
        })
        reveal.append({
            "blind_id": blind_id,
            "group": group,
            "problem_uid": row["problem_uid"],
            "hypothesis_uid": row["hypothesis_uid"],
            "subset": row["subset"],
        })
    entries.sort(key=lambda row: digest(row["blind_id"]))
    reveal.sort(key=lambda row: row["blind_id"])

    out.mkdir(parents=True)
    packet = {
        "purpose": "manual feasibility of independently checkable process fragments; no model effect claim",
        "blinding": "outcome and proposed-answer correctness omitted; groups selected by released LOO labels",
        "source_revision": REVISION,
        "sample_salt": SALT,
        "review_fields": ["verifiable_from_problem_without_gold", "specific_executable_or_symbolic_check", "reason"],
        "review_labels": ["yes", "no", "partial", "unclear"],
        "entries": entries,
    }
    packet_hash = write_json(out / "blind_packet.json", packet)
    reveal_hash = write_json(out / "reveal.json", {"packet_sha256": packet_hash, "entries": reveal})
    summary = {
        "source_revision": REVISION,
        "file_sha256": {name: source_hash for name, (_, source_hash) in FILES.items()},
        "source_rows": {"hypotheses": len(hypotheses), "problems": len(problems), "credit": len(credit)},
        "eligible_loo_events": len(loo),
        "wbu_events": len(useful),
        "wbu_unique_hypotheses": len(useful_hypotheses),
        "wbu_unique_problems": len(useful_problems),
        "wrong_eligible_hypotheses": len(wrong),
        "audit_entries": len(entries),
        "packet_sha256": packet_hash,
        "reveal_sha256": reveal_hash,
        "limitation": "Cached Gemma-4-31B LOO labels; no prospective Qwen result, independent reviewer, or prevalence estimate.",
    }
    write_json(out / "summary.json", summary)
    print(json.dumps(summary, sort_keys=True))


if __name__ == "__main__":
    main()
