# Source-obligation HotpotQA pilot: negative mechanism result

**Decision, 2026-11-29:** the source-aware peer policy did not pass its frozen development gate. On all eight cases it chose the same sources and produced the same final answer as source-blind routing. Its answer F1 was **0.4875** in both arms. The one-pass full-information control reached **0.6894** answer F1 and **0.3797** official joint F1, versus **0.2250** joint F1 for either peer arm. This is a development diagnostic, not evidence of IJCAI competitiveness. No revised results-bearing paper or PDF was compiled.

## Scope, protocol and provenance

Eight hash-selected **HotpotQA train/distractor** cases were split into ten paragraphs each. Four equal-rank logical peers received 2–3 paragraphs by task/title hash; the receiving peer rotated by task ID. The receiver could ask for at most two bounded, byte-checked witnesses from another peer. A changed answer had to cite a newly admitted witness. Source-aware routing added an unseen-root bonus to title/question overlap; the source-blind control omitted that bonus. Neither route uses gold labels. The source-root digest checks paragraph identity, not semantic entailment, source reliability or independence. All peers ran serially in one Qwen2.5-7B-Instruct NF4 process on the author's Colab Pro+ Tesla T4, so this is not physical decentralization or a network-failure study. The [protocol and controls](SOURCE_OBLIGATION_SPEC.md) and [full-text novelty audit](sources/undermind-postnegative-scope-2026-11-28.md) were written before outcome inspection.

The source was [`bcc04bc`](https://github.com/dakiemdarktharr/hive/commit/bcc04bced8f76d16b406bc3561a6b41799125e69), with frozen schedule hash `793c5602b2104a27af6bb5fd0f87fad5c6f0631a65ca40ef5536f7d63b15c6d4`. The pinned model revision was `a09a35458c702b33eeacc393d103063234e8bc28`, LM Format Enforcer 0.11.3, temperature 0.5, maximum 384 new tokens per call; each arm had a two-call/20,000-token ceiling. The pinned HotpotQA dataset revision was `1908d6afbbead072334abe2965f91bd2709910ab`. The capture checkout passed **133/133** Colab contracts and recorded **48/48** scheduled episodes, including errors. Gold was loaded only after all raw results existed.

The capture scorer used an incorrect shortcut for `joint_f1` on one episode. Before reading outcomes, we committed a separate [official-formula audit](../scripts/hotpot_obligation_score_audit.py) at [`65ddaae`](https://github.com/dakiemdarktharr/hive/commit/65ddaaeca00437c99ba24660ba81585fadba719a). It passed **137/137** hosted contracts and rescored all 48 raw predictions without rerunning inference. Its only disagreement was one `joint_f1` value: 0.078431 in capture versus 0.111111 with the [pinned official scorer](https://github.com/hotpotqa/hotpot/blob/3635853403a8735609ee997664e1528f4480762a/hotpot_evaluate_v1.py). The table below uses the official formula. The content-free publisher initially refused a numeric summary field named `witnesses`; the [allowlist correction](https://github.com/dakiemdarktharr/hive/commit/a3ff15ef9caee895a4813efed7f8b349bca6a07a) only changes public projection and passed **138/138** further Colab contracts. Capture and audit bytes remain unchanged.

The complete private capture is `D:\hive\results\hiveflow\hotpot-obligation-2026-11-29\capture.tar.xz` (63,388 bytes; SHA-256 `431a09dfc0aaa8167a515285250b990e76290af1b0aa1b49b08f6e694a7d9d1e`). The private audit is `D:\hive\results\hiveflow\hotpot-obligation-2026-11-29\audit.tar.xz` (21,796 bytes; SHA-256 `87fc62154ada26b5b54488241c8ec94c78bbdb50a18e28b4ef6cf5e40f9861d6`). The publication-contract archive is 12,096 bytes, SHA-256 `a1c3f8896c9d199117d3f0eabe06d3a705c0fcef2a8842ad26d02ac891807874`. The executed [Colab notebook](https://colab.research.google.com/drive/1CWxr-e4oXGbLpFnzVVCl3qhE_oGZiTxE?authuser=1) is a saved Drive notebook under `daethphate@gmail.com`; its existing T4 was reused when Colab could not allocate a second GPU. The separate [pilot template](../notebooks/Colab_Hotpot_Source_Obligation_Pilot.ipynb) was copied to Drive but was not executed. The [public numerical ZIP](../evidence/hotpot-obligation-pilot-2026-11-29/numerical.zip) contains all 48 allowlisted rows and no prompts, answers or source paragraphs; its [receipt](../evidence/hotpot-obligation-pilot-2026-11-29/receipt.json) records SHA-256 `2d9a1ef9d5d031ff0fbb284fc1e35ea875eb3d4a48360cdfc35d6032372c970f`.

## All six arms

Scores are mean per-case official HotpotQA metrics across **all eight** cases, with errors retained as fallback/empty predictions. Costs are totals across the eight episodes. Seconds are summed model inference time within one T4 process, not distributed wall-clock latency. `full_info` sees all ten paragraphs at once and is an upper-access central reference; it is not token-matched to one local peer. `full_info_reflect` adds a second-model-call option. All other arms start from the same local input and decode setting.

| Arm | Answer EM | Answer F1 | Support F1 | Joint F1 | Errors /8 | Calls | Input tokens | Output tokens | Inference s |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| No message | 0.250 | 0.3625 | 0.2667 | 0.2250 | 2 | 8 | 4,438 | 1,069 | 110.71 |
| Self reflect | 0.250 | 0.3125 | 0.3083 | 0.2250 | 2 | 14 | 7,318 | 1,317 | 134.08 |
| Source blind peer | 0.375 | 0.4875 | 0.2667 | 0.2250 | 2 | 10 | 6,203 | 1,125 | 118.19 |
| Source-aware peer obligation | 0.375 | 0.4875 | 0.2667 | 0.2250 | 2 | 10 | 6,203 | 1,125 | 118.09 |
| Full information | **0.625** | **0.6894** | **0.5292** | **0.3797** | 0 | 8 | 19,454 | 699 | **82.20** |
| Full information + reflect | 0.375 | 0.4420 | 0.3333 | 0.2384 | 2 | 16 | 34,426 | 1,208 | 150.68 |

The peer arms improve answer F1 over the no-message local answer by **0.1250** and use about **32%** of `full_info` input tokens. But the root-aware rule adds **zero** over source-blind routing: source selections, final predictions and statuses matched in **8/8** paired cases. Only **four** witnesses were admitted across eight episodes, and mean gold supporting-title coverage from admitted witnesses was **0.125**. There was one beneficial answer change and no harmful answer change in each peer arm; supporting-fact and joint F1 did not improve over no message. The peer policy had four no-witness episodes and two initial JSON decode errors; self reflect and no message each had two initial JSON decode errors. The full-information reflect arm had two post-initial `ValueError` fallbacks and two harmful changes. These failures remain in the denominator. Zero rejected witness records does **not** establish zero false citations or semantic validity.

## Assessment and next release

The frozen gate required at least +0.05 answer F1 over source-blind routing, +0.05 over self reflection, quality within 0.05 of full-information reflection at at most 75% of its input tokens, and zero invalid/false citations. The source-blind delta is **0**, so the candidate fails irrespective of the other checks. Citation truth was not independently audited, so that clause is unverified. `full_info` remains stronger in answer, support and joint scores and is faster in summed inference despite its larger prompt. Eight train cases and one run give no run-level interval or holdout estimate. No capable centralized adaptive retrieval/HA comparator, exact emulator, adverse provenance variants or ordinary unseen task distribution has been run. **Paper readiness: no.** Root-aware title routing and receiver-bound witnesses also overlap RIRS, PBRC and other work in the novelty audit.

For the next version, stop treating the unseen-root bonus as a research algorithm. First repair the shared local JSON output contract for **every** arm and verify full generations, while preserving this attempt unchanged. Then test a decision-contingent acquisition rule that names a missing answer facet, identifies the holder likely to supply its bridge evidence from private content, and abstains when no admissible source can close that facet. Specify the exact central adaptive retrieval/HA and single-agent baselines with identical source access and budget before inference. Freeze a larger train-only, repeated-run schedule with ordinary cases and paired misleading, copied-root and absent-source variants; separately audit citation entailment and source coverage. If the new rule cannot beat the strong controls without harming ordinary cases, change mechanism again. An untouched validation schedule and a result-bearing single-author paper follow only after a development advantage survives these checks.

## Reproduce and audit

Run the following **on Colab**, from the pinned capture checkout, with a T4 and the project dependencies installed. Use fresh output paths; never overwrite attempt 1.

```bash
python scripts/colab_contracts.py --source-ref bcc04bced8f76d16b406bc3561a6b41799125e69 --out /content/NEW_CONTRACTS
python scripts/hotpot_obligation_pilot.py prepare --root /content/HiveFlowHotpot --out /content/NEW_PILOT
python scripts/hotpot_obligation_pilot.py run --root /content/HiveFlowHotpot --out /content/NEW_PILOT --readiness /content/NEW_CONTRACTS/manifest.json
```

From the separate audit checkout at `65ddaaeca00437c99ba24660ba81585fadba719a`, run:

```bash
python scripts/colab_contracts.py --source-ref 65ddaaeca00437c99ba24660ba81585fadba719a --out /content/NEW_AUDIT_CONTRACTS
python scripts/hotpot_obligation_score_audit.py --root /content/HiveFlowHotpotAudit --capture /content/NEW_PILOT --out /content/NEW_AUDIT
```

The private notebook archives were recovered with [the hash-checking extractor](../scripts/recover_colab_archive.py). The [publisher](../scripts/publish_hotpot_obligation.py) at `a3ff15e` reads the saved capture/audit and writes only allowlisted numbers. It performs no model inference or rescoring. See the receipt and ZIP for every numeric row, including failures.
