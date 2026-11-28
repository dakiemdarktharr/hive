# Span-ID repair development pilot — 29 November 2026

## Decision

The interface repair worked, but **the receiver-conditioned selector still failed the advantage gate**. On the same eight development cases as [v1](COUNTERCLAIM_DEV_PILOT_REPORT.md), `contrast` and `flat` both improved some RAMDocs answers after source exchange. `contrast` had the same exact score and **lower** answer F1 than `flat`, with similar cost. On the two ContraQA conflict cases, both messaging arms lost a correct no-message result. No high-novelty or IJCAI-readiness claim follows from this small diagnostic.

The [Colab notebook](https://colab.research.google.com/drive/1CWxr-e4oXGbLpFnzVVCl3qhE_oGZiTxE?authuser=1) ran on the author's Pro+ Tesla T4. It used pinned `Qwen/Qwen2.5-7B-Instruct` revision `a09a35458c702b33eeacc393d103063234e8bc28`, NF4, temperature zero and the same decoder across arms. Peers were **logical equal-rank roles in one GPU process**, not separate machines. [The v2 protocol](COUNTERCLAIM_PROTOCOL.md) uses deterministic 320-character, 40-character-overlap source windows; a donor selects a span ID, and the runtime retrieves the original bytes. All arms use the same public-question-based yes/no guidance and citation deduplication.

## Capture and provenance

| Item | Observed value |
| --- | --- |
| Source and audit commit | `73b2d8c7b333049485e45f629df40758758e1359` |
| [Frozen configuration](../configs/counterclaim-span-id-repair.json) | 4 RAMDocs, 2 ContraQA conflict, 2 ContraQA ordinary; four arms; 32 episodes |
| Frozen manifest SHA-256 | `f2c0dfb8a683495135b3e57ccd450650177f5b76c9a8ee2e4150b02544418d11` |
| Hosted contracts | **157/157 passed** |
| Raw and independent audit | **32/32** captured, **32/32** independently rescored, zero score disagreements |
| Drive archive | `My Drive/HiveFlow/2026-11-29-counterclaim-v2-dev/archive/hiveflow-counterclaim-v2-2026-11-29-evidence.tar.gz`; 493,710 bytes, 143 files; SHA-256 `2d8b764bab59d3185545e7fce975673deee801fd9ae97b13bee9fdc7c146cfd7` |
| Separate independent audit summary | `My Drive/HiveFlow/2026-11-29-counterclaim-v2-dev/independent-audit/summary.json`; SHA-256 `888d9ee95654051a5c064cbfc32551519f975fdd7b9a42b07f87cad81a238ace` |
| Post-capture resolution construct audit | `My Drive/HiveFlow/2026-11-29-counterclaim-v2-dev/independent-audit/hiveflow-counterclaim-v2-construct-audit-2026-11-29.json`; 1,195 bytes; SHA-256 `67f05ea2933e247869e8fd9378e60a565cc23b24e7a99cd89ca6c299c451c3e9` |

The Drive copies were re-read and hash-verified; the synchronization thread reported no errors. The private archive contains the frozen manifest, 32 raw JSON outputs, 32 scored outputs, 32 independent audit rows, hosted test records, model/runtime metadata, run log and data manifests. Public data and sealed labels remain outside GitHub. Scoring labels were opened only after all 32 raw episodes existed. The [readiness report](CONFLICT_DATA_READINESS_REPORT.md) records dataset revisions and split hashes. No confirmation case was run.

## Numerical comparison

These are **custom normalized answer-set scores**, not the datasets' official paper scores. Inference seconds sum model calls. Failures remain in each arm's eight-case denominator.

| Arm | n | Exact | Answer F1 | Resolution proxy* | Calls | Input tokens | Output tokens | Inference seconds | Errors | Selected / rejected warrants |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| `no_message` | 8 | 0.250 | 0.5000 | 0.625 | 8 | 6,820 | 307 | 34.5 | 0 | 0 / 0 |
| `full_info` | 8 | 0.125 | 0.5833 | 0.375 | 8 | 16,531 | 517 | 64.5 | 0 | 0 / 0 |
| `flat` | 8 | 0.250 | **0.6458** | 0.625 | 38 | 30,898 | 1,322 | 145.6 | 0 | 15 / 3 |
| `contrast` | 8 | 0.250 | 0.6307 | 0.625 | 38 | 30,916 | 1,298 | 139.0 | 0 | 15 / 3 |

Paired `contrast − flat`: **0 exact**, **−0.0152 F1**, 0 exact wins/0 losses/8 ties. `contrast − no_message`: **0 exact**, **+0.1307 F1**, 1 exact win/1 loss/6 ties, at 38 versus 8 calls and 32,214 versus 7,127 total tokens. `contrast − full_info`: +0.125 exact, +0.0473 F1, 1 win/0 losses/7 ties, but the eight-case central all-document arm used eight calls and 17,048 total tokens. None establishes a cost-adjusted advantage; adaptive central retrieval and IMP-style controls have not yet been run.

*The recorded “resolution proxy” is **not a valid conflict-detection measure**. The scorer compared `resolution=multiple` with the dataset conflict label, but `multiple` also describes more than one non-conflicting answer, and the model sometimes returned one answer with `multiple` or several with `unresolved`. A separate post-capture Colab audit of all 32 raw outputs found resolution/cardinality mismatches in **2/8 `no_message`, 3/8 `full_info`, 5/8 `flat` and 5/8 `contrast`** episodes. Its audit JSON is hash-verified on Drive above. These numeric proxy values are retained as originally computed, not used for scientific conclusions. The next output contract must ask for an independent typed conflict flag and validate it. Exact/F1 values above do not depend on `resolution` and remain unchanged.*

| Stratum (cases per arm) | `no_message` exact / F1 | `full_info` exact / F1 | `flat` exact / F1 | `contrast` exact / F1 |
| --- | --- | --- | --- | --- |
| ContraQA conflict (2) | **0.50 / 0.8333** | 0 / 0.6667 | 0 / 0.6667 | 0 / 0.6667 |
| ContraQA ordinary (2) | 0 / 0.3333 | 0 / 0.3333 | 0 / 0.3333 | 0 / 0.2727 |
| RAMDocs mixed (4) | 0.25 / 0.4167 | 0.25 / 0.6667 | **0.50 / 0.7917** | **0.50 / 0.7917** |

The source-window repair raised selected warrants from **3 to 15** per messaging arm and reduced rejected warrants from **16 to 3** relative to v1. All three v2 rejections were `none` responses with nonempty span ID or answers. `flat` changed four receiver answer sets; `contrast` changed five. In `ramdocs-0053`, both messaging arms repaired an incorrect local answer to exact correctness. In `healthver_114_claims_2.3.2`, both changed a correct no-message answer to an incorrect one. The selector chose different evidence in three cases, but one difference harmed F1 on an ordinary ContraQA case; the other two did not change F1. This is evidence of a working exchange interface, **not** a useful contrastive ranking rule.

All four arms scored better than their v1 counterparts after the **shared** output and citation repair: v1 `no_message` exact 0.125/F1 0.2708; v2 0.250/0.5000. V1 `full_info` had three errors; v2 had zero. The cross-version improvement cannot be attributed to peer messaging. The sampled ContraQA boolean questions now produce partially meaningful yes/no predictions, but long-form ordinary answers still have zero exactness under normalized string matching. A semantic entailment or answer-alias audit is still missing.

## Strengths, limits, paper readiness and next release

The strengths are exact original-source byte transfer without model quote copying, equal software/decoder rules across arms, complete capture, independent answer-score agreement and verified private retention. The weak points are an unchanged exact score versus `flat`, a harmful conflict flip, higher compute cost, only eight development cases, an invalid conflict proxy, two difficult long-form ordinary cases, no evidence-entailment audit and no strong adaptive central/IMP control. No run-level confidence bound from this pilot would justify generalization. **This version is not ready for a result-bearing IJCAI draft or confirmation.** It also gives no physical HA evidence.

The next release will (1) retire the present Jaccard/divergence ranker as a paper claim; (2) implement and freeze a genuinely different peer admission rule only after a closer method-level audit against [IMP, ExComm, ArbGraph and Best-of-Evidence](sources/post-hotpot-prior-art-and-conflict-scope-2026-11-29.md); (3) build fair all-document, adaptive central, IMP-style, flat and exact-emulator controls with the same source registry, output contract, model and budget; (4) run a larger balanced **development** schedule with RAMDocs ordinary/ambiguity/misinformation cells and ContraQA conflict/ordinary cells, including all failures; and (5) audit source entailment and decide a task-compatible metric before any sealed confirmation. If no rule beats `flat` and central adaptive retrieval without harming ordinary cases, narrow or abandon the algorithmic claim rather than tuning the holdout. Only a successful frozen confirmation could justify compiling new result-bearing LaTeX.

## Reproduce on Colab

Use fresh directories; the scripts enforce Colab execution and refuse overwrite. The original frozen schedule and raw outputs are in the private archive.

```bash
git clone https://github.com/dakiemdarktharr/hive.git /content/HiveFlowConflict
cd /content/HiveFlowConflict
git checkout 73b2d8c7b333049485e45f629df40758758e1359
python -m pip install -e . -r requirements-colab.txt
python scripts/colab_contracts.py --source-ref 73b2d8c7b333049485e45f629df40758758e1359 --out /content/v2-contracts-new
python scripts/ramdocs_prepare.py --root /content/HiveFlowConflict --out /content/v2-ramdocs-new
python scripts/contraqa_prepare.py --root /content/HiveFlowConflict --out /content/v2-contraqa-new
python scripts/counterclaim_pilot.py prepare --root /content/HiveFlowConflict --ramdocs /content/v2-ramdocs-new --contraqa /content/v2-contraqa-new --out /content/v2-pilot-new --config configs/counterclaim-span-id-repair.json
python scripts/counterclaim_pilot.py run --root /content/HiveFlowConflict --out /content/v2-pilot-new --readiness /content/v2-contracts-new/manifest.json
python scripts/counterclaim_score_audit.py --root /content/HiveFlowConflict --capture /content/v2-pilot-new --out /content/v2-audit-new
```

Regenerated attempts will have different creation timestamps and hashes; they must not be described as the historical capture.
