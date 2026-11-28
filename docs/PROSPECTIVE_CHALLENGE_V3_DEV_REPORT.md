# Prospective peer challenge: v3 development pilot — 29 November 2026

## Decision

The prospective challenge **did not beat the simpler flat exchange**. On eight previously inspected development cases, `adaptive_gate` and `flat` both obtained exact answer-set accuracy 0.125, while `adaptive_gate` had lower answer F1 (0.6042 versus 0.6098), with six more model calls and 7,390 more total tokens. The gate closed twice but did not protect an initially correct answer; the answer-protection rule never fired. The adaptive second donor without the gate scored F1 0.6250, also at greater cost than `flat`. This is a negative diagnostic, not an IJCAI advantage or a confirmation result.

The [protocol](PROSPECTIVE_CHALLENGE_V3_PROTOCOL.md) defines the equal-rank peer roles and original-source window verification. Four logical peers shared one Colab GPU process. The study does not test physical availability, network partitions or independent machines. The [prior-art audit](sources/post-v2-admission-and-harm-audit-2026-11-29.md) identifies close work including TrueMAD, TRACE-QA, SEEDS and epistemic admission; novelty remains an open question.

## Capture and provenance

| Item | Observed value |
| --- | --- |
| Colab Pro+ T4 notebook | [Development notebook](https://colab.research.google.com/drive/1CWxr-e4oXGbLpFnzVVCl3qhE_oGZiTxE?authuser=1) |
| Capture and auditor source commit | `96660ab6139b276aca3e3a67cf8dabb4b88a1afe` |
| [Frozen configuration](../configs/counterclaim-prospective-v3.json) | 4 RAMDocs and 4 ContraQA cases, six arms, 48 episodes |
| Freeze manifest SHA-256 | `79132b19bd01cea8eab554048bd12677f989dd3c521f230e40f8694a46235c84` |
| Model | `Qwen/Qwen2.5-7B-Instruct` revision `a09a35458c702b33eeacc393d103063234e8bc28`, NF4, temperature zero, `lm-format-enforcer==0.11.3` |
| Hosted contracts | **163/163 passed** after two retained failed setup attempts |
| Capture and independent auditor | **48/48 raw**, **48/48 scored**, **48/48 independently rescored**, zero score disagreements |
| Private Drive archive | `My Drive/HiveFlow/2026-11-29-prospective-v3-dev/archive/hiveflow-prospective-v3-2026-11-29-evidence.tar.gz`; **5,781,777 bytes**, 2,947 tar members; SHA-256 `0fe02d31bc4b80e1799878f6aa07d2e6e151377b95026735c1fa836473479bb1` |
| Independent audit summary | `My Drive/HiveFlow/2026-11-29-prospective-v3-dev/independent-audit/summary.json`; SHA-256 `7f81210f6117f6ddcaa754dfbd41981b5c4a732dcd3d303c6147cad7470213ae` |

The Colab run retained all 48 outputs, including one `full_info` formatting failure. All raw outputs existed before the auditor opened labels. The live Drive sync copied 48/48 raw outputs without errors. The archive and audit summary were copied to Drive, read back and verified by SHA-256. The archive contains the successful attempt's contracts, frozen schedule, case manifests, model/runtime metadata, raw results, scored results, independent audit rows and logs. Failed contract and prepare attempts remain in earlier Colab cells and separate attempt directories; they were corrected before the frozen successful capture and are not represented as successful episodes. The same eight cases were inspected in v1/v2, so this pilot cannot estimate generalization. No holdout was opened.

## Numerical comparison

Scores are **custom normalized answer-set exact/F1**, not official dataset scores or semantic equivalence judgments. `source_conflict` is a separate typed Boolean; only ContraQA has an explicit conflict-pair label. All eight scheduled cases stay in each arm's denominator. Inference seconds sum model-call time and are not end-to-end latency.

| Arm | n | Exact | Answer F1 | ContraQA conflict accuracy (4 cases) | Calls | Input / output tokens | Inference s | Errors | Selected / rejected windows | Gate closed |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| `no_message` | 8 | 0.000 | 0.2292 | 0.75 | 8 | 6,990 / 362 | 38.8 | 0 | 0 / 0 | 0 |
| `full_info` | 8 | 0.125 | 0.2500 | **1.00** | 8 | 16,709 / 425 | 53.2 | 1 | 0 / 0 | 0 |
| `flat` | 8 | 0.125 | **0.6098** | 0.50 | **32** | **26,869 / 1,250** | **127.0** | 0 | 13 / 3 | 0 |
| `safe_parallel` | 8 | 0.125 | 0.6042 | 0.50 | 39 | 34,027 / 1,755 | 191.9 | 0 | 13 / 1 | 1 |
| `adaptive_no_gate` | 8 | 0.125 | **0.6250** | 0.50 | 40 | 36,400 / 1,783 | 200.0 | 0 | 12 / 3 | 0 |
| `adaptive_gate` | 8 | 0.125 | 0.6042 | 0.50 | 38 | 33,792 / 1,717 | 187.4 | 0 | 12 / 3 | 2 |

Paired `adaptive_gate − flat`: **0 exact**, **−0.0057 F1**, 0 exact wins/0 losses/8 ties. The gate arm used **6 more calls**, **7,390 more total tokens** and **60.4 more inference seconds**. `adaptive_gate − adaptive_no_gate`: 0 exact and −0.0208 F1; the sole F1 difference was `ramdocs-0205`, where the gate kept an extra incorrect answer. `adaptive_gate − safe_parallel`: 0 exact and 0 F1, despite one fewer call. `adaptive_gate − no_message`: +0.125 exact and +0.3750 F1, but 38 versus 8 calls. `adaptive_gate − full_info`: 0 exact and +0.3542 F1, while the central all-document arm used eight calls and suffered one formatting error. These differences do not establish an accuracy–cost advantage.

On the four RAMDocs cases, `flat` and `adaptive_no_gate` reached F1 0.7500; `adaptive_gate` and `safe_parallel` reached 0.7083. All four exchange arms repaired `ramdocs-0053` to exact correctness, so the repair is **not specific to prospective challenge**. On two ordinary ContraQA cases, `adaptive_gate` and `safe_parallel` reached F1 0.3333 versus `flat` 0.2727, but exactness was zero for all arms. The ContraQA conflict score in the table covers both ordinary and conflict cases; no conflict-stratum superiority claim follows from four cases.

The final `adaptive_gate` answers had one beneficial exact repair and zero initial-exact-to-wrong flips, as did `flat` and `adaptive_no_gate`. That is **not** a safety advantage. The two closed-gate cases were `ramdocs-0205` and `healthver_114_claims_2.3.2`; neither was initially exact in this v3 capture. The deterministic answer-protection rule restored **zero** answers. Source-window root and byte checks establish provenance of the quoted bytes, not that the quote entails the proposed answer or that two different roots contain independent facts.

A post-capture **manual spot check**, visible in the Colab notebook but not a systematic entailment score, identified concrete contract failures. In `ramdocs-0270` (question: which year the 80th Regiment of Foot was raised?), the selected span used to support `1793` is a list of the 93rd–96th regiments; that span does not establish the 80th's year. In `healthver_114_claims_2.3.2` (question: whether *most people* recover from COVID-19), a selected `yes` span says five treated patients recovered; five cases do not establish the population-level quantifier. In `climate-fever.224.1`, the prospective falsifier concerns a 1926 cooling prediction while the question asks for consequences of greenhouse gas emissions. These examples show that the pledge and byte-provenance checks can be formally valid yet semantically off target. Their frequency across the full sample remains unmeasured.

## Strengths, weaknesses, readiness and next release

The working pieces are a shared typed conflict contract that separates conflict from answer count, an equal-rank donor/receiver protocol, byte-exact original-source windows, frozen case pairing, full raw capture, a separately executed scorer and verified private retention. Weaknesses are no gain over `flat`, higher token/call cost, a gate that blocks a useful cleanup, no observed protection benefit, only eight inspected cases, one seed, custom answer matching, no semantic source-entailment audit, and no capable budget-matched central adaptive/IMP/TrueMAD controls. A zero audit disagreement validates scorer consistency, not the construct or scientific claim. **V3 is not ready for a result-bearing IJCAI draft or sealed confirmation.**

The next release should retire unconditional second-donor escalation and the current two-root rule as default behavior. First, define and manually label a **question–answer–source-span entailment** sample, including quantifiers, entity identity and off-topic precommitments. Then implement a typed challenge whose answer-change condition names an actual claim and whose selected window is checked for support or rebuttal before admission; test whether it prevents the observed wrong-span cases without blocking valid RAMDocs repairs. A second peer should be requested only when independent evidence is needed to decide a material contradiction, with all costs counted. Keep the same admission rule available to a central adaptive retriever. Add a central exact emulator, budget-matched central adaptive, AOD-style need-triggered assistance, IMP-style targeted forwarding, TrueMAD-style directed advice, random valid-window control and gate/protection ablations. Freeze a larger balanced development schedule of at least 24 cases and three run seeds, with ordinary and adverse strata, source-entailment labels and run-level confidence intervals. Open an untouched confirmation set only after a predeclared advantage over the strongest fair control at comparable cost and ordinary-task non-inferiority. Compile the new result-bearing LaTeX only after that confirmation succeeds.

## Reproduce on Colab

The [frozen protocol](PROSPECTIVE_CHALLENGE_V3_PROTOCOL.md#reproduce-the-diagnostic-on-colab) gives the exact Colab commands. Fresh paths produce a new run and must not be relabeled as the historical capture. The private Drive archive above is the historical evidence.
