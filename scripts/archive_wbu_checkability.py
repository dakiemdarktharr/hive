"""Copy the pinned WBU audit to the authorized Colab Google Drive folder.

Run inside Colab after ``drive.mount('/content/drive')``. This script only
reads and copies the frozen development audit; it never replaces existing
Drive files. The source packet contains third-party benchmark text and stays
in the user's private Drive, not the public GitHub repository.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import shutil
from pathlib import Path


DRIVE_ROOT = Path("/content/drive/MyDrive/HiveFlow")
PACKET_HASH = "324ff1839ea8d041c2733636f80f700bf7e563dfc35728284988219d5c4b621f"
REVEAL_HASH = "2c4b1f33ae5e62dae964bf441af133d8c1c1cd64375376c9d27e00b46b5ef016"
PACKET_FILES = {
    "packet/blind_packet.json": "blind_packet.json",
    "packet/summary.json": "summary.json",
    "sealed/reveal.json": "reveal.json",
}
REVIEW_FILES = {
    "review/blind_review.json": "blind_review.json",
    "review/checkability_score.json": "checkability_score.json",
}


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def read_json(path: Path) -> dict:
    value = json.loads(path.read_bytes())
    if not isinstance(value, dict):
        raise ValueError(f"expected JSON object: {path}")
    return value


def verify_source(source: Path, phase: str) -> dict[str, str]:
    files = dict(PACKET_FILES)
    if phase == "review":
        files.update(REVIEW_FILES)
    hashes = {relative: sha256(source / name) for relative, name in files.items()}
    if hashes["packet/blind_packet.json"] != PACKET_HASH or hashes["sealed/reveal.json"] != REVEAL_HASH:
        raise ValueError("packet or reveal differs from the frozen WBU sample")
    summary = read_json(source / "summary.json")
    if summary.get("packet_sha256") != PACKET_HASH or summary.get("reveal_sha256") != REVEAL_HASH:
        raise ValueError("summary does not match the frozen packet/reveal")
    if phase == "review":
        review = read_json(source / "blind_review.json")
        score = read_json(source / "checkability_score.json")
        if (review.get("packet_sha256") != PACKET_HASH
            or score.get("packet_sha256") != PACKET_HASH
            or score.get("reveal_sha256") != REVEAL_HASH
            or score.get("review_sha256") != hashes["review/blind_review.json"]):
            raise ValueError("review/score hashes do not match the frozen sample")
    return hashes


def archive(source: Path, destination: Path, phase: str, pack_commit: str) -> None:
    if not os.path.ismount("/content/drive"):
        raise RuntimeError("Google Drive is not mounted at /content/drive")
    source = source.resolve(strict=True)
    root = DRIVE_ROOT.resolve()
    destination = destination.resolve()
    if destination == root or root not in destination.parents:
        raise ValueError("destination must be a named folder under MyDrive/HiveFlow")
    if not isinstance(pack_commit, str) or len(pack_commit) != 40 or any(c not in "0123456789abcdef" for c in pack_commit):
        raise ValueError("pack commit must be a 40-character lowercase Git SHA")
    hashes = verify_source(source, phase)
    destination.mkdir(parents=True, exist_ok=True)
    copied = []
    for relative, name in ({**PACKET_FILES, **(REVIEW_FILES if phase == "review" else {})}).items():
        target = destination / relative
        target.parent.mkdir(parents=True, exist_ok=True)
        if target.exists():
            if sha256(target) != hashes[relative]:
                raise FileExistsError(f"existing Drive file differs: {target}")
        else:
            shutil.copy2(source / name, target)
            copied.append(relative)
        if sha256(target) != hashes[relative]:
            raise IOError(f"Drive read-back hash mismatch: {target}")
    receipt = {
        "phase": phase,
        "pack_commit_declared_from_notebook": pack_commit,
        "source_revision": read_json(source / "summary.json").get("source_revision"),
        "files_sha256_read_back": hashes,
        "limits": "The receipt verifies Drive bytes; it does not prove the declared pack commit or blind review order.",
    }
    receipt_name = f"archive_receipt_{phase}.json"
    receipt_path = destination / receipt_name
    receipt_bytes = (json.dumps(receipt, sort_keys=True, indent=2) + "\n").encode()
    if receipt_path.exists():
        if receipt_path.read_bytes() != receipt_bytes:
            raise FileExistsError(f"existing Drive receipt differs: {receipt_path}")
    else:
        with receipt_path.open("xb") as handle:
            handle.write(receipt_bytes)
    if sha256(receipt_path) != hashlib.sha256(receipt_bytes).hexdigest():
        raise IOError("Drive receipt read-back mismatch")
    print(json.dumps({"destination": str(destination), "phase": phase, "copied": copied,
                      "files_sha256_read_back": hashes, "receipt_sha256": sha256(receipt_path)}, sort_keys=True))


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--source", type=Path, required=True)
    parser.add_argument("--destination", type=Path, required=True)
    parser.add_argument("--phase", choices=("packet", "review"), required=True)
    parser.add_argument("--pack-commit", required=True)
    args = parser.parse_args()
    archive(args.source, args.destination, args.phase, args.pack_commit)


if __name__ == "__main__":
    main()
