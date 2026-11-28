# Fixed source-scoped evidence-pruning controls

These are strong controls motivated by the oracle's false-positive pruning opportunity, not the new HiveFlow contribution. Both use the shared compact decoder and the same public full source context, candidate labels and sentence IDs. They never see evaluator labels, oracle choices or hidden quality. Direct-prune uses one direct extraction followed by one source-scoped pruning call; peer-prune uses the three independent document extractions followed by that identical pruning action. Existing direct, refinement, voting and worker-union arms remain in the same six-arm schedule.

The review may only keep or drop each original evidence packet. It cannot add documents, alter labels or invent a better rationale. The prompt checks the entire abstract for scope/negation/causality/quantifier qualifiers and asks whether the original label and rationale are both justified. Its K/N verdict is another fallible model output, not a truth certificate. An empty proposal skips only the extra review. Every admitted call, format repair, reservation and denied-budget event is retained. If extraction consumes the four-call budget, pruning cannot obtain a free extra call or silently report a partial parent success.

Any equal peer can perform the temporary review; the identity rotates deterministically by public claim ID/seed. It is not a permanent manager/judge and its distinct identity does not imply independent errors. Centralized emulation gets the same review prompt/context and tools. This schedule measures the extraction/pruning policy, not a physical distributed-system advantage.

Freeze 32 already-used training tasks, all six arms, seed 197, the same source/model/data pins and four-call/24k-token/eight-tool maxima per task. Record native rationalized abstract/sentence F1, exact complete outcomes, empty-answer control, false-positive/false-negative counts, protocol failures, actual model/tool tokens/calls and episode wall/CPU time. Tasks remain statistical units. No selection by gold, no post-hoc removal of failures, no pooling repeated development attempts as confirmation. The new schedule is prepared only; same-source hosted contracts and tokenizer checks precede inference.

```bash
# Hosted Colab only, after same-source readiness.
python -m hiveflow.cli scifact-pruning-prepare --data /content/hiveflow-scifact-data --out /content/NEW_PRUNING_PLAN
python -m hiveflow.cli scifact-preflight --data /content/hiveflow-scifact-data --out /content/NEW_PRUNING_PLAN --readiness /content/CONTRACTS/manifest.json
```

Strength: matches a capable single-agent pruning control and full source access instead of using a syntax-fragile comparator. Limitation: fixed one-round pruning may discard true evidence or reinforce the same model's misconception; no risk guarantee, calibrated model set, adaptive acquisition or useful peer interaction has been established. A positive result for these controls would be engineering evidence, not sufficient novelty. [Undermind overlap audit](sources/undermind-fragment-admission-audit-2026-11-28.md), [oracle limits](SCIFACT_FRAGMENT_AUDIT.md), [shared infrastructure](SCIFACT_COMPACT_PROTOCOL.md).

Hosted readiness: source `b644aca` passes 109/109 tests in 4.310 s, including all six arms under the common decoder, source-scoped keep/drop validation, charged review and repair budget exhaustion. No model inference or scorer execution in this CPU run. [Receipt](../evidence/pruning-controls-2026-11-28/cpu-attempt1-receipt.json), [CPU notebook](../notebooks/Colab_SciFact_Pruning_Contracts.ipynb). The 192-episode six-arm pilot is not yet launched; the preceding 128-episode common-decoder capture remains in progress.
