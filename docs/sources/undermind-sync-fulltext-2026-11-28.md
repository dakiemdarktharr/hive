[Ju26]:
## Bottom line

Ju’s paper establishes a **semantic criterion for when correctness requires coordination**, not an implementable equal-rank agent protocol. Its central idea—let monotone work proceed without coordination and coordinate when new information can invalidate earlier conclusions—is the CALM monotonicity principle applied to organizational tasks. The paper does **not** specify read/write footprints, assumption declarations, amendment messages, an operational invalidation detector, or a peer-to-peer repair protocol. It therefore neither establishes novelty for the proposed policy nor provides enough protocol detail to distinguish it from decentralized optimistic concurrency control, escrow, or related mechanisms.

### What the paper formally guarantees

The paper defines a specification as monotone when, for every history extension, each previously admissible outcome still has a refinement. In its Supporting Information, the CALM result is stated as: a task specification admits a coordination-free implementation **if and only if it is monotone** (Definition S5, PDF p. 14). “Coordination-free” means exposing only correct outcomes while permitting all causally admissible histories without blocking agents to prevent future inconsistency (Definition S4, p. 14).

The paper’s **Thompson–CALM Bridge Theorem** is narrower and task-structural:

- **Pooled tasks:** monotone, hence coordination-free, given monotone subtasks and aggregation by a join-semilattice.
- **Sequential tasks:** monotone under causal ordering, given an acyclic dependency graph and non-retractive, order-preserving local functions.
- **Reciprocal tasks:** not classified by structure alone. Feedback that retracts or constrains prior admissible outcomes makes the specification non-monotone; additive feedback need not.

These are Theorem 1 and Proposition 1 (PDF p. 3); the formal definitions and proof are in Supporting Information S1–S2 (PDF pp. 14–16). The theorem’s stated assumptions include **deterministic task evaluation, reliable message delivery, and eventual consistency in state propagation** (Theorem 1, p. 3). The paper also stresses that CALM addresses correctness, not speed, stylistic consistency, or other performance goals (Introduction, p. 2).

That semantic boundary resembles the proposal’s trigger—“a state change that can invalidate a peer’s committed assumptions”—but the paper does not turn it into a protocol or guarantee a particular commit discipline.

### Protocol elements: what is and is not in the paper

| Proposed element | What Ju specifies |
|---|---|
| Equal-rank agents | **Not specified.** No authority or rank model is given. |
| Per-agent state | Only abstract histories, events, admissible outcomes, and—in sequential tasks—non-retractive local functions. No concrete replica, version, or commit state is defined. |
| Message/event ordering | A happened-before partial order is formalized. For sequential tasks, causal delivery is required; pooled work permits concurrent events. No message format, broadcast rule, or ordering protocol is supplied. |
| Read/write footprints | **Absent.** No read sets, write sets, dependency tracking, or predicate footprints are described. |
| Declarations and amendments | **Absent.** Agents do not declare assumptions, publish proposed writes, or send amendment/retraction messages under a specified protocol. |
| Synchronization trigger | **Semantic, not operational:** coordination is needed when extending history can invalidate a previously admissible outcome. The paper gives shared finite resources, negation, retraction, and content dependencies as heuristic warning signs (SI Table S1, PDF p. 16). It does not specify how agents detect that event at runtime. |
| Repair mechanism | **Not specified generally.** The simulations use an orchestrator to review and reconcile conflicts for non-monotonic tasks. There is no decentralized repair, retry, merge, rollback, or amendment algorithm in the theorem. |
| Privileged agent | **No privileged agent in the abstract theorem.** But the coordinated simulation condition does use a privileged orchestrator LLM; it plans assignments, passes outputs, reviews consistency, and reconciles resource conflicts (Materials and Methods, p. 9; SI S8, PDF p. 22). |

Thus, the paper offers a criterion for *when* correctness requires coordination under its task representation, but not the proposed policy’s mechanics for detecting and repairing invalidated assumptions.

## Existing mechanisms and overlap

These comparisons are useful for a novelty audit, but **they are not claims that Ju evaluates these mechanisms**.

- **CALM / monotone distributed computation:** This is the closest direct overlap and is the paper’s foundation. A policy that runs monotone work without coordination and introduces coordination for non-monotone effects instantiates CALM’s broad distinction. A more specific online protocol for discovering invalidations could still be a separate contribution, but Ju does not describe one.
- **Escrow:** For shared finite resources, escrow-style rights or preallocated quotas let agents make independent local changes while preserving a global bound; synchronization is needed when rights must be transferred or rebalanced. Ju’s shared-resource examples are classified as non-monotone, but its sensitivity analysis also says that dividing a shared pool into local budgets can make some allocations monotone (SI S9, PDF pp. 24–26). That is a close conceptual overlap with preallocation/escrow, not a protocol Ju develops.
- **Optimistic concurrency control (OCC):** A conventional OCC design allows speculative independent work, records read/write dependencies, validates assumptions at commit, and aborts or retries on a conflict. That already resembles “synchronize when a write invalidates a peer’s assumptions.” OCC is not specified or tested in Ju. A proposed policy would need to show what it does beyond a distributed OCC system—for example, whether it uses monotonicity-aware validation to avoid false conflicts, allows safe additive merges, or repairs conflicts without a central commit authority.

**Centralized emulator:** Yes. A central service can implement the same *observable policy* by tracking declared assumptions and updates, detecting invalidations, and requesting reconciliation only when needed. That would not establish an equal-rank or decentralized protocol; the service would be a privileged sequencer/validator. Ju’s own coordinated simulations use an orchestrator, though they do not implement the proposed footprint-based policy.

## Evidence in the PDF—and its limits

The PDF header identifies the document as **arXiv:2602.18673v3 [cs.MA], 26 May 2026** (PDF p. 1). The abstract reports 74% monotonic APQC workflows, 42% monotonic O*NET tasks, and up to 24–57% of coordination spending unnecessary for correctness. The main text qualifies those as **decomposition-dependent classifications and upper bounds under uniform-coordination assumptions**, not measured organizational waste (Results, pp. 4–6; Discussion, pp. 8–9). The paper reports no head-to-head experiment on the proposed policy or on CALM, escrow, or OCC implementations.

- **APQC:** 65 team-level workflows across 13 categories; 48/65 (73.8%) classified monotonic—39 fully coordination-free and 9 requiring causal ordering—and 17 classified non-monotonic (Results, p. 4; Table 1, p. 5). In a sensitivity analysis, 7 of 10 sampled tasks retained their monotone/non-monotone status; 3 crossed that boundary under alternative decompositions (SI S9, PDF pp. 24–26).
- **O*NET:** The main text says 13,417 tasks and reports 5,564 monotonic (41.5%, 95% CI [40.6, 42.3]) across 22 SOC groups (Results, p. 5). There is a small count discrepancy: SI Table S4’s category totals sum to **13,416**, including 7,852 non-monotonic tasks (PDF p. 21). The paper’s O*NET labels come from a calibrated LLM classifier, not direct formal verification. On the 65-task APQC calibration set, classifier configurations achieve at least 95% accuracy and κ ≥ 0.887; every reported error is conservative in the direction of labeling a monotonic task non-monotonic (SI S7, PDF pp. 21–22).
- **Simulations:** Ten tasks (four monotonic, two ordering-only, four non-monotonic), 10 repetitions at temperature 0, and three models: GPT-4.1 mini, Claude Haiku 4.5, and Claude Sonnet 4.5 (Materials and Methods, p. 9; SI S8, PDF pp. 22–24). In the uncoordinated condition, all four non-monotonic tasks have **0% validity for every model**. Most monotonic tasks are at or near 100%, but the ordering-only ticket-escalation task is only 60% for Haiku and 70% for Sonnet; marketing content is 90% for Sonnet (Table 2, p. 7). These are meaningful adverse/null results for a simple “monotone means reliably successful” interpretation: capability and task details still matter. The paper says coordinated runs “substantially recover” non-monotonic validity, but Table 2 reports **uncoordinated** validity rates, not a complete coordinated-versus-uncoordinated rate table.
- **Cost:** Coordinated simulation runs use 2.3–4.4 times as many tokens as uncoordinated runs (SI Table S7, PDF p. 24). The Coordination Tax is a formula-derived upper bound, not a direct estimate of organizational waste: 42–57% using APQC and 24–32% using O*NET at those overhead ratios (Results, pp. 5–6; Equation 1, p. 4). The paper explicitly says actual organizations may already differentiate coordination and realize only a fraction of that bound (p. 6).
- **Field evidence:** None is reported. The paper characterizes the simulations as controlled AI-setting illustrations, not observations of organizational field behavior (Materials and Methods, p. 9; Discussion, p. 9).

The abstract’s summary numbers are therefore not evidence that an equal-rank protocol was implemented or validated. They summarize corpus classifications and a cost calculation under stated assumptions.

The occupational-category figure shows monotonic-task prevalence by SOC group, with a 41% O*NET average and 74% APQC comparison line; it contextualizes the classification results, not a runtime policy evaluation.
[REGION: page=6, bbox=96,96,645,906]

The APQC table gives category-level counts for fully monotone, ordering-only, and non-monotone workflows; the total is 39, 9, and 17 out of 65, respectively.
[REGION: page=5, bbox=82,97,430,906]

The simulation table reports **uncoordinated validity** across the three models: all four non-monotonic tasks score 0%, while the ordering-only ticket-escalation task and Sonnet’s marketing-content result show exceptions to ceiling performance on nominally monotone work.
[REGION: page=7, bbox=272,95,568,907]

SI Table S1 lists the paper’s five heuristic classification tests—shared finite resource, negation, retraction, dependency, and merge. These are screening questions, not declared read/write footprints or an executable synchronization protocol.
[REGION: page=16, bbox=353,96,675,904]

## Narrow opportunity and executable evaluation

The paper leaves open an **implementation-level** question, but its absence of a protocol is not proof that such a protocol is novel. The narrowest defensible opportunity is to evaluate whether **explicit, machine-checkable assumption and effect declarations can provide safe, decentralized, lower-overhead validation for LLM-agent workflows**—in particular, avoiding unnecessary conflicts for monotone/additive updates while detecting genuinely retracting or constraint-breaking updates. The contribution would have to be defined against CALM-compatible merges, escrow, and OCC rather than presented as the general idea of coordinating only when correctness demands it.

A concrete evaluation should:

1. **Specify a protocol and guarantee.** Define per-agent versions, declared assumptions/read predicates, proposed writes/effects, when an output becomes committed, the exact invalidation predicate, amendment/retraction messages, and the repair rule. State safety (for example, a global invariant is never committed as false) and liveness conditions separately, including delivery and failure assumptions.
2. **Use the paper’s task boundary cases.** Include pooled/additive merge tasks, causally ordered handoffs, revisionary review, shared-budget allocation, and pre-partitioned-resource variants. Add indirect dependencies, stale reads, and write-skew-style cases that test whether declared footprints are complete.
3. **Compare meaningful baselines:** independent execution/merge; CALM-style monotone merge with causal delivery; OCC with read/write validation and retry; escrow or preallocated rights for resource tasks; a centralized orchestrator; and the proposed equal-rank protocol.
4. **Run ablations** removing footprints, assumption declarations, causal ordering, the invalidation trigger, amendment handling, or repair. Measure invariant violations, false-positive synchronizations, retries/repairs, completion rate, latency, messages/tokens, and fairness or starvation—not token savings alone.
5. **Test robustness** with delayed or reordered messages and incomplete or incorrect declarations. If the guarantee depends on deterministic evaluation and reliable eventual delivery, report that explicitly; LLM nondeterminism and tool-side effects may violate the paper’s idealized assumptions.

A centralized implementation can serve as a useful baseline or emulator, but it cannot by itself substantiate the claimed **equal-rank, decentralized** property.

---

[Lyu26b]:
## Bottom line

The PDF does **not** describe an equal-rank policy. Its central protocol, MTPO, assigns agents a **pre-established serial order**, filters reads according to that order, and directs relevant notifications from lower rank to higher rank. It therefore overlaps substantially with the proposed policy’s *optimistic progress, change notification, and selective repair*, but it does not establish that equal-rank coordination is already solved—or that the proposal is novel.

The proposal as stated is not formal enough to assess exact novelty: “equal rank,” “monotone work,” and “committed assumptions” need operational definitions. Some parts are covered by established ideas: CALM covers coordination-free progress for genuinely monotone computation; escrow covers certain invariant-preserving, bounded or commutative updates; OCC covers optimistic conflict detection, usually with transaction abort/retry. None, from those descriptions alone, subsumes a general policy that tracks agent premises and selectively repairs an LLM’s plan. MTPO is the paper’s closest match to that broader idea, but it relies on a serial pre-order that the proposed equal-rank policy may be trying to avoid.

## What the paper actually guarantees

In §5.1, the paper’s proposition is: **assuming A1–A3 and the MTPO rules, at `GlobalQuiet` the run is notified-serializable in the fixed order \( \prec_\sigma \), and each object’s final state equals the state left by that serial execution.** This is a quiescent guarantee—not a guarantee that every intermediate live state is serial, nor a guarantee for runs that never reach quiescence.

The assumptions are:

- **A1, individual success:** run alone from a state satisfying its premises, an agent terminates with its intent met.
- **A2, well-formedness:** every shared-state action uses a registered tool within its declared footprint, and the agent consumes a delivered notification before its next action.
- **A3, self-healing:** a notified agent correctly identifies whether its premises are affected and rewrites the pending operations that depend on the changed value.

The footprint must also be accurate: §5.1 calls this the **latent object schema assumption**. The framework does not infer a tool’s full read/write effects from arbitrary code. In particular, the paper’s proof depends on the agent’s notification judgment being correct; A3 is an assumption, not a consequence of the protocol.

The paper is explicit that a relevant notification is advisory: the LLM decides whether to keep, rewrite, or retract affected work. The framework—not the LLM—handles the separate case of writes that landed in the wrong serial position, using inverses to undo and reapply them.

## Protocol details relevant to the proposal

| Requested element | What the PDF specifies |
|---|---|
| **Per-agent state** | Each agent has an append-only context and a fixed rank \( \sigma_j \). Reads enter that context as premises. Its pending work can be revised after notification. At the framework level, each object has a write trajectory ordered by \( \prec_\sigma \); the framework also tracks tool footprints, notifications, and inverses. See §§2.1, 5.1, 5.3. |
| **Message and event ordering** | MTPO distinguishes the fixed serial order \( \prec_\sigma \) from physical tool-call execution order \( \prec_t \). Tool calls are ordered by physical execution time and take effect atomically. Notifications travel only from lower-\(\sigma\) writers to higher-\(\sigma\) readers; they must arrive before the recipient’s next inference/action. A late, out-of-order write may require undoing a higher-\(\sigma\) suffix and replaying it in serial order. See §§5.1, 5.3, 6. |
| **Read/write footprints** | Every registered tool declares read set \(R(\tau)\) and write set \(W(\tau)\), over an object tree of natural and abstract objects. Calls must execute within those declared footprints. Each write is classified as **blind** or **read–modify–write (RMW)**; reversibility and an inverse are registered where applicable. See §§2.1, 5.1, 6.1, 6.3. |
| **Declarations and amendments** | The paper requires declarations when tools are registered. The ToolSmith can discover missing objects, audit or synthesize a requested command, and register new tools, footprints, and inverses online (§6.4). It does **not** specify a runtime protocol for a Worker to amend an existing tool’s footprint, revise a declaration retroactively, or negotiate an amendment with agents that already relied on the old declaration. |
| **Synchronization trigger** | A lower-rank write to an object already read by a higher-rank agent triggers a notification with the refreshed, rank-legal value. This is a footprint-level trigger: the notification can turn out to be semantically irrelevant, which the agent judges. A write arriving contrary to \( \prec_\sigma \) triggers framework undo/reordering when required. An irreversible write is held until all lower-rank agents commit. See §§5.3, 6.2–6.3. |
| **Repair** | On notification, the agent may retain its plan, reread and patch the affected operations, retract them, or effectively do nothing if its premises remain valid. For an out-of-order write, the framework invokes registered saga-style inverses and replays in \( \sigma \)-order. Tools use `prepare`, `exec`, and `reverse` phases. See §§5.3, 6.3. |
| **Privileged agent** | The **ToolSmith** is privileged to read and explore the target system, but is forbidden to mutate it. It creates footprint-bound tools for Workers. Workers’ target-system reads and writes must go through those registered tools. See §6.4 and Figure 4. |

“Committed assumptions” is not quite the paper’s terminology. MTPO’s agents accumulate read values as premises and may have pending operations based on them. The formal commit notion is tied to completion/quiescence; the paper does not define a separate protocol for marking particular assumptions as committed and thereafter immutable.

**Figure 3** illustrates MTPO’s filtered read, one-way notification followed by agent judgment, and framework undo/reordering. It is useful for comparing the proposed synchronization and repair steps with the paper’s protocol.
[REGION: page=7, bbox=289,497,519,934]

## Relationship to existing mechanisms

These are comparisons with established mechanism families; the paper itself does **not** discuss CALM or escrow. Its relevant comparisons are to 2PL, OCC, multiversion timestamp ordering, sagas, and semantic concurrency control (§§3, 5, 8).

- **CALM / monotone computation:** If an agent’s outputs and shared-state effects are genuinely monotone—so later information only adds facts and cannot invalidate a premise or require retracting an earlier result—then coordination-free progress for that portion is already the natural CALM case. But the proposed trigger is specifically a change that *can invalidate* a peer’s assumptions. That is outside the simple monotone case; CALM does not by itself supply a general premise tracker, notification protocol, or LLM repair mechanism. A proposal that merely says “allow monotone work to proceed independently” is not, by itself, a new synchronization algorithm.

- **Escrow:** Escrow-style techniques let participants make certain updates independently while maintaining constraints, for example by allocating rights or reserves so each local update is safe. This can cover bounded or otherwise specially structured updates. It does not generally cover arbitrary shared state, broad agent reads, or semantic repair of a plan whose premises changed. If the proposal’s “monotone work” is actually an escrowable resource operation, its independent-progress part may be implemented by escrow rather than being a new mechanism.

- **OCC:** OCC already allows optimistic execution and detects conflicts using read/write information at validation. The paper’s §3.3 distinction is that classical OCC typically responds by aborting and retrying the whole transaction; MTPO instead notifies a reader and asks the agent to repair only affected work. A policy that detects conflicts and then aborts/restarts fits OCC closely. A policy that selectively repairs premises without full restart is not thereby identical to classical OCC, though OCC can supply conflict detection underneath it.

- **MTPO / CoAgent:** This is the closest mechanism in the paper: optimistic execution; declared footprints; notifications for read/write interference; LLM judgment about semantic relevance; selective repair; and inverse-based reordering. The important difference is that MTPO fixes a serial order before execution and directs conflicts according to that order. It does **not** provide an equal-rank group policy that lets same-rank agents jointly progress without a tie-break or serial interpretation. It also does not define “notify only a change that actually invalidates a committed assumption” as a framework-detectable predicate; the framework detects footprint overlap, then the agent judges semantic relevance.

**Figure 2** shows why notification alone is insufficient in the paper’s example: with no precedence between two mutually dependent agents, healing can induce further writes indefinitely. This is directly relevant to an equal-rank policy that must explain how it avoids cycles or livelock.
[REGION: page=7, bbox=64,498,311,933]

Thus, **the paper does not prove that the proposed equal-rank policy is already subsumed**, but it does cover much of the non-equal-rank machinery. Nor does absence from this paper establish novelty. A defensible novelty claim would need to isolate what the proposal does beyond monotone execution, escrow-like safe updates, OCC-style detection, and MTPO’s ordered notification-and-repair design.

## Can a centralized emulator implement it?

**Yes, conditionally.** CoAgent itself is a centralized tool-call middleware, so a single emulator/coordinator can mediate reads and writes, keep the event order and footprints, track which agents read which objects, and deliver notifications. It can also implement equal-rank groups as a policy layer.

But the emulator still needs precise semantics for:

1. which operations are certified monotone or escrow-safe;
2. what counts as an assumption, and when it becomes “committed”;
3. which footprint intersection is only a possible conflict versus a premise-invalidating change;
4. whether equal-rank writes commute, receive a deterministic tie-break, or trigger repair;
5. what happens on declaration amendments, missing footprints, or non-reversible effects.

It cannot infer arbitrary semantic dependencies mechanically just by centralizing traffic. CoAgent addresses that limitation by declaring footprints and delegating semantic relevance to the agent; it uses inverse operations or delays irreversible actions. A centralized emulator with the same declaration and repair assumptions can implement the same policy, but centralization alone does not supply those assumptions.

## Evidence and limitations in the PDF

The document read here is the **14-page PDF** whose first page identifies it as *CoAgent: Concurrency Control for Multi-Agent Systems*, arXiv:**2606.15376v1**, `[cs.DC]`, dated **13 June 2026**. The supplied shorthand **[Lyu26b]** is not the PDF’s own citation key, and the PDF alone does not establish what other version that shorthand might refer to. The results below are from this v1 PDF, not a claim about a later revision.

**Contended evaluation (§7.1–7.2; Figure 5, PDF page 11).** The paper constructs ten contended workload cells—five based on WorkBench and five on AIOpsLab—with a hand-constructed matching second agent so each pair exhibits a concurrency anomaly. It runs \(N=10\) trials per protocol/cell. Worker agents use **DeepSeek-v4-flash** through OpenRouter. The paper reports:

| Protocol | Correctness | Speedup vs serial | Token cost vs serial |
|---|---:|---:|---:|
| Serial | 98% | 1.00× | 1.00× |
| Naive, uncoordinated | 13% | 1.54× | 1.06× |
| 2PL-saga | 96% | 1.04× | 1.45× |
| OCC-saga | 93% | 0.93× | 1.83× |
| MTPO | 93% | 1.43× | 1.15× |

2PL deadlocks **0.81 times per trial** and OCC aborts **0.95 times per trial**; retries are capped at five, and trials exceeding that cap are counted as failures (§7.1). MTPO’s reported correctness is about five percentage points below the serial baseline: the authors attribute five failures in 100 trials to a receiver misjudging notification relevance, an empirical A3 failure (§7.2). “Within 5% of serial correctness” therefore does not mean that the formal guarantee is unconditional.

**Canary case study (§7.3; Figure 6, PDF page 11).** The serial baseline takes 50.2 s. In the plotted case, naive execution takes **31.8 s** but violates the invariant; 2PL takes **53.1 s**; OCC takes **63.7 s**; MTPO takes **32.8 s** and satisfies it. MTPO’s triggering write to completed repair takes 6.4 s, compared with about 29 s for OCC’s abort-and-redo in this trace. This is a single illustrated workload, not a population-wide estimate.

**Online tool growth (§7.4; Figure 7, PDF page 12).** On 71 AIOpsLab tasks, the bash baseline passes **45/71**; the CoAgent Worker passes **63/71**. The paper uses DeepSeek-v4-pro here, a 40-round cap, and excludes eight of AIOpsLab’s 79 instances because their fault injection requires unavailable Chaos Mesh. CoAgent takes **4,910 s versus 6,118 s** (0.80×) and costs **$0.64 versus $0.75** (0.86×), with the CoAgent cost split reported as $0.43 Worker and $0.22 ToolSmith. The online library reaches 25 tools: 11 snapshot reads, 2 live reads, and 12 undoable writes. This is evidence for online tool construction and the Worker/ToolSmith setup, **not** an evaluation of equal-rank coordination.

Figure 5 shows the aggregate correctness, speed, cost, and Pareto comparison; Figure 6 shows the per-protocol timeline for the canary trace. These matter because the aggregate advantage comes with a correctness gap, while the trace makes the recovery paths and wasted work visible.
[REGION: page=11, bbox=78,67,279,933]

Figure 6 plots the canary workload on a shared time axis: naive is fastest but incorrect; 2PL deadlocks and retries; OCC aborts and redoes work; MTPO notifies and repairs the canary image in place. It illustrates one case, not a general timing distribution.
[REGION: page=11, bbox=255,68,646,491]

Figure 7 shows the online tool-library composition and the bash-versus-CoAgent comparison; the visible counts are 25 tools total and 63/71 versus 45/71 passes, with lower reported time and cost for CoAgent.
[REGION: page=12, bbox=72,67,409,501]

## Narrow opportunity and executable evaluation

The narrowest plausible opportunity is **not** “coordination-free monotone work,” which is already covered by monotonicity-based reasoning, nor generic optimistic detection or repair. It is a precisely specified protocol for **equal-rank or otherwise unordered agents** that:

- recognizes monotone/commutative work that can safely proceed without imposing a serial order;
- identifies changes that invalidate already-adopted assumptions;
- synchronizes or repairs only at those changes;
- provides a termination/cycle argument despite peers having no fixed rank precedence.

That is a conditional opportunity, not a novelty finding. The present proposal needs formal definitions of equal rank, monotonicity, assumption commitment, invalidation, and how conflicting same-rank writes are reconciled. MTPO’s Figure 2 is a concrete warning: symmetric notification and repair without an ordering rule can livelock.

An executable evaluation should compare the proposed policy against at least serial execution, naive execution, OCC, and MTPO; add CALM-only and escrow baselines for workloads that actually satisfy their restrictions. Use paired traces with (a) monotone/commutative operations, (b) bounded escrowable operations, (c) benign footprint overlaps, (d) premise-invalidating writes, (e) RMW operations, (f) equal-rank cycles, and (g) irreversible effects. For every run, check the stated invariant and, where claimed, an oracle for serializability or the proposal’s exact weaker guarantee. Measure completion time, token cost, repair work, message count and delay, false-positive notifications, missed invalidations, retractions, starvation/livelock, and results under inaccurate or amended footprints.

The most informative ablations are: no notification; raw footprint-triggered versus semantic filtering; whole-agent OCC retry versus selective repair; fixed serial ranks versus equal ranks; no versus active monotonicity/escrow classification; and no versus online ToolSmith/declaration amendments. These tests would establish whether the claimed gain comes from a new equal-rank algorithm, from known monotone/escrow-safe operations, from selective LLM repair, or simply from a stronger tool/declaration layer.

---

[Nik26b]:
## Bottom line

**The proposed rule is not novel at the level of its central coordination idea.** Letting monotone work proceed without coordination, while coordinating when a change could invalidate another participant’s assumptions, closely matches the established *coordination-avoidance* idea associated with CALM. Escrow methods and optimistic concurrency control (OCC) provide related, concrete mechanisms for avoiding coordination or detecting conflicts. Those connections are not discussed in the supplied paper, so this is an external comparison—not a claim the paper makes.

The paper is also relevant prior art: Claim Plane already proposes deterministic pre-write admission over declared, versioned change intents, with static serialization on overlap and dynamic promotion or fail-closed blocking. But it **does not specify or evaluate** the proposed policy’s key semantic distinction—*monotone work versus state changes that invalidate peers’ committed assumptions*—or an equal-rank, peer-to-peer policy. Its results therefore neither establish that the proposed policy is novel nor show that it has been evaluated.

## What the paper specifies—and does not

**There is no exact formal guarantee in this PDF** in the theorem/proof sense: it states no assumptions and theorem guaranteeing serializability, invariant preservation, or safe monotone progress. Its strongest operational specification is conditional on the runtime enforcing the relevant write boundary:

- A `ChangeIntent` has an exact base revision, typed resources, dependencies, and operations marked **committed** or **contingent**. Committed scope participates in admission; contingent scope does not reserve write authority until promotion is needed (§§1, 2.1–2.2, pp. 1–2).
- Under **static** admission, all calibrated declaration scope is committed before execution; unresolved overlap serializes the pair.
- Under **dynamic** admission, committed scope is admitted initially; a mutation within contingent scope requires promotion and re-admission; a mutation outside both scopes is blocked.
- The control plane—not the planner—owns admission and mutation authority (§2.1, p. 2).

Those are policy rules, not a formal correctness guarantee. The paper itself cautions that enforcement depends on interception: “Claim Plane can only enforce mutations that cross its observable boundary” (§7, p. 8). It does not claim that the policy proves peer assumptions remain valid, nor does it establish a semantic monotonicity criterion.

| Requested aspect | What this PDF says |
|---|---|
| **Per-agent state** | It specifies feature-level declarations and their committed/contingent scope, dependencies, and operations. It does **not** give a full per-agent state machine or say that each peer tracks a committed-assumption set. The 60 planner declarations were frozen and reused across the Claim Plane arms and coder seeds (§3.2, p. 2). |
| **Message/event ordering** | It describes declaration before implementation, and promotion/re-admission before an associated contingent mutation. It does not define a peer message protocol, event-ordering model, delivery guarantees, or how peers learn of state changes. |
| **Read/write footprints** | It describes typed resources, operations, declared scope, and region-level mutation coordinates. It does **not** specify distinct read and write sets or an assumption-read footprint whose invalidation triggers synchronization. |
| **Declarations and amendments** | Static admission commits all calibrated declaration scope. Dynamic admission starts with committed scope and can promote contingent scope. There is no operative bounded amendment/replan continuation for work outside declared scope; the paper identifies that omission as a failure and recommends an amendment/replan state (§§2.2, 5.3, pp. 2, 7). |
| **Synchronization trigger** | The stated triggers are unresolved overlap at static admission, promotion of a contingent mutation, or a fail-closed block for undeclared mutation. These are scope/authority triggers, **not a stated semantic test for whether a state change invalidates a peer’s committed assumptions**. |
| **Repair** | No automatic repair mechanism for blocked dynamic work is evaluated. Dynamic execution fails closed; the paper recommends classification, re-admission, and possible continuation, serialization, replanning, escalation, or denial (§§4.4, 5.3, pp. 5, 7). |
| **Privileged agent** | There is a privileged **control plane**, not a privileged coding-agent role. A planner proposes intents; the deterministic control plane admits or blocks mutations (§2.1, p. 2). The experiment uses a planner model, but that is not an evaluated peer-arbitration protocol. |

## Relationship to existing mechanisms

- **CALM / coordination avoidance:** The proposal’s broad rule—monotone progress can proceed independently; coordination is needed when a change can invalidate conclusions or assumptions—is the recognizable CALM-style principle. CALM is a conceptual foundation, not a complete LLM-agent runtime protocol. The proposal would need to say what “monotone” means for repository mutations and how invalidation is detected.
- **Escrow:** Escrow techniques allow some invariant-preserving updates to proceed independently by allocating bounded rights or resources. They may avoid synchronization for permitted updates and coordinate or deny updates that exceed those rights. That is relevant to “independent progress,” but is narrower than arbitrary code changes and assumption invalidation.
- **OCC:** OCC permits speculative work and validates relevant reads/writes at a commit point; conflicts can trigger abort or retry/repair. A proposal that tracks peers’ assumptions and synchronizes when writes invalidate them needs to distinguish itself from such validation, especially if it adds continuous or pre-write notification rather than commit-time validation.
- **Claim Plane:** Its declarations, overlap admission, contingent promotion, and fail-closed behavior are close prior art in this paper. But the paper does not formulate the CALM-like monotone/invalidation rule, nor show that its dynamic scope policy implements it. Its central missing mechanism—safe handling of newly discovered scope—is explicitly acknowledged, not solved.

The paper does not cite or discuss CALM, escrow, or OCC in its Related Work (§6, pp. 7–8). That absence is **not** evidence of novelty. Nor does the paper establish whether a more specific proposed algorithm is covered by those mechanisms: that depends on its formal semantics, state model, and recovery rules.

## Experiments and results relevant to the comparison

The study evaluates **Claim Plane**, not the proposed equal-rank policy:

- **Population:** 30 frozen CooperBench feature pairs from seven tasks and three Python project families, balanced as 15 conflict-labelled and 15 clean-labelled pairs. Three coder seeds and four arms produced **360 executions** (§§3.1–3.3, pp. 2–3).
- **Models:** DeepSeek V4 Pro generated 60 feature-level plans once, using planner seed 1701; DeepSeek V4 Flash performed coding with seeds 101, 202, and 303. Plans were frozen across coder seeds and Claim Plane arms (§3.2, p. 2).
- **Arms:** unconstrained parallel, Claim Plane static, Claim Plane dynamic, and always serial (Table 1, p. 3).
- **Reliability:** static Claim Plane achieved **45/90 pair passes (50.0%)**, versus **21/90 (23.3%)** for parallel; the paired task-cluster difference was **+26.7 percentage points** (95% bootstrap CI **+9.6 to +60.0**). Integration success was **87/90 (96.7%)** static versus **59/90 (65.6%)** parallel. Always serial had 45/90 pair passes and 86/90 integrations (§4.1, pp. 3–4; Table 2).
- **Conflict/clean split:** static raised conflict pair pass from **3/45 (6.7%)** parallel to **27/45 (60.0%)**, matching always serial on that stratum. On clean pairs, static and parallel both had **18/45 (40.0%)** pair pass. But static serialized **42/45 (93.3%)** clean executions and all 45 conflict executions (§§4.2–4.3, p. 4; Table 3).
- **Dynamic failure:** dynamic serialized 30/45 conflict executions (**66.7%**) but only 6/45 clean executions (**13.3%**); despite that selectivity, it achieved only **20/90 (22.2%)** pair pass and **42/90 (46.7%)** integration success. It failed closed on undeclared scope in **46/90** executions. **45 of 46** blocked mutations targeted files already represented in a declaration, indicating region undercoverage/amendment problems rather than simply missing entire files (§§4.1, 4.3–4.4, pp. 4–5; Tables 2–4).
- **Latency caveat:** API calls were physically sequential. The reported critical paths are logical estimates, not measured concurrent-provider speedups. Parallel’s mean logical critical path was 134.2 s, static 188.0 s, dynamic 172.3 s, and always serial 181.4 s (§§3.4, 4.5, pp. 3, 6; Table 5).

The important adverse/null outcomes are therefore: static admission recovers reliability largely by serializing almost everything; it does not improve clean-pair pass over parallel. Dynamic admission preserves substantially more clean concurrency but performs poorly overall because it blocks out-of-scope mutations. The experiment **does not show useful wall-clock parallel speedup**, and it does not test the proposed policy, equal-rank coordination, or a monotonicity/invalidation trigger. Its seven repository–task bootstrap clusters and narrow benchmark/model/context setup also limit generalization (§§3.1, 3.4–3.5, 7, pp. 2–3, 8).

**Relevant figure/table locations**

Table 1 defines the four tested arms; static admission serializes unresolved overlap, while dynamic admission promotes contingent mutations and blocks undeclared writes. This frames the closest evaluated comparison to the proposed policy.
[REGION: page=3, bbox=341,79,539,921]

Table 2 reports overall pair pass, integration success, confidence intervals, and effective serialization for all four arms. It shows static’s reliability gain and dynamic’s lower performance.
[REGION: page=3, bbox=862,85,967,915]

Table 2 continues on this page with the dynamic and always-serial rows. Figure 2 visualizes pair-pass and integration-success rates with cluster-bootstrap intervals; Table 3 breaks outcomes down by conflict and clean labels. These are the key results for assessing the reliability/selectivity trade-off.
[REGION: page=4, bbox=36,86,154,914]

Figure 2 compares pair pass and integration success across arms; Table 3 shows that static matches parallel pair pass on clean cases while serializing 93.3% of them, and matches always serial on conflict pair pass.
[REGION: page=4, bbox=260,91,631,910]

Figure 3 compares serialization by policy and benchmark label: static serializes 100% of conflict and 93.3% of clean executions, whereas dynamic serializes 66.7% of conflict and 13.3% of clean executions.
[REGION: page=5, bbox=42,95,431,904]

Table 4 reports the dynamic mechanism counts, including 90 promotion attempts, 38 successful promotions, 46 undeclared-scope blocks, and 317 wasted dynamic steps. Figure 4 shows that 45 of 46 blocked mutations were in files already present in declarations, supporting the paper’s region-undercoverage diagnosis.
[REGION: page=5, bbox=399,96,634,905]

Figure 4 contrasts 45 blocked mutations in already-declared files but outside admitted regions with one mutation in an entirely undeclared file.
[REGION: page=6, bbox=48,73,325,933]

Table 5 reports cost and logical critical-path estimates; the paper cautions that these are accounting/model quantities, not measured provider-level speedups.
[REGION: page=6, bbox=396,84,555,917]

## Version and scope of this audit

This assessment is of the **provided 10-page PDF**, whose cover labels it **“Preprint, August 2026.”** It is the paper titled *Claim Plane: Reliability Gains and the Limits of Selective Concurrency for Parallel Coding Agents*. Its bibliography identifies the companion design paper as Nikolaev, “Claim Plane: Enforceable Change Intents and Dynamic Scope for Parallel Coding Agents,” arXiv:2607.21909 (2026). The supplied PDF does not identify itself with the citation key “[Nik26b]”; I cannot verify from the PDF alone whether that key denotes another version or metadata record. The abstract’s headline numbers are corroborated in the body’s Results (§4); the limitations above come from the methods, detailed results, and threats-to-validity sections, not from treating the abstract as a full specification.

## Centralized emulator and the narrowest remaining opportunity

**Yes, a centralized emulator could implement the same policy’s observable decision behavior.** A broker/coordinator could keep the event log and current version, register each agent’s declared read/assumption and write footprints, admit monotone or non-invalidating operations, detect writes that invalidate another agent’s committed assumptions, and then notify, delay, revalidate, serialize, or block as the policy prescribes. The paper’s own control-plane design and physically sequential API execution make a centralized implementation plausible (§§2.1, 3.4, p. 3).

That would emulate the **policy outcomes**, not automatically provide the same liveness, timing, or failure behavior as a decentralized protocol. A meaningful comparison should test centralized and decentralized implementations under the same event schedules, delays, and failures. “Equal-rank agents” alone does not require decentralized coordination; it can describe equal worker privileges under a central broker.

A defensible **narrow opportunity** is not the general monotone-work principle, but a precise, incremental runtime for coding agents that:

1. represents each agent’s committed assumptions and read/write regions;
2. detects exactly which proposed mutations invalidate another agent’s assumptions;
3. permits safe monotone or commuting updates without unnecessary pairwise serialization;
4. has a bounded, audited amendment/revalidation path for newly discovered work; and
5. specifies repair, retry, and safety behavior when validation fails.

That could be a useful systems contribution if it gives semantics and guarantees that CALM-style coordination avoidance, OCC validation, escrow-style rights, and Claim Plane’s declared-scope admission do not already provide. **This PDF leaves those details open; it is not evidence that the resulting algorithm would be novel.**

A concrete evaluation should compare the policy against **parallel**, **always serial**, Claim Plane **static/dynamic**, an **OCC/MVCC-style read/write validator**, and a centralized emulator. Use tasks with explicit monotone updates, commuting writes, bounded invariants, and deliberate assumption-invalidating changes. Include exact versus incomplete/overbroad declarations and controlled event delays/reordering. Ablate monotonicity classification, assumption/read-footprint tracking, invalidation notifications, amendment/revalidation, repair, and any privileged coordinator. Report invariant violations and accepted-patch correctness alongside pair pass/integration; also count unnecessary synchronization, missed invalidations, aborts, amendment and repair success, serialization, wasted work/cost, and **measured concurrent** wall-clock latency. Keep the paper’s useful conflict/clean split, but evaluate on unseen tasks and report cluster-aware uncertainty.

---

[Mie26]:
## Bottom line

The proposal, as stated, is a **coordination principle**, not yet a fully specified policy: it does not define what counts as “monotone work,” how assumptions or footprints are represented, how a state change is determined to invalidate an assumption, or how conflicting commits are ordered and repaired. So its exact guarantee and novelty cannot be established from that sentence alone.

The paper does **not** present that policy or formally analyze CALM, escrow, or optimistic concurrency control (OCC). It does, however, overlap with the proposal’s broad aim—parallel local work plus coordination over shared state—and provides a useful contrast. LATTE formalizes a shared task graph and serialized graph mutations, but it has a privileged Lead, task-level rather than read/write-footprint coordination, and no formal invalidation-and-repair protocol for peer assumptions.

## What the paper actually specifies

The PDF is *Improving the Efficiency of Language Agent Teams with Adaptive Task Graphs*, Elizabeth Mieczkowski et al., **arXiv:2605.06320v1, dated 7 May 2026** (front matter, PDF p. 1). The abstract broadly claims that LATTE reduces resource use and coordination failures while matching or exceeding standard designs. The details below refer to the supplied **v1 PDF**, not to a later version or independent metadata record.

| Requested element | What is in the PDF |
|---|---|
| **Formal guarantee** | Definition 1 specifies a directed acyclic task graph with dependency edges and node statuses; Definition 2 defines the ready frontier. Section 3.2 states that all listed operators preserve the DAG invariant: `DISCOVER` is the only operator that adds nodes/edges, and requires conditions that preserve acyclicity; other operators change node assignment/status only. Section 3.4 claims maximal dispatch parallelism: LATTE dispatches `min(|Fₜ|, |W|)` Workers and says no valid protocol can dispatch more without violating dependencies. These are **graph/protocol properties**, not a guarantee that artifacts are serializable, that assumptions stay valid, or that results are correct. |
| **Applicability assumptions** | The graph represents subtasks whose dependency ordering can be specified; a task can be considered ready when its predecessor nodes are done. The paper’s evaluations are in domains with natural subtask boundaries—exploratory data analysis, debugging, and code generation/extension. The paper does not define monotone task updates or assumptions invalidation as a class of computations. |
| **Per-agent state** | A graph node is assigned an agent and status, with statuses `pending`, `assigned`, `in_progress`, `done`, `verified` (Definition 1, §3.1). Workers reason from local task context/traces; they receive their assigned subtask and direct predecessors. The Lead sees the graph and messages, not the Workers’ full execution traces (§3.4; Appendix A4.1). This is task/progress state, not a formal per-agent read set, write set, snapshot, or committed-assumption record. |
| **Message/event ordering** | Section 3.3 and Algorithm 1 (Appendix A4.5) describe heartbeat monitoring, frontier identification, dispatch, parallel agent execution, and application of emitted actions. Appendix A4.1 says the orchestrator steps the Lead first, then dispatches Workers in parallel; A4.4 resolves concurrent claims FIFO by processing order. The text says shared graph updates are serialized, but does not specify a general transaction/event-ordering rule for concurrent artifact writes. |
| **Read/write footprints** | None are formally declared or tracked. The Lead prompt advises against assigning two agents to tasks that modify the same function, but that is guidance, not footprint enforcement (Appendix A4.2). The paper measures overwrites and concurrent writes after the fact (§5.3), rather than preventing them through declared access sets. |
| **Declarations/amendments** | `DISCOVER(v, deps)` adds a subtask and dependency edges; `ASSIGN`, `CLAIM`, `COMPLETE`, `RELEASE`, `CLOSE`, and `VERIFY` change graph structure or status (Section 3.2; Appendix A3). There is no declaration of assumptions or data footprints, nor a protocol for amending them after other agents have relied on them. |
| **Synchronization trigger** | Graph changes are centrally mediated/serialized. Workers can propose local graph changes, while the Lead controls graph-wide consequences such as assignment, verification, and closure. The paper does not define a trigger of the form “synchronize only when a change invalidates another agent’s committed assumption.” |
| **Repair** | The Lead can `RELEASE` assigned/in-progress work after a stall so it can be reassigned; `VERIFY` inserts a verification task; and `CLOSE` can force-complete stale work (Section 3.2; Appendix A3). These are task recovery and review mechanisms, not rollback/revalidation/repair of a peer’s work after an assumption becomes invalid. |
| **Privileged agent** | Yes. LATTE is explicitly hybrid, not equal-rank: the Lead maintains the graph and exclusively invokes graph-wide operators such as `ASSIGN`, `VERIFY`, and `CLOSE` (§3.2, §3.4). Workers execute tasks, can propose discoveries/completions, and can self-claim ready work. |

A key limitation for the proposed comparison is that LATTE’s **graph consistency is not the same as shared-artifact consistency**. The paper’s formal DAG invariant does not prove that concurrent code/file edits are safe. Indeed, the paper measures overwrites and concurrent edits, and its implementation lets agents edit files in a shared task environment.

### Relationship to CALM, escrow, and OCC

These are relevant **external conceptual comparisons**, not methods analyzed in this PDF:

- **CALM (Consistency As Logical Monotonicity):** The broad idea that monotone computations can proceed without coordination, while non-monotone conclusions may require coordination, is close to the proposal’s “independent progress for monotone work” intuition. But CALM does not by itself specify LLM-agent assumption declarations, amendments, selective repair, or a particular invalidation protocol. “Synchronize only at invalidating changes” needs a precise semantics for which changes invalidate which assumptions.
- **Escrow techniques:** These can permit decentralized updates while preserving certain global invariants by allocating rights or quotas—for example, bounded updates whose available rights are partitioned among agents. They are a close fit only when the relevant invariant and rights can be represented and maintained. They are not a general solution to arbitrary semantic assumption invalidation.
- **OCC:** Agents can execute speculatively against a snapshot, record read/write sets, then validate at commit; a conflicting transaction can be rejected and retried or repaired. That is a close existing mechanism for “progress independently, synchronize when a peer’s committed assumptions may have become invalid.” It is not identical to the proposed policy unless the proposal specifies its validation, conflict ordering, and repair semantics.

Thus, the **broad principle is not enough to distinguish the proposal from established coordination ideas**. A more specific contribution would need to show what its agent-level declarations and amendments, semantic invalidation detection, and repair provide beyond CALM-style monotonicity, escrowable invariants, and OCC validation. The paper neither establishes nor rules out novelty on that question.

## Experiments and results in this PDF

**Population and setup.** Section 4 (PDF p. 6) reports **300 trials**: 5 team structures × 2 models × 3 tasks × 10 repetitions. The models are Claude Sonnet 4-6 and GPT-5.2. The structures are LATTE, Leader–Worker, decentralized, static-graph ablation, and MetaGPT. Teams were held to five total agents for comparison; Appendix A4.1 specifies one Lead plus four Workers for LATTE. The tasks are exploratory data analysis, debugging, and library extension. Results are not reported as a population study of human participants.

**Overall results.** Section 5.1 reports pooled accuracy of **79.7%** for LATTE, versus 70.1% Leader–Worker, 73.9% decentralized, 57.6% static graph, and 33.9% MetaGPT. LATTE’s accuracy difference from decentralized teams was **not significant** (`p = 0.16`); its difference from Leader–Worker was reported as `p = 0.04`. The paper reports normalized pooled token cost of 47.5% for LATTE versus 86.9% for the next-best static graph ablation (`p < 0.01`), and normalized wall-clock time of 66.7%; decentralized latency was 69.3% and **not significantly different** (`p = 0.34`). Table 2’s task breakdown also shows an important null/limitation: on **Library Extension**, LATTE’s accuracy was **40 ± 2%**, the same as static graph, while the other methods scored lower. In the paper’s interpretation, this task’s required functions were known in advance, so there was less to gain from dynamic discovery.

The following table reports accuracy, token usage, and time **across successful trials per task**. It is useful for checking the aggregate claims against task-level outcomes; in particular, Library Extension accuracy is tied with static rather than superior.
[REGION: page=7, bbox=79,170,302,829]

Figure 2 plots expected token/time cost and accuracy against normalized token cost. Its cost measure weights by trial completion rate, so it includes runs that fail to terminate; the plot and caption summarize LATTE’s efficiency–accuracy tradeoff across the two models.
[REGION: page=6, bbox=80,156,427,845]

**Coordination results.** Section 5.3 reports, per trial, **4.3** cross-agent overwrites for LATTE versus **22.8** Leader–Worker and **35.4** decentralized; concurrent writes of **1.0** versus **8.5** and **11.5**; and **5,236** wasted characters versus **45,436** and **78,062**. LATTE sent **20.4** inter-agent messages per task versus **31.4** and **34.8**, and **42,484** message characters versus **50,073** and **60,394**. Agents were active for 48.7% of rounds on average; Leader–Worker agents were deployed for 80% of rounds. These are measured effects of LATTE’s coordination design, not measurements of the proposed assumption-invalidation policy.

Figure 4 shows distributions for overwrites, concurrent writes, wasted output, communication overhead, and inactivity. It gives a visual comparison of the conflict and communication metrics summarized above; it does not test read/write-set validation or assumption-triggered synchronization.
[REGION: page=9, bbox=82,155,467,849]

**Recovery and operator use.** Section 5.2 reports that `RELEASE` was used in **36%** of trials and `VERIFY` in **19%**. Trials with verification averaged 18.1 rounds, versus 8.1 rounds for successful trials without verification; this is an association, not evidence that verification caused the longer duration. Section 5.3 reports average node completion time of 39.2 seconds for LATTE versus 75.6 seconds for static, and 95th-percentile times of 130 versus 294 seconds. Figure 3 documents operator use, task-graph growth, and one evolving run; it supports claims about LATTE’s graph-level adaptation, not the proposed policy’s invalidation mechanism.
[REGION: page=8, bbox=74,156,484,847]

**Adverse results and limits.** The paper explicitly notes that graph initialization can impose overhead on short or simple tasks, that its evaluations concentrate on domains with natural subtask boundaries, and that scaling beyond the fixed team size is future work (Conclusion, PDF pp. 9–10). Appendix A6.3 says dynamic planning seeded a mean of 3.8 nodes in 14.5 seconds, compared with 8.3 nodes in 16.7 seconds for static planning; dynamic orchestration also activated the Lead in 30.8% of execution rounds versus 14.8% for static. The paper says these costs did not outweigh the benefits on its evaluated tasks, but it does not show they are negligible on simple tasks.

## Could a centralized emulator implement the proposal?

**Yes, at the level of policy semantics, in principle.** Agents could do work in parallel, submit declarations/amendments and candidate changes to a central validator, and have that validator decide whether a change invalidates another agent’s recorded assumptions. A centralized service could also serialize accepted commits and trigger repair. LATTE itself demonstrates a related architecture—parallel Workers with serialized, Lead-mediated graph updates—but does **not** implement the proposed assumption/footprint policy.

Whether the emulator is “the same policy” depends on the formal specification. It needs, at minimum, defined assumptions and footprints, a rule for invalidation, a linearization/commit order, and a repair outcome. Centralization can reproduce those decisions; it does not reproduce the latency, availability, or coordination-free properties that a genuinely decentralized implementation might claim.

## Narrow opportunity and executable evaluation

The most defensible unresolved opportunity is **not** the general slogan “let monotone work proceed and synchronize on conflicts.” Existing CALM/OCC/escrow ideas already cover much of that space. The narrower research opportunity would be an LLM-agent protocol that:

1. elicits and records machine-checkable task assumptions or read/write footprints;
2. detects which later changes actually invalidate those assumptions;
3. selectively validates and repairs only affected work; and
4. measures whether doing so beats ordinary OCC-style validation, escrow where applicable, and LATTE’s task-graph coordination.

A concrete evaluation should use tasks with known ground truth for monotonicity, dependencies, and invalidation. Compare sequential execution, decentralized execution, LATTE, OCC-style read/write-set validation, and the proposed protocol. Ablate declarations, amendments, invalidation checking, and repair separately. Include both disjoint/monotone work and overlapping, assumption-changing work, and vary contention, message delay, and stragglers. Report correctness/invariant violations and stale-assumption errors alongside completion time, tokens, messages, discarded work, repair success, and tail latency. This would test whether the proposal adds value **beyond** existing mechanisms rather than merely renaming their coordination trigger.

Region format: page is 1-indexed; bbox=top,left,bottom,right, normalized 0-1000 from top-left.
