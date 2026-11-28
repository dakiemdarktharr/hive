/Action-disagreement tests — novelty disconfirmation (status: completed, finished: 2026-11-28)
  Research goal:
  ```
  Disconfirm or refine a proposed algorithm for equal-rank LLM peer tool workflows: from the same recipient checkpoint generate the next action WITHOUT a candidate peer message and WITH it; when they differ, synthesize/select the cheapest allowed PUBLIC observation or test that specifically distinguishes their decision-relevant effects, then choose a branch or abstain. The test must not access hidden benchmark labels and cannot release side effects during probing. Charge all branches, test generation, tool queries and inference. The key proposed contribution is adaptive test acquisition from the action DIFFERENCE, not just binary validation of both candidates or classic version binding. Find closest prior art in discriminative test generation for candidate programs, CodeT/test-time code selection, active verification, counterexample-guided agent planning, value of computation, LLM multi-agent communication and uncertainty abstention. Compare to Ask on Demand, ExComm, receiver-specific semantic valuation and SafeRoute-MAS. A simple binary RICE gate differs from sequential message+validator mostly when both candidates pass, so that alone is weak novelty. Identify exact algorithmic overlaps and strong compute-matched controls; say if this is only an incremental combination. Seek alternatives that preserve genuinely equal-rank collaborating agents and ordinary-task utility, with feasible evaluation on AppWorld/WebShop in one Colab GPU. Literature through Nov 2026; don't promise novelty from missing search hits.
  ```
  Summary of results (based on available abstracts and metadata, not full texts):
  ```
  The core mechanism is best framed as decision-focused differential testing: its nearest precedents generate inputs that expose behavioral differences between candidate programs, but do not select a tool-action branch using safe, receiver-local evidence [Ete24, All25, Ma26d]. CodeT and oracle-guided selection likewise use generated distinguishing tests to rank candidates, making “tests from action disagreement” alone an incremental transfer, not a cleanly new primitive [Che22, Fan24].
  
  The sharper gap is the combination of a fixed recipient checkpoint, message/no-message action contrast, and cheapest allowed public probe chosen specifically to resolve that contrast before commitment. BlackSwan already tests action-refuting hypotheses with non-mutating environment queries, but is not peer-message counterfactual selection [Oh26]. Ask on Demand learns whether targeted peer help is worthwhile; ExComm audits conflicts with tool verification; neither, in the supplied descriptions, chooses a probe from the receiver’s paired next-action difference [Yan26, Son26]. Receiver-specific semantic valuation directly estimates message effects on receiver decisions, while SafeRoute-MAS gates messages from pre-integration risk/coverage signals; both are close controls and make broad “message-aware verification” claims untenable [Deh26, Xue26].
  
  Novelty therefore depends on showing adaptive, discriminative probe acquisition—not a binary RICE gate. Compare against sequential validation of both candidates, random/uncertainty probes, AOD-style gating, and equal-compute extra reasoning; freeze the checkpoint and charge all generations, branches, queries, and inference. Use only public, non-mutating observations, with no labels in selection. On AppWorld/WebShop, report ordinary-task utility, abstention, side effects, and cost under equal-rank peer setups. A small local model and capped trials fit a one-GPU pilot. The evidence supports a plausible incremental combination; it cannot establish prior-art absence or novelty.
  ```
  Relevant Papers (showing 1-14 of 132):
    [Oh26] r=1.580 - Action Verification through Conjecture and Refutation for Language Model Agents (2026)
    Unknown Journal
    By Minhyeon Oh, ..., and Jungseul Ok
    PDF ✓
    Full text summary: This paper tests a single agent’s proposed actions by generating possible failures and probing them with read-only observations before execution.
    + It improves AppWorld challenge success by 14.9 percentage points over the strongest baseline and transfers to WebShop.
    • Its token-cost analysis reports up to 9.4× ReAct’s cost, but does not provide compute-matched controls.
    − Tests target one action’s potential failures, not differences between actions generated with and without a peer message.
    − Unresolved suspicions do not block execution, and the implementation executes the last draft after exhausting redrafts.
    [Fan24] r=1.480 - Oracle-Guided Program Selection from Large Language Models (2024)
    Proceedings of the 33rd ACM SIGSOFT International Symposium on Software Testing and Analysis
    By Zhi-Yu Fan, ..., and Abhik Roychoudhury - 17 citations - 7.7 cit./yr
    PDF X
    [Zha26n] r=1.420 - Best-of-Evidence: Best-of-N Selection under Partial Verification (2026)
    ArXiv
    By Ce Zhang, ..., and Lei You - 1 citations - 2.0 cit./yr
    PDF ✓
    Full text summary: This paper keeps a fixed pool of candidate answers, extracts claims they assert or deny, and sequentially buys evidence checks scored by their estimated value for changing the final selection.
    + Its closest overlap is adaptive, cost-aware evidence acquisition based on decision impact, with one check able to support some candidates and contradict others.
    + It formalizes evidence access that excludes benchmark references and shows how shared claim checks can reduce queries versus checking whole candidates in a constructed setting.
    • The controller uses a plug-in expected-value score and signed claim updates; this is related to, but not the same as, generating a test specifically from two differing next actions.
    − It studies medical VQA selection, not peer messages, tool workflows, side-effect-free probing, or equal-rank collaboration, so it does not evaluate the proposed setting.
    − Reported query costs are synthetic, and channel calibration uses the same ledger as replay; the small gains do not establish a robust allocation advantage.
    [Ma26d] r=1.380 - Scaling Agentic Verifier for Competitive Coding (2026)
    ArXiv
    By Ze-Yao Ma, ..., and Bin-Yuan Hui - 8 citations - 9.8 cit./yr
    PDF ✓
    [Son26] r=1.320 - ExComm: Exploration-Stage Communication for Error-Resilient Agentic Test-Time Scaling (2026)
    ArXiv
    By Woo-Min Song, ..., and Aram Galstyan - 1 citations - 1.9 cit./yr
    PDF ✓
    [Wan26f] r=1.320 - When Is a Memory Safe Enough to Act On? Action-Conditioned Verification for Long-Lived Agents (2026)
    Unknown Journal
    By Yi-Qi Wang, ..., and Ming-Kai Zheng
    PDF ✓
    [Siv25] r=1.270 - DART: Leveraging Multi-Agent Disagreement for Tool Recruitment in Multimodal Reasoning (2025)
    Conference of the European Chapter of the Association for Computational Linguistics, pp. 5445-5464
    By Nithin Sivakumaran, ..., and Mohit Bansal - 9 citations - 9.3 cit./yr
    PDF ✓
    [Li26n] r=1.260 - Agentic World Modeling for Agent Test-time Scaling without Environment Replica (2026)
    Unknown Journal
    By Wen-Di Li, ..., and Sharon Li
    PDF ✓
    [Che22] r=1.250 - CodeT: Code Generation with Generated Tests (2022)
    ArXiv
    By B. Chen, ..., and Wei-Zhu Chen - 694 citations - 159 cit./yr
    PDF ✓
    [Zha25b] r=1.240 - Co-Sight: Enhancing LLM-Based Agents via Conflict-Aware Meta-Verification and Trustworthy Reasoning with Structured Facts (2025)
    ArXiv
    By Hongwei Zhang, ..., and Peng Zou - 17 citations - 16 cit./yr
    PDF ✓
    [Lee25b] r=1.220 - Program Synthesis via Test-Time Transduction (2025)
    ArXiv
    By Kang-il Lee, ..., and Kyomin Jung - 5 citations - 4.2 cit./yr
    PDF ✓
    [Dai26b] r=1.210 - TwinCheck: Evidence-Grounded Negative-Twin Verification for Stateful Tool Agents (2026)
    ArXiv
    By Jia-Xuan Dai, Tian-Yi Huang - 2 citations - 4.0 cit./yr
    PDF ✓
    [Gon26b] r=1.180 - Locating and Closing Information Gaps in Multi-Agent Systems (2026)
    Unknown Journal
    By Ya-Xin Gong, ..., and Xin-Ting Hu
    PDF ✓
    [Yan26] r=1.170 - Ask on Demand: Targeted Peer Communication for Parallel Agentic Systems (2026)
    Unknown Journal
    By Hao-Fu Yang, ..., and Han-Mo Zhang
    PDF ✓

Scores (r): r=1 is the 'precisely relevant' threshold — a paper that just barely meets the search goal. Everything else is relative importance: r=2 is 2× as relevant, r=0.5 is half as relevant.

PDF symbols - ✓ PDF available; X No PDF available; … PDF download attempt in progress

Use detail_level='full' for paper abstracts and expanded details.

When presenting papers in your reply, fetch their DOIs with get_paper_info (show_doi=true) and present cite keys as [[cite_key]](https://doi.org/<DOI>). Use the Link returned by get_paper_info for papers without a DOI.

When mentioning this deep search to the user, include its web-app link: https://app.undermind.ai/projects/ac6a3582-5439-405e-aa89-26eba586dfdd?path=<its URL-encoded path>
