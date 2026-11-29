# WBU checkability audit on Colab

29 November 2026. Development-only data diagnostic. Run in Colab Pro+ signed in as `daethphate@gmail.com`; a CPU runtime is sufficient. The browser step uses the cloud browser. The user has authorized mounting Google Drive and storing a private HiveFlow archive. Do not publish the packet's third-party problem text to GitHub. This audit does not establish a HiveFlow advantage or reopen the vetoed state-patch algorithm.

## Hosted status and evidence boundary

The [saved source-audit notebook](https://colab.research.google.com/drive/1jvcZ5JFYWa2O4m_wTgYLUS2y2rpmDHlg?authuser=1) was read through the Drive connector on 29 November at 05:39 UTC; Drive metadata reported a 05:06 UTC modification and 242,047 bytes. Saved cell 57 reports packet-builder return code 0 at source commit `24fe3d21ca2eeddea05ca28583415e7bbe451f94`, 7,000 eligible leave-one-out events, 114 wrong-but-useful events, 12 audit entries, and the two expected packet hashes below. Saved cell 59 reports `Mounted at /content/drive`. Saved cell 58 has no output, so the later packet recreation is unverified. The notebook snapshot contains no archive read-back receipt or completed blind review. Mount success alone is not evidence that the private archive exists.

## 1. Recreate the frozen blind packet

In a Colab code cell, run the following Python. The two repositories separate the pinned packet builder from the later archive/review tools. An existing packet is reused only if its hashes match; no file is deleted or overwritten.

```python
import pathlib, subprocess, sys, hashlib, json

pack_commit = "24fe3d21ca2eeddea05ca28583415e7bbe451f94"
tools_commit = "4c5f657cddcf4f2391e0b05994a6db9de4dab631"
pack_repo = pathlib.Path("/content/hiveflow-wbu-pack")
tools_repo = pathlib.Path("/content/hiveflow-wbu-audit-tools")
out = pathlib.Path("/content/hiveflow-wbu-checkability-v0")

for target, revision in ((pack_repo, pack_commit), (tools_repo, tools_commit)):
    if not target.exists():
        subprocess.run(["git", "clone", "https://github.com/dakiemdarktharr/hive.git", str(target)], check=True)
        subprocess.run(["git", "checkout", revision], cwd=target, check=True)
    actual = subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=target, text=True).strip()
    assert actual == revision, actual

if not out.exists():
    subprocess.run([sys.executable, str(pack_repo / "scripts/wbu_checkability_pack.py"),
                    "--out", str(out)], cwd=pack_repo, check=True)
expected = {
    "blind_packet.json": "324ff1839ea8d041c2733636f80f700bf7e563dfc35728284988219d5c4b621f",
    "reveal.json": "2c4b1f33ae5e62dae964bf441af133d8c1c1cd64375376c9d27e00b46b5ef016",
}
for name, digest in expected.items():
    actual = hashlib.sha256((out / name).read_bytes()).hexdigest()
    assert actual == digest, (name, actual)
print("packet_source_commit", pack_commit, "review_tools_commit", tools_commit)
print("packet_files", [(p.name, p.stat().st_size, hashlib.sha256(p.read_bytes()).hexdigest())
                       for p in sorted(out.iterdir())])
```

If a notebook runtime already contains the exact packet, verify the two hashes and source commit in its saved output. The cell above reuses the packet after the hash check. The builder refuses to overwrite an output directory.

## 2. Archive the packet, with read-back hashes

The first mount may require Google account verification by the account owner. After the mount succeeds, run:

```python
from google.colab import drive
drive.mount("/content/drive")

archive = pathlib.Path("/content/drive/MyDrive/HiveFlow/2026-11-29-wbu-checkability-v0")
subprocess.run([sys.executable, str(tools_repo / "scripts/archive_wbu_checkability.py"),
                "--source", str(out), "--destination", str(archive),
                "--phase", "packet", "--pack-commit", pack_commit], check=True)
```

The script copies `blind_packet.json` and `summary.json` into `packet/`, places `reveal.json` under `sealed/`, and prints source and Drive read-back SHA-256 values. It refuses to replace a differing file. `archive_receipt_packet.json` records the bytes verified; its declared source commit is supported by the notebook output, not proven by the receipt alone.

## 3. Label while blind, then score

Initialize a template **before viewing `reveal.json`**:

```python
subprocess.run([sys.executable, str(tools_repo / "scripts/wbu_checkability_review.py"),
                "init", "--packet", str(out / "blind_packet.json"),
                "--out", str(out / "blind_review.json")], check=True)
packet = json.loads((out / "blind_packet.json").read_text())
for row in packet["entries"]:
    print(json.dumps(row, ensure_ascii=False, indent=2))
```

For each `blind_id`, fill `candidate_claim`, `verifiable_from_problem_without_gold`, `specific_executable_or_symbolic_check`, `witness_or_check`, and `reason` in `blind_review.json`. The two labels must be one of `yes`, `no`, `partial`, `unclear`. A `yes` for an executable or symbolic check requires an explicit check and a `yes` for gold-free verifiability. Preserve partial and unclear cases. An assistant review must keep `reviewer_kind="assistant_preliminary"`; it cannot be described as independent annotation. Save the completed file and record its hash before scoring.

Only after all blind entries are complete, run:

```python
print("frozen_review_sha256", hashlib.sha256((out / "blind_review.json").read_bytes()).hexdigest())
subprocess.run([sys.executable, str(tools_repo / "scripts/wbu_checkability_review.py"),
                "score", "--packet", str(out / "blind_packet.json"),
                "--review", str(out / "blind_review.json"),
                "--reveal", str(out / "reveal.json"),
                "--out", str(out / "checkability_score.json")], check=True)
subprocess.run([sys.executable, str(tools_repo / "scripts/archive_wbu_checkability.py"),
                "--source", str(out), "--destination", str(archive),
                "--phase", "review", "--pack-commit", pack_commit], check=True)
```

The descriptive gate requires at least four of six WBU-enriched entries with a deterministic check and at least one in each JEE subject. It estimates neither prevalence nor a live Qwen treatment effect. Passing does **not** authorize the state-patch pilot, whose novelty gate failed against SemanticGraft and DDRG. Report the counts, all ambiguous labels, and the archive receipts; then choose a new mechanism before model compute.
