/Decision assumptions and minimal synchronization novelty audit (status: completed, finished: 2026-11-28)
  Research goal:
  ```
  I need to determine whether a specific research candidate for equal-rank LLM tool agents is already covered by existing algorithms, and whether a more distinctive contribution is possible. Each agent would publish machine-checkable predicates describing the assumptions needed for its pending decision, with links to the observations that support them. A peer's state update would trigger deterministic re-evaluation only of affected predicates; overlapping read or write regions alone would not force the agent to throw away its plan. Newly discovered scope would require an explicit amendment before a tool write, with bounded continuation rather than blanket fail-closed termination. This is only a candidate, not a novelty claim. The preceding audit found that CALM already gives the monotonicity principle, CoAgent MTPO already uses footprint-triggered notifications and LLM selective repair in a fixed serialization order, and Claim Plane already enforces versioned change intents but its dynamic policy suffers from undeclared-region blocks. I want the closest work that could subsume the candidate, including older database and distributed-systems mechanisms as well as recent language-agent systems, and a precise account of what would remain algorithmically new if anything. Avoid treating equal worker permissions, removing a privileged tool builder, using one GPU, or transferring a classical mechanism to LLMs as sufficient novelty. The practical target is to reduce needless model re-reasoning and coordination while preserving useful correctness on evolving stateful tasks, measured against an equally capable centralized implementation of the same policy and strong existing controls. If the candidate is just semantic concurrency control under a new name, say so and identify a concretely different research question that the evidence supports.
  ```
  Summary of results (based on available abstracts and metadata, not full texts):
  ```
  The core mechanism is already substantially covered: ATR explicitly records executable decision justifications, rechecks only conditions affected by state changes, preserves still-valid actions, and binds checks to commit with a transaction or compare-and-set [Lyu26]. CoAgent independently combines footprint-triggered notifications with selective LLM repair, though under a fixed serialization order [Lyu26b].

  The underlying ideas are older still: rationale-based plan monitors and truth-maintenance systems track reasons and revise only dependent conclusions [Vel98, Doy79]; semantic optimistic concurrency control uses operation-specific validation to accept interleavings that read/write overlap would reject [Her90]; transaction healing and dependency-directed re-execution reuse unaffected work [Wu16]. Revise applies dependency-intersection and localized recomputation to agent workflow updates [Qi26]. Claim Plane covers versioned pre-write intents and scope promotion, but its reported dynamic policy still blocks on undeclared scope [Nik26b]. Thus, predicate dependencies, selective invalidation, and bounded repair are not by themselves a distinct synchronization algorithm.

  A defensible new question is whether agents can produce and maintain complete, evidence-linked decision predicates and dependency frontiers under incomplete observations and evolving shared state—a gap ATR identifies in automatic condition extraction [Lyu26]. Test that against the same policy implemented centrally and strong controls, measuring model re-reasoning, coordination cost, safe completion, missed invalidations, and needless blocks. Explicit amendment and bounded continuation matter only if they improve this trade-off without weakening commit-time enforcement.
  ```
  Relevant Papers (showing 1-18 of 169):
    [Lyu26] r=1.850 - From Version Conflicts to Decision Conflicts: Selective Revalidation for Long-Running AI Agents (2026) - PDF ✓
    [Zhe26b] r=1.480 - Stale Does Not Mean Unsafe: Guard Precision for Tool-Using LLM Agents under Infrastructure State Races (2026) - PDF ✓
    [Cha26] r=1.360 - Mnemosyne: Agentic Transaction Processing for Validating and Repairing AI-generated Workflows (2026) - PDF ✓
    [Xia15] r=1.340 - Software partitioning of hardware transactions (2015) - PDF X
    [Xia13] r=1.320 - Composable Partitioned Transactions ∗ (2013) - PDF X
    [Wu16] r=1.310 - Transaction Healing: Scaling Optimistic Concurrency Control on Multicores (2016) - PDF X
    [He26d] r=1.300 - When AI Agents Commit: Cognitive Serializability Across Data, Evidence, Policy, and Authority (2026) - PDF ✓
    [Lyu26b] r=1.260 - CoAgent: Concurrency Control for Multi-Agent Systems (2026) - PDF ✓
    [Qi26] r=1.260 - REVISE: Validity-Guided Recovery for Online Revisions in Agent Workflows (2026) - PDF ✓
    [Nik26] r=1.190 - Claim Plane: Enforceable Change Intents and Dynamic Scope for Parallel Coding Agents (2026) - PDF ✓
    [Vel98] r=1.180 - Rationale-Based Monitoring for Planning in Dynamic Environments (1998) - PDF X
    [Her90] r=1.170 - Apologizing versus asking permission: optimistic concurrency control for abstract data types (1990) - PDF X
    [Che26n] r=1.160 - Fresh Memory, Stale Plans: Derivation Currency for Distributed LLM-Agent Memory (2026) - PDF ✓
    [Nik26b] r=1.150 - Claim Plane: Reliability Gains and the Limits of Selective Concurrency for Parallel Coding Agents: A 30-Pair, Three-Seed Confirmatory Study of Deterministic Pre-Write Admission (2026) - PDF ✓
    [Ter95] r=1.140 - Managing update conflicts in Bayou, a weakly connected replicated storage system (1995) - PDF ✓
    [Puu01] r=1.130 - Workflow Concurrency Control (2001) - PDF X
    [Doy79] r=1.120 - A Truth Maintenance System (1979) - PDF X
    [Don23b] r=1.110 - Fine-Grained Re-Execution for Efficient Batched Commit of Distributed Transactions (2023) - PDF X

Scores (r): r=1 is the 'precisely relevant' threshold — a paper that just barely meets the search goal. Everything else is relative importance: r=2 is 2× as relevant, r=0.5 is half as relevant.

PDF symbols - ✓ PDF available; X No PDF available; … PDF download attempt in progress

Use detail_level='full' for paper abstracts and expanded details.

When presenting papers in your reply, fetch their DOIs with get_paper_info (show_doi=true) and present cite keys as [[cite_key]](https://doi.org/<DOI>). Use the Link returned by get_paper_info for papers without a DOI.

When mentioning this deep search to the user, include its web-app link: https://app.undermind.ai/projects/ac6a3582-5439-405e-aa89-26eba586dfdd?path=<its URL-encoded path>
