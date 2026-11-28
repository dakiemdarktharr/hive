# Original-label structural decoding after compact regression

Compact v3 removed malformed outputs but regressed rationalized F1. Its 128-episode result and the unlaunched compact six-arm prototype remain intact. The next six-arm development pilot uses `per_document_predictions_v2_constrained`: the **original v2 full-label prediction prompt**, with a decoder-side structural schema. No shorthand labels or rationale-string recoding is used. Direct, refinement, voting, worker union, direct-prune and peer-prune all receive the same model, decoder, validator, repairs, tools and budgets.

The model still emits the familiar `predictions` list with `doc_id`, full `SUPPORT`/`CONTRADICT`/`NOT_ENOUGH_INFO` labels and a sentence array. The public schema requires the list length and object fields, enumerates actual document IDs, and binds each document branch to its available zero-based sentence IDs. Every normalized valid old answer remains expressible, including arbitrary document/sentence order. Document multiplicity, the three-rationale maximum, duplicated rationale sentences and label/empty consistency require native post-validation; the decoder is not advertised as enforcing every cross-field rule or semantic truth. One bounded charged repair remains available to all arms.

This separates the original prompt from the compact representation intervention, although constrained sampling itself can still change semantics. Do not attribute the prior regression to shorthand alone. Real data must verify identical original extraction prompt hashes across old and new arms. The new tests check prompt equality, every arm's native constrained interface and costs, legal old answer shapes, reference guards and the continuing need for post-validation. A six-fixture real tokenizer audit covers both historical compact and native schemas before weights load. Quality remains unverified until the complete frozen schedule and evaluator finish.

The prepared schedule is 32 reused training tasks × six arms = 192 episodes, seed 197, common four-call/24k-token/eight-tool maxima. It is neither confirmation nor a novel adaptive HiveFlow method. Gold remains evaluator-only after all predictions. A repaired syntax contract is insufficient evidence of a gain, and the stronger original-format F1 baseline stays in every release report. The fixed pruning reviewer remains fallible, equal-rank and available identically to direct and peer controls.

```bash
# Hosted Colab only; passing same-source contracts and tokenizer audit first.
python -m hiveflow.cli scifact-pruning-prepare --config configs/scifact-pruning-native-pilot.json --data /content/hiveflow-scifact-data --out /content/NEW_NATIVE_PRUNING_PLAN
python -m hiveflow.cli scifact-preflight --data /content/hiveflow-scifact-data --out /content/NEW_NATIVE_PRUNING_PLAN --readiness /content/CONTRACTS/manifest.json
```

[Full compact regression](SCIFACT_COMPACT_CAPTURE_REPORT.md), [fixed pruning rules](SCIFACT_PRUNING_CONTROLS.md), [novelty/risk limits](sources/undermind-adaptive-risk-audit-2026-11-28.md). The repaired native-format CPU readiness passed, and the later [192-episode T4 pilot](SCIFACT_NATIVE_PRUNING_PILOT_REPORT.md) completed. No new result-bearing manuscript is compiled.

## Readiness attempt 1: decoder failure retained

Source `fe096356373909e6b6668ea6af7092dc1f7bc50e`, hosted Colab CPU, 117/117 same-source contracts passed in 5.29 s. The subsequent real Qwen-tokenizer/LMFE audit failed before official rescoring or model inference. The third native fixture is a valid original-format answer with three rationale sentences; LMFE 0.11.3 with nested `maxItems: 3` forbade its comma before the third sentence. A hosted diagnostic identified native fixture 3, token index 15 and the prefix `{"predictions":[{"doc_id":"11","sentences":[2,0`. Exploratory probes on the same runtime found that `maxItems: 4` and an omitted maximum accepted that fixture; omitting the maximum also accepted a three-document fixture containing a 25-sentence public abstract. These probes are engineering diagnostics, not a passed frozen audit.

The repaired source removes that decoder-side maximum and keeps the original shared post-validator's one-to-three rationale rule. It also adds a three-document tokenizer fixture. The [failed-run receipt and full logs](../evidence/native-protocol-2026-11-28/attempt1-receipt.json) remain public; private notebook recovery also retains the cloud UI diagnosis. The native six-arm GPU pilot has not launched.

## Readiness attempt 2: structural checks passed

Source `25f3beef0ee675c7c7f78c9ff286c5d07df11200` passed 117/117 hosted CPU contracts, 7/7 real tokenizer/LMFE fixtures, and 792/792 original-scorer comparisons on the *previous* compact predictions. The [numerical receipt](../evidence/native-protocol-2026-11-28/attempt2-receipt.json) and [release report](SCIFACT_NATIVE_READINESS_REPORT.md) record exact pins and limits. The compact completed-packet gold-only ceiling is 19/32 including 14 empty-gold tasks; no captured success requires multiple methods. No new native-format model output or six-arm result exists yet.
