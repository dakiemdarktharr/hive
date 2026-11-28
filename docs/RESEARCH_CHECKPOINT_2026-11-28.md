# Research checkpoint, 28 November 2026

Status: active redesign and novelty audit. No new paper-ready algorithm or verified effectiveness gain.

| Evidence | Result | Interpretation |
|---|---|---|
| Latest CPU Colab contracts, source 689d07a | 56/56 pass, 1.47 s | Protocol implementation correctness in the tested cases; no model effectiveness inference |
| Existing 7B authored ordinary fixture | Single agent 1/1 at 723 tokens; self-refine 1/1 at 2,435; binary RICE 1/1 at 2,545, per topology | RICE costs 3.52 times the single-agent tokens for identical observed success; one observation per cell |
| New broad Undermind audit | 257 papers; four targeted full-text answers | Shared state, queues and equal workers are already close prior art; no intrinsic topology advantage established |
| New assumption/synchronization audit | 169 papers; four additional targeted full-text answers | ATR closely covers executable decision justifications and selective revalidation; reject this broad novelty claim |

Strengths: equal worker permissions, retained failures, raw evidence and hashes, explicit per-attempt tool costs, public/hidden evaluator separation, and a working Colab test pipeline. The latest contracts include private-history isolation, bounded row predicates and separate memory-factor analysis.

Weaknesses: no external LLM task success study, no new method-versus-strong-control gain, one GPU serial model execution, incomplete arbitrary-write/long-trajectory AppWorld validation, and substantial prior-art overlap. Some provider full-text answers read old versions; [version cautions](sources/version-cautions-2026-11-28.md) prevent mixing their numbers with current abstracts. Counts of papers are search coverage, not a measure of evidentiary strength or independent replication.

Paper readiness remains insufficient. Do not compile a new result-bearing draft from these contracts or relabel the old smoke as positive effectiveness evidence. The next milestone is selecting a mechanism after the evidence-lineage/independence audit, specifying peer state and interactions, and testing a bounded external preflight. Only then build a prospective development schedule and estimate a held-out confirmation campaign. [Active scope and gates](RESEARCH_RESET.md).

[Reproducible Colab commands](../README.md#reproduce-in-colab), [attempts and failures](ATTEMPTS.md), [latest receipt](../evidence/cmt-2026-11-28/cpu-attempt2-receipt.json), [next milestone](RESEARCH_RESET.md#selection-gates).
