# ADR-003: Develop evidence allocation under uncertain dependence

Status: development candidate, not a high-novelty or effectiveness claim. Supersedes CMT as the direction being prototyped; CMT and all historical evidence remain available.

Further prior-art caution (29 November): [Iskandar, *Value of Information under Imprecise Probabilities*](https://arxiv.org/html/2607.06570) explicitly treats weakly identified dependence and finite sets of probability measures, distinguishes rule-specific value from a fixed-measure VOI envelope, and studies sample-information decisions. This removes any defensible claim that a credal/model set plus robust value of a metadata or observation query is novel by itself. A HiveFlow contribution would have to lie in a new, validated model-set construction from peer evidence and an externally useful policy, with Iskandar-style VOI and fixed-measure envelopes as controls. Neither has been demonstrated.

The first exact diagnostic is complete. It exposes a risk/coverage tradeoff, silent misspecification and a rectangularity counterexample; it does not establish superiority over Bayesian planning. Keep this kernel as a control while developing the model-set construction and external interface. [Numerical report and next development gates](MECHANISM_REPORT_2026-11-28.md).

## Why this candidate

The lineage audit returned 170 papers. CAMA already combines dependence inference and active retrieval; Epistemic Sybil Resistance distinguishes ancestry from statistical independence; GraphEcho shows that reducing repeats can lose useful evidence; JABER already plans evidence acquisition with a joint shared-bias belief. [Audit and metadata](sources/undermind-lineage-fulltext-2026-11-28.md), [additional comparisons](sources/undermind-robust-acquisition-fulltext-2026-11-28.md).

The candidate question is narrower: can peers use an explicit *set* of plausible evidence/dependence models to decide whether to inspect provenance or acquire a further observation under one budget, improving the decision/cost frontier when a point dependence estimate is unreliable? Model-set decision stability and the metadata/observation trade-off differ from the closest inspected LLM methods. Robust sequential decisions, imprecise beliefs and value of information are inherited ideas. The semantic search retrieved Kowalski et al. 2023 on evidential value of information and Min 2025 on uncertain signal structure; their full text has not been audited. Novelty is **provisional with material classical overlap**, not established by absence from the inspected papers.

Do not keep launching broad searches instead of testing a falsifiable mechanism. Build a bounded kernel, test its failure cases, and then assess whether the model-set construction and acquisition policy provide a distinct and useful contribution. A generic minimax Bellman recursion alone is not the contribution.

## Agent and workflow architecture

Every peer runs the same class and has identical read, query, publish and finalization permissions. No model serves as a manager or privileged truth judge. A scheduler selects which peer executes a turn; a centralized emulator runs the same policy over the same packets. Neutral infrastructure stores immutable observations, provenance envelopes, budgets and event revisions.

```mermaid
flowchart LR
  P1[Peer 1] <--> B[Evidence board: observations, possible ancestry, budget, events]
  P2[Peer 2] <--> B
  P3[Peer 3] <--> B
  P1 <--> P2
  P2 <--> P3
  P3 <--> P1
  B --> K[Shared deterministic ambiguity and acquisition kernel]
  K --> Q[Selected evidence or metadata query]
  Q --> T[Public tool gateway]
  T --> B
  K --> F[Decision and conditional stability record]
```

Each peer has (1) private observation/context history, (2) an inbox of immutable claim/receipt references, (3) a model interface for extracting task-relevant evidence, (4) the shared deterministic policy, and (5) a publisher that attaches evidence references and consumes the same global budget. Local roles rotate. All model extraction calls are charged, including failures. The board contains receipt references and declared uncertainty, not hidden truth or a fabricated independent-source flag.

```mermaid
flowchart TB
  I[Inbox and public task] --> C[Bounded local context]
  C --> E[Same open-weight model: extract or reason]
  E --> R[Claim plus receipt references]
  R --> U[Uncertainty interface: known facts, possible dependencies, unknowns]
  U --> A[Same acquisition and stopping policy]
  A --> X[Query proposal or final decision]
  X --> O[Atomic publish and budget accounting]
```

Interactions use `OBSERVATION`, `CLAIM`, `QUERY_PROPOSAL`, `QUERY_RESULT`, `MODEL_SET_REVISION` and `DECISION` records. Messages reference existing IDs; a peer cannot manufacture a tool receipt or label its own output independent. Any peer may propose the next query or finish; the common policy and revision check determine whether the proposal is applicable. A later revision invalidates a stale proposal before spending its budget. Messages and scheduling are infrastructure mechanisms, not a new research claim.

## First bounded kernel

Use a finite model pool. Each model specifies a joint distribution over a binary task outcome and a finite set of possible observable query results. Dependence is represented by the joint distribution, rather than multiplying report marginals. Models are supplied from public metadata and development-calibrated assumptions; online code never sees the evaluator's true model or task answer. Each query has a positive integer tool cost, and both metadata and observation queries draw from the same budget.

At each step, condition every feasible model on the actual observed results. Terminal actions are label 0, label 1 and abstain, with a disclosed fixed abstention loss. The robust policy minimizes the worst model-conditional expected loss. A bounded lookahead compares terminal loss with query cost plus the worst model's expected continuation value. It uses a rectangular robust recursion: the worst model may differ across future branches. This is a conservative surrogate, not an optimal policy for every fixed-model ambiguity problem. The Bayesian model-averaging control instead conditions joint model/world mass and uses the same action set, costs, horizon and recursion depth.

An output records per-model probabilities, the risk interval, each model's preferred terminal action, and whether the selected answer is preferred across all retained models. This is **conditional decision stability**, not a truth/safety guarantee. The true process can be outside the pool; source IDs do not prove independence. If all models assign zero probability to an observation, report model misspecification and abstain rather than deleting the inconvenient observation or silently inventing a posterior. No search result or gold label enters this online interface.

## Experiments and gates

1. CPU Colab: joint dependence, conditioning, metadata-versus-observation choice, abstention, zero-likelihood events, bounded recursion/budgets, Bayesian model-weight updates, permutation invariance, stale proposal rejection and peer/emulator transcript equality. These are contract tests, not effectiveness evidence.
2. CPU mechanism diagnostics: preregister finite model families and schedules covering complementary, redundant and misleading evidence; include pool misspecification and unhelpful/expensive metadata. Compare robust, Bayesian model averaging, point-model planning, fixed metadata-first/new-evidence-first, random and full acquisition under common envelopes. Retain all runs. No LLM claim from simulated evidence.
3. External data feasibility: inspect the actual CPB/ESB releases and licences. CPB authored lineage is evaluator/oracle-only and must not become an operational query response. An extension may expose *runtime-recorded* access/relay metadata to every method at identical cost, but must be labelled as an extension. Trace visibility does not prove actual causal use or source independence. If usable queries cannot be built without an oracle, reject that benchmark for this acquisition question.
4. Add a bounded real-model public-task pilot only after the above gates. Compare single-agent retrieval, evidence-ID references, deduplication, a CAMA-style adapted control, shared-bias Bayesian planning, point-model and model-averaging planning, and the central emulator. Do not call adaptations official reproductions. Keep ordinary tasks with little redundancy and adverse tasks with genuinely distinct false sources or misspecified dependence.
5. Estimate power and costs on development data, then freeze genuinely unseen tasks, all variants/seeds, endpoints, model/config/source hashes, maximum budgets and analysis. Pair within task and cluster variants/seeds by originating task. Report correctness, coverage/abstention, realized loss, model/tool tokens, trace/new-observation counts, unique roots and unknown provenance, malformed outputs, pool inconsistency, timing and hardware. Report topology contrasts separately from policy contrasts.

The external pipeline, model-set elicitation and positive confirmation are not implemented by this ADR. If the bounded kernel merely reproduces classical robust source selection without a useful new model-set construction or empirical advantage, it does not pass the paper novelty gate. Compile the new paper only after the research reset's positive-confirmation gate and author-provided initial prose.
