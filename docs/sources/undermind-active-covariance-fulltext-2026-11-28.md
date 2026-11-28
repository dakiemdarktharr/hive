# Structured aggregation queries and active clustering audit

Undermind targeted full-text answers, 28 November 2026. These are provider reading notes, not independently checked theorem proofs. A targeted semantic query returned these close foundations after the broad lineage audit. Missing full text for Kow23 and Min25 remains an unresolved limitation; their read attempts returned unavailable-PDF errors. Min's SSRN primary metadata now dates the revised manuscript 6 February 2026, not merely 2025.

+[Fro25]:
## Bottom line

[Fro25] is closest to your workflow in one important respect: it studies **asking experts additional, structured questions about what other experts know or report**, rather than aggregating only their initial forecasts. Its partial-information model also makes overlap between experts’ information explicit.

But it does **not** study the proposed workflow as a whole. Its queries are not source-provenance or overlap-detection questions, it does not maintain or update a set of plausible dependence models, and it does not choose adaptively between asking questions and acquiring new evidence. Nor does it analyze imperfect or non-Bayesian LLM extractors. Its results are worst-case guarantees for a particular Bayesian, independent-signal model—not a general method for making decisions robust to uncertain evidence dependence.

## What the paper means by “structured queries”

In §2.2, a query is a function of an expert’s information and the prior, and is designed to be elicitable with a scoring payment. The authors arrange queries in a directed acyclic graph (DAG): an expert’s answer can be scored against the answers to downstream queries, ultimately linked to the target \(Y\). Under the paper’s assumptions, this construction makes truthful reports a unique Bayes–Nash equilibrium (Observation 1).

The clearest example is on page 2: an expert is asked to predict another expert’s forecast. In the shared-signal example, one expert’s expectation of another expert’s report reveals their common signal, allowing the principal to reconstruct the information needed for the optimal aggregate (Introduction, Example 1). In the partial-information model, related iterated-expectation queries reveal sums of signals shared by specified groups of agents (§3.2, Proposition 2). “Difference queries” instead elicit information an expert adds beyond information already represented by earlier queries (§3.4, Proposition 4).

That is the strongest conceptual overlap with an overlap-aware workflow. But the queries concern **experts’ Bayesian expectations of the target or other experts’ reports**. They do not ask whether two reports came from the same source, whether one report depends on another, or what provenance links exist.

The paper’s Figure 1 illustrates standard forecast queries and higher-order or multi-agent queries; it is useful for seeing what “order” and “agent” complexity mean here.
[REGION: page=7, bbox=70,96,465,905]

## Assumptions and guarantees

The main results use the partial-information model of §2.3:

- There is one latent random signal \(X_T\) for each subset \(T\) of agents. It is observed by exactly the agents in \(T\).
- These signals are **mutually independent, mean-zero**, and have finite variance.
- The target is their sum, \(Y=\sum_T X_T\); an expert’s initial forecast is the sum of the signals that expert observes.
- The experts know the prior distribution \(D\); the principal is not assumed to know \(D\).
- Experts are Bayesian and respond truthfully to elicitable queries under the paper’s scoring-payment construction.

Thus, overlap is represented as a known structural fact about who observes each independent signal. The model does not allow arbitrary dependence among latent signals: the authors explicitly identify correlated signals as future work (§5.1). Nor does it model uncertain source identities or uncertain overlap relations.

The paper’s error is a worst-case normalized squared-error measure (Eq. 1; in this model, Eq. 2). Its guarantees are therefore minimax accuracy results under the stated model, not decision-stability or abstention guarantees.

## Complexity and optimality results

The paper defines three query-set complexities in §2.2: **query complexity** (number of questions), **order complexity** (longest chain of reasoning), and **agent complexity** (how many agents’ beliefs can be relevant to a query).

- **Exact optimal aggregation:** Difference queries reconstruct \(Y\) with \(n\) queries and agent and order complexity at most \(n\) (Theorem 2, §3.5). Intersection queries also achieve exact aggregation, but with exponentially many queries, reported as \(2^n\) in Theorem 1 (§3.3).
- **A budget of \(d<n\) queries:** Theorem 3 (§4.1) gives best achievable worst-case error \(1-d/n\). Each additional query reduces this bound by \(1/n\). This is a finite-query-budget result, but not a result about choosing *which kind* of question to ask based on earlier answers.
- **Limited agent and order complexity:** For randomized **linear** aggregation rules, Theorem 4 (§4.2) gives error \(1-\Theta(d^2/n)\) when \(d=o(\sqrt n)\), a nonzero limiting range when \(d=\Theta(\sqrt n)\), and an upper bound \(O(e^{-4d/\sqrt n})\) when \(d=\omega(\sqrt n)\). Proposition 6 shows the error is still strictly positive for \(d<n\). In this regime, the paper does **not** impose a query-count budget; its restriction is on agent and order complexity.

Figure 2 shows the upper- and lower-bound behavior across these complexity regimes, including the decline in the upper bounds when \(d\) grows faster than \(\sqrt n\).
[REGION: page=13, bbox=74,96,404,907]

One practical qualification: exact reconstruction with difference queries uses only \(n\) questions, but can require experts to reason about up to \(n\) agents and \(n\) query orders. The paper presents these as separate complexity burdens; a small question count alone does not imply an easy task for the experts.

## What is—and is not—covered relative to your workflow

| Proposed workflow element | What the paper covers |
|---|---|
| Ask questions beyond initial reports | Yes: elicitable questions about the target or other experts’ reports, including iterated expectations and difference queries. |
| Source-overlap or provenance questions | No. Overlap is encoded in the model as which agents observe each latent signal; the questions do not elicit provenance or source identity. |
| Finite query budget | Partly. Theorem 3 characterizes the worst-case error with \(d\) queries. It does not choose adaptively between overlap questions and new-report acquisition. |
| Maintain plausible joint dependence models | No explicit model set, updating rule, or elicitation of dependence hypotheses. The minimax guarantee is robust over the paper’s allowed distributions, but that is not the same procedure as maintaining and updating plausible models. |
| Abstain unless the decision is stable | Not studied. The objective is estimating \(Y\) under squared loss, not checking whether a decision is invariant across models or deciding when to abstain. |
| Acquire new evidence or reports | Not in the proposed sense. The model has a fixed pool of signals and agents; queries elicit functions of experts’ existing information. |
| Imperfect or non-Bayesian LLM extractors | Not studied. Truthful Bayesian reporting is an assumption supported by the elicitation mechanism, not a model of noisy extraction, miscalibration, or heuristic responses. |

There is an important nuance to “uncertainty over models”: because the principal does not know \(D\), the paper does give **worst-case guarantees over possible \(D\)** within its model class. But the experts do know \(D\), and the paper does not represent uncertainty as an explicit set of plausible joint dependence models that questions progressively narrow.

## Computational tractability

The paper gives mathematical constructions and bounds, not an end-to-end computational method for the proposed workflow. Difference-query reconstruction has a linear number of queries, whereas the intersection-query construction is exponential in \(n\). For the agent/order-limited linear case, the authors reduce the minimax error to a finite polynomial minimax problem over \(t\in\{1,\ldots,n\}\) (Lemma 4, Eq. 4), and derive Chebyshev-based bounds in §4.3. This provides a tractable-looking finite optimization formulation, but the paper does not establish an algorithmic complexity result for the full elicitation process, for choosing queries, or for maintaining dependence-model sets.

## A substantive research gap

A legitimate extension would not merely rename these expectation queries as “overlap questions.” It would change both the information model and the decision problem: let reports be noisy outputs of LLM extractors; represent source provenance and dependence as uncertain; make question and evidence-acquisition actions costly and selectable; update a set of plausible joint evidence models from answers; and evaluate whether a decision is stable across that set, with abstention when it is not.

That would address issues absent from [Fro25]: whether the elicited answers are reliable when agents are not Bayesian, whether provenance questions actually reduce dependence uncertainty, when acquiring a new report is better than asking about overlap, and how to guarantee decision stability under residual model uncertainty. The paper’s results provide relevant foundations for *eliciting structured beliefs under a specified Bayesian model*, but do not already solve those practical problems.

---

[Teo26]:
## Overlap with provenance acquisition

**There is a useful but limited overlap:** the paper’s query is a repeated, noisy pairwise test of whether two items belong to the same latent group. That could represent a *same-source* test between peer reports, if “same source” is a genuine equivalence relation. But the paper does **not** model provenance as directed ancestry, report-level measurement acquisition, or downstream prediction decisions.

### Model and target

For \(M\) items, each item \(i\) has an unknown cluster assignment \(c_i\), and the number of clusters \(K\in[M]\) is **not known in advance**. At each time \(t\), the algorithm chooses an unordered pair \((i,j)\), possibly adaptively and repeatedly, and receives a binary response:
\[
Y_{ij}\sim
\begin{cases}
\mathrm{Ber}(p),&c_i=c_j,\\
\mathrm{Ber}(q),&c_i\ne c_j,
\end{cases}
\qquad 0\le q<\tfrac12<p\le1,
\]
where the common parameters \(p,q\) are also unknown. This is the model in Section II, equation (1). It assumes homogeneous same-cluster and different-cluster response probabilities—not pair-specific noise levels. The target is recovery of the **entire partition**, up to cluster-label permutation, with error probability at most a requested \(\delta\).

For peer reports, this corresponds most directly to asking whether two reports share a source. It is not a model of a general ancestry relation: partitions encode symmetric, transitive “same group” relations, whereas ancestry can be directed, indirect, or have multiple parents.

### Adaptive querying and stopping

The paper studies a **fixed-confidence** objective: minimize expected query count subject to a target error probability, rather than obey a stated hard query budget. Its lower bound (Theorem 1, equation (2)) compares the true clustering with alternative clusterings using weighted KL divergences. The closest alternatives for that lower-bound calculation can be reduced to a single **merge or split** (Theorem 2, equation (6)).

The statistically motivated stopping rule uses the generalized likelihood ratio
\[
Z(t)=\inf_{C'\in\mathrm{Alt}(C_t)}
\sum_{(i,j)\in\mathcal I}N_{ij}(t)\,
\mathrm{KL}\!\left((\hat v_t)_{ij},v'_{ij}\right),
\]
and stops when \(Z(t)>\beta(t,\delta)\) (Section IV-B, equations (10)–(11)). Here the alternatives are incorrect clusterings, and the statistic uses the observed pairwise feedback and query counts. The paper establishes \(\delta\)-correctness for this rule (Proposition 3). It is asymptotically optimal with its specified adaptive sampling scheme, in the vanishing-\(\delta\) regime.

Computing that native GLR is described as computationally infeasible: the search involves many possible partitions and, for each, unknown alternative parameters. The practical A3CNP variant factors out the smallest pairwise query count to form a surrogate statistic (equations (13)–(14)); the paper gives a finite-search simplification in Appendix D, Proposition 4. This surrogate is also \(\delta\)-correct, but its asymptotic complexity can have a multiplicative gap from the information-theoretic lower bound (Theorem 4 and Section IV-D). The sampling procedure also projects empirical pairwise means onto a feasible clustering and uses D-tracking with a uniform-sampling mixture (Section IV-A, Algorithm 1 and equations (8)–(9)); it initializes by querying every pair once.

There is no explicit heterogeneous query-cost model, runtime constraint, or fixed total query budget. Also, although the paper presents a computationally feasible stopping-statistic variant, its projection step is defined as an optimization over feasible clusterings; the paper does not turn that into a general real-time computational-budget guarantee.

### What transfers to partial ancestry queries—and what does not

The reusable idea is **adaptive allocation of pairwise tests**: spend more queries on relationships that are ambiguous under the current clustering estimate, while maintaining a confidence-based stopping rule. But the guarantees in this paper are for recovering the **full clustering** and testing against alternative full partitions. They do not directly establish a stopping rule or sample-complexity guarantee for recovering only selected ancestry links. Nor do they cover a directed lineage structure. Applying the method to either would require changing the target and the alternative hypotheses.

### It does not jointly choose measurements and provenance tests

**No.** The action in the paper is always “query this pair of items about whether they are in the same cluster.” There is no action for acquiring a new task-relevant measurement, no downstream prediction-loss objective, and no joint optimization between measurement acquisition and ancestry testing. The optimization is about identifying the full partition with high confidence, not minimizing downstream prediction loss.

Finally, **ancestry is not evidence of statistical error independence**. Even a correctly recovered same-source or different-source relation says how reports are grouped; it does not specify the dependence structure of their errors. Reports from distinct sources might share data, models, annotators, or systematic biases, and reports from the same source need not have identical errors. The paper’s Bernoulli model concerns the accuracy of the *pairwise oracle response* conditional on same versus different cluster; it does not model dependence among errors in the reports’ substantive measurements.

Region format: page is 1-indexed; bbox=top,left,bottom,right, normalized 0-1000 from top-left.
