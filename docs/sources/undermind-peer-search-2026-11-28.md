/Peer workflow advantage mechanisms and disconfirmation (status: completed, finished: 2026-11-28)
  Research goal:
  ```
  I am redesigning HiveFlow, a workflow of equal-rank language-model agents that act on stateful tools. I need to discover a defensible, potentially novel mechanism and a practically important regime where collaboration improves task success or the quality-cost frontier compared with capable single-agent, centralized multi-worker, and hierarchical workflows under matched total model calls, tokens, tool access, memory, and scheduling resources. The agents must remain peers, although they may share neutral storage and scheduling infrastructure. Please investigate what existing work actually establishes about the source of such gains and where it fails, including whether a strong centralized coordinator could simply implement the same policy. I want evidence and disconfirmation that help select one promising research direction rather than a collection of added components. Recovery, recipient-conditioned message valuation, action-disagreement-triggered verification, and read-only counterfactual tool tests are already crowded areas in our prior audit and should not be assumed novel. Our implementation can use open-weight models with serialized inference on one hosted GPU, so apparent speedups from giving peers extra hardware or unfairly restricting a central baseline would not be meaningful. The aim is a falsifiable algorithmic contribution with realistic public benchmarks and ordinary as well as adverse conditions, not a universal claim that decentralized topology is superior. Identify the closest prior methods, their actual mechanisms and evaluation limitations, and the unresolved opportunity most worth testing.
  ```
  Summary of results (based on available abstracts and metadata, not full texts):
  ```
  The literature does not establish a topology-specific peer advantage: under controlled budgets, collaboration is task- and capability-dependent, and homogeneous workflows can often be reproduced by a strong single agent [Kim25b, Xu26g, Kim26d].

  Closest peer mechanisms are already crowded: DeLM uses an asynchronous shared task queue and context [Mao26]; AgentFugue trains a shared reasoning hub [Hu26b]; LATTE evolves a dependency graph [Mie26]; Coral Discovery allocates effort using direction-specific credit and exploration bonuses [Ren26e]. Their reported gains do not establish that peers outperform a coordinator implementing the same policy under serialized inference and fully matched resources. Conversely, coordination can sharply reduce success on conflicting coding tasks [Kha26c, Med26]. These results make hardware parallelism, extra calls, and weak central baselines inadequate evidence of peer synergy.

  A promising, falsifiable direction is monotonicity-aware peer synchronization: let peers proceed independently where additional state cannot invalidate prior work, and synchronize at non-monotonic decision boundaries. This connects the formal coordination criterion [Ju26] to stateful LLM-tool workflows, beyond existing asynchronous task graphs and transaction-control systems [Mie26, Lyu26b]. Test whether it improves success or token-cost frontier—not wall-clock claims—against a centralized policy with identical state, calls, tools, and scheduling. Use ordinary repository/tool tasks plus conflict-heavy CooperBench or ParallACT; if the central emulator ties, the result supports a useful policy, not an inherent peer advantage.
  ```
  Relevant Papers (showing 1-40 of 257):
    [Mao26] r=1.600 - Decentralized Multi-Agent Systems with Shared Context (2026) - PDF ✓
    [Xu26g] r=1.560 - Rethinking the Value of Multi-Agent Workflow: A Strong Single Agent Baseline (2026) - PDF ✓
    [Kha26c] r=1.510 - CooperBench: Why Coding Agents Cannot be Your Teammates Yet (2026) - PDF ✓
    [Hu26b] r=1.500 - AgentFugue: Agent Scaling for Long-Horizon Tasks through Collective Reasoning (2026) - PDF ✓
    [Kim26d] r=1.500 - Capable language models can outgrow the benefits of collaboration (2026) - PDF ✓
    [Par26b] r=1.500 - Scaling Discovery through Test-Time Communication (2026) - PDF ✓
    [Gen26] r=1.490 - Effective Strategies for Asynchronous Software Engineering Agents (2026) - PDF ✓
    [Med26] r=1.480 - Decentralized Multi-Agent Coordination and Communication in Shared Codebases (2026) - PDF ✓
    [Liu26n] r=1.480 - Multi-agent Collaboration with State Management (2026) - PDF ✓
    [Zha26w] r=1.450 - Stateless Language Agents: Scaling Long-Horizon Automated Research (2026) - PDF ✓
    [Xue26b] r=1.440 - AECP: Artifact-Exclusive Communication Protocol for Multi-Agent Code Generation (2026) - PDF ✓
    [Kim25b] r=1.430 - Towards a Science of Scaling Agent Systems (2025) - PDF ✓
    [Qi26b] r=1.430 - Scaling Multi-Agent Intelligence with Substrate-Centric Coordination (2026) - PDF ✓
    [Mie26] r=1.420 - Improving the Efficiency of Language Agent Teams with Adaptive Task Graphs (2026) - PDF ✓
    [Nik26b] r=1.390 - Claim Plane: Reliability Gains and the Limits of Selective Concurrency for Parallel Coding Agents: A 30-Pair, Three-Seed Confirmatory Study of Deterministic Pre-Write Admission (2026) - PDF ✓
    [Cho26b] r=1.380 - AgentRoom: Concurrent Multi-Agent Coding in a CRDT-Backed Shared Workspace (2026) - PDF ✓
    [Qu26d] r=1.370 - CORAL: Towards Autonomous Multi-Agent Evolution for Open-Ended Discovery (2026) - PDF ✓
    [Lyu26b] r=1.360 - CoAgent: Concurrency Control for Multi-Agent Systems (2026) - PDF ✓
    [Ren26e] r=1.350 - Coral Discovery: The Division of Cognitive Labor in Autonomous Research (2026) - PDF ✓
    [Xia26b] r=1.330 - Passes Alone, Fails Together: Benchmarking Semantic Coordination in Parallel LLM-Agent Development (2026) - PDF ✓
    [Cai26] r=1.320 - Fork-and-Flush: Escaping Idea Basins in Autoresearch Agents (2026) - PDF ✓
    [Zha26u] r=1.310 - Agensh: Scaling Organizational Intelligence to 1,024 Agents (2026) - PDF ✓
    [Jwa26] r=1.310 - The Illusion of Multi-Agent Advantage (2026) - PDF ✓
    [Jha26b] r=1.310 - s$^3$: Simple Scaling of Swarms via Cooperative Multi-agent RL (2026) - PDF ✓
    [Gao26d] r=1.290 - AutoScientists: Self-Organizing Agent Teams for Long-Running Scientific Experimentation (2026) - PDF ✓
    [Tan26f] r=1.280 - Scaling Discovery Requires Forgetting (2026) - PDF ✓
    [Vir26] r=1.280 - SwarmResearch: Orchestrating Coding Agents for Open-Ended Discovery (2026) - PDF ✓
    [Sam26] r=1.270 - Scaling Inference-Time Compute with Teams of Coding Agents (2026) - PDF ✓
    [Yu26e] r=1.260 - When Do Multi-Agent Systems Help? An Information Bottleneck Perspective (2026) - PDF ✓
    [Moh26b] r=1.250 - More Agents, More Samples, or More Thinking? Untangling Coordination, Ensembling, and Test-Time Compute in Multi-Agent LLMs (2026) - PDF ✓
    [Tan26d] r=1.240 - Parallel Environments for Agents (2026) - PDF X
    [Yan26] r=1.220 - Ask on Demand: Targeted Peer Communication for Parallel Agentic Systems (2026) - PDF ✓
    [Nik26] r=1.220 - Claim Plane: Enforceable Change Intents and Dynamic Scope for Parallel Coding Agents (2026) - PDF ✓
    [She26c] r=1.190 - World of SWECraft: Agent Collaboration at Scale via Simulated Software Worlds (2026) - PDF ✓
    [Ren26] r=1.190 - AgentRadio: Passive Awareness for Long-Horizon Multi-Agent Collaboration (2026) - PDF ✓
    [Hsu26] r=1.190 - OpenCollab: A Multi-Agent Coding Framework with Programmable Collaboration and Controllable Runtime (2026) - PDF ✓
    [Anc26] r=1.190 - Attention Tax, Handoff Tax: A Stylised Model of When Multi-Agent LLM Systems Help (2026) - PDF ✓
    [Tra26] r=1.190 - Single-Agent LLMs Outperform Multi-Agent Systems on Multi-Hop Reasoning Under Equal Thinking Token Budgets (2026) - PDF ✓
    [Sar26b] r=1.190 - The Specification Gap: Coordination Failure Under Partial Knowledge in Code Agents (2026) - PDF ✓
    [Koh26] r=1.190 - Multi-Agent Computer Use (2026) - PDF ✓

Scores (r): r=1 is the 'precisely relevant' threshold — a paper that just barely meets the search goal. Everything else is relative importance: r=2 is 2× as relevant, r=0.5 is half as relevant.

PDF symbols - ✓ PDF available; X No PDF available; … PDF download attempt in progress

Use detail_level='full' for paper abstracts and expanded details.

When presenting papers in your reply, fetch their DOIs with get_paper_info (show_doi=true) and present cite keys as [[cite_key]](https://doi.org/<DOI>). Use the Link returned by get_paper_info for papers without a DOI.

When mentioning this deep search to the user, include its web-app link: https://app.undermind.ai/projects/ac6a3582-5439-405e-aa89-26eba586dfdd?path=<its URL-encoded path>
