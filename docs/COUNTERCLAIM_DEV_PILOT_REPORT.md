# Counter-warrant development pilot — 29 November 2026

## Decision

**The candidate failed its development gate.** On eight cases and 32 scheduled Colab T4 episodes, receiver-conditioned `contrast` and simpler `flat` selected the same evidence and produced the same final answers in **8/8** pairs. Both matched `no_message` on accuracy while using more calls and tokens. This is a small diagnostic, not confirmation evidence or a demonstrated IJCAI contribution.

The [notebook](https://colab.research.google.com/drive/1CWxr-e4oXGbLpFnzVVCl3qhE_oGZiTxE?authuser=1) ran on the author's Colab Pro+ account with pinned `Qwen/Qwen2.5-7B-Instruct` revision `a09a35458c702b33eeacc393d103063234e8bc28`, NF4. Four equal *logical* peers shared one model process. No separate-machine, network-partition or HA behavior was tested. The [protocol](COUNTERCLAIM_PROTOCOL.md) and [configuration](../configs/counterclaim-development-pilot.json) specify the arms and budgets.

## Freeze and retention

| Item | Observed value |
| --- | --- |
| Capture source | `8f7359bb533fc30d1b6be483728a14e8e8089ec0` |
| Independent audit source | `721c36fe24f5c02747ad0836922e99d7c93d7f06` |
| Frozen schedule/manifest SHA-256 | `5fe1cece1dc29436643a593f1d897156738a6f87b036eab7d1f6365f199c3dd6` |
| Raw capture | **32/32** episode JSON files; eight cases × four arms |
| Independent score audit | **32/32** checked; zero score disagreements |
| Hosted contracts | **153/153 passed** at capture and audit commits |
| Private archive | `My Drive/HiveFlow/2026-11-29-counterclaim-dev/archive/hiveflow-counterclaim-dev-2026-11-29-evidence.tar.gz`; 471,328 bytes, 159 files; SHA-256 `a7316eb8c818a3705a742f8f783961afd8853799027846861fa6fae9981c559f` |
| Separate audit summary | `My Drive/HiveFlow/2026-11-29-counterclaim-dev/independent-audit/summary.json`; SHA-256 `2cafbceb431a9fa143ace900c4aa62c18b6443834904fe453dd697a14f1a4f67` |

The Colab runtime copied results to the author's Google Drive as they arrived, then hash-verified the final archive and summary. Raw prompts, outputs, validation failures and costs remain private. Dataset and split hashes are in the [readiness report](CONFLICT_DATA_READINESS_REPORT.md). The runner saw only public case paths; scoring labels were opened after all 32 raw episodes existed. Confirmation cases remain unused.

## Numerical comparison

These are **custom normalized answer-set scores**, not the official RAMDocs or ContraQA scores. Inference seconds sum model-call time, not network or distributed-system latency.

| Arm | n | Exact | Answer F1 | Resolution proxy* | Calls | Input tokens | Output tokens | Inference seconds | Errors |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| `no_message` | 8 | 0.125 | 0.2708 | 0.500 | 8 | 6,688 | 419 | 43.0 | 0 |
| `full_info` | 8 | 0.000 | 0.1875 | 0.500 | 8 | 16,367 | 984 | 112.6 | 3 |
| `flat` | 8 | 0.125 | 0.2708 | 0.500 | 33 | 23,358 | 3,511 | 379.1 | 0 |
| `contrast` | 8 | 0.125 | 0.2708 | 0.500 | 33 | 23,358 | 3,511 | 377.9 | 0 |

`contrast − flat` and `contrast − no_message` were **0 exact and 0 F1**, with 0 wins, 0 losses and 8 ties each. Against `full_info`, `contrast` had +0.125 exact and +0.0833 F1 (1 win, 0 losses, 7 ties), but the one-call comparator had **three validation errors** and much lower cost. This is not credible superiority evidence. Eight selected development cases do not support a population-level effect estimate.

*The “resolution proxy” column is retained from the frozen scorer but **should not be interpreted as conflict-detection correctness**. A later v2 audit found that `resolution` was often inconsistent with answer cardinality and that ordinary questions can have several non-conflicting valid answers. V1 did not independently validate this field; a future contract must use a separate typed conflict flag. Exact/F1 do not rely on `resolution`.*

Both ContraQA conflict cases and both ordinary cases had exact 0 and F1 0 **in every arm**. For four RAMDocs cases, `contrast`, `flat` and `no_message` each had exact 0.25 and F1 0.5417; `full_info` had exact 0 and F1 0.375, with one error. Sampled ContraQA conflict gold was `[True, False]`, while the output contract requested free-form text answers. Another ordinary case had sentence-length gold. This task-output mismatch makes the ContraQA floor hard to interpret as reasoning failure. The schema isolation check did not establish score compatibility.

## Failure audit and paper readiness

Each of `flat` and `contrast` rejected **16 donor warrants**: 12 non-exact copied quotes, three `none` responses with nonempty source/quote, and one JSON parse error. Each selected only **three** valid warrants. **Zero** revisions changed the initial answer. The selectors used identical scout calls, so their token counts matched; the rank rule never received enough discriminating valid candidates to show an effect. `full_info` had two citation validation errors and one JSON parse error. The byte verifier caught failures but did not check entailment or truth.

The strengths of this version are frozen scheduling, label separation, full raw capture, independent score agreement and hash-verified Drive retention. Weaknesses are a dead selector contrast, fragile quote copying, a ContraQA output mismatch, and missing adaptive central, IMP-style and exact-emulator baselines. The RAMDocs paper used different models and scoring; these custom Qwen-7B results cannot be compared with its published numbers. **No result-bearing IJCAI draft should use this pilot as a positive result.**

## Next version

1. Replace model-copied quote strings with deterministic original-source sentence/span IDs. A donor selects an allowed ID; the runtime supplies bytes and verifies owner/root. Use the same preprocessing, decoder and verifier for peer and central arms. Record invalid IDs and separately audit entailment.
2. Specify a task-compatible ContraQA verdict and answer contract, including boolean conflict cases and long-form ordinary cases. Apply the same contract and any citation canonicalization to every arm. Freeze a blind manual audit plan; retain all errors.
3. Expand the development screen using logged public selection rules and disclosed strata. Keep the original 32 failures in the release history; do not inspect confirmation labels.
4. Include all-document and adaptive central reading, equal-rank IMP-style source forwarding, flat multi-value memory, random valid-span selection and a central exact emulator. Give them the same model, source registry, output contract and budget menu. Report both maximum and realized costs.
5. Promote only a rule that makes distinct valid selections, improves accuracy over strong controls at defensible cost and does not damage ordinary cases. Then audit [method-level prior art](sources/post-hotpot-prior-art-and-conflict-scope-2026-11-29.md), freeze inference and test untouched confirmation once. Compile result-bearing LaTeX only after that gate.

## Reproduce on Colab

The public scripts refuse non-Colab execution. Use **new** output directories. The [readiness report](CONFLICT_DATA_READINESS_REPORT.md) documents dataset preparation. The original schedule and raw outputs remain in the private archive.

```bash
git clone https://github.com/dakiemdarktharr/hive.git /content/HiveFlowConflict
cd /content/HiveFlowConflict
git checkout 8f7359bb533fc30d1b6be483728a14e8e8089ec0
python -m pip install -e . -r requirements-colab.txt
python scripts/colab_contracts.py --source-ref 8f7359bb533fc30d1b6be483728a14e8e8089ec0 --out /content/counterclaim-contracts-new
python scripts/ramdocs_prepare.py --root /content/HiveFlowConflict --out /content/ramdocs-new
python scripts/contraqa_prepare.py --root /content/HiveFlowConflict --out /content/contraqa-new
python scripts/counterclaim_pilot.py prepare --root /content/HiveFlowConflict --ramdocs /content/ramdocs-new --contraqa /content/contraqa-new --out /content/counterclaim-pilot-new
python scripts/counterclaim_pilot.py run --root /content/HiveFlowConflict --out /content/counterclaim-pilot-new --readiness /content/counterclaim-contracts-new/manifest.json
```

`prepare` creates a new attempt with its own timestamp and hashes; do not call it the historical capture. The [independent auditor](../scripts/counterclaim_score_audit.py) at commit `721c36fe24f5c02747ad0836922e99d7c93d7f06` should be run on complete raw results before interpreting scores.
