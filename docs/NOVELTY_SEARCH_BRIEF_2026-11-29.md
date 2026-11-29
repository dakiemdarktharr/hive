# Replacement-method search brief

29 November 2026. This brief fixes the next Undermind question before the free quota resets. It is a search plan, not a method selection.

**Execution status:** launched at 2026-11-29 00:00 UTC as [Replacement peer mechanism after prior art veto](https://app.undermind.ai/projects/ac6a3582-5439-405e-aa89-26eba586dfdd?path=/Replacement%20peer%20mechanism%20after%20prior%20art%20veto), now complete. Its abstract-level synthesis returned no defensible new triple; [12-paper full-text audit](REPLACEMENT_SEARCH_FULLTEXT_AUDIT_2026-11-29.md) also selected no candidate.

## Research question

For equal-rank open-weight LLM peers with partial private observations and a shared task, is there a **specific failure** that a new peer interaction rule can repair at a better externally scored quality/total-cost frontier than strong single-model and central multi-worker implementations, without harming ordinary cases? A centralized exact emulator of the same rule is a parity control, so the primary claim should be about the rule, not intrinsic topology superiority.

## Exclusions from the novelty claim

Already close or empirically negative here: process recovery; generic disagreement and read-only checking; ancestry-aware voting; robust/credal value-of-information alone; missing-hop obligation registers and negative-search receipts; adaptive source rereading; query-first message compression; receiver-specific interpretation probes; recipient-aware private disclosure; dynamic model/role/topology routing. The source-backed boundaries are in [research reset](RESEARCH_RESET.md), [MuSiQue veto](MUSIQUE_NOVELTY_VETO_2026-11-29.md), [privacy screen](PRIVACY_DIRECTION_SCREEN_2026-11-29.md) and [ADR-003](ADR-003-evidence-ambiguity.md). Do not count combining two inherited primitives as novelty without a distinct estimand, decision rule or failure mechanism.

## What the next search must return

1. At most three candidate **failure–intervention–benchmark** triples. For each, give the nearest primary algorithm, the exact mechanism-level difference, and a counterexample or expected adverse regime. Return “none” if no candidate survives.
2. Prefer public tasks with an official or deterministic scorer and enough paired episodes for development and untouched confirmation. Include source licensing, held-out label separation, open-weight 7–8B feasibility on serial Colab GPU, and whether the official score needs a paid judge.
3. Specify matched controls: strong single-model workflow including a OneFlow-style sequential simulator, capable central multi-worker baseline, exact central emulator, closest specialized prior, fixed/random policy and no-message/ordinary-case ablations. Charge all prompts, outputs, calls, tools, communication and failed attempts.
4. Separate a benchmark-only novelty opportunity from a workflow method. A candidate without a causal method and an executable evaluation path does not authorize a model pilot or an IJCAI result section.

Search English scholarly work available by 29 November 2026; inspect full method/evaluation text for load-bearing collisions. The previous Undermind 231-paper result was an abstract/metadata search, and its full-PDF follow-up remains due after the quota reset. New web full-text screens do not count as Undermind PDF reads.

## Last measured baseline

On the frozen 360 MuSiQue answerable train-development cases at six surfaced paragraphs, peer bridge β=1 covered complete annotated support in **96**, static global BM25 in **70**, and matched central adaptive β=1 in **108**. This is a negative retrieval screen, not answer accuracy. [Raw archive, commands and limits](MUSIQUE_BRIDGE_SCREEN_DEV_REPORT.md). No replacement workflow has run. The next release must first pass this brief's novelty and feasibility gates, then execute a Colab pilot with full raw retention. Paper readiness remains negative until a positive matched-control confirmation exists.
