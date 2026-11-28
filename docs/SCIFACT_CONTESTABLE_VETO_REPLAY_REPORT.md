# Contestable-veto replay: complete negative development result

**Decision, 2026-11-28:** the typed peer appeal did not pass the prespecified development gate. It rescued **0/5** correct rejected `CONTRADICT` packets in either branch. The result does not support a HiveFlow advantage or a revised IJCAI results section. The original scorer failed after inference; the complete raw schedule was recovered and scored by a separately committed, evaluator-only Colab audit.

## Scope and provenance

The [capture notebook](../notebooks/Colab_SciFact_Contestable_Veto_Replay.ipynb) ran on the author's Colab Pro+ Tesla T4 under `daethphate@gmail.com`. Its source was [`9437c3b`](https://github.com/dakiemdarktharr/hive/commit/9437c3bab77759337e2ab1c4116b9d1713131a06); the frozen schedule hash was `70b7f1c0719d1d2e8eb8837f346c2f43cea6c9a363060391f7314282a6b394ba`. It retained **192/192** raw episodes: 32 reused SciFact **train** claims × direct-prune or peer-prune initial state × peer typed appeal, self typed appeal or repeated review. All arms start from the same frozen proposal and first veto within a branch. The added budget is two model calls and 12,000 tokens per episode. The capture used Qwen2.5-7B-Instruct revision `a09a35458c702b33eeacc393d103063234e8bc28`, NF4, temperature 0.5, 384 new tokens per call and LMFE 0.11.3. These are serial logical roles on one GPU, not independent physical agents or a fault-tolerance experiment.

The capture checkout passed **127/127** hosted contracts and **4/4** real-tokenizer decoder fixtures. The original `run` command returned an error only after all 192 raw predictions had been written: an inactive `repeat_review` row had `prediction_any = null`, which its scorer passed to `score_evidence`. Four partially scored files were retained but are **not** used below. The original `driver-state.json` records 192 completed results; no `summary.json` was produced there. The capture archive is private at `D:\hive\results\hiveflow\contestable-veto-replay-attempt1.tar.xz` (124,592 bytes; SHA-256 `9126712e90c4aa4ec9c7d769955f05f13ff7d0393bc8a601d6058a5e42b57162`).

Before viewing scored outcomes, we committed the [audit scorer](../scripts/scifact_appeal_score_audit.py) and [inactive-repeat fix](../src/hiveflow/scifact_appeal.py) at [`9f321a7`](https://github.com/dakiemdarktharr/hive/commit/9f321a7). The separate [hosted audit notebook](../notebooks/Colab_SciFact_Contestable_Veto_Score_Audit.ipynb) ran from checkout [`7c7dacc`](https://github.com/dakiemdarktharr/hive/commit/7c7daccd9bccf4e6a805ba9927dd8e1aab03135d), passed **128/128** Colab contracts, verified source/freeze/data hashes and every raw run ID before reading gold, then scored **192/192** rows. It replaced a missing secondary score view with the unchanged primary prediction for **29 inactive repeated-review** rows; it did not alter any raw prediction. The private audit archive is `D:\hive\results\hiveflow\contestable-veto-audit-attempt1.tar.xz` (107,392 bytes; SHA-256 `ffee99b36926775a8e2cf2970c847b115eb8d47058f6d0d6e67fdc0414fdddce`). The executed private [Colab notebook](https://colab.research.google.com/drive/1CWxr-e4oXGbLpFnzVVCl3qhE_oGZiTxE?authuser=1) contains both lossless archives.

The [public numerical package](../evidence/contestable-veto-replay-2026-11-28/attempt1-numerical.zip) contains the freeze, contracts, hashes, summary and all 192 numerical rows; prompts, source abstracts, generated text and full error messages remain private. Its [receipt](../evidence/contestable-veto-replay-2026-11-28/attempt1-receipt.json) records both private hashes and the public package SHA-256. The public export was inspected for unredacted free text; its longest string in an episode row is the fixed 87-character scope label.

## All-arm comparison

Scores are pooled across all 32 claims, including inactive triggers and failures. An error makes an otherwise unchanged prediction ineligible for complete success. “Correct rescued” counts original packets that match the gold abstract label and rationale and were restored; “false restored” counts incorrect original packets restored. Additional calls and tokens exclude the common frozen initial state. The baseline rows come from the [preceding frozen pilot](SCIFACT_NATIVE_PRUNING_PILOT_REPORT.md).

| Initial branch and action | Abstract F1 | Sentence F1 | Complete /32 | Errors /32 | Correct rescued | False restored | Added calls | Added tokens |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Direct prune, no replay | 0.3429 | 0.3529 | 14 | 0 | 0/5 | 0/12 | 0 | 0 |
| Direct prune, peer typed | 0.3429 | 0.3529 | 10 | 12 | **0/5** | 0/12 | 25 | 29,623 |
| Direct prune, self typed | 0.3243 | 0.3243 | 11 | 8 | 0/5 | 2/12 | 26 | 30,408 |
| Direct prune, repeat review | 0.3830 | 0.2970 | 14 | 0 | 3/5 | 9/12 | 34 | 27,546 |
| Peer prune, no replay | 0.3784 | 0.3291 | 14 | 2 | 0/5 | 0/13 | 0 | 0 |
| Peer prune, peer typed | 0.3590 | 0.3059 | 6 | 13 | **0/5** | 2/13 | 25 | 27,556 |
| Peer prune, self typed | 0.4211 | 0.3659 | 10 | 10 | 1/5 | 0/13 | 29 | 33,387 |
| Peer prune, repeat review | 0.3922 | 0.2857 | 10 | 2 | 3/5 | 11/13 | 36 | 27,010 |

The predefined gate required at least **3/5** correct rescues and at most **2** false restorations **per branch**, followed by an advantage over matched self and repeat controls at defensible cost. Peer typed appeal meets neither rescue threshold. Repeated review reaches 3/5 rescues but restores 9/12 or 11/13 false packets. Peer-prune self appeal has the highest abstract F1 in this table, but rescues only 1/5 correct packets, has ten error episodes and reduces complete success from 14 to 10. Selecting its F1 alone would change the target after observing the data.

## Failure analysis and limits

There are **39** typed-arm `JSONDecodeError` episodes: 20 at the appeal call and three at the response call in the peer-typed arm, and 15 at appeal plus one at response in the self-typed arm. Every last failed call emitted exactly **384** output tokens, the configured cap, and ended in an unterminated JSON string. The four tokenizer fixtures did not test full model generations. The peer-prune branch also inherits two earlier `model_call_budget_exhausted` states in each arm; these were retained. The long free-text appeal fields made the protocol too fragile for its cap. That is a diagnosed implementation failure, not evidence that a shorter appeal will succeed semantically.

The 32 training claims and initial states were reused for mechanism development. There is **one** hosted model run, so 192 episodes are not 192 independent runs; no held-out estimate or run-level confidence interval is warranted. The current replay is not end-to-end. It has no capable centralized HA alternative, exact emulator, independent agent knowledge transfer, quote-hash validation, conditional source acquisition, or measured behavior on ordinary unseen cases. SciFact metric parity was established for the preceding pilot, but this new replay does not establish an IJCAI result. The literature [novelty audit](sources/undermind-contested-veto-fulltext-2026-11-28.md) already finds overlap with debate and challenge-aware retrieval. **Paper readiness: no.**

## Next version

1. Keep this failure fixed as attempt 1. Use the new targeted Undermind search to decide whether a compact source-bound challenge protocol is novel enough to test, or whether to pivot to a different information-asymmetry mechanism. Do not tune on SciFact dev/test labels.
2. If continuing this mechanism, replace unbounded explanation strings with a bounded certificate: original sentence IDs, a source hash, small enumerated claim-facet and veto-risk codes, and a response that can restore only the original packet. Validate the exact generated schema and token length on a small **train-only** smoke set before freezing another complete replay. Preserve equal peer rank and give the same source and protocol improvements to the self and centralized controls.
3. Freeze a new train-only schedule, source hashes, budgets and decision gate before inference. Compare compact peer certificate, compact self certificate, repeated review and initial no-replay states on every case; retain malformed outputs and errors. Report rescue, false restoration, complete success, pooled F1 and realized calls/tokens/latency. Do not interpret a cap increase alone as a workflow contribution.
4. Only after a development gate passes, run a fresh end-to-end protocol with a capable centralized HA alternative and exact centralized emulator, then prespecify an untouched held-out analysis covering both ordinary and mechanism-active cases. Compile a revised result-bearing single-author LaTeX/PDF only after that confirmation is positive and all weaknesses are disclosed.

### Reproduce the hosted capture and audit

Run the [capture notebook](../notebooks/Colab_SciFact_Contestable_Veto_Replay.ipynb) on Colab T4 from a fresh checkout at capture source `9437c3b` with the prior pilot package and SciFact data. It freezes its own schedule; the command and exact hashes are in the private executed notebook and public package. The original scorer error is expected at this source after all 192 raw files. **Do not rerun or overwrite attempt 1.** In the same hosted runtime, run the [audit notebook](../notebooks/Colab_SciFact_Contestable_Veto_Score_Audit.ipynb) at audit source `7c7dacc` against the complete original capture. Its driver command is:

```bash
python scripts/scifact_appeal_score_audit.py \
  --capture /content/hiveflow-contested-veto-replay/20261128-154525/replay \
  --data /content/hiveflow-scifact-data \
  --out /content/NEW_AUDIT_DIR \
  --readiness /content/NEW_AUDIT_CONTRACTS/manifest.json \
  --capture-source 9437c3bab77759337e2ab1c4116b9d1713131a06 \
  --capture-freeze 70b7f1c0719d1d2e8eb8837f346c2f43cea6c9a363060391f7314282a6b394ba
```

For lossless private recovery and content-free public projection, see [archive recovery](../scripts/recover_colab_archive.py) and [publisher](../scripts/publish_scifact_appeal.py). These do not run local inference or scoring.
