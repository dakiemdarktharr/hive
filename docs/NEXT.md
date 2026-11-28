# Next release goals

Current scope: [research reset](RESEARCH_RESET.md). The list below records the earlier CMT roadmap; items 2–4 are now implemented at protocol level and have passed Colab contract tests, but no real-model CMT advantage is established. A new contribution has not been selected. Complete the new mechanism audit before scheduling its experiments; keep the v0.1 report and old negative evidence intact.

1. Extend the passing AppWorld discovery/error-isolation/completion-marker/evaluator preflight to arbitrary app writes and long trajectories. Final-source contracts already pass 31/31 on CPU Colab. Keep protected raw task/evaluator traces in the author's archive; publish content-free receipts/hashes.
2. Implement peer-local histories and tool-derived handoff capsules. Give centralized workers the same observations, retrieval, tools and context budget. Keep the current redundant shared-history regime as a negative control.
3. Implement [CMT](ALGORITHM_SPEC.md), its grounded predicate DSL, read-only API allowlist and budgeted probe controller. It is currently a specification. Test grounding errors, forbidden writes, malformed predicates, stale state, timeout and abstention on Colab.
4. Build disconfirming controls: single-action refutation adapted; two no-message candidates with the same probes; same-menu random/full-scan; binary RICE, public gate and self-refine. Report common maximum envelopes and realized cost frontiers separately.
5. Establish useful external solver quality on dev before the 12-task × 3-seed pilot. Keep schema/API failures. Do not tune on holdout. Stop the algorithm claim if controls explain the gain.
6. Add a second benchmark/model cohort only after its Colab gate passes. WebShop is conditional and unimplemented; authored tasks cannot substitute for it.
7. Estimate power/CU on dev, then freeze control/task IDs/N/endpoints/source/model/config/analysis before confirmation. Keep favourable, ordinary and adverse strata, nulls and shortages.
8. The sole author writes initial prose. Polish supplied text concisely, audit claims/citations, compile named/anonymous PDFs and check anonymization/KBS overlap.

No large confirmation campaign is scheduled automatically by opening the smoke notebook. Current implementation status for each experiment is in `configs/experiment_registry.json`.
