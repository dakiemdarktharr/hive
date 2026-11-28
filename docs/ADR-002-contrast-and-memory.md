# ADR-002: Contrast tests and peer-local observations

Status: implementation under Colab validation. This is a research prototype, not a novelty or performance claim. The v0.1 measurements at source 3ddbe3b remain unchanged.

## Decision

Add CMT with a finite predicate language and a registered test plan before new evidence. Plan literals must be traceable to public context/candidates, and each support predicate must reference its candidate and a public probe. Missing, ambiguous or ill-typed values remain unknown. Goal quotation and literal provenance do not prove that the model chose the right semantic test.

The targeted policy chooses unresolved predicate coverage per declared API cost. It is a heuristic, not a calibrated value-of-information estimator or a new theorem. Same-menu random/full-scan controls and a two-no-message-candidate control share the interpreter and gateway. The latter's planner never receives the donor message. Single-action refutation is an adapted control with deferred cases allowing the original candidate; it is not an official BLACKSWAN reproduction.

AppWorld probes require HTTP GET in freshly retrieved official API documentation. Every lookup, replay and target invocation is counted before execution. Target calls execute in discarded worlds. This enforces documented GET and live-state isolation, not purity of arbitrary backend code. A documented mutating API is a negative control. SDK output is serialized as one JSON value; no salvaging a convenient object from a failed execution.

Peers keep their own observations. The previous acting peer can send a claim grounded in its own history to the next recipient; shared-history remains an information-strong control. Every peer uses the same class and permissions. Centralized HA receives the same memory policy, model, checks, probes and budgets. A single agent retains its own history and has no forced handoff.

The shared graph records public contracts, claims and receipt/state hashes. Private observations and forks stay in the run's audit trace, rather than silently giving the no-message branch the donor's observations. The current runtime remains a serial logical workflow on one GPU; this change does not establish concurrent multi-host execution or autonomous task decomposition.

## Consequences

More useful checks can resolve a binary validity tie, but test generation, API-doc reads and replay can be expensive. Overly conservative grounding can abstain; a grounded but semantically wrong predicate can still authorize a harmful switch. Measure both. Tool quotas stop requests and can stop another model call before a depleted tool budget; evaluator replay is a separate reported phase, never an online signal.

Authored stale/conflicting donor observations only apply with `authored_donor`. Reject configurations that label unmodified natural histories or AppWorld as stale/conflicting. Do not turn an unused label into an apparent experimental condition.

## Validation schedule

1. CPU Colab: all contract tests, malformed plans, tri-valued logic, candidate selectors, message isolation, registration ordering, state mutation, tool limits and peer memory. No local tests.
2. CPU SDK preflight: structured outputs, GET capability lookup, rejection of a documented write, error/completion replay and evaluator. Old adapter preflight hashes must be rejected after this change.
3. Bounded GPU smoke: freeze eight methods × two schedulers on one authored ordinary task/seed. Start only after 1–2 pass; retain failures and all costs. This checks integration, not algorithmic superiority.
4. Natural AppWorld solver preflight and richer read/write replay before a dev pilot. Keep authored mechanisms separate from external benchmark evidence. Formal confirmation remains disabled.
