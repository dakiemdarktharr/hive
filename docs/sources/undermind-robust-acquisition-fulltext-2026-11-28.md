[Yan26z]:
## Bottom line

JABER already implements **sequential evidence acquisition under a latent shared-bias model**, with Bayesian belief updates and finite-horizon cost-sensitive action selection. It does **not** implement the candidate’s central model-set and robustness features: preserving several plausible dependency/ancestry models, selecting by worst-case risk, or checking whether an answer is stable across that model set. Nor does it treat querying trusted provenance metadata as an acquisition action competing for the same budget as another annotation.

That is a comparison of what this paper specifies and evaluates—not a claim that the remaining ingredients are novel in the wider literature.

## What JABER formally models

**Latent state and belief (Section 3.3, Eqs. 1–5).** The held label’s correctness is \(z_t=\mathbf 1[\hat y_t=y^*]\); the episode-level shared-bias state is \(\xi=(\xi_1,\ldots,\xi_K)\), with \(\xi_k=1\) indicating active bias type \(k\). The platform maintains a joint posterior \(P_t(z,\xi)\), not just separate correctness and bias marginals:

\[
P_t(z,\xi)\geq 0,\qquad \sum_{z\in\{0,1\}}\sum_{\xi\in\{0,1\}^K}P_t(z,\xi)=1. \tag{3}
\]

The marginal readouts are

\[
b_t=\sum_{\xi}P_t(1,\xi),\qquad
\rho_{t,k}=\sum_z\sum_{\xi:\xi_k=1}P_t(z,\xi). \tag{4}
\]

At initialization only, correctness and biases are assumed independent:

\[
P_0(z,\xi)=\operatorname{Bern}(z;b_0)
\prod_{k=1}^{K}\operatorname{Bern}(\xi_k;\rho_{0,k}). \tag{5}
\]

After evidence arrives, the joint posterior can capture dependence between correctness and bias. In the paper’s terms, this is the **belief representation/aggregation**: Bayesian aggregation over latent correctness and shared-bias states, rather than a vote or a fitted dependency graph among named sources.

**Bias and observation model (Section 3.4, Eqs. 6–10).** A cue has direction \(s_{t,k}\in\{-1,0,+1\}\), intensity \(m_{t,k}\in[0,1]\), and strength \(r_{t,k}=s_{t,k}m_{t,k}\). Action \(a\)’s bias shift is

\[
\Delta_t(a,\xi)=\sum_{k=1}^{K}\phi_{a,k}\xi_k r_{t,k}. \tag{8}
\]

For binary observation \(e_t\in\{+1,-1\}\), the likelihood is

\[
\Pr(e_t\mid z_t,\xi,a_t,x,\hat y_t)
=\sigma\!\left(e_t\left[(2z_t-1)w_{a_t}+\Delta_t(a_t,\xi)\right]\right). \tag{9}
\]

Here \(w_a\) is an action’s baseline diagnostic strength, and \(\phi_{a,k}\) its coupling to bias type \(k\). The paper assumes \(w_D>w_R\geq w_I>0\) (Eq. 7). A shared latent bias makes observations dependent after the latent state is marginalized out; they are assumed conditionally independent **given** correctness, bias state, action, and context (Assumption 2, Eq. 10). The bias state is fixed within an episode (Assumption 1). Thus, this is a specified latent-factor dependence model, not an ensemble of alternative source-ancestry models.

**Bayesian update and label switching (Section 3.5, Eqs. 11–12).** For likelihood \(L_t(z,\xi)=\Pr(e_t\mid z,\xi,a_t,x,\hat y_t)\), first update the full joint table:

\[
\widetilde P_{t+1}(z,\xi)=
\frac{P_t(z,\xi)L_t(z,\xi)}
{\sum_{z',\xi'}P_t(z',\xi')L_t(z',\xi')}. \tag{11}
\]

Inspect leaves the held label and correctness indexing unchanged, so \(P_{t+1}=\widetilde P_{t+1}\). For Relabel, agreement \(e_t=+1\) leaves the held label unchanged; disagreement \(e_t=-1\) replaces it and flips the correctness coordinate:

\[
P_{t+1}(z,\xi)=
\begin{cases}
\widetilde P_{t+1}(z,\xi),&e_t=+1,\\
\widetilde P_{t+1}(1-z,\xi),&e_t=-1.
\end{cases} \tag{12}
\]

The cue direction is recomputed relative to a replaced label.

## Actions, budget, and termination

Section 3.2 defines the core actions:

- **Inspect (I):** obtain pass/fail support for the held label; update belief, do not replace the label.
- **Relabel (R):** obtain a new label; compare it with the held label, update belief, and replace the held label on disagreement.
- **Accept (A):** output the held label and terminate.
- **Arbitrate (D):** obtain a final judgment and terminate.
- **Unresolved (U):** terminate without a final label.

The first two are continuing actions; the last three are terminal outcomes. The paper’s observed binary outcome means pass/fail for Inspect and agreement/disagreement with the held label for Relabel and Arbitrate.

The planning state is

\[
S_t=(P_t,\hat y_t,C_t,t), \tag{19}
\]

where \(C_t\) is accumulated Inspect/Relabel cost. A continuing action’s two branches have probabilities obtained by marginalizing the observation model over \(P\):

\[
\Pr(e\mid S,a;x)=\sum_{z,\xi}P(z,\xi)\Pr(e\mid z,\xi,a,x,\hat y), \tag{20}
\]

and transition to \(S'=\tau(S,a,e)=(P',\hat y',C+c_a,t+1)\) (Eq. 21).

The feasible-action rule (Eq. 13) permits Inspect or Relabel only if their costs fit the evidence-acquisition budget \(C_{\max}\) and the continuing-step limit \(T_{\max}\); terminal actions remain available. Arbitration’s cost \(c_D\) contributes to total loss but is **outside** the Inspect/Relabel evidence budget.

The episode loss (Eq. 16) is the sum of continuing-action costs, plus arbitration cost if used, plus \(c_{\rm err}\) for an incorrect Accept/Arbitrate output or \(c_U\) for Unresolved. JABER minimizes expected episode loss, \(J(\pi)=\mathbb E_{P^\pi}[L_{\rm episode}]\) (Eqs. 17–18).

For termination comparisons, correctness of the current label gives

\[
L_A(S)=c_{\rm err}[1-b(S)],\qquad
L_D(S)=c_D+c_{\rm err}[1-\alpha_D(S)],\qquad
L_U(S)=c_U,
\]
\[
J_{\rm term}(S)=\min\{L_A(S),L_D(S),L_U(S)\}. \tag{23}
\]

Arbitration’s probability of returning a correct label is \(\alpha_D(S;x)\) in Eq. 22, computed by marginalizing its action likelihood over the joint belief.

**Finite-horizon acquisition and stopping (Section 5, Eqs. 24–26).** JABER evaluates a continuing action by its acquisition cost plus the expected optimal future loss:

\[
V_0(S)=J_{\rm term}(S),\qquad
V_h(S)=\min_{a\in A_t^{\rm feas}}Q_h(S,a), \tag{24}
\]
\[
Q_h(S,a)=
\begin{cases}
L_a(S),&a\in\{A,D,U\},\\
c_a+\sum_{e\in\{-1,+1\}}\Pr(e\mid S,a;x)V_{h-1}(\tau(S,a,e)),
&a\in\{I,R\}.
\end{cases} \tag{25}
\]

At the current state it selects the minimum-loss feasible action over the remaining depth \(T_{\max}-t\) (Eq. 26), executes it, and replans on the realized branch. The formal stopping time is the first time a terminal action is selected (Eq. 15). The paper also gives a finite bound on continuing actions: at most \(\min\{T_{\max},\lfloor C_{\max}/c_{\min}\rfloor\}\), where \(c_{\min}=\min(c_I,c_R)>0\) (Section 5.3).

## What is assumed—and what is not

- **Known model rather than uncertain graph set.** The theoretical results and exact planning guarantee assume known model parameters; the algorithm plans under the specified observation model. For FEVER, parameters are fit on development data and then frozen. The model contains \(K\) latent bias indicators and action-specific couplings; it does not maintain alternative source ancestries or alternative dependency graphs and compare them as competing models.
- **Imperfect reliability is represented, but not learned as arbitrary source reliability.** \(w_a\) gives baseline action diagnostic strength and the bias shift can alter support probabilities. The model therefore permits imperfect judgments. It does not, in its core formulation, track a separate evolving reliability state for each named source or learn a general graph of source-to-source dependence.
- **Correlation is restricted to the modeled latent factors.** The conditional-independence assumption applies only after conditioning on \(z,\xi,a,x,\hat y\). Persistent correlation comes from the episode-level shared bias. This is not a general model of arbitrary correlated errors.
- **No robust worst-case or across-model stability objective.** The objective is expected QC loss under one fitted/specified model, not maximum loss over a set of plausible models. The paper tests some forms of misspecification, but does not use those tests to define a minimax or answer-stability decision rule.
- **No provenance-metadata query action.** The candidate’s budget competition between querying trusted provenance metadata and obtaining another source/observation is not in the action set. JABER does choose between Inspect and Relabel under a common acquisition budget, and has terminal Arbitrate at a separately accounted cost. In FEVER, Arbitrate retrieves evidence independently of the shared background account; this is not a metadata-query action.

## Formal results relevant to the comparison

Section 5.4 establishes four main results under the stated model:

1. **CI updating can become falsely certain.** Lemma 1: if the true state is an incorrect held label with active bias, \((z,u)=(0,1)\), and the bias shift for Inspect satisfies \(d_I>w_I\), repeated Inspect with conditional-independence updating gives \(b_t^{CI}\to1\) almost surely.
2. **The joint posterior preserves irresolvable ambiguity.** At the exact Inspect aliasing point \(d_I=2w_I\), the incorrect-label/active-bias explanation \((0,1)\) and correct-label/no-bias explanation \((1,0)\) have identical Inspect observation distributions. Proposition 1 says their posterior probability ratio is preserved under repeated Inspect; the other two explanations vanish, and correctness converges to
   \[
   b_\infty^{\rm alias}=
   \frac{b_0(1-\rho_{0,k})}
   {b_0(1-\rho_{0,k})+(1-b_0)\rho_{0,k}}
   \in(0,1). \tag{29}
   \]
3. **Relabel can distinguish what Inspect cannot.** At that Inspect aliasing point, Proposition 2 says Relabel is discriminative if
   \(w_I\phi_{R,k}\ne w_R\phi_{I,k}\); its expected pre-label-switch log-odds increment under the bias explanation is
   \[
   \mathbb E[\widetilde\Lambda_{t+1}-\Lambda_t\mid a_t=R]
   =D_{\rm KL}(p_R^{\rm bias}\|p_R^{\rm correct})>0. \tag{30}
   \]
   This is an information result, not a guarantee that paying for Relabel is worthwhile.
4. **Marginals alone do not determine the optimal action.** Proposition 3 constructs two interior joint beliefs with identical correctness and bias marginals but different optimal first actions. In its example, one belief prefers Relabel and the other Inspect.
5. **Planning guarantee.** Proposition 4 says the backward-induction recursion solves the finite-horizon problem under the specified model and constraints, and increasing planning depth cannot increase minimum expected loss.

These are conditional, model-based results—not claims that JABER handles every plausible dependence structure.

## Empirical evidence, matched controls, and caveats

**Synthetic experiments (Sections 6.2 and Appendix D.1–D.2).** Observations are generated from the paper’s model with known parameters. The strongest ablations isolate distinct components:

- **Marginal-Projection:** same observation model, updates, and finite-horizon planner, but projects the joint belief to the product of its marginals.
- **CI Updating:** removes the bias variables and treats successive judgments as conditionally independent given correctness.
- **One-step lookahead:** retains joint-belief updates but considers only one continuing action before a terminal decision.
- The paper also compares against **Best Precommitted Sequence**, which uses JABER’s joint belief and planning but fixes the Inspect/Relabel order in advance.

On the single-bias grid, JABER reduces expected loss relative to Marginal-Projection by an average of **4.65%** in the risk-sensitive setting. In a separate planning-depth experiment, it reduces expected loss relative to One-step lookahead by **3.40%** under Original and **10.05%** under Risk-sensitive costs (Section 6.4). However, under the Original cost setting JABER’s lower total loss can come with **higher false-accept rates** than the updating ablations in five configurations; the paper explicitly frames this as a cost/error tradeoff, not uniform improvement on every metric. Under its examined sigmoid-to-probit and centered complementary-log-log misspecification experiments, JABER still beats Marginal-Projection, but those are particular tested misspecifications, not a worst-case guarantee.

**Real-API FEVER experiment (Sections 6.3, Appendix D.3).** The evaluation uses **40 separate Supported/Refuted claims**, with 32 correct and 8 incorrect initial labels; development calibration used 16 claims. The shared background account is given to Inspect and Relabel, while Arbitrate retrieves evidence independently. Inspect uses **Qwen-Flash `qwen-flash-2025-07-28`**; Relabel uses **Qwen-Plus `qwen-plus-2025-12-01`**; Arbitrate uses **DeepSeek `deepseek-v4.1-flash`**. JABER makes online action choices; comparison policies use a shared recorded-response pool for paired replay.

In the primary setting, JABER produced **0 errors** and mean total QC loss **0.8845 × 10⁻³ CNY**, versus Marginal-Projection’s 0 errors and 0.9088, and One-step lookahead’s 0 errors and 1.0656. It reduced loss by **2.67%** versus Marginal-Projection and **16.99%** versus One-step lookahead. It used 36 Inspect actions versus 58 for Marginal-Projection. But it matched Best Precommitted Sequence exactly in paths and loss on all 40 claims—so this experiment does **not** show an advantage from dynamically changing the acquisition order over that precommitted plan.

The ranking is sensitive to the terminal penalties: with the paper’s lower-error setting, JABER’s loss is **19.33% higher** than Marginal-Projection; with doubled error loss, it is **6.43% higher** than Best Precommitted Sequence (Appendix D.3). Realized Inspect/Relabel fees also exceeded the forecast acquisition budget in **7/40** primary JABER episodes, although all paths met the forecast-fee constraint.

**Additional dataset diagnostics (Sections 6.4, Appendix D.4–D.5).**

- **HealthContradict:** dataset of 920 expert-verified health YES/NO samples; the primary protocol uses 20 gold-NO calibration samples and 40 evaluation samples, each represented under two passage conditions (80 episodes). The API model is `qwen-flash-2025-07-28` at temperature 0. With reference-assisted Relabel, measured evaluation accuracy is 92.5%, and near the measured Relabel/Inspect API-fee ratio of 1.013 the methods select immediate Relabel. When Relabel receives both conflicting passages instead, calibrated accuracy is 72.73%, and JABER selects Unresolved throughout; Always-Relabel has lower realized loss for Relabel costs 1–3. This is a concrete calibration failure mode.
- **LLMBar:** initial model **GRM-Llama-3.2-3B**, with six follow-up scoring models; the test set has 98 adversarial and 30 natural pairs. On adversarial cases, follow-up support is nearly identical for incorrect and correct initial choices (68.5% vs. 68.8%), so at the tested cost further Inspect loses to immediate acceptance.
- **PPE-IFEval:** initial **InternLM2-7B**, Inspect by its 20B and 1.8B variants, Blind Relabel by cross-family **Gemma**; 495 complete held-out records from 500 episodes. Results show same-family persistence of errors and unstable correctness signals; all three updating methods immediately Accept at the six tested cost points.
- **LLMJudge:** initial **Olz-gpt4o**; follow-ups **Olz-exp**, **willia-umbrela1**, **h2oloo-fewself**; replacement **prophet-setting4 (Llama-3-8B)**. Follow-up support is 17.19 percentage points higher for correct than incorrect initial labels, but replacement labels have higher overall error than initial labels. History-based switching improves error by only 0.723 percentage points versus the fixed same-source mode, with a 95% interval including zero.
- **STEM expert-review subset:** 150 records, 92 with a third rating and 76 where the first two experts agree; the third expert agrees on 75/76 of those records. This is an expert-comparison diagnostic, not an LLM-ancestry model experiment.

The main graphical summaries are useful for checking the reported comparisons:

Table 1 and Figure 2 report synthetic expected loss/false-accept comparisons and the loss-reduction grid; Figure 2’s grid shows reductions of 0.6%–13.2% across the displayed single-bias configurations, averaging 4.65%.
[REGION: page=11, bbox=36,57,382,512]
[REGION: page=11, bbox=345,56,596,513]

Table 2 and Figure 3 report the 40-claim FEVER results and action counts. JABER, Marginal-Projection, and One-step lookahead all have zero errors in the primary setting, but JABER has the lowest mean loss among those three and uses fewer Inspect calls than Marginal-Projection.
[REGION: page=12, bbox=36,57,261,512]
[REGION: page=12, bbox=39,488,269,946]

Figure 4 plots HealthContradict mean QC loss against Relabel cost. It shows JABER matching Always-Relabel for costs 1–9 in the reference-assisted setting and switching to Unresolved at cost 10.
[REGION: page=20, bbox=36,487,344,947]

## Comparison to the proposed candidate

| Candidate ingredient | In this paper? |
|---|---|
| Keep multiple plausible source-ancestry/dependency models instead of one inferred graph | **No, not as described.** JABER keeps a joint posterior over correctness and a specified set of latent bias indicators, not a posterior or robust set over alternative dependency graphs/ancestries. |
| Model dependence among LLM judgments | **Yes, in a restricted form.** Dependence arises through persistent shared latent bias; observations are conditionally independent given modeled latent state and context. |
| Evaluate worst-case decision risk | **No.** The objective is expected loss under one specified/calibrated observation model. |
| Require or report answer stability across the model set | **No.** There is no model-set stability criterion in the policy or results. |
| Allocate a common budget between trusted provenance metadata and another source/observation | **Partly, but not the metadata part.** Inspect and Relabel compete under a common evidence budget; Arbitrate is terminal and its cost is outside that budget. No metadata-query action is defined. |
| Stop, accept, escalate, or remain unresolved based on future value and cost | **Yes.** Accept, Arbitrate, and Unresolved are explicit terminal choices; Inspect/Relabel are evaluated by finite-horizon expected loss. |

**Relation to classical work:** the paper explicitly builds on POMDP workflow control and sequential crowdsourcing, and cites active sequential hypothesis testing as a foundation for choosing informative observations. JABER’s Bellman recursion, belief-state planning, and cost-constrained active evidence acquisition therefore overlap directly with classical sequential decision and active-source-selection ideas. Its specific formulation adds the joint correctness/shared-bias state and the Inspect/Relabel/Arbitrate QC workflow; the paper does not establish that the candidate’s model-set robust or provenance-query formulation is new relative to the broader literature.

## Release links

I found **no linked JABER source-code, experiment-data, or model-parameter release** in the paper. The text identifies the paper as **arXiv:2611.02892v1** but does not give an author code/data repository URL.

The paper does contain two other URLs, neither presented as a JABER release:

- Alibaba Cloud pricing page, in Appendix D.4: `https://help.aliyun.com/zh/model-studio/model-pricing`
- A cited repository for the expert-agreement data/code reference [35]: `https://github.com/noureddinekhender-alt/judge-human-agreement`

The latter is attributed in the references to Khender et al., not to the JABER authors.

**References cited for the classical overlap:** P. Dai, C. H. Lin, Mausam, and D. S. Weld, “POMDP-based control of workflows for crowdsourcing,” *Artificial Intelligence*, vol. 202, pp. 52–85, 2013; V. C. Raykar and P. Agrawal, “Sequential crowdsourced labeling as an epsilon-greedy exploration in a Markov decision process,” *AISTATS*, PMLR 33, pp. 832–840, 2014; M. Naghshvar and T. Javidi, “Active sequential hypothesis testing,” *The Annals of Statistics*, vol. 41, no. 6, pp. 2703–2738, 2013.

---

[Wan26am]:
## Bottom line

Relative to the candidate you describe, **GraphEcho implements provenance-aware exploration on a single, specified provenance mapping**, not robust reasoning over a set of plausible source-ancestry or extraction-dependence models. It does have a fixed action budget, explicit distinct-origin and repeat-visit measures, provenance metadata controls, and a trained policy rewarded for coverage and avoiding repeats. But the paper does **not** define worst-case decision risk over alternative dependency models, test answer stability across such a model set, or let the agent spend a shared budget choosing between querying provenance metadata and obtaining another source observation.

That is a comparison with this paper, **not a claim that the remaining candidate ingredients are novel in the broader literature**. The paper itself does not establish such a novelty claim.

## What the paper formally defines

### Provenance and evidence aggregation

Section 3.1 defines a fixed mapping from each graph path \(p\) to an evidence-provenance atom \(e\), \(\pi(p)=e\). For a path set \(P\), it defines:

\[
N_{\text{path}}=|P|,\qquad
N_{\text{prov}}=\left|\{\pi(p):p\in P\}\right|.
\]

A condition denoted \(sSkP\) has \(s\) distinct origins and \(k\) paths. These definitions distinguish structural multiplicity from provenance multiplicity; they do **not** define a belief update or a posterior over sources or dependency structures.

For the synthetic benchmark, every atom has equal relative reliability weight \(1.0\). The verdict label is determined by the balance of distinct origins in the displayed condition: SUPPORT for a supporting-origin majority, REFUTE for a refuting-origin majority, and MIXED for a tie (Section 3.2). The paper explicitly says equal weight does not make an observation infallible. In SciFact, document identifiers serve as observable provenance, but the authors say they do **not** establish statistical independence between scientific studies (Section 3.4).

The paper does not give a Bayesian, weighted-evidence, or other probabilistic aggregation equation for combining observations into a verdict. It elicits a model-reported confidence—defined as subjective claim probability, not calibrated probability—and a categorical verdict (Section 5.1).

### Agent state, actions, budget, and stopping

Section 4.1 describes the interaction state operationally: the agent sees its current node, visited nodes, available neighbors, short previews, and remaining walk budget. A walk reveals the selected neighbor’s full content; a stop action returns the final judgment. **The paper does not specify a formal state-transition equation, belief state, or Bayesian update rule.**

The primary walk budget is six; additional evaluations use budgets three, five, and eight. Every action follows a graph edge. Connector movements are recorded separately from repeated evidence acquisition. Shared-claim edges make other candidate observations directly reachable. In the controlled synthetic setup, the first visit to an atom gives the full observation, so a later visit through an equivalent representation is redundant.

The documented action set is therefore **walk to a neighbor** or **stop and return a judgment**. PAPT can stop early. The paper does not describe a separate action that queries trusted provenance metadata; instead, provenance information is made visible under some inference-time conditions.

### Acquisition metrics and training reward

Let \(W\) be all walk attempts, \(V\) valid visits to evidence-bearing nodes, \(U\) distinct acquired origins, \(D\) graph-reachable origins, and \(E\) valid visits to an origin already visited. Equations (6)–(7), Section 5.3, define:

\[
\mathrm{UPC}=U/V,\qquad \mathrm{EWR}=E/W,
\]
\[
\mathrm{USR}=U/D,\qquad \mathrm{WE}=U/W.
\]

These are unique-provenance coverage, echo walk rate, unique source recall, and walk efficiency. Connector and invalid actions count in \(W\); only valid evidence-bearing visits count in \(V\), and only valid repeat visits count in \(E\). The ratios are set to zero when their denominators are zero.

PAPT’s reward, Equation (3), is:

\[
R=R_{\text{verdict}}+0.4R_{\text{count}}
+0.4R_{\text{coverage}}-0.4R_{\text{echo}}-0.05R_{\text{cost}}.
\]

The verdict reward is \(+1\) for a correct final judgment and \(-1\) otherwise. With \(B\) the budget, the paper defines coverage as \(U/\max(1,\min(B,D))\), echo as \(E/\max(1,W)\), and cost as \(W/B\). The count reward is zero for invalid final output; otherwise it is \(\max(0,1-\Delta/\max(1,U))\), where \(\Delta\) is the summed absolute support- and refute-count error over acquired origins.

For static evidence comparisons, Equations (4)–(5), Section 5.2, define:

\[
\mathrm{PME}_k=C(1SkP)-C(1S1P),\qquad
\mathrm{ISE}_k=C(kSkP)-C(1SkP).
\]

PME measures the confidence change from adding same-origin paths; ISE measures the change from adding distinct origins at fixed path count. These are measurements of responses, not worst-case risks or stability criteria.

## Assumptions and what is—and is not—robustified

- **Dependency/provenance structure:** The synthetic generator assigns each atom a source identifier and preserves it through graph construction. The path-to-origin mapping is specified for the benchmark; the experiment varies assignments in controlled conditions. This is not an inference procedure maintaining multiple plausible ancestry graphs. In SciFact, document IDs are used as a provenance proxy, with the stated caveat that document boundaries do not prove statistical independence.
- **Reliability:** Synthetic atoms have equal relative weight. The benchmark does not model uncertain or source-specific reliability weights.
- **Correlated errors:** The paper evaluates individual model policies and uses paired claim comparisons and claim-level bootstrap intervals. It does not specify a model of correlated source errors, extraction errors, or correlated errors across an ensemble of LLMs. Nor does it aggregate outputs from a model set into a robust answer.
- **Risk and stability:** No minimax decision-risk, worst-case regret, ambiguity-set, or answer-stability-across-dependency-models objective is defined. Confidence differences, verdict flips, accuracy, count errors, echo rate, and source recall are reported instead.

Thus, the paper does handle **known provenance labels and repeated evidence**; it does not handle **uncertainty about which provenance/dependence structure is true** in the candidate’s robust, set-valued sense.

## Empirical population, systems, and findings

GraphEcho-Syn has 800 claims across four domains, split into 500 training, 100 development, and 200 test claims; variants of a claim remain in the same split (Section 3.2). The frozen models are Qwen3-1.7B, Qwen3-4B, and Qwen3-8B; GPT-5-mini is a supplementary API baseline with native sampling settings (Section 5.1). PAPT is trained on Qwen3-4B with GRPO and LoRA, using 500 synthetic examples for one epoch, seed 42 (Section 4.3). SciFact evaluation uses 188 labeled development claims and 584 graph instances; PAPT uses synthetic supervision only (Section 3.4).

The main controlled conditions compare one source/one path, one source/five paths, and five sources/five paths. In static synthetic evaluation, the response to redundant paths varies by model: Qwen3-4B has PME \(+7.47\) percentage points and ISE \(+0.42\); Qwen3-8B has PME \(-1.85\) and ISE \(+6.00\); GPT-5-mini has PME \(-4.49\) and ISE \(+7.96\) (Table 2, Section 6.1). In active exploration, redundant support raises echo walk rate for all four frozen agents: C2-minus-C1 changes range from \(+5.80\) to \(+38.84\) points. Accuracy changes in both directions, rather than uniformly declining (Table 3, Section 6.2).

PAPT’s principal tradeoff is particularly relevant to the candidate: relative to frozen Qwen3-4B, it improves synthetic accuracy by \(41.47\) points and reduces synthetic echo rate by \(36.89\) points, but reduces synthetic source recall by \(8.32\) points. On SciFact it reduces echo rate by \(36.00\) points while **reducing accuracy by \(3.55\) points** (Table 5). In the common-seed-zero synthetic agent comparison, PAPT has \(87.12\%\) accuracy, \(4.17\%\) echo rate, and \(80.48\%\) source recall (Table 4). The authors identify C3 as a major coverage problem: PAPT reaches about one-third of the available origins there, versus more than four-fifths for the frozen policy (Section 6.3).

The paper’s cheaper controls include M1, which exposes provenance identifiers; M2, which adds an instruction to count distinct origins; and M3, which groups equivalent paths while preserving multiplicity (Section 4.2). M3 is a strong control: in Table 4 it has zero echo rate and 100% source recall, though PAPT has higher accuracy in that comparison. The paper also reports that M3 nearly eliminates static redundant-path sensitivity while retaining a response to distinct sources (Section 6.3; Appendix C).

**Figure 1** contrasts the three core graph conditions: one source/one path, one source/five paths, and five sources/five paths. It clarifies that the paper controls path count separately from origin count—the relevant experimental distinction for comparing against a dependency-model-set proposal.
[REGION: page=2, bbox=67,98,298,901]

**Table 3** reports C2-minus-C1 active-agent differences. Its key result is that all four frozen agents increase echo walk rate under redundant support, while accuracy moves in both directions.
[REGION: page=6, bbox=253,97,464,903]

**Tables 4 and 5** compare inference controls and PAPT on accuracy, coverage, echoing, recall, and transfer. They show both the synthetic gains and the adverse source-recall/SciFact-accuracy results; these are central to judging whether less repetition means better evidence use.
[REGION: page=7, bbox=66,98,299,903]
[REGION: page=7, bbox=268,96,534,904]

**Tables 7 and 8** report static mitigation effects and task-quality results, including M3’s near-zero synthetic PME and PAPT’s distinct accuracy/coverage tradeoffs. They help distinguish the paper’s implemented provenance controls from a robust dependency-model set.
[REGION: page=11, bbox=617,287,921,713]
[REGION: page=12, bbox=73,98,373,903]

## Novelty audit against the candidate

**Already present, in a narrower form:** explicit source/provenance identifiers; path-versus-origin distinctions; controls that expose provenance or collapse repeated evidence; distinct-origin counting and coverage; penalties for repeated acquisition; a finite action budget; and learned early stopping. The paper also evaluates whether fewer repeats come at the cost of unseen evidence.

**Distinct from the proposed ingredients:** preserving multiple plausible source-ancestry or extraction-dependence models; evaluating worst-case decision risk across that model set; measuring whether the answer is stable across the set; and allocating one shared budget between *actively querying trusted provenance metadata* and acquiring another source or observation. GraphEcho fixes the benchmark’s provenance assignment, measures model responses to interventions, and rewards acquisition behavior; it does not pose those four operations as a joint robust decision problem.

**Relation to classical frameworks:** The proposed worst-case-over-dependence-models formulation is naturally related to robust sequential decision-making under ambiguity: decisions are evaluated against a set of possible data-generating or dependency structures rather than one known structure. Choosing between a metadata query and another observation is also an active information-acquisition/source-selection problem, where actions have costs and can be compared by their value for the final decision. GraphEcho overlaps in having sequential actions, a fixed budget, provenance-aware acquisition, and a stopping action. It does not supply the ambiguity set, a minimax/value-of-information objective, or the metadata-versus-observation action tradeoff. These are conceptual relations; the paper does not itself make a formal comparison to those frameworks.

## Release links

In the supplied paper text, I find **no linked data, code, or project release**. The paper gives the identifier **arXiv:2609.17695v1** and mentions official model cards, but supplies no URLs for a repository, dataset, or code. The presence of the arXiv identifier is not itself a data/code-release link.

Region format: page is 1-indexed; bbox=top,left,bottom,right, normalized 0-1000 from top-left.
