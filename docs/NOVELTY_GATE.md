# Novelty gate: current algorithm versus a stronger research candidate

The runtime's viability and a paper's algorithmic novelty are separate questions. The current one-step binary RICE prototype is **not sufficient evidence of high novelty**.

Let A be the no-message candidate and B the message candidate. With deterministic public validity checks:

| A passes | B passes | Binary RICE | Sequential message + public gate |
|---|---|---|---|
| false | false | A, inconclusive | A after B fails |
| false | true | B | B |
| true | false | A | A after B fails |
| true | true | A, inconclusive | B |

Thus the policies select different actions chiefly in the case where the checker provides no distinction. More paired compute alone does not create a signal about semantic message utility. This is a structural limitation, not an empirical claim that every stochastic rollout is identical.

Before confirmation, investigate whether an action difference can guide a useful additional **public** observation/test: choose a test that distinguishes the pending alternatives, charge it, and abstain when its mapping to the goal is unverified. Compare against single-candidate verification, two no-message candidates plus the same test generator, self-refine, and full-scan testing under matched budgets. Hidden benchmark results remain offline evaluation only.

This is another novelty candidate, not a claim of an original algorithm. Counterexample-guided methods, discriminative generated tests, active verification and value-of-computation are strong overlap risks. [Undermind disconfirmation search](https://app.undermind.ai/projects/ac6a3582-5439-405e-aa89-26eba586dfdd?path=/Action-disagreement%20tests%20%E2%80%94%20novelty%20disconfirmation) completed with 132 papers. Four closest full texts were audited: [BLACKSWAN](https://arxiv.org/abs/2611.02950), [TwinCheck](https://arxiv.org/abs/2609.26911), [DART](https://arxiv.org/abs/2512.07132), and [Best-of-Evidence](https://arxiv.org/abs/2607.20950). Generated action-specific tests, pairwise alternatives, disagreement-triggered tool use and cost-aware evidence acquisition are already present across these works. The remaining candidate is the message-conditioned recipient pair and its explicitly contrastive probe contract, not those broad ingredients. [Full audit](sources/undermind-action-tests-fulltext-2026-11-28.md).

Decision: **no-go for a strong novelty claim about binary RICE**. [CMT](ALGORITHM_SPEC.md) is implemented as a narrow protocol prototype; source `689d07a` passed 56 Colab contract tests. It has no real-model CMT advantage result and is not established as highly novel. The author's new [research reset](RESEARCH_RESET.md) reopens the choice of mechanism. Freeze a final contribution only after method-level comparison and a measurable advantage over disconfirming controls. Preserve equal-rank peers throughout.

The current code remains useful for protocol tests, explicit failure evidence, and controlled baselines. Do not relabel it as the stronger algorithm or run a large confirmation campaign before this gate is resolved.

The next provisional direction is [split-conflict handoff with equal-rank peers](CONFLICT_HANDOFF_NOVELTY_AUDIT.md). Recent work makes the handoff failure concrete, while several papers already cover conflict memory, evidence contracts, and explicit peer stances. The proposed routing/certificate mechanism still needs a method-level Undermind audit and a central exact-emulator comparison.
