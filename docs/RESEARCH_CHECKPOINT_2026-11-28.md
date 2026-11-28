# Research checkpoint, 28 November 2026

Status: active redesign and novelty audit. No new paper-ready algorithm or verified effectiveness gain.

| Evidence | Result | Interpretation |
|---|---|---|
| Latest CPU Colab contracts, source 6baa8a6 | 70/70 pass, 1.866 s | Includes 14 new evidence-kernel/peer protocol contracts; no model effectiveness inference |
| Existing 7B authored ordinary fixture | Single agent 1/1 at 723 tokens; self-refine 1/1 at 2,435; binary RICE 1/1 at 2,545, per topology | RICE costs 3.52 times the single-agent tokens for identical observed success; one observation per cell |
| New broad Undermind audit | 257 papers; four targeted full-text answers | Shared state, queues and equal workers are already close prior art; no intrinsic topology advantage established |
| New assumption/synchronization audit | 169 papers; four additional targeted full-text answers | ATR closely covers executable decision justifications and selective revalidation; reject this broad novelty claim |
| New evidence-lineage audit | 170 papers; six targeted full-text answers and two semantic searches | Deduplication, active retrieval and shared-bias planning already exist. A model-set/acquisition candidate remains provisional, with classical overlap |

Strengths: equal worker permissions, retained failures, raw evidence and hashes, explicit per-attempt tool costs, public/hidden evaluator separation, and a working Colab test pipeline. The latest contracts include private-history isolation, bounded row predicates and separate memory-factor analysis.

Weaknesses: no external LLM task success study, no new method-versus-strong-control gain, one GPU serial model execution, incomplete arbitrary-write/long-trajectory AppWorld validation, and substantial prior-art overlap. Some provider full-text answers read old versions; [version cautions](sources/version-cautions-2026-11-28.md) prevent mixing their numbers with current abstracts. Counts of papers are search coverage, not a measure of evidentiary strength or independent replication.

Paper readiness remains insufficient. Do not compile a new result-bearing draft from these contracts or relabel the old smoke as positive effectiveness evidence. [ADR-003](ADR-003-evidence-ambiguity.md) now specifies the development candidate, peer state, interactions and gates. Its finite-model kernel and serial harness pass contracts, including joint dependence, robust versus Bayesian decisions, misspecification, failed-query accounting and central-emulator equality. The external model-set construction and acquisition adapter are not implemented. Next: freeze mechanism diagnostics, implement a development-only observable external query interface, then run a bounded real-model pilot. Only then estimate a held-out confirmation campaign. [Benchmark feasibility and exposure limits](EXTERNAL_EVIDENCE_FEASIBILITY.md).

[Reproducible Colab notebook](../notebooks/Colab_Evidence_Contracts.ipynb), [attempts and failures](ATTEMPTS.md), [latest receipt](../evidence/evidence-ambiguity-2026-11-28/cpu-attempt1-receipt.json), [next milestone](ADR-003-evidence-ambiguity.md#experiments-and-gates).
