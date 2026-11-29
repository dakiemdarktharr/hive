"""Freeze blind WBU checkability labels, then report a descriptive gate.

Run ``init`` before opening reveal.json. Fill the template without consulting
gold answers, proposal correctness, or cached WBU labels. Run ``score`` only
after the completed review has been saved. This script does not establish that
the reviewer was independent or that the review was actually blind.
"""

from __future__ import annotations

import argparse
import hashlib
import json
from collections import Counter
from pathlib import Path


LABELS = {"yes", "no", "partial", "unclear"}
SUBSETS = ("math", "chem", "phy")
GROUPS = ("wbu", "no_wbu")
EXPECTED_PACKET_SHA256 = "324ff1839ea8d041c2733636f80f700bf7e563dfc35728284988219d5c4b621f"
EXPECTED_REVEAL_SHA256 = "2c4b1f33ae5e62dae964bf441af133d8c1c1cd64375376c9d27e00b46b5ef016"


def read_json(path: Path) -> tuple[dict, str]:
    raw = path.read_bytes()
    value = json.loads(raw)
    if not isinstance(value, dict):
        raise ValueError(f"{path} must contain a JSON object")
    return value, hashlib.sha256(raw).hexdigest()


def write_new(path: Path, value: dict) -> None:
    raw = (json.dumps(value, ensure_ascii=False, sort_keys=True, indent=2) + "\n").encode()
    with path.open("xb") as handle:
        handle.write(raw)


def packet_ids(packet: dict) -> set[str]:
    entries = packet.get("entries")
    if not isinstance(entries, list) or len(entries) != 12:
        raise ValueError("expected the frozen 12-entry packet")
    ids = [row.get("blind_id") for row in entries]
    if not all(isinstance(item, str) and len(item) == 16 for item in ids):
        raise ValueError("invalid blind_id")
    if len(set(ids)) != len(ids):
        raise ValueError("duplicate blind_id in packet")
    return set(ids)


def init(packet_path: Path, out: Path) -> None:
    packet, packet_hash = read_json(packet_path)
    if packet_hash != EXPECTED_PACKET_SHA256:
        raise ValueError(f"packet hash differs from frozen sample: {packet_hash}")
    packet_ids(packet)
    rows = [
        {
            "blind_id": row["blind_id"],
            "candidate_claim": "",
            "verifiable_from_problem_without_gold": "",
            "specific_executable_or_symbolic_check": "",
            "witness_or_check": "",
            "reason": "",
        }
        for row in packet["entries"]
    ]
    write_new(
        out,
        {
            "packet_sha256": packet_hash,
            "reviewer_kind": "assistant_preliminary",
            "review_protocol": "blind_to_reveal_and_reference_answer",
            "entries": rows,
        },
    )
    print(json.dumps({"template": str(out), "entries": len(rows), "packet_sha256": packet_hash}))


def validate_review(review: dict, packet_hash: str, expected_ids: set[str]) -> dict[str, dict]:
    if review.get("packet_sha256") != packet_hash:
        raise ValueError("review does not reference this packet hash")
    if review.get("review_protocol") != "blind_to_reveal_and_reference_answer":
        raise ValueError("review protocol must declare blinded inspection")
    if review.get("reviewer_kind") not in {"assistant_preliminary", "independent_human"}:
        raise ValueError("reviewer_kind must describe who supplied the labels")
    rows = review.get("entries")
    if not isinstance(rows, list) or len(rows) != len(expected_ids):
        raise ValueError("review must contain every packet entry once")
    indexed = {}
    for row in rows:
        if not isinstance(row, dict) or row.get("blind_id") in indexed:
            raise ValueError("invalid or duplicate review entry")
        blind_id = row.get("blind_id")
        if blind_id not in expected_ids:
            raise ValueError(f"unrecognized blind_id: {blind_id}")
        for field in ("verifiable_from_problem_without_gold", "specific_executable_or_symbolic_check"):
            if row.get(field) not in LABELS:
                raise ValueError(f"{blind_id}: {field} must be a completed label")
        for field in ("candidate_claim", "reason"):
            if not isinstance(row.get(field), str) or not row[field].strip():
                raise ValueError(f"{blind_id}: {field} must be nonempty")
        if row["specific_executable_or_symbolic_check"] == "yes":
            if not isinstance(row.get("witness_or_check"), str) or not row["witness_or_check"].strip():
                raise ValueError(f"{blind_id}: yes requires a concrete witness or check")
            if row["verifiable_from_problem_without_gold"] != "yes":
                raise ValueError(f"{blind_id}: a deterministic check must also be gold-free")
        indexed[blind_id] = row
    return indexed


def score(packet_path: Path, review_path: Path, reveal_path: Path, out: Path) -> None:
    packet, packet_hash = read_json(packet_path)
    if packet_hash != EXPECTED_PACKET_SHA256:
        raise ValueError(f"packet hash differs from frozen sample: {packet_hash}")
    expected_ids = packet_ids(packet)
    review, review_hash = read_json(review_path)
    indexed = validate_review(review, packet_hash, expected_ids)
    reveal, reveal_hash = read_json(reveal_path)
    if reveal_hash != EXPECTED_REVEAL_SHA256:
        raise ValueError(f"reveal hash differs from frozen sample: {reveal_hash}")
    if reveal.get("packet_sha256") != packet_hash:
        raise ValueError("reveal does not reference this packet hash")
    reveal_rows = reveal.get("entries")
    if not isinstance(reveal_rows, list) or len(reveal_rows) != 12:
        raise ValueError("invalid reveal length")
    if {row.get("blind_id") for row in reveal_rows} != expected_ids:
        raise ValueError("reveal IDs differ from packet IDs")

    counts = {group: {subset: Counter() for subset in SUBSETS} for group in GROUPS}
    for row in reveal_rows:
        group, subset = row.get("group"), row.get("subset")
        if group not in GROUPS or subset not in SUBSETS:
            raise ValueError("unexpected reveal stratum")
        item = indexed[row["blind_id"]]
        counts[group][subset][item["specific_executable_or_symbolic_check"]] += 1
    if any(sum(counts[group][subset].values()) != 2 for group in GROUPS for subset in SUBSETS):
        raise ValueError("expected two cases in each frozen stratum")

    yes_by_subject = {subset: counts["wbu"][subset]["yes"] for subset in SUBSETS}
    gate_pass = sum(yes_by_subject.values()) >= 4 and all(value >= 1 for value in yes_by_subject.values())
    summary = {
        "packet_sha256": packet_hash,
        "review_sha256": review_hash,
        "reveal_sha256": reveal_hash,
        "reviewer_kind": review["reviewer_kind"],
        "sample_design": "12 distinct problems; two per WBU/control x JEE subject; enriched by cached LOO outcomes",
        "counts_by_group_subject_and_check_label": {
            group: {subset: dict(counts[group][subset]) for subset in SUBSETS} for group in GROUPS
        },
        "wbu_yes_by_subject": yes_by_subject,
        "feasibility_gate_pass": gate_pass,
        "interpretation": "Feasibility gate only; no prevalence, causal method effect, live Qwen result, or novelty claim.",
        "blinding_limit": "A file hash does not prove review order, blindness, or independent annotation.",
    }
    write_new(out, summary)
    print(json.dumps(summary, sort_keys=True))


def main() -> None:
    parser = argparse.ArgumentParser()
    sub = parser.add_subparsers(dest="command", required=True)
    init_parser = sub.add_parser("init")
    init_parser.add_argument("--packet", type=Path, required=True)
    init_parser.add_argument("--out", type=Path, required=True)
    score_parser = sub.add_parser("score")
    score_parser.add_argument("--packet", type=Path, required=True)
    score_parser.add_argument("--review", type=Path, required=True)
    score_parser.add_argument("--reveal", type=Path, required=True)
    score_parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args()
    if args.command == "init":
        init(args.packet, args.out)
    else:
        score(args.packet, args.review, args.reveal, args.out)


if __name__ == "__main__":
    main()
