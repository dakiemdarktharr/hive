# Conflict benchmark readiness — 29 November 2026

## What ran

On the Colab Pro+ account specified by the author, a Tesla T4 runtime cloned public repo commit `746a8a0dfd02ff5f3f7b0e272a4d66cc7056c694`, installed `requirements-colab.txt`, ran hosted contracts, and prepared two public datasets. The [Colab notebook](https://colab.research.google.com/drive/1CWxr-e4oXGbLpFnzVVCl3qhE_oGZiTxE?authuser=1) retains the commands and printed outcomes in its added cells. No model inference or effectiveness test ran in this readiness pass.

| Check | Observed outcome |
| --- | --- |
| Hosted contracts | **147/147 passed**, 8.33 s pytest time; runner wall time 14.88 s |
| RAMDocs | 500 cases; 200 development, 300 sealed confirmation |
| ContraQA v1.0 | 855 cases; 315 development, 540 sealed confirmation; split by 100 vs 167 topic IDs |
| RAMDocs dataset bytes SHA-256 | `c67f699c97349f00cf1bd08d1dbf8ca1d0cc38c306715c93a10a4f961dcf28b7` |
| RAMDocs split SHA-256 | `25feed3209ac809e288775cb4a425217c688ef4f0eada0b91c163e19a43a6dd9` |
| ContraQA dataset bytes SHA-256 | `49829eae8af04be047bbad8fbfa3ad2dbb3bde026ef3d26c6c0768bf82b7ae60` |
| ContraQA split SHA-256 | `83aa364fc2fcc1e78f050fb1ff839c9b20330adb8f908d2a1f07806eb3934d82` |

The policy-visible RAMDocs packet keys are `case_id`, `documents`, `peer_count`, `question`; each document has `doc_id`, `holder`, `root`, `text`. Its scoring-only record contains `gold_answers`, `wrong_answers`, `disambig_entity` and document annotations. ContraQA's visible record contains `case_id`, `paragraphs`, `peer_count`, `question`; scoring-only records contain `answers`, `conflicting_answer_pairs`, `evidences`, `topic_id` and question/answer types. The hosted sample inspection and all 147 contracts passed. This is a **schema boundary check**, not a proof that the text contains no answer, and it does not validate source entailment.

The Colab runtime made a 138,293-byte archive of both manifests, contract XML and logs, SHA-256 `fe349397d0ba7a71f41111dbad6d3d269157b5a7986b335550b13fb2db1c8b15`. The first `files.download` attempt did not expose a durable receipt. The author later authorized a Google Drive mount. The runtime copied the archive to `My Drive/HiveFlow/2026-11-29-counterclaim-dev/readiness/` and re-read it there to verify the same SHA-256. The [later pilot](COUNTERCLAIM_DEV_PILOT_REPORT.md) stored a separate complete private evidence archive. These Drive copies are durable relative to the Colab runtime; no claim is made about independent off-account backup.

## Comparison and readiness

At this readiness step, the last effectiveness comparison was the [Hotpot obligation pilot](HOTPOT_OBLIGATION_PILOT_REPORT.md): 48/48 scheduled episodes on eight training cases, source-aware and source-blind selections and final answers identical on **8/8** paired cases, mean official answer F1 **0.4875 vs 0.4875**; full-information answer F1 **0.6894**. These data loaders added no positive result. Their strength was a reproducible, label-separated development/confirmation split with a natural no-conflict control. Their weaknesses were RAMDocs' originally test-only publication, ContraQA v1.0's **855** cases versus the paper's **677**, and no scored conflict algorithm. The [subsequent counter-warrant pilot](COUNTERCLAIM_DEV_PILOT_REPORT.md) was also negative. Paper readiness: **no result-bearing IJCAI draft**.

## Reproduce on Colab

```bash
git clone https://github.com/dakiemdarktharr/hive.git /content/HiveFlowConflict
cd /content/HiveFlowConflict
git checkout 746a8a0dfd02ff5f3f7b0e272a4d66cc7056c694
python -m pip install -e . -r requirements-colab.txt
python scripts/colab_contracts.py --source-ref 746a8a0dfd02ff5f3f7b0e272a4d66cc7056c694 --out /content/conflict-contracts-attempt-1
python scripts/ramdocs_prepare.py --root /content/HiveFlowConflict --out /content/ramdocs-attempt-1
python scripts/contraqa_prepare.py --root /content/HiveFlowConflict --out /content/contraqa-attempt-1
```

Each output directory must be new. The scripts refuse a non-Colab environment or an overwritten attempt. `requirements-colab.txt` installed successfully in the observed T4 runtime despite unrelated preinstalled Gradio/Diffusers dependency warnings; future runtime images may differ.

## Next version

1. The readiness archive was exported and hash-verified in Drive. Preserve its original attempt identity.
2. Read the [32-episode development result](COUNTERCLAIM_DEV_PILOT_REPORT.md): `contrast` tied `flat` and `no_message`, with no final answer revisions. Repair the exact-span interface and task-output contract on development data.
3. Add central active retrieval, IMP-style sharing, flat memory and exact-emulator controls under a common model, decoder and budget. Record errors, zero effects and harms.
4. Use untouched confirmation only if a repaired development effect survives strong controls, ordinary-task non-inferiority and a cost audit. Compile result-bearing LaTeX only after that confirmation.
