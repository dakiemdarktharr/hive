/Novelty audit — recipient-conditioned evidence transfer (status: completed, finished: 2026-11-28)
  Research goal:
  ```
  Find closest prior art for equal-rank LLM multi-agent workflows that fork the recipient's checkpoint into with-message and without-message continuations before committing effects. Public task-visible checks (not hidden benchmark labels) score branches. Investigate decision-local, version-bound evidence leases: reuse permission conditional on recipient state and dependent versions, revoked after state changes. Search counterfactual/causal communication, gating, correlated errors, belief revision, stale evidence, runtime assurance, transactional agent tools. Specifically compare Ask on Demand, ExComm, SafeRoute-MAS, DeLM, AgentFugue and upstream-message interference work. Seek disconfirming evidence. Distinguish online methods from retrospective oracle labels, algorithmic novelty from classic versioning, and genuine natural long-horizon tool evaluation from toy diagnostics. Need a narrow falsifiable scope, not claims that shared memory/decentralization/recovery/verifiers are novel. Literature through November 2026.
  ```
  Summary of results (based on available abstracts and metadata, not full texts):
  ```
  No cited work combines recipient-checkpoint counterfactuals, task-visible branch scoring, pre-effect commitment, and revocable state/version-bound reuse; the closest threat to novelty is AOD’s paired-continuation supervision, while the proposed lease semantics overlap established selective revalidation [Yan26, Lyu26].
  
  - **Communication counterfactuals:** AOD trains a gate from paired team continuations and final outcomes/cost, making it the nearest precedent for recipient-conditioned value—but, as described, not an online with/without-message fork scored by public checks at each decision, nor a lease invalidated by recipient/dependency changes [Yan26]. Upstream-interference experiments directly establish harmful message substitution under fixed evidence [Gon26]; ICR separates correction/preservation from added-reasoning effects [Li26]. Both are diagnostic rather than pre-commit runtime protocols.
  - **Adjacent systems:** ExComm verifies and feeds back conflicts during exploration; AgentFugue and DeLM provide shared or asynchronous peer context, not branch counterfactual admission [Son26, Hu26b, Mao26]. SafeRoute-MAS is an important disconfirmer for retrospective selection: its cached labels are unstable, and the paper explicitly reports retrospective rather than prospective qualification [Xue26].
  - **Narrow novelty test:** require equal-rank agents; fork the recipient’s identical checkpoint with and without a message; score both using public, task-visible checks; and permit reuse only while the recipient state and declared dependencies remain version-valid, revoking it before effects after relevant change. ATR already formalizes decision-local revalidation; transactional runtimes already stage effects, so novelty must be the integrated online protocol and evidence, not versioning or commit barriers alone [Lyu26, Moh26].
  
  Natural long-horizon tool evidence exists in AOD and DeLM, but does not establish this combined mechanism; fixed-answer diagnostics and deterministic mutation suites cannot substitute for that evaluation.
  ```
  Relevant Papers (showing 1-18 of 67):
    [Yan26] r=1.350 - Ask on Demand: Targeted Peer Communication for Parallel Agentic Systems (2026)
    Unknown Journal
    By Hao-Fu Yang, ..., and Han-Mo Zhang
    PDF ✓
    Full text summary: This paper trains a gate for targeted requests among parallel agents, retrieving peer evidence when the gate approves a request.
    + Training compares paired full-team continuations from the same checkpoint with a request approved or denied.
    + On AppWorld and WebShop, AOD beats independent agents and an adapted AgentFugue in most tested settings.
    • Paired rollouts use final benchmark outcomes as training labels; the online gate does not run branches or access rewards.
    − It does not test branches before committing effects or bind reuse permission to state and dependency versions.
    [Xue26] r=1.310 - SafeRoute-MAS: Coverage-Aware and Risk-Calibrated Message Routing for Multi-Agent Scientific Reasoning (2026)
    Unknown Journal
    By Zhi-Ming Xue, ..., and Jing Yang
    PDF ✓
    Full text summary: This paper learns a pre-integration gate to keep all specialist messages or prune one, using cached full-versus-leave-one-out outcomes to train and evaluate routing on scientific reasoning tasks.
    + Its message-level counterfactual routing and explicit abstention make it a close comparator for deciding whether to use a specialist message.
    • The source-cache gain is positive, but repeated tests on a different hosted endpoint establish neither an accuracy gain nor selector advantage.
    − It uses retrospective final-answer correctness effects, not task-visible branch checks, and does not fork recipient state or bind reuse to dependent versions.
    [Gon26] r=1.280 - When Upstream Messages Override Correct Answers: A Controlled Study of Multi-Agent LLM Collaboration (2026)
    ArXiv
    By Ya-Xin Gong, ..., and Xiang-Nan He - 2 citations - 4.0 cit./yr
    PDF ✓
    Full text summary: This paper runs paired, controlled QA and SQL handoff experiments, varying whether a receiver sees an upstream message and whether its conclusion is reversed while holding task evidence fixed.
    + Shows erroneous messages can causally displace correct, evidence-supported answers; 94% of audited harmful flips adopt the peer’s specific wrong answer.
    + Conclusion-reversal controls establish that message content drives answer shifts, offering relevant evidence for selective communication gating.
    • Recovery tests include an imperfect LLM error detector, but oracle-known errors are used to isolate intervention benefits and estimate an upper bound.
    − It does not implement checkpoint forking, version-bound evidence leases, or transactional tool effects; its short benchmark tasks use gold-label scoring, not public task-visible checks or long-horizon tool workflows.
    [Wan26c] r=1.240 - Matoi: Selective Revalidation of Consequence Evidence for Agent Authorization (2026)
    Unknown Journal
    By Ze-Xu Wang - 1 citations - 2.0 cit./yr
    PDF ✓
    [Lyu26] r=1.230 - From Version Conflicts to Decision Conflicts: Selective Revalidation for Long-Running AI Agents (2026)
    ArXiv
    By Yongjian Lyu, ..., and Wen-Ting Liu - 3 citations - 6.0 cit./yr
    PDF ✓
    [Li26] r=1.220 - Beyond Final Accuracy: Auditing Communication in LLM Multi-Agent Systems (2026)
    Unknown Journal
    By Shi-Xuan Li, ..., and P. Bogdan
    PDF ✓
    [Bha26] r=1.180 - Runtime Control for AI Agents: Closing the Evaluation--Execution Gap in Operational Workflows (2026)
    Unknown Journal
    By Jayesh Bhadane, ..., and Sumit Kumar
    PDF ✓
    [Son26] r=1.150 - ExComm: Exploration-Stage Communication for Error-Resilient Agentic Test-Time Scaling (2026)
    ArXiv
    By Woo-Min Song, ..., and Aram Galstyan - 1 citations - 1.9 cit./yr
    PDF ✓
    [Li26d] r=1.150 - MemTX: Transactional Belief Commit for Stateful Agent Memory (2026)
    ArXiv
    By Xiao-Yang Li, ..., and Tao-Tao Cai - 17 citations - 34 cit./yr
    PDF ✓
    [Hu26b] r=1.150 - AgentFugue: Agent Scaling for Long-Horizon Tasks through Collective Reasoning (2026)
    ArXiv
    By Yuyang Hu, ..., and Zhi-Cheng Dou - 4 citations - 7.7 cit./yr
    PDF ✓
    [Kno24] r=1.080 - Knowledge Molecules in AI Knowledge Assistants: Task–State Boundary Certificates for Evidence Reuse (2024)
    International Journal of Information Systems and Computer Sciences
    By Unknown Authors
    PDF X
    [Deh26] r=1.070 - Receiver-Specific Interventional Valuation of Semantic Atoms for Budget-Constrained Multi-Agent Communication (2026)
    Unknown Journal
    By Danial Dehghani, ..., and Norman Franchi
    PDF ✓
    [Qi26] r=1.060 - REVISE: Validity-Guided Recovery for Online Revisions in Agent Workflows (2026)
    ArXiv
    By Ruo-Ling Qi, ..., and Yi-Rui Liu - 1 citations - 2.0 cit./yr
    PDF ✓
    [Mao26] r=1.040 - Decentralized Multi-Agent Systems with Shared Context (2026)
    ArXiv
    By Yu-Zhen Mao, ..., and Azalia Mirhoseini - 15 citations - 30 cit./yr
    PDF ✓
    [Moh26] r=1.030 - Atomix: Timely, Transactional Tool Use for Reliable Agentic Workflows (2026)
    ArXiv
    By Bardia Mohammadi, ..., and Laurent Bindschaedler - 38 citations - 49 cit./yr
    PDF ✓
    [Xie26b] r=1.020 - Bayes-Sufficient Compression Is Not Enough: How Does Communication Help Multi-Agent Systems? (2026)
    Unknown Journal
    By Yi Xie, ..., and Bo Liu - 1 citations - 2.0 cit./yr
    PDF ✓
    [Che26c] r=1.010 - Cordon: Semantic Transactions for Tool-Using LLM Agents (2026)
    ArXiv
    By Zheng Chen, ..., and Jidong Zhai - 31 citations - 62 cit./yr
    PDF ✓
    [Wan26f] r=1.010 - When Is a Memory Safe Enough to Act On? Action-Conditioned Verification for Long-Lived Agents (2026)
    Unknown Journal
    By Yi-Qi Wang, ..., and Ming-Kai Zheng
    PDF ✓

Scores (r): r=1 is the 'precisely relevant' threshold — a paper that just barely meets the search goal. Everything else is relative importance: r=2 is 2× as relevant, r=0.5 is half as relevant.

PDF symbols - ✓ PDF available; X No PDF available; … PDF download attempt in progress

Use detail_level='full' for paper abstracts and expanded details.

When presenting papers in your reply, fetch their DOIs with get_paper_info (show_doi=true) and present cite keys as [[cite_key]](https://doi.org/<DOI>). Use the Link returned by get_paper_info for papers without a DOI.

When mentioning this deep search to the user, include its web-app link: https://app.undermind.ai/projects/ac6a3582-5439-405e-aa89-26eba586dfdd?path=<its URL-encoded path>
