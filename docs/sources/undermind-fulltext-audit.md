[Deh26]:
## Audit verdict

**Dehghani et al. disclose offline, prospective payload randomization and receiver-specific counterfactual valuation—not an online recipient-checkpoint branching protocol.** Their method is close prior art if HiveFlow’s claim is simply “estimate whether a message helps a particular recipient, then select messages under a budget.” It does **not**, on the paper’s account, disclose the stronger combination of online branching through the recipient’s deployed checkpoint, public checks before effects, or explicit checkpoint/version binding and safe reuse.

### What they optimize

The receiver-specific utility is the expected bounded difference reward under **forced delivery** of payload \(S\), conditional on public context \(c\) and candidate atoms \(Z\):

\[
U_{j,t}(S\mid c,Z)
=\mathbb{E}_{\beta_{j,t},\omega_t}
\left[Y_{j,t}\mid do(S_{i\to j,t}=S),c,Z\right].
\]

Here \(Y_{j,t}\) compares the team reward after the receiver acts with the payload against a counterfactual receiver action drawn from its **no-current-payload policy**, holding the other agents’ realized actions fixed (Eq. (3)); the controlled-delivery utility is Eq. (4), Sec. II-B. For atom \(m\), the LOO value is

\[
\phi^{LOO}_{i\to j,m,t}
=U_{j,t}(Z\mid c,Z)-U_{j,t}(Z\setminus\{q_m\}\mid c,Z)
\]

(Eq. (8), Sec. III-A). Positive means the atom improves this utility relative to withholding it from the full payload; negative means withholding it would improve utility. The deployment objective is to maximize \(U_{j,t}(S\mid c,Z)\) subject to the per-link bit budget (Eq. (6)); the paper’s practical selector instead maximizes the sum of estimated positive atom scores under that budget (Eq. (13), Sec. III-C). That additive selector is an approximation when utility is nonadditive.

### What “with-versus-without” means here—and what it does not

There **is** a meaningful with/without-message comparison in the method. In MRIR logging, a receiver acts after prospective randomized delivery of a payload; the logger also evaluates the same frozen receiver policy with an empty current payload, using the same local information, to obtain the no-message baseline (Sec. IV-B, Eq. (14)). The baseline is summed over the receiver’s five possible actions while holding the state and other agents’ actions fixed.

But this is **offline prospective logging plus a counterfactual baseline**, not an online procedure that branches the deployed recipient checkpoint into two complete with-message/without-message executions for each candidate message. Only prospective logging changes what the receiver sees before it acts; the paper says retrospective logging and retrospective occlusion do not (Sec. III-B(a)). At deployment, the transmitter queries a learned scalar shadow receiver, not the recipient’s policy or checkpoint. The paper explicitly says deployment uses transmitter-available inputs and has no access to the recipient’s private state, realized action/outcome, or an environment rollout (Sec. III-B(c)).

Nor does “public context” amount to the claimed “public checks before effects.” The paper conditions valuation on context \(c\) (e.g., receiver identity, role, route, task query, or public link metadata) and intervenes on delivery before the receiver acts (Sec. II-B; Sec. III-B). It does **not** specify public validation checks, a gating procedure that must pass before effects, or a side-effect-control protocol.

### Algorithm and labels

The disclosed workflow is:

1. Extract a fixed candidate set of independently deliverable atoms.
2. **Offline**, randomize delivery masks before the recipient acts.
3. Compute scalar bounded-difference labels \(Y\); train a permutation-invariant DeepSets shadow receiver by MSE (Eqs. (10)–(11), Sec. III-B).
4. At deployment, predict full-payload and leave-one-atom-out utilities; use their differences as LOO scores (Eq. (12)).
5. Exclude nonpositive scores and solve a budgeted knapsack (Eq. (13), Sec. III-C).

The label is **not assumed to be available to the transmitter from public data**. In MRIR, the offline logger has privileged simulator access to the state, receiver’s local information, frozen policy, and reward function; it computes the no-payload baseline by evaluating that same checkpoint with an empty payload and exactly summing over counterfactual receiver actions (Sec. IV-B). The paper says practical training needs a simulator or an equivalent reward-evaluation and receiver-feedback mechanism. The regressor receives only transmitter-side inputs—augmented public context, atoms, and delivery mask—not the state, private state, or baseline policy distribution.

### Evaluation and lifecycle

Evaluation is a controlled, single-round MRIR benchmark with one transmitter, four receivers, fixed policies, and 8–10 atoms per instance (Sec. IV-A; Table I). On 8,000 held-out receiver cells, prospective logging achieved **68.4%** sign accuracy on non-negligible LOO effects and Spearman \(\rho=0.302\); retrospective occlusion achieved 63.8% and 0.256, while retrospective logging achieved 50.3% and 0.008 (Sec. V-A, Fig. 1). On a separate 4,000-cell budgeted evaluation, receiver-specific LOO outperformed shared LOO and random feasible selection at interior budgets. At full affordability, full payload utility was 0.3739 versus 0.4653 for the evaluation-only exhaustive subset oracle (Sec. V-B, Fig. 2). These are benchmark results, not an online deployment test of recipient-checkpoint branching or public-check enforcement.

The receiver policy is **frozen** across logging, valuation, and deployment in this study (Sec. II-A; Sec. IV-A). The paper does not describe checkpoint IDs, recipient-version verification, cache keys, stale-score invalidation, or a reuse protocol binding a valuation to a specific deployed checkpoint. It does acknowledge that dynamic settings would require updating the surrogate as policies or context distributions change (Sec. V-C; Sec. VI). Thus fixed-policy experimental control is present; operational version binding is not.

## Does it subsume the HiveFlow claim?

- **Potentially novelty-killing overlap:** If HiveFlow’s claim is only recipient-specific message valuation from pre-action randomized delivery, signed with/without-payload effects, and budget-constrained selection, this paper already provides a close and explicit version of that idea (Eqs. (4), (8), (10)–(13)).
- **Not established as subsumed:** If HiveFlow specifically claims *online* execution/branching through the recipient’s actual checkpoint, *public checks before effects*, or checkpoint-bound reuse/version safety, those features are not disclosed here. The closest component is the **offline** empty-payload counterfactual computed with a frozen policy; that is not evidence of the complete online mechanism.
- **Limit of this comparison:** The supplied paper cannot establish whether HiveFlow’s exact claim is novel without its precise wording and implementation. On this paper alone, the broad valuation-and-selection concept overlaps; the stronger operational claims above are not shown.

**Useful figures:** Figure 1 compares LOO estimation fidelity across prospective (P), retrospective occlusion (RO), and retrospective (R) logging, including sign accuracy and rank correlation—the evidence for the advantage of pre-action randomization.  
[REGION: page=6, bbox=45,58,251,511]

Figure 2 plots controlled utility against normalized communication budget for receiver-specific LOO, receiver-specific Shapley, shared LOO, random feasible selection, full payload, and the exhaustive evaluation-only oracle. It shows receiver-specific selection’s budgeted gains and the gap between full payload and the oracle at full affordability.  
[REGION: page=6, bbox=49,492,320,943]

Table I summarizes the MRIR setup, including the four-receiver experiment, 8–10 atoms, fixed packet cost, training/logging sizes, and evaluation counts.  
[REGION: page=5, bbox=48,75,315,488]

---

[Lyu26]:
## What selective revalidation does

ATR treats a changed version as a **signal to inspect**, not as automatic proof that an agent’s decision is invalid. In the paper’s model (Section 2.1), an agent transaction is \(T=\langle R,D,I,E\rangle\): reads, decisions, proposed intents, and effects. Its immutable dependency graph connects these objects—typically \(R \rightarrow D \rightarrow I \rightarrow E\)—with an edge meaning that the downstream object may depend on the upstream one.

A **decision dependency** is therefore a recorded path from an observed read or evidence item to a decision and pending effect. Each typed premise records the evidence fields it uses, a deterministic validator, its failure severity, and a validator/policy version. A reverse index lets ATR start from a changed read and find the affected downstream decisions and pending actions, rather than scanning all recorded state (Sections 2.1 and 3.1; Algorithm 1).

At a change notification—or immediately before releasing an effect—ATR:

1. finds the affected dependency closure;
2. obtains current observations for the required premises;
3. re-evaluates those premises; and
4. returns the strongest applicable outcome: **KEEP**, **REFRESH**, **REPLAN**, or **BLOCK**.

Thus, a premise still satisfied can preserve the intent; a presentation-only change can trigger a specified refresh; a decision-invalidating change can require replanning; and a false, missing, contradictory, or unverifiable safety-, authority-, policy-, or irreversible-effect-critical premise blocks release. The effect is then bound to checked state using a target-side transaction/CAS or another explicit mechanism where available (Sections 2.2–2.3 and 3.2).

**Evidence invalidation** is semantic in this model: current evidence falsifies or makes unverifiable a required premise. A **version conflict** is merely a mismatch between the connector-defined version recorded with a read and the current version. Versions can be counters, timestamps, ETags, hashes, or equality-only tokens (Section 3.1). A mismatch triggers inspection; it does not by itself establish a decision conflict. For example, a refund limit changing from 100 to 90 changes the version but leaves an 80 refund within the limit; a change to 50 falsifies that premise (Section 2.2).

**Where to look:** Figure 1 shows the read-to-effect dependency path, reverse-indexed affected closure, validation gate, and target-side CAS boundary.  
[REGION: page=2, bbox=96,69,437,932]

**Where to look:** Table 1 defines the four validation outcomes and their operational responses.  
[REGION: page=2, bbox=420,497,669,933]

**Where to look:** Table 2 applies those outcomes to the five refund mutations: name change → REFRESH, limit 100→90 → KEEP, defect removed → REPLAN, and limit 100→50 or another refund issued → BLOCK.  
[REGION: page=3, bbox=84,69,290,501]

## Does it handle recipient-specific counterfactual message checks online?

**Not as described or evaluated in this paper.** ATR provides an online pre-effect validation architecture, but its demonstrated validators check explicit business premises such as refund eligibility, authority, limits, and duplicate effects. It does not describe recipient-specific message generation, counterfactual checks of what a particular recipient would see or infer, or an evaluation of those checks.

A message-safety condition could potentially be represented as an application-supplied typed premise and rechecked at the gate. That would be an extension, not a capability demonstrated by Lyu et al. The paper explicitly says it does not measure natural-language premise extraction; model-generated premises must be mapped to executable validators, and omitted or unsound premises are not repaired by ATR (Section 7).

## What is already covered, and what baseline is needed?

If the proposed contribution is **version-aware selective revalidation using explicit dependencies and validators, rather than aborting on every version change**, that core idea is already covered: it is the paper’s central model and runtime protocol, and the authors list the reverse-index protocol, four outcomes, and target-side checked-state binding among their contributions (Introduction; Sections 2–3). A distinct contribution would need to be more specific—for example, defining and validating recipient-specific counterfactual message premises—not simply applying selective revalidation to another domain.

For controlled comparisons, the paper uses **FullScan** as the main selectivity baseline: it evaluates all recorded typed premises without the reverse index. It also uses **VersionAbort** (replan on every version mismatch) and **NoCheck** (release the original intent) to expose the safety/selectivity tradeoff (Section 4). In its controlled durable workflow cells, FullScan and ATR both matched all outcomes, while ATR evaluated 0.6 premises per resumed change versus FullScan’s 6.0 (Table 3; Section 5).

For a new recipient-specific message-checking claim, a controlled study should keep the messages, recipient profiles, mutation cases, and outcome oracle fixed, then compare the proposed selective online check against **FullScan of the same recipient-specific premises**. NoCheck and VersionAbort would also help show what the method improves over, but they do not replace FullScan as the comparison for a claim about *selectivity*. Report false allows/blocks as well as the cost of checks. That is a recommended design for the new claim, not an experiment in this paper.

**Where to look:** Figure 2 reports exact four-outcome agreement and the runtime scaling comparison between ATR and FullScan as recorded reads increase.  
[REGION: page=5, bbox=92,68,362,934]

## Important limitation

ATR’s safety depends on complete dependency capture, sound validators, faithful version tokens, and atomic enforcement of the bound tokens. The paper’s omission study illustrates the risk: omitting the sole critical dependency edge produced false-allow rates of 0.95%, 5.05%, and 9.97% at 1%, 5%, and 10% omission, respectively (Section 5). A target-side CAS also does not protect a relevant external policy or authorization record unless that evidence is bound through a token or equivalent mechanism (Sections 2.3 and 3.2). The evaluation is deterministic and developer-authored; the paper does not establish premise-extraction accuracy, production generality, or distributed-system behavior (Section 7).

---

[Wan26c]:
## Verdict

**Not as demonstrated in this paper.** Matoi supplies a bounded mechanism for reusing consequence evidence while keeping authorization live and revocable. It does **not** specify or evaluate an online algorithm that tests message-recipient counterfactuals—such as checking what a message would do if sent to each alternative recipient. Its message experiments use recipient-bound policies and fixed message plans; message meaning is not analyzed. Combining that kind of counterfactual check with Matoi’s lease design could be an application of the architecture, but the paper does not establish it as a contribution or benchmark it.

## What Matoi actually does

The closest concrete algorithm is the **finite query-aware evidence** path (Sections 12, 17, and 19):

1. For a bounded workflow and snapshot, derive an ordered effect trace and the exact active query observations. Observations include branch inputs, ordered collection membership, and both present and absent keyed lookups.
2. Before retaining a candidate summary, reconstruct the observations and effects with a reference interpreter and require exact agreement. Keep accepted evidence in consumer-private storage.
3. On reuse, compare the current observations with the retained ones. If they still match, reuse the checked subtree evidence; otherwise reanalyze or refuse. Reuse is limited to the same workflow position and full binding context.
4. Separately, check the fixed grant and **current** authority, including revocation/epoch, expiry, occurrence identity, and budget. At claim or dispatch, bind the actual request to the authorized effect and body. An uncertain dispatch is not automatically retried.

That is selective evidence revalidation, **not** recipient counterfactual reasoning. In the message profile, effects identify destination and byte count; durable body hashes bind exact bytes separately. The paper explicitly says message meaning is not authorized by the recipient policy (Section 18).

## What is guaranteed—and what is not

The guarantees are conditional and finite-profile:

- **Evidence:** successful checked ingestion plus applicable query observations implies the same ordered finite effect trace for the supported profile (Section 12.2, Eq. 9; the later fixed-context result is Proposition 5, Section 17.1).
- **Authority:** applicable evidence does not itself grant permission. Current authority, quota, occurrence and claim checks remain separate (Sections 5.2–5.4 and 17.3).
- **Recovery:** the durable extension reconstructs evidence and preserves uncertain reservations under a single, protected, non-forked journal history (Section 14.2, Proposition 4). It does not promise remote atomicity, global exactly-once execution, or automatic retry after uncertainty.
- **Recipient/content safety:** a permitted destination is not a judgment that message content is safe. The Slack study retains an example where route-compatible phishing is permitted (Sections 18 and 23).
- **Complete mediation:** Matoi’s receiver guarantee requires every covered effect to reach an effective owner. The DRS study shows that a falsely complete inventory can hide a raw writer; the system does not discover such omissions (Sections 16.1–16.2).

Thus, “state/version-bound authorization” is only partly a description of Matoi: **evidence applicability is state-observation-bound**, while authority has its own live lifecycle and, in the durable extension, an epoch. Restoring state values can restore evidence applicability, but it does not restore an earlier authorization epoch (Sections 5.2 and 14.1).

## What was benchmarked

- **Slack plans (Section 18):** 10 of 21 user tasks fit the covered message profile. The governed strategies preserved all 14 exact benign message appends and made the specified boundary refusals. In the phishing study, they blocked 7 of 10 cases whose recipient was unauthorized, but permitted 3 whose routes were allowed. This is evidence of a route boundary, not semantic content or counterfactual validation.
- **Banking plans (Section 20):** whole-plan eligibility was 5/16 user plans and 7/9 attack plans. The seven attacks were crossed with five policies, yielding **35 repeated crosses**, not 35 independent attack goals. Each governed strategy refused all 35 at the recipient boundary and appended no transfers. The paper notes that simple recipient membership explains these refusals. It also reports a pre-satisfied benign utility predicate, so refusal must not be equated with recovered task utility.
- **Reuse cost (Section 19):** with compact input bytes held identical, subtree reuse reduced whole-cell cost versus complete rechecking by 3.49% in JS and 1.79% in Python. The larger reductions versus explicit full proof also change representation and transport. These are finite-kernel costs, not measurements of online recipient counterfactual checks.
- **Protected-cache comparison (Section 15):** the earlier same-kernel qualification did not establish a full-lifecycle advantage over a competent protected reference cache.

## Public versus hidden checks

The AgentDojo task definitions and predicates are upstream, externally authored **but public**; the paper does not present the Slack or Banking results as a hidden-task or independent-laboratory evaluation. It says reserved skill-boundary collaboration holdouts were not consumed (Sections 17.4 and 21.1).

There is a different, explicitly hidden-path test in the supporting DRS study: strategies receive a supplied physical inventory, while an oracle checks physical routes they are not given. That test exposes the falsely-complete-inventory failure; it is not a hidden recipient-message benchmark (Section 16). The paper also reports internal replay and same-project checks, while stating that raw research archives are not public downloads and that these checks are not external attestation or independent validation (Appendices A and C).

**Bottom line:** Matoi provides a precise bounded pattern for *checked evidence reuse plus live, revocable authorization*. The paper does not show that adding online recipient-message counterfactuals to it is more than a proposed composition, nor does it provide an algorithm or benchmark for that composition.

The Slack table summarizes utility, exact observed messages, boundary refusals, and the phishing result; it is relevant because the allowed-route phishing cases limit what recipient checks establish.  
[REGION: page=39, bbox=72,95,278,905]

The Banking table reports original utility predicates before and after, new utility satisfactions, attacker-predicate outcomes, and actual appends. It matters because refused attacks and utility recovery are measured separately.  
[REGION: page=44, bbox=72,96,341,904]

The Banking control table attributes refusals to their first decisive layer—including recipient boundary, authority, money adapter, and count adapter—rather than treating all refusals as one kind of check.  
[REGION: page=45, bbox=199,97,539,904]

---

[Yan26]:
## Audit: AOD’s closest overlap with online RICE

**Scope caveat:** This PDF does not define or describe RICE. I can pin down AOD’s method from the paper, but cannot verify RICE’s implementation or establish a direct method-by-method difference from this source alone. If the RICE side of your comparison is *recipient-local forks* and *public-check feedback*, the contrasts below are conditional on that characterization—not claims verified by this paper.

| Axis | What AOD does | Comparison and limitation |
|---|---|---|
| **Forks / rollouts** | For gate training, AOD restores the **full team state** just before a proposed request, then branches into two **full-team continuations**: approve this request or deny it. Subsequent requests in both branches follow the same rollout policy, defaulting to approval probability \(p=0.5\). Branches share a random seed; AOD begins with five paired continuations per request and may increase to twenty (Section 3.3, Eqs. 7–10). | This is a team-level counterfactual evaluation of one request. It is not described as forking only the recipient’s local continuation. That makes the training intervention broader than a local recipient fork, but the paper does not compare it directly with RICE. |
| **Training signal** | AOD labels a request using the **selected final team outcome** and remaining inference cost. A reward gain means APPROVE; when reward is tied within tolerance, APPROVE only if it lowers remaining cost; otherwise DENY (Section 3.4, Eq. 11). The selected outcome comes from a fixed confidence-based rule over agents’ trajectories; it is not an average over the team (Section 3.1, Eq. 2). | The stated AOD signal is downstream benchmark/team outcome, not a named “public checks” signal. The paper does not establish whether RICE uses public checks, how they are exposed, or whether those checks are comparable to AOD’s reward. |
| **“Online” gate** | At task inference, a trained Qwen3-0.6B gate sees the proposed request and requester-local context and approves or denies it. The task model formulates the request; the gate does not rewrite it. No paired rollouts or environment rewards are required at inference (Sections 3.2 and 3.4). | AOD has an **online decision point**, but its gate is trained offline from replayed paired continuations. So “online gate” should not be taken to mean online learning or live reward-based adaptation. The paper does not say whether RICE updates its gate online. |
| **Cost accounting** | Cost is total input plus output tokens across task and auxiliary model calls (Section 3.1, Eq. 3). Gate labels use the **remaining cost after the branch point**, with cost breaking reward ties. Reported method cost includes auxiliary calls; non-model storage and retrieval costs are excluded. Figure 3 reports token changes relative to Independent (Section 4.1). | AOD’s cost signal is token-based inference cost, not a general measure of communication or compute overhead. Its exclusions matter: storage and retrieval costs are not included. The PDF supplies no RICE accounting definition to compare against. |
| **AppWorld setup** | The evaluation uses a **120-task subset spanning 40 scenarios**. The default team has three agents, each solving the task in a separate environment. Task models include Qwen3.5-35B-A3B and Qwen3.5-4B; the gate is trained using Qwen3.5-35B-A3B trajectories on both benchmarks. Final selected performance uses agent self-confidence; Oracle@3 uses benchmark feedback. Results are repeated with three generation seeds (Section 4.1). | These are the paper’s reported setup details; task selection and data splits are deferred to supplementary material, which is not included in the supplied text. The paper does not state whether RICE uses the same AppWorld subset, environment protocol, selection rule, or scoring setup. |
| **Code / model availability** | The paper names the models used and says the gate is Qwen3-0.6B, fully fine-tuned; task and answering models remain frozen. | **No code repository, trained-gate release, or explicit availability statement appears in the supplied PDF.** Model names are not evidence that AOD’s code or trained weights are released. Supplementary material is mentioned, but its availability cannot be assessed from this PDF. |

**Bottom line:** AOD’s closest procedural overlap is *evaluating whether a proposed help request is worth executing by comparing continuations*. Its specific training design is paired **full-team** approve/deny continuations, followed by labels from selected final team reward and token cost; its deployed gate then makes a local-context decision without rollouts or rewards. Those facts support a careful comparison with a recipient-fork/public-check approach, but do not by themselves establish what RICE does or which method is novel.

Figure 2 lays out both AOD’s online request/gate/peer-answer flow and its paired full-team training branches; it is the clearest visual for the fork and gate distinction.
[REGION: page=4, bbox=72,74,545,929]

Table 1 reports AppWorld and WebShop results, including selected and Oracle@3 outcomes for the listed models and baselines. It is useful for checking the benchmark results, but not for resolving whether RICE used the same AppWorld task subset or evaluation protocol.
[REGION: page=7, bbox=71,75,522,925]

Region format: page is 1-indexed; bbox=top,left,bottom,right, normalized 0-1000 from top-left.
