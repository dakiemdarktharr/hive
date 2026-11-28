# Research reset: find and confirm a useful peer workflow mechanism

28 November 2026, updated 29 November. This is the active research process requested by the author. The v0.1 release and its unfavourable results remain historical evidence; its preparation milestone is not the new goal's completion. The later [MuSiQue retrieval screen](MUSIQUE_BRIDGE_SCREEN_DEV_REPORT.md) also failed its matched central-adaptive gate (96 versus 108 of 360 answerable complete-support cases at β=1), and the [obligation design was vetoed](MUSIQUE_NOVELTY_VETO_2026-11-29.md) after primary-paper comparison. No replacement method is selected yet.

A [privacy-constrained peer exchange screen](PRIVACY_DIRECTION_SCREEN_2026-11-29.md) also found close recipient/channel, scoped disclosure and contextual risk-planning methods. The narrower idea of protecting both the requester's information need and the responder's evidence remains only a hypothesis, without a verified algorithm or benchmark result.

[MASBench feasibility](MASBENCH_FEASIBILITY_SCREEN_2026-11-29.md) identifies a released partial-observation benchmark with deterministic reasoning, scheduling and game scores, but no HiveFlow run. Its published protocol/memory/routing factors are close controls, and its message-only cost and omitted-unanswered Reasoning convention require recomputation before any fair comparison.

## Question and search boundaries

Which mechanism helps equal-rank language-model agents solve stateful tool tasks at a better quality/cost frontier than strong single-agent and centralized multi-worker controls? Separate a protocol improvement from an effect of peer topology. A centralized implementation can emulate many peer policies; merely renaming a scheduler is not a contribution.

The new [Undermind search](https://app.undermind.ai/projects/ac6a3582-5439-405e-aa89-26eba586dfdd?path=/Peer%20workflow%20advantage%20mechanisms%20and%20disconfirmation) was launched on 28 November 2026. It covers scholarly work on mechanisms, favourable and adverse regimes, nearest alternatives and benchmark evidence. No publication-year filter was imposed; the observation cutoff is the search date. English-language goal wording and the provider's corpus limit coverage. This is a targeted research audit, not an exhaustive systematic review.

Include primary papers with an explicit mechanism, comparable baseline or useful disconfirmation. Trace empirical claims to full text and inspect the nearest methods before choosing a new algorithm. Reviews can guide discovery but do not count as independent replications. Do not infer novelty from a missing search hit or from changing a method's name.

Previous audits found substantial overlap for recipient-conditioned evidence valuation, recovery, disagreement-triggered checks, counterfactual read-only tests and cost-aware evidence acquisition. Binary RICE fails the strong novelty gate. CMT is now a tested protocol prototype, but its algorithmic novelty and real-model advantage remain unestablished. Neither is the default destination of this reset.

[OneFlow](https://arxiv.org/html/2601.12307) provides a particularly demanding single-model control: under stated visible-history and decoding assumptions, a homogeneous multi-agent workflow can be simulated by one model with the same transcript distribution, sometimes with KV-cache savings. Local private histories may alter the exact cache advantage but do not by themselves refute simulation if the controller is allowed to keep separate contexts. A future HiveFlow method must compare against a strong sequential one-model implementation as well as a centralized multi-worker emulator; role labels alone cannot establish a quality gain.

Switching to heterogeneous backbones or cost-aware collaboration alone is also insufficient as a novelty fix: [MeterRouter](https://arxiv.org/html/2611.34327) already chooses roles, models, incoming connections and stopping under a per-query budget, while OneFlow compares a heterogeneous pilot. A new method would need a different failure mode and a quality/cost effect that survives model-pool and total-inference-cost controls.

The first new search returned 257 papers and motivated a monotonicity/assumption synchronization audit. Its narrower follow-up returned 169 papers and identified ATR as a close match for executable decision assumptions and selective revalidation. **Do not develop this broad mechanism as the new contribution.** [Search record](sources/undermind-minimal-sync-search-2026-11-28.md). Eight new targeted full-text answers were retained; several use older PDFs, so [version cautions](sources/version-cautions-2026-11-28.md) apply.

A further search now examines evidence ancestry and useful independent contributions: when multiple agreeing peers inherit the same observation, can a workflow avoid double-counting and buy genuinely additional evidence at lower total cost? This is an open selection question. Ancestry does not prove statistical independence, and classical distributed fusion and modern evidence-aware LLM methods are required disconfirming comparisons. Do not implement a provenance graph and call it novel without this audit.

That audit completed with 170 papers and six targeted full-text answers, including CAMA, Epistemic Sybil Resistance, CPB, GraphEcho and JABER. Simple provenance voting and active retrieval are already covered. [ADR-003](ADR-003-evidence-ambiguity.md) selects a **development candidate** around a model set, conditional decision stability and the choice between investigating provenance and buying another observation. A bounded kernel and serial equal-peer/emulator harness are implemented and awaiting Colab validation. Generic robust planning is inherited; high novelty and external effectiveness are still unproven. [External benchmark feasibility](EXTERNAL_EVIDENCE_FEASIBILITY.md) records native permissions and the prohibition on exposing scorer-only lineage as a query result.

## Selection gates

1. State one practical failure of existing strong controls, and a mechanism that could address it. Identify the closest prior algorithm and the exact difference; label inherited primitives.
2. Define each peer's state, rights, observations, decision policy, message contract and event order. All peers share the same permissions and class; neutral infrastructure does not become an unaccounted manager or evaluator.
3. Give centralized workers the same tools, observations, retrieval, checks, context limits and scheduling resources. Include a centralized implementation of the proposed protocol to test whether topology explains anything.
4. State the expected favourable regime, an ordinary regime and a credible adverse regime before running them. Include a simpler mechanism-matched control and removal/randomization ablations that could explain away a gain.
5. Validate the external task adapter and useful model behaviour in a bounded preflight before a development grid. Authored diagnostic fixtures remain separate from public-benchmark evidence.
6. Estimate cost and uncertainty on development data. Lock tasks, source/model/configuration hashes, budgets, endpoints, failure handling, statistical unit and analysis before held-out confirmation. Repeated seeds of the same task are clustered; incomplete and failed runs stay in denominators.
7. Accept a positive claim only at its supported scope: a reproducible quality/cost advantage against the strongest relevant controls, with uncertainty, overhead and adverse results reported. A successful toy fixture or one favourable seed cannot pass this gate. A topology claim additionally needs a topology contrast that survives shared-policy controls.

## Execution and evidence

Use hosted Colab Pro+ through the cloud browser for tests and inference. No local benchmark/inference, rented GPU or paid model API. One hosted GPU serializes model inference, so do not attribute inference speedup to peer parallelism. Freeze and retain raw prompts, outputs, tool attempts, failures, costs, timings, source/model/configuration hashes and schedules. Keep protected benchmark content in the author's archive and publish content-free receipts where distribution is restricted.

Development can change the method and abandon candidates after negative results. It cannot relabel old negative results, tune on confirmation tasks or stop confirmation as soon as a positive result appears. A failed locked confirmation requires a new disclosed research cycle and genuinely untouched confirmation data.

## Current verified boundary

At source `689d07ac576c24376262481a70071ec7c6b4b702`, hosted CPU Colab passed 56/56 contract tests in 1.47 s. This verifies bounded predicates, private-history isolation, budget accounting and study factors; it is not an LLM effectiveness result. The AppWorld adapter preflight was reused only after adapter hash equality, and the unchanged process experiment was not rerun. [Receipt](../evidence/cmt-2026-11-28/cpu-attempt2-receipt.json).

The only completed 7B workflow comparison remains one authored task/seed: single agent, self-refine and binary RICE each succeeded, while RICE used 3.52 times the single-agent tokens. No new workflow advantage has been established. [Historical release](RELEASE.md).

## Paper gate

Compile the new architecture/experiment/result draft only after a positive result passes the confirmation gate. The author is solely Lưu Anh Khôi, UEH. Under the recorded IJCAI policy, the sole author supplies initial manuscript prose; generated figures, tables, technical specifications and editorial help do not substitute for that prose. Keep KBS and IJCAI contributions distinct and recheck the official policy before submission.
