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

This is another novelty candidate, not a claim of an original algorithm. Counterexample-guided methods, discriminative generated tests, active verification and value-of-computation are strong overlap risks. [Undermind disconfirmation search](https://app.undermind.ai/projects/ac6a3582-5439-405e-aa89-26eba586dfdd?path=/Action-disagreement%20tests%20%E2%80%94%20novelty%20disconfirmation) is running. Freeze a final contribution only after method-level comparison and a measurable advantage over those controls. Preserve equal-rank peers throughout.

The current code remains useful for protocol tests, explicit failure evidence, and controlled baselines. Do not relabel it as the stronger algorithm or run a large confirmation campaign before this gate is resolved.
