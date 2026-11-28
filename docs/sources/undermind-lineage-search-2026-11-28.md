/Evidence lineage and useful independent peer contributions (status: completed, finished: 2026-11-28)
  Research goal:
  ```
  I want to establish whether there is a genuinely unresolved algorithmic opportunity in preventing double-counted information during collaboration between equal-rank language-model agents. Agents may independently inspect different tool outputs or source documents, then exchange claims and reuse each other's reasoning. Several apparently agreeing agents can consequently trace back to the same observation or inherited claim; counting these as independent support can create false confidence and collapse exploration diversity. The desired workflow would track the ancestry of evidence and distinguish independent new observations from paraphrases and reused conclusions, using that distinction to choose what further evidence or independent work is worth acquiring under a fixed total token and tool budget. I need the closest existing methods that already do this and the exact remaining gap, including older distributed data-fusion and belief-aggregation algorithms, recent LLM debate or shared-memory systems, and matched-budget collaboration studies. This is not a request to justify a predetermined provenance-graph implementation: if ancestry-aware voting or evidence selection is already solved, identify that plainly and explain what practically important problem remains. The implementation uses an open-weight model with serialized inference on one hosted GPU, retains equal worker permissions, and must be compared with a strong single agent with retrieval and a centralized emulator with the same evidence access and policy. I am interested in success and quality-cost gains under complementary, redundant and misleading evidence, not in hardware parallelism, recovery, commit guards or a renamed classical algorithm. Find public benchmarks with faithful evidence provenance and explain where source ancestry cannot establish statistical independence, because shared model errors or copied sources can remain correlated.
  ```
  Summary of results (based on available abstracts and metadata, not full texts):
  ```
  Evidence ancestry is not a new algorithmic primitive: pedigree-based data fusion and dependence-aware truth discovery already address recycled observations under explicit models, while the unresolved LLM problem is selecting useful new evidence under imperfect lineage and correlated model errors [Bre07, Don09, Li26ab, Bar26b].

  #### What is already solved—and what is not
  Classical fusion can exactly avoid double counting when information paths or source footprints are known; conservative methods handle unknown correlations at a possible accuracy cost [Kri13, Ara08]. Li26ab gives an exact poset/Möbius-inversion rule for auditable cumulative evidence. CAMA is the closest LLM-memory proposal: it combines inferred dependencies and provenance priors with cost-aware retrieval of alternative evidence [Lin26c]. These results rule out novelty claims based only on ancestry graphs, deduplication, or provenance-aware voting. They do not establish a robust end-to-end policy that jointly tracks uncertain claim lineage, estimates dependence, and allocates a fixed tool/token budget for complementary, redundant, and misleading evidence. Source ancestry is not statistical independence: copied documents, shared priors, and correlated extraction errors can persist across distinct roots [Bar26b, Poc14].

  #### Evaluation gap
  CPB-Live records scenario-defined source lineage; GraphEcho varies evidential origins and tests active exploration, making them relevant public starting points [Li26ad, Wan26am]. Distributed-information failure benchmarks and evidence-asymmetry results expose the complementary-evidence case [Li25, Li26e]. Compare against a strong retrieval single agent and a centralized emulator at matched evidence access and total tokens/tool calls—not wall-clock parallelism—since matched-budget studies find collaboration often ties or loses to single-agent sampling [Tra26, Fer26c, Xu26g]. The open contribution is an empirical, budget-aware evidence-selection policy that beats both baselines across controlled dependence regimes, not ancestry bookkeeping alone.
  ```
  Relevant Papers (showing 1-15 of 170):
    [Bar26b] r=1.700 - Epistemic Sybil Resistance: Multiplying AI Agents Without Multiplying Evidence (2026) - PDF ✓
    [Lin26c] r=1.610 - Beyond Memory Majority: Latent-Source Reasoning for Multi-Agent Memory Arbitration (2026) - PDF ✓
    [Li26ab] r=1.480 - Exact Data-Incest Removal for Provenance-Aware Bayesian Fusion via Poset Möbius Inversion (2026) - PDF X
    [Kri13] r=1.390 - Mis-Information Removal in Social Networks: Constrained Estimation on Dynamic Directed Acyclic Graphs (2013) - PDF X
    [Gao26b] r=1.380 - Copies or Sources? Measuring How LLM Aggregators Count Restated Evidence in Multi-Agent Systems (2026) - PDF ✓
    [Ham13] r=1.360 - Removal of Data Incest in Multi-agent Social Learning in Social Networks (2013) - PDF ✓
    [Li26ad] r=1.340 - A Benchmark and Diagnostic Study of Epistemic Admission in Shared Agent Memory (2026) - PDF ✓
    [Don09] r=1.320 - Integrating Conflicting Data: The Role of Source Dependence (2009) - PDF X
    [Hua26g] r=1.320 - Provenance-Aware Belief Updating in Human-AI Feedback Loops (2026) - PDF ✓
    [Bre07] r=1.310 - Optimal Data Incest Removal in Bayesian Decentralized Estimation Over a Sensor Network (2007) - PDF X
    [Poc14] r=1.300 - Fusing data with correlations (2014) - PDF ✓
    [Sha17] r=1.270 - Optimizing Source Selection in Social Sensing in the Presence of Influence Graphs (2017) - PDF X
    [Wan26am] r=1.250 - GraphEcho: Structural Redundancy and Evidence Provenance in LLM Graph Agents (2026) - PDF ✓
    [Mcl03] r=1.240 - Managing data incest in a distributed sensor network (2003) - PDF X
    [Yan26j] r=1.240 - When Truth Is Distributed: Misinformation Derails Collective Fact Recovery in LLM-Based Multi-Agent Systems (2026) - PDF ✓

Scores (r): r=1 is the 'precisely relevant' threshold — a paper that just barely meets the search goal. Everything else is relative importance: r=2 is 2× as relevant, r=0.5 is half as relevant.

PDF symbols - ✓ PDF available; X No PDF available; … PDF download attempt in progress

Use detail_level='full' for paper abstracts and expanded details.

When presenting papers in your reply, fetch their DOIs with get_paper_info (show_doi=true) and present cite keys as [[cite_key]](https://doi.org/<DOI>). Use the Link returned by get_paper_info for papers without a DOI.

When mentioning this deep search to the user, include its web-app link: https://app.undermind.ai/projects/ac6a3582-5439-405e-aa89-26eba586dfdd?path=<its URL-encoded path>
