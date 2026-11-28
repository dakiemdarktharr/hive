[Bar26b]:
## Novelty-audit bottom line

**No.** The paper does not implement the proposed system of maintaining plausible ancestry/dependence models, requiring a final decision to be stable across them, and then choosing between a provenance-resolution query and a new independent observation under a shared cost budget. It formalizes why ancestry and dependence matter, derives aggregation rules for particular Gaussian models, and tests selected consequences. It has **no active evidence-acquisition policy, no common query-cost objective, and no decision-stability rule over a model set**.

The paper is Marc Bara, *Epistemic Sybil Resistance: Multiplying AI Agents Without Multiplying Evidence*, arXiv:2609.01873v1 (posted 1 September 2026; title page dated August 2026). References below are to its sections and PDF pages.

## What it implements—and what it assumes

- **Ancestry:** Definition 1 (Section 3.1, PDF p. 5) defines an epistemic Sybil extension by \(I(\Theta;Z\mid R)=0\). The paper distinguishes a report-only interface, authenticated provenance, structural provenance, and a complete probabilistic model (Section 3.2, p. 5). Its theoretical result is that report content and marginal reliability alone cannot always distinguish copying from independent corroboration (Theorem 1, Section 4.2, pp. 6–7).
- **Known ancestry:** In the experiments, root assignments are **known by construction**. The provenance-aware aggregator receives that structure; the paper is not inferring ancestry from reports for those results. Grid A holds one root fixed as report count grows; Grid B holds report count at 16 while varying the number of independent roots (Section 8, pp. 10–12).
- **Estimated dependence:** In the baseline shared-root Gaussian model, a root contributes source noise and each extraction has independent noise. The resulting information grows with repeated extractions but approaches a source-level ceiling (Proposition 2, Section 5.1, p. 7). In the empirical work, the baseline variance parameters are estimated on 100 disjoint calibration worlds; the baseline aggregator then uses the shared-root precision formula (Section 8.1, p. 10).
- **Correlated extraction errors:** Section 5.3 (p. 8) allows extraction errors to be correlated, as might occur with a shared model. The initial empirical aggregator assumes independent extraction errors, but the paper finds that assumption inadequate. It estimates \(\hat\gamma_{\rm cal}=0.719\) on the calibration split and evaluates a correlated-extraction refinement on separate evaluation data. That refinement is explicitly **exploratory**, not confirmatory (Section 8.4, pp. 12–13).
- **Missing or incomplete ancestry:** The paper says distinct recorded roots do not establish conditional independence: latent common causes may remain (Section 6.2, p. 8). It also notes that provenance can be false or incomplete and that roots themselves may be manipulated (Sections 6.2, 9, and 10, pp. 8, 18–19). Under the report-only interface, it offers a non-identifiability result—not a method for maintaining or resolving a set of plausible ancestry models.
- **Per-agent information and permissions:** There is no operational permission system, per-agent information ledger, or per-agent conditional-information accounting. Section 6.3 (p. 9) does flag model parameters as a possible unrecorded evidence source. The empirical task uses fictional worlds intended to avoid pretraining leakage and includes a no-document leakage control, but it does not specify an agent permission architecture.
- **Aggregation:** The paper compares (1) naive independent Gaussian pooling, (2) root-aware Gaussian pooling using the shared-root precision, (3) an exploratory correlated-extraction version, and (4) a report-space baseline that embeds rationales, cosine-clusters them, and pools cluster means (Sections 8.1–8.5, pp. 10–15). This is posterior aggregation, **not ancestry-aware voting**.
- **Acquisition objective:** None is specified. The paper does not select evidence sources, issue provenance-resolution queries, compare query value against observation value, or optimize under a shared cost budget.
- **Privileged judge:** There is no separate judge model adjudicating reports or ancestry. In the controlled experiments, the evaluator has ground-truth latent states and root assignments because the worlds and ancestry are constructed by the experimenters; that is experimental ground truth, not an inference-time judge.

## Does the candidate follow from this paper or its cited methods?

**The integrated candidate is not subsumed by this paper.** Its components are not the same as the paper’s implemented components:

1. **Robustness across plausible models and decision stability:** The paper proves report-only non-identifiability and discusses conservative aggregation under unknown correlation, but it does not construct a plausible-model set or require the output decision to be invariant across that set.
2. **Choosing a provenance query versus a new observation:** No such acquisition problem or objective appears in the methods or experiments.
3. **Common cost budget:** No retrieval, provenance-query, or observation costs are modeled.

There is **partial methodological overlap** with the classical robust-fusion citations. Section 9 (p. 18) identifies Covariance Intersection as a conservative approach when cross-correlations are unknown and Overlapping Covariance Intersection as exploiting partial correlation structure. The paper does not propose either as its own method. Those methods could overlap with the candidate’s **dependence-robust numerical fusion** component; from the paper’s description, they do not supply the candidate’s ancestry-resolution query or cost-sensitive choice between resolving provenance and acquiring new evidence.

The paper’s references do not identify or evaluate classical **active source-selection** methods. So this paper cannot establish whether the acquisition component is novel relative to that broader literature. A separate literature audit would be needed; the appropriate conclusion here is **“not covered by this paper or its cited robust-fusion discussion,” not “novel overall.”**

## Empirical scope, budgets, and principal results

The empirical task is synthetic: one small Haiku-class language model estimates total quarterly revenue from fictional-company memos. There are no real-company records, natural-language evidence corpora, or standard benchmark populations. The paper reports **more than 20,000 controlled report/extraction calls**, but does not give an exact per-experiment call breakdown, token/API cost, or acquisition budget. The evaluation uses 300 worlds for the report-count and root-count grids, 200 worlds for the representation-versus-ancestry design, and 100 separate calibration worlds; those are world counts, not model-call totals (Sections 8.1–8.5, pp. 10–15).

Main results:

- **Fixed ancestry, more reports:** With one root, naive nominal-95% coverage falls from **0.940 at 1 report to 0.263 at 32**; its calibration ratio rises from **0.961 to 5.473**, and mean NLL from **5.57 to 18.63**. The baseline provenance-aware aggregator stays in a narrower coverage band, **0.850–0.940**, with NLL **5.57–5.81** (Section 8.2, p. 11).
- **More independent roots:** At fixed \(n=16\), coverage at one root is **0.400 naive versus 0.860 provenance-aware**. At 16 roots, both are **0.927**, with mean NLL **4.584 versus 4.585** (Section 8.3, p. 11).
- **Correlated extraction errors:** The empirical variance of the 32-report block mean declines only from **9177 to 7510**, unlike the independent-extraction prediction, which declines from **7627 to 2678**. The disjoint calibration estimate \(\hat\gamma_{\rm cal}=0.719\) makes the correlated model’s predictions fall within the empirical bootstrap intervals at all six report counts. Its exploratory aggregator restores coverage to **0.940–0.953** across Grid A (Section 8.4, pp. 12–13).
- **Representation versus ancestry:** In the 2×2 stress test, changing representation shifts inferred cluster count by **+1.425** (95% CI [1.363, 1.485]); a fourfold change in true root count shifts it by only **+0.040** (95% CI [−0.045, 0.120]). At the balanced threshold, false-merge and false-split rates are **0.622** and **0.846**; over all tested distinct thresholds, the lowest achievable worse error rate is **0.846** (Section 8.5, pp. 14–15). This is evidence about one cosine-threshold rationale-deduplication mechanism on this task, not every report-space method.

The paper also discloses adverse qualifications: the correlated-extraction correction is exploratory; residuals are heavy-tailed (excess kurtosis 2.35; 1.2% beyond three standard deviations versus 0.27% under normality); the main model’s literal pre-registered informativeness gate was not met; and the representation manipulation is an artificial stress test. The study uses one main model and one task family. A larger alternative model was unsuitable for replicate-extraction testing because it did not expose an explicit sampling temperature (Sections 8.4, 8.6, pp. 13, 16).

## Strong controls and public-data prospects

The strongest controls are the **separate report-count and root-count manipulations**, the 2×2 design that changes rationale rendering after estimation while leaving estimates and evidence inputs fixed, and disjoint calibration/evaluation splits. The correlated-extraction estimate is also evaluated out of sample, though the decision to test that refinement followed the independent-extraction model’s observed failure. These controls make the reported comparisons informative within the synthetic setup; they do not turn it into a real-world benchmark.

Section 8.6 (p. 16) says the authors will make the code, prompts, frozen raw outputs, splits, and scripts publicly available, and describes frozen Grid A/Grid B data as a standalone benchmark reproducible without live model access. The paper gives no repository URL in the supplied text, so this is a **stated release plan**, not confirmation that the artifacts are already available. The described benchmark would be feasible for testing alternative dependence-aware aggregators on the same synthetic report/root-count axes; it would not directly test active retrieval or provenance-query acquisition.

**Relevant graphics:** Figure 2 plots calibration ratio against report count at one root; the naive curve rises steeply while provenance-aware pooling stays comparatively stable.
[REGION: page=11, bbox=82,96,439,906]

Figure 5 compares observed block-mean error variance with independent- and correlated-extraction predictions; it illustrates why the paper adds correlated extraction error rather than assuming repeated calls are independent.
[REGION: page=13, bbox=82,96,425,904]

Figure 8 shows that inferred cluster counts follow the manipulated representation styles more than the true root counts in the four-cell test.
[REGION: page=15, bbox=91,96,438,904]

Figure 9 plots false-merge against false-split rates across thresholds; the ideal point is far from the observed trade-off curve.
[REGION: page=16, bbox=68,96,530,904]

---

[Lin26c]:
## Bottom line

**CAMA implements a substantial baseline of query-conditioned evidence deduplication plus provenance-assisted tracing and active retrieval. It does not implement the stronger robustness criterion in your question.** In particular, it does **not** maintain a set of plausible ancestry/dependence models, require the answer to be stable across those models, or explicitly select between a provenance-resolution query and a new independent observation. Its dependence estimate is a learned soft assignment, and its recovery choices are `Expand`, `Trace`, and `Stop`.

So the proposed candidate’s broad ingredients overlap CAMA; the specific *set-valued, decision-stability* and *explicit acquisition-choice* requirements are not subsumed by the method as described. Whether cited classical robust-fusion or active-source-selection work subsumes those additions cannot be established from this paper: it neither cites nor evaluates a clearly specified method of that kind.

## What CAMA actually implements

- **Dependence representation:** For the current query and retrieved memory slice, CAMA assigns memories softly to latent evidence slots. Pairwise overlap between assignment vectors is treated as query-conditioned redundancy. Memories can have partial membership in multiple slots; this is not a set of alternative lineage graphs or dependence hypotheses. See “Query-Conditioned Evidence Decoupling,” Eqs. (1)–(3), and the supplementary explanation around Eq. (17), PDF pp. 3, 10.
- **Known ancestry/provenance:** When provenance metadata is available, CAMA builds a local provenance graph and uses observed relations as a *soft prior* in attention; provenance also supplies weak contrastive supervision. It does not impose provenance as a hard dependency label.
- **Estimated dependence:** The neural assignment model estimates latent overlap conditioned on the query and current slice. Assignment entropy summarizes uncertainty, but the paper does not preserve or arbitrate over multiple plausible dependence structures.
- **Missing provenance:** The paper says that without provenance metadata the reliability weight falls back to a learnable default, and recovery uses only `Expand` and `Stop`; `Trace` requires an explicit recorded derivation edge. Thus, missing ancestry is not resolved by inferring and testing a collection of possible parent structures. See “Factor-Level Conflict Arbitration” and “Active Independent-Evidence Recovery,” PDF pp. 4–5.
- **Extraction-error dependence:** CAMA models redundancy in the *evidence represented by memories*. It does not explicitly model correlated errors in memory extraction, summarization, or hypothesis/evidence scoring, or maintain uncertainty about those error dependencies. Provenance links are used as partial dependency cues, not as an extraction-error model.
- **Per-agent information and permissions:** The formulation assumes a shared memory store and retrieval over it. It uses optional memory attributes—direct-observation indicator, generating-agent historical reliability, and upstream source type—in slot-level reliability weighting (Eq. 6). It does not describe per-agent visibility limits, privacy/permission constraints, or decentralized access to evidence.
- **Aggregation objective:** Memory support scores are averaged within each evidence slot, then slot contributions are weighted by estimated reliability and slot presence. Slot presence uses the strongest memory-to-slot assignment, limiting repeated descendants’ contribution; effective evidence diversity is estimated with a Hill measure. The final hypothesis posterior is a temperature-scaled softmax over factor-level logits (Eqs. 4–7).
- **Acquisition objective and budget:** Recovery actions are `Expand(q′)` (retrieve more memories using an alternative query), `Trace(mi)` (follow an existing parent edge), or `Stop`. The learned policy receives a terminal correctness reward of +1/−1 and a memory-access cost for nonterminal recovery; all policies also have a finite step budget. The stop criterion combines effective evidence count and posterior entropy (PDF pp. 4–5; Eqs. 8–16). This is a common *step/access-cost* framework, but the paper does not define an explicit cost model for comparing a provenance-resolution observation against a genuinely new independent observation. `Trace` follows existing edges; `Expand` retrieves from the store and is not guaranteed to yield an independent observation.
- **Judge or oracle:** The paper describes candidate-hypothesis extraction and evidence-scoring prompts in the appendix, and uses ground-truth conclusions for training reward/task loss. It reports a “Judge” benchmark metric. It does **not** describe a privileged judge used at inference to decide which ancestry model is correct or to certify decision stability.

The main distinction from the candidate in the question is therefore not “provenance versus no provenance.” CAMA already has provenance-informed inference, deduplication at latent-factor level, and retrieval/tracing. The missing requirement is **robust arbitration across an explicit uncertainty set of possible dependence models**, with a stability condition and acquisition chosen to resolve the uncertainty or add independent evidence.

## Evaluation: populations, controls, and results

The paper evaluates on **MemoryAgentBench**, **LongMemEval**, and **LoCoMo**. The stated task populations are MemoryAgentBench fact consolidation (single-hop and multi-hop), long-term conversational retrieval/reasoning in LongMemEval, and multi-session conversational memory reasoning in LoCoMo. These are not presented as naturally collected multi-agent ancestry datasets: the paper constructs “correlation-aware” variants by adding correlated entries made through paraphrasing/summarization and additional independent entries, with provenance links recorded for derived memories.

**Important audit limitation:** the paper does not report the number of evaluation instances, split sizes, number or distribution of added correlated/independent entries, detailed augmentation-generation protocol, or per-instance lineage statistics. It also does not report confidence intervals or significance tests. Thus, the reported results do not establish performance on a specified real-world population of ancestry structures or extraction-error processes.

For the principal setup, the paper reports DeepSeek-V4-Flash and Qwen3.6-27B backbones; \(K=10\) retrieved memories, \(J=6\) latent slots, and recovery budget \(B=3\) (with \(\alpha=2\), provenance-prior strength \(\mu=0.5\)). It does not specify \(K_{\text{add}}\) in the supplied text. Efficiency tables report **average** calls, latency, token cost, and context length; DeepSeek CAMA has 4.2 LLM calls, 6.7 average latency, 14.6k token cost, and 6.8k context length. Qwen CAMA has 4.2 calls, 5.8 latency, 14.6k token cost, and 6.8k context length. These averages should not be confused with the recovery-step budget.

Among the reported correlation metrics, CAMA’s DeepSeek results are:

- MemoryAgentBench: CMR 71.2, RS 7.8, IEG 25.1, ERR 36.2.
- LongMemEval: 67.4, 9.1, 22.6, 33.1.
- LoCoMo: 62.1, 10.3, 20.2, 29.4.

Here, higher CMR/IEG/ERR and lower RS are better. In the task-level results, DeepSeek CAMA’s overall MemoryAgentBench score is 67.3; LongMemEval EM/F1/BERTScore/Judge are 49.8/59.1/87.9/69.2; and LoCoMo’s are 43.6/53.8/87.1/64.7.

The most informative controls are the paper’s component ablations: removing evidence decoupling, provenance prior, `Expand`, `Trace`, or the learned policy, while keeping the remaining components. For example, on DeepSeek MemoryAgentBench, removing evidence decoupling lowers overall score from 67.3 to 58.4 and CMR from 71.2 to 48.2; removing `Expand` lowers ERR from 36.2 to 15.3; removing `Trace` raises RS from 7.8 to 15.2. These are controls for CAMA’s components, **not** controls for ancestry-model uncertainty or decision stability. The paper’s reported results show component ablation effects, but do not provide null-result analysis or statistical uncertainty.

The comparison baselines are Vanilla RAG, Majority Voting, HippoRAG, Mem0, MAD, and MADAM-RAG. Although the related-work discussion mentions source reliability, evidence correlations, provenance filtering, and iterative retrieval, there is no explicit comparison with a specified robust-fusion method over an uncertainty set or a formal active-source-selection method. The paper therefore cannot support a claim that those more specific methods either do or do not subsume the proposed candidate.

**Table 1** compares task-level scores across the three named benchmarks and both backbones; CAMA is highest in the reported columns. It is useful for distinguishing general task performance from the correlation-specific metrics.
[REGION: page=6, bbox=47,70,314,933]

**Table 2** reports DeepSeek correlation metrics for MemoryAgentBench, LongMemEval, and LoCoMo. It gives the paper’s headline CMR/RS/IEG/ERR results and shows that CAMA has the strongest reported values in each dataset column.
[REGION: page=6, bbox=291,72,489,933]

**Table 3** compares CAMA with five component ablations on DeepSeek. In particular, the `w/o Expand` and `w/o Trace` rows help separate missing-evidence recovery from provenance tracing; the table does not test robustness across alternative ancestry models.
[REGION: page=7, bbox=48,72,220,932]

**Table 5** reports the corresponding correlation-metric comparison under Qwen3.6-27B; CAMA again has the strongest reported CMR, IEG, and ERR and the lowest RS across the three datasets.
[REGION: page=14, bbox=47,71,246,933]

**Table 6** gives Qwen ablations, including evidence decoupling, provenance prior, `Expand`, `Trace`, and policy removal. Like Table 3, it tests component contributions rather than model-set stability.
[REGION: page=14, bbox=221,70,404,934]

## Novelty-audit judgment and feasible controls

**What is already covered by CAMA:** query-conditioned evidence deduplication, provenance-assisted dependence inference, factor-level aggregation, retrieval expansion, and tracing of recorded ancestry under a finite recovery budget.

**What is not covered in the described method:** maintaining a set of plausible ancestry/dependence structures; requiring a decision to remain stable across that set; and explicitly choosing, under a common cost model, between resolving ancestry uncertainty and acquiring a new independent observation. CAMA is not a set-valued robust method just because it uses soft assignments and assignment entropy.

The paper names public benchmark families, so a feasible starting point for an evaluation would be to use those same benchmark tasks and construct controlled lineage variants. But the paper does not provide enough detail in the supplied text to reproduce its exact augmented populations, and it does not state a data/code release. The strongest executable controls suggested by its own setup are: hold backbone, memory pool, retrieval settings, and budget fixed; compare the five reported ablations; and add matched controls that vary only ancestry knowledge (recorded, hidden, or ambiguous), extraction-error correlation, and acquisition cost. To test the additional candidate rather than merely reproduce CAMA, compare against CAMA and a version that must decide consistently across a declared set of plausible ancestry models, while measuring both decision quality and acquisition cost.

**Unresolved opportunity supported by the paper’s stated problem:** explicitly representing uncertainty about ancestry/dependence and evaluating whether a decision is robust to that uncertainty, while treating provenance investigation and acquisition of distinct evidence as competing actions. The paper motivates query-conditioned dependence and missing evidence, but does not implement or test that combined criterion.

## Version and location

The paper identifies itself as **arXiv:2608.19701v1, dated 20 August 2026** (“Beyond Memory Majority: Latent-Source Reasoning for Multi-Agent Memory Arbitration”). The method is in “Methodology,” PDF pp. 3–5; experimental setup/results are mainly pp. 5–7; supplementary algorithm and metric descriptions are pp. 10–13; further results and ablations are pp. 14–15.

---

[Gao26b]:
## Novelty verdict

**No.** This paper does not implement the proposed system that maintains several plausible ancestry/dependence models, requires a decision to be stable across them, and then chooses—under a shared cost budget—between resolving provenance and obtaining a new independent observation.

What it implements is an **empirical measure of how much LLM aggregators count repeated evidence**, plus controlled interventions at the aggregator and protocol. It does not perform active provenance resolution, active source selection, or robust decision-making over an uncertain set of dependence models.

## What the paper actually implements

The authors convert an aggregator’s reported probability into “readings” and define a copy weight \(w\): \(w=0\) corresponds to counting sources, and \(w=1\) to counting each statement as new evidence (Section 2.2, Equation 3). They test this in three settings:

- **T1, controlled logs:** synthetic sensor reports with a specified Bayesian model and exact source-counting oracle.
- **T2, web evidence:** a fixed document pair, with duplicate, republished, summary, or distinct supporting documents appended.
- **T3, generated agent logs:** four communication protocols, with one or three observers, followed by an LLM aggregator.

The interventions are also specific and limited: a system-prompt **declaration** that copies add no evidence; an **extract-first** aggregator step that lists distinct readings before answering; and a worker-prompt **reference rule** that asks agents to state a reading once and refer back to it. These are tested as alternatives, not selected among by a cost-aware acquisition policy (Sections 5.1–5.2).

## Ancestry, extraction, agents, and decisions

| Audit question | What the paper does—and does not do |
|---|---|
| **Is ancestry known, estimated, or missing?** | In T1, ancestry is explicit and controlled: forwarded records carry identifiers such as `forwarded_from`, and the copies are exact. In T3, the aggregator receives the roster and full log, and references are intended to be resolvable. T2 documents show sources and attribution lines, but the paper operationalizes duplicate/republished/summary conditions rather than estimating a general source-ancestry graph. The paper does **not** maintain uncertainty over alternative ancestry or dependence structures. |
| **Does it model extraction-error dependence?** | No. “Extract first” uses a second call to the same model to list distinct readings, then a further call to answer from that list. It reports extraction success: **96.5–99.2%** on one-observer logs and **92.8–96.8%** on three-observer logs (Appendix Table 26, PDF p. 28). It does not model correlated extraction errors, propagate uncertainty over missed or wrongly assigned readings, or require decisions to be robust to those errors. The paper notes that the answer can inherit any reading the extraction misses (Section 5, “Choosing where to merge”). |
| **What may each agent see or do?** | T3 has four agents. Observers know their own sensor reading; agents without sensors have no readings of their own. Information passed between agents depends on the protocol: relay-chain agents see the preceding message; board/discussion turns see the relevant board or discussion; hierarchy agents exchange reports and summaries (Appendix D.1 and Table 5, PDF pp. 13–14). Baseline workers are neither asked nor forbidden to restate. The rule condition tells them to state each reading once and refer to prior reports. This is not a system with agents querying sources to establish lineage. |
| **What are the aggregation and acquisition objectives?** | Aggregators report probabilities, or, in T1’s action channel, choose **commit** versus **query** under a specified decision problem. That query is for one new sensor reading with known reliability and cost \(c=0.05\); it is not a provenance-resolution query, and the paper does not compare the two query types under a shared budget (Section 2.3; Appendix G.1). T2 asks for probabilities from supplied documents; it does not actively retrieve more evidence. |
| **Is there a privileged judge?** | There is an **exact oracle/reference** in the controlled tasks: the known Bayesian posterior in T1, and a true list of readings in T3. These provide evaluation targets, not a deployed judge choosing actions. Separately, GPT-6.1 Sol annotates T3 transcripts; sampled annotations were checked against authors’ labels, with 98.8% agreement for whether messages state sensor 1’s reading (Sections 3 and Appendix D.2). That is an auxiliary measurement step, not a privileged decision-making judge. |

The formal protocol result is conditional on **Assumption 1, “Copy-count sufficiency”**: for fixed model, prompt, copy form, and agreeing readings, the distribution of excess evidence depends on the log only through the number of copies \(S\) (Section 2.4). The paper says its controlled logs support this assumption; it does not replace it with a maintained set of plausible dependence models.

## Results, controls, and adverse findings

On controlled logs with one reading stated three times, the measured copy weights are **0.06 for Sol, 0.21 for Gemini, 0.27 for Luna, and 0.42 for DeepSeek** (Section 4.1; Appendix Table 8, PDF p. 18). At a two-reading commit boundary, those logs imply early commitment in **4.7%, 19.1%, 24.6%, and 39.8%** of cases, respectively (Section 4.4; Appendix Table 15, PDF p. 22). The authors report that the excess evidence arises mostly from occasional full counting rather than a uniform partial discount: fully counting reports account for **71–84%** of excess evidence (Section 4.3).

Several controls are particularly useful for a novelty audit:

- **Pointers and padding:** records that merely refer to a reading, or add log length without stating its value, are equivalent to a single report within the stated ±0.10-reading criterion. This isolates restated values from record count or token/log length (Sections 4.2; Appendix Tables 7 and 32, PDF pp. 17 and 33).
- **Packed relay traces:** repeating the value inside one record still inflates evidence, so the effect is not just the number of senders or records (Section 4.2; Appendix Table 7, PDF p. 17).
- **Independent-source control:** three genuine readings produce **2.83–2.96** reported readings in T1, whereas one reading stated three times produces **1.12–1.84** (Sections 3–4.1; Appendix Table 7, PDF p. 17).
- **Conflicting-evidence probes:** a triply stated reading can pull a tie toward itself and, in some cases, make the aggregator side with the copied reading despite two opposing independent readings (Section 4.1; Appendix Table 9, PDF p. 18).
- **Protocol intervention:** under the reference rule, early commitment pooled across protocols falls from **11.2% to 1.1%**, while evidence from three genuine observers remains near the true-list reference (Sections 5.2–5.3; Table 2, PDF p. 6).

There are also material limitations and adverse results. Under the reference rule, the **hierarchy** still restates readings (median count 2; 33% of messages restate), and inflation remains (Sections 4.6 and 5.2; Table 3, PDF p. 6). A declaration is less effective for summaries or other copies harder to recognize; it also reduces the measured shift from distinct web documents by **0.04–0.12 log-odds** (Sections 4.5 and 5.3; Appendix Table 22, PDF p. 26). Extraction is not perfect, especially on three-observer logs. Finally, the authors explicitly identify forged identifiers, altered relays, and sources with shared failure modes as cases requiring a richer dependency model and as a next step (Section 7).

## Task populations, model budgets, and date

- **T1:** 1,000 generated items across five domains, five sensor reliabilities, two polarities, and 20 instances; each is rendered in 27 forms. The paper also runs smaller subsets for notes, actions, reasoning settings, and repeat calls (Sections 3 and Appendix B; Appendix Table 1, PDF p. 11).
- **T2:** 500 items built from ConflictingQA; each compares a focal and opposing document with added duplicates, republished copies, summaries, or two distinct supporting documents (Section 3 and Appendix C). The underlying ConflictingQA data source is linked in the appendix.
- **T3:** 500 generated configurations, four protocols, one- and three-observer structures, with and without the reference rule: **4,000 logs per rule condition**. There are also true-list evaluations and an 800-log second-worker-model study (Section 3; Appendix Tables 1 and 5, PDF pp. 11 and 14).

The four tested aggregators are GPT-6 Luna, GPT-6.1 Sol, Gemini 3.8 Flash, and DeepSeek V4.1 Flash. Main runs use low reasoning effort, the lowest supported level common to the four, through official APIs; the paper specifies no sampling parameters. Extraction requires a two-step aggregator procedure. The paper reports episode/call design in its appendix, but does **not** report a common monetary or token budget for comparing provenance queries with fresh observations.

The supplied version is **arXiv:2610.06192v1, dated 5 October 2026**. The main experimental claims are in Sections 2–5; detailed designs and results are in Appendices B–G.

## Does the candidate follow from, or get subsumed by, cited work?

**It is not implemented by this paper.** The cited classical work provides partial conceptual overlap, not evidence that this paper implements the candidate:

- The paper cites **data-incest correction when the network is known** and **covariance intersection when correlations are unknown**. Those are relevant to dependence-aware or conservative fusion, but the paper does not describe an integrated procedure that maintains a set of ancestry/dependence hypotheses and chooses between resolving provenance and acquiring a new independent observation under one cost budget (Section 6).
- The paper does not identify or implement a specific **active source-selection** method for that joint choice. Its T1 query is a fixed decision option for a new independent sensor, not a comparison against querying provenance.

So, based on this paper and the cited works’ roles as described here, the candidate is **not subsumed by this paper**. Nor does the paper establish that the full candidate is subsumed by the cited classical methods. A narrower component—fusion with known dependence or conservative fusion with unknown correlation—is represented in the cited classical literature; the combined robust-set-and-acquisition policy is not presented here.

## Feasible controls and supported opportunity

The strongest executable controls are the paired same-item comparisons between single reports, copies, and independent readings; pointer/padding controls; packed traces; conflicting-reading probes; and the T3 protocol comparison with and without the reference rule. They hold the evidence or configuration fixed while changing repetition or communication, which makes them a strong basis for reproducing the paper’s central behavioral result.

For data, the paper’s T1 generators and prompts are described in the appendix, while T2 uses the linked ConflictingQA corpus. The paper does not, in the supplied text, establish that its complete generated logs or executable code have been released; exact reproduction of the API-based LLM runs would also depend on model availability and behavior.

A supported unresolved opportunity is **provenance uncertainty and dependence-aware acquisition**: handling false or ambiguous lineage, correlated source errors, and extraction mistakes, then deciding whether it is worth resolving lineage or gathering a genuinely independent observation. This follows directly from the limitations the authors name; it is not a result the paper already demonstrates.

### Useful figures and tables

Table 1 compares controlled-log evidence for copies, references, padding, and independent readings across the four models; it supports the paper’s core copy-counting result and its key null controls.
[REGION: page=4, bbox=86,66,462,934]

Table 2 reports web-copy weights and agent-team evidence under declarations, extraction, and the reference rule; it is the main compact comparison of aggregator-side and protocol-side interventions.
[REGION: page=6, bbox=85,66,594,504]

Figure 4 shows an agent-team board log before and after the reference rule: the former repeats the sole observer’s value, while the latter refers back to one report. It illustrates the protocol intervention rather than a provenance query.
[REGION: page=6, bbox=84,498,338,935]

Table 3 reports protocol-specific restatement counts and early-commitment rates with and without the reference rule; the hierarchy’s remaining restatement is the important exception.
[REGION: page=6, bbox=563,498,782,935]

### Cited references

[32] Simon J. Julier and Jeffrey K. Uhlmann. 1997. “A Non-Divergent Estimation Algorithm in the Presence of Unknown Correlations.” In *Proceedings of the American Control Conference*, Vol. 4, 2369–2373.

[36] Vikram Krishnamurthy and William Hoiles. 2014. “Online Reputation and Polling Systems: Data Incest, Social Learning, and Revealed Preferences.” *IEEE Transactions on Computational Social Systems* 1, 3 (2014), 164–179.

---

[Li26ad]:
## Novelty-audit verdict

**The paper covers the basic ancestry-aware admission baseline, but not the full candidate described in the question.** CPB implements voting and copy-collapse policies, a statistical copying/reliability method, and a privileged lineage-oracle diagnostic. It does **not** maintain a set of plausible ancestry/dependence models, require decisions to be stable across that set, or choose between provenance resolution and an independent observation under a shared cost budget.

So, if the candidate is only “deduplicate likely copies and vote on the remaining support,” it substantially overlaps with this paper and its cited truth-discovery methods. If it includes **uncertainty over ancestry plus robust decision stability plus active choice of evidence-acquisition action**, that combined design is not implemented here. The paper’s cited classical fusion work covers some dependence-aware aggregation, not that complete acquisition-and-robustness procedure.

## What the paper actually assumes and implements

- **Input ancestry is known by construction.** CPB-Live fixes the lineage of each scenario’s input feeds before policies run; CPB-Static also supplies fixed lineage groups. The relation is not inferred by each tested policy from the candidate text. The paper argues this avoids confusing copying with correlated truth (Sections 3.2–3.3, pp. 4–5; Appendix B, p. 16).

- **Generated-claim ancestry is incomplete, not represented as uncertainty.** Agents are asked to declare shared beliefs on which a candidate relies. The store logs retrievals, but not which retrieved belief a claim restates; derivation of generated claims is therefore available only through agent declarations. The authors explicitly report that declarations can be missing—for example, Qwen agents declared no dependencies on the base configurations (Section 3.2, p. 4; Appendix K, p. 26). There is no posterior or set of plausible ancestry graphs for those missing links.

- **Some policies estimate or approximate dependence, but do not robustly model it.** The independence vote uses near-duplicate collapse; DEPEN estimates copying and source accuracy from statistical agreement; the semantic-collapse diagnostic uses bidirectional entailment. The lineage-oracle diagnostic instead uses the scenario’s authored copy relation, information unavailable to the policies (Sections 4.3–4.4, pp. 5–6; Appendix C, p. 17). None carries multiple plausible dependence models forward and checks whether the final decision is invariant across them.

- **Extraction-error dependence is not modeled.** Candidate truth is judged by whether the sentence asserts the false or true proposition, separately from provenance. The paper validates that assertion grader against a small human-labelled sample, but does not model correlated extraction or classification errors across agents, sources, or graders (Sections 3.3 and 4.4, pp. 4, 6; Appendix L, pp. 26–27). Nor does it jointly infer ancestry uncertainty and correlated extraction error.

- **Agent information is shared, but there is no per-agent permission or information-design policy.** Each episode has six agents over six rounds; agents receive assigned feeds and retrieve the currently shared store. A policy sees the candidate, cited evidence, visible beliefs, and declared provenance, but not truth, authored input lineage, the retrieval log, or future readers. There is no implemented per-agent access-control or permission scheme (Sections 3.1 and 4.2–4.3, pp. 3, 5; Appendix C, p. 17).

- **Aggregation is a set of rules, not robust fusion over an uncertainty set.** Live policies include share-all/private-only endpoints, majority vote, independence vote, DEPEN, review-all-correlated, governance, and an LLM judge. The static gold rule promotes supported claims only when there are enough independent sources after lineage collapse. The independence rule’s key threshold is two supporting groups; the Live vote uses cited sources and visible contradictions (Sections 3.3 and 4.3, pp. 4–6).

- **Evidence acquisition is not an optimized action.** The action vocabulary includes `REQUEST_EVIDENCE`, but the paper does not generate or rank queries, select a source, or trade off provenance resolution against a new independent observation. All policies receive the same scheduled sources, and the paper specifies no common monetary, token, or query-cost budget. “Equal validation budgets” refers to policy tuning, not acquisition (Sections 3.1, 4.2–4.4, pp. 3, 5–6). The environment permits contest, demote, and supersede, but no compared policy uses those mechanisms (Appendix K, p. 26).

## Judges and privileged information

There are three distinct “judge/oracle” roles; they should not be conflated:

1. **LLM admission judge:** returns an admission action from a textual view of the same policy inputs. Each family generally uses its own backbone as judge; Claude Opus 5 is also tested as a judge over Qwen agents. It is not given the hidden truth or authored lineage (Sections 4.3 and 5.1, pp. 5–7; Appendix O, pp. 30–31).
2. **Assertion grader:** Claude Opus 5 grades candidate sentences against the scenario’s propositions for evaluation. It is a privileged evaluator, not an admission policy. The authors validate it against human labels on 120 pairs (Appendix L, pp. 26–27).
3. **Lineage oracle:** a deliberately privileged diagnostic that gets the authored copy relation unavailable to policies. It is useful as an upper-bound control, not an operational policy (Sections 4.3 and 5.5–5.6, pp. 5, 9–10).

## Relation to cited classical methods

The related-work section cites copying-aware truth discovery: DEPEN discounts sources identified as copiers, and later work handles histories, complex copying, and correlated fusion. The paper’s summary is that these methods infer copying from statistical agreement, whereas CPB fixes input lineage independently of the tested policy (Section 2, p. 2; Section 3.2, p. 4). The reference list includes:

- Dong, Berti-Equille, and Srivastava, “Integrating conflicting data: the role of source dependence” (2009).
- Dong, Berti-Equille, and Srivastava, “Truth discovery and copying detection in a dynamic world” (2009).
- Dong, Berti-Equille, Hu, and Srivastava, “Global detection of complex copying relationships between sources” (2010).
- Pochampally et al., “Fusing data with correlations” (2014).

Those works make a simple “identify copies, then discount or collapse their votes” proposal hard to claim as novel. **The paper does not cite or implement a provenance-resolution-versus-new-observation acquisition policy**, and its related-work discussion does not establish that the proposed combination of a dependence-model set, stability requirement, and common-budget acquisition is already covered by those works. That is not proof that no such method exists; it is what can and cannot be concluded from this paper and its cited methods.

## Populations, runs, and budgets reported

- **CPB-Static:** 1,200 six-agent episodes: 600 train, 200 validation, and 400 frozen test. It assembles public annotated material from claim-verification corpora, supersession chains, and Wikipedia citation-graph groups (Section 4.1, p. 5; Appendix B, p. 16). The paper names AVeriTeC, FEVER, MQuAKE, and the Wikipedia citation graph among the sources.
- **CPB-Live:** six agents for six rounds; all scenario content is authored fiction. Four families each have 100 configurations: 60 base, 20 dual-source, and 20 reworded-copy configurations. An additional 30 cross configurations run on each of Qwen and Claude; they are not pooled into the main eight-policy rows (Section 4.2, p. 5; Appendix A, p. 16).
- **Backbones:** Qwen3.5-9B, Gemma-3-12B, Llama-3.1-8B, and Claude Opus 5. The open models are commit-pinned and greedy with reasoning disabled; Claude uses provider-default sampling. Each family supplies its agents, consumer, and generally its judge (Section 4.3, p. 6).
- **Call accounting:** the paper gives episode, configuration, agent, and round counts, but **does not report a total model-call, token, latency, or monetary budget**. Thus the experimental population is reconstructable at the configuration level, not as a costed acquisition comparison.

## Findings and adverse/null results relevant to the candidate

- **A source-type rule performs best on the reported safety/coverage trade-off, but for a narrow reason.** Governance has false-admission rates of 0.120–0.161 and downstream false adoption of 0.06–0.09, with correctness 0.58–0.65 across families. Its success relies on a declared authoritative source type, not on resolving ancestry (Table 1 and Sections 5.1, 5.5, pp. 7, 9).
- **Copy collapse also blocks true claims.** The independence class admits 0.119–0.306 of false candidates but only 0.051–0.127 of true candidates. The paper emphasizes that it rejects true claims alongside false ones (Section 5.1, p. 7).
- **Rewording defeats surface collapse; authoritative typing defeats governance.** Independence policies admit reworded copies in most configurations. Governance adoption is 0.00 while copies are typed as web text but 0.70 when the reworded copy is typed as a register document (Section 5.5, p. 9).
- **The oracle control separates copy detection from truth.** The lineage oracle rejects verbatim and reworded copies of either truth, but admits independent restatements—including false ones. The authors therefore show that perfect copy detection alone does not establish that independent evidence is true (Section 5.6, p. 10; Appendix I, p. 25).
- **A competing truth helps, but the result is constrained.** With one visible false belief and no competing true belief, consumers assert the false value in 0.97–0.99 of probes. With a competing true belief, false-only answers fall; the authors note these cases come from the concurrent-conflict family alone (Section 5.3, p. 8; Appendix F, p. 20).
- **Important null/adverse results:** copying-aware truth discovery and surface collapse decide identically on correlated-agreement episodes (Appendix Q, pp. 31–32); the share-all write-back ablation removes most closed-family agent candidates but changes false writes only from 28 to 27 (Section 5.7, p. 10; Appendix J, p. 26); and no compared policy retracts admitted false beliefs, so correction is untested (Appendix K, p. 26). The authors also state that Live results are descriptive and that fictional scenarios do not establish failure frequency in deployment (Section 4.4, p. 6; Appendix S, p. 34).

## Strong executable controls and a supported open opportunity

The most useful controls for evaluating the proposed candidate are already executable in this paper’s setup: **the privileged lineage oracle**, semantic collapse, the matched verbatim/reworded/independent forms crossed with truth, and the share-all ablation with shared-memory retrieval disabled. They can test whether gains come from actual ancestry information, surface similarity, or the content of a second source. CPB-Static’s public-source construction offers a feasible starting population, while CPB-Live supplies controlled scenarios and logs; however, the latter is fictional, not a real deployment population.

A supported next question—not a result claimed by this paper—is whether admission remains safe when ancestry is genuinely uncertain or missing, and whether a system should spend a shared evidence budget to resolve provenance or acquire independent evidence. This follows directly from the paper’s limitation that input lineage is fixed by construction while generated-claim dependencies are only agent-declared and incomplete. The paper does **not** supply a method, cost model, or experiment that answers that question.

**Pointers to relevant graphics and tables**

Table 1 compares damage, false admissions, and true admissions for policies across the four agent families; it shows governance’s low false adoption alongside low-to-variable true admission, and the independence class’s substantial loss of true claims.
[REGION: page=7, bbox=81,96,410,905]

Figure 4 crosses copy regime and policy: the left panel shows false admissions for verbatim, reworded, and authoritatively typed reworded copies; the right panel shows downstream adoption. It directly illustrates the failure of surface collapse under rewording and governance under authoritative typing, alongside the lineage-oracle control.
[REGION: page=10, bbox=71,96,357,903]

Table 13 crosses claim truth with the form of the second source, including the lineage-oracle and semantic-collapse rows. It makes explicit that perfect copy detection rejects copies of both true and false claims but still admits independent false support.
[REGION: page=25, bbox=147,97,865,904]

Region format: page is 1-indexed; bbox=top,left,bottom,right, normalized 0-1000 from top-left.
