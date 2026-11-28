# Research checkpoint, 28 November 2026

Status: active redesign and novelty audit. No new paper-ready algorithm or verified effectiveness gain.

| Evidence | Result | Interpretation |
|---|---|---|
| Latest completed contracts, source ce6ec8e | 81/81 pass, 1.458 s on Colab T4 | Shared output contracts, charged repair and self-refinement; no model effectiveness inference from tests |
| SciFact preflight R2, same six training claims | Workers/direct/self-refine abstract F1 0.50/0.40/0.40, sentence F1 0.2353/0.16/0.16; total tokens 14,812/13,058/22,807 | 18/18 retained episodes, 0/1/1 protocol errors; no proposed adaptive policy, no fresh confirmation |
| Existing 7B authored ordinary fixture | Single agent 1/1 at 723 tokens; self-refine 1/1 at 2,435; binary RICE 1/1 at 2,545, per topology | RICE costs 3.52 times the single-agent tokens for identical observed success; one observation per cell |
| New broad Undermind audit | 257 papers; four targeted full-text answers | Shared state, queues and equal workers are already close prior art; no intrinsic topology advantage established |
| New assumption/synchronization audit | 169 papers; four additional targeted full-text answers | ATR closely covers executable decision justifications and selective revalidation; reject this broad novelty claim |
| New evidence-lineage audit | 170 papers; six targeted full-text answers and two semantic searches | Deduplication, active retrieval and shared-bias planning already exist. A model-set/acquisition candidate remains provisional, with classical overlap |

Strengths: equal worker permissions, retained failures, raw evidence and hashes, explicit per-attempt tool costs, public/hidden evaluator separation, and a working Colab test pipeline. The latest contracts include private-history isolation, bounded row predicates and separate memory-factor analysis.

Weaknesses: only six unique external development claims, no new method-versus-strong-control gain, one GPU serial model execution, incomplete arbitrary-write/long-trajectory AppWorld validation, and substantial prior-art overlap. Worker union regressed from four to three complete successes after the shared schema changed; preserve both attempts. Self-refinement added tokens without improving predictions here. Some provider full-text answers read old versions; [version cautions](sources/version-cautions-2026-11-28.md) prevent mixing their numbers with current abstracts. Counts of papers are search coverage, not a measure of evidentiary strength or independent replication.

Paper readiness remains insufficient. Do not compile a new result-bearing draft from these contracts or relabel the old smoke as positive effectiveness evidence. [ADR-003](ADR-003-evidence-ambiguity.md) now specifies the development candidate, peer state, interactions and gates. Its finite-model kernel and serial harness pass contracts, including joint dependence, robust versus Bayesian decisions, misspecification, failed-query accounting and central-emulator equality. The external model-set construction and acquisition adapter are not implemented. Next: freeze mechanism diagnostics, implement a development-only observable external query interface, then run a bounded real-model pilot. Only then estimate a held-out confirmation campaign. [Benchmark feasibility and exposure limits](EXTERNAL_EVIDENCE_FEASIBILITY.md).

[Reproducible Colab notebook](../notebooks/Colab_Evidence_Contracts.ipynb), [attempts and failures](ATTEMPTS.md), [latest receipt](../evidence/evidence-ambiguity-2026-11-28/cpu-attempt1-receipt.json), [next milestone](ADR-003-evidence-ambiguity.md#experiments-and-gates).

Latest external evidence: [SciFact R2 receipt](../evidence/scifact-2026-11-28/gpu-attempt2-receipt.json), [reproducible T4 notebook](../notebooks/Colab_SciFact_Preflight.ipynb), [preflight contract and commands](SCIFACT_PREFLIGHT.md). Next executable gate: [exact mechanism diagnostics](EVIDENCE_DIAGNOSTICS.md). This diagnostic code has been statically parsed but has not yet passed hosted tests or executed its schedule.
