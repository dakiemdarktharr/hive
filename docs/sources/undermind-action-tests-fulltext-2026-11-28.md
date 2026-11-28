[Oh26]:
## Bottom line

**A substantial part of HiveFlow’s proposed verification loop is already present in BLACKSWAN.** A novelty claim based on “generate possible ways a proposed action is wrong, use read-only tool calls to investigate them, then accept or block the action” would be difficult to sustain against this paper.

The distinction that remains is more specific: **BLACKSWAN tests one agent’s pending write against preregistered falsifiers; it does not test whether a received message changed a peer’s proposed action, compare the pre-message and post-message candidates, or select probes specifically to discriminate between those two candidates.** The paper also has no peer-communication mechanism or shared, cross-agent probe-cost budget. That is a plausible narrow gap *relative to this paper*—not, on this evidence alone, a claim of novelty against the broader literature.

## What overlaps, and what does not

| HiveFlow element | What BLACKSWAN does | Audit |
|---|---|---|
| **Generate tests from candidate disagreement** | It generates suspicions from one proposed write, its predicted effect, the task/context, and the proposed code’s variables and API calls. | **Partial, important overlap:** generated, action-specific hypotheses drive evidence gathering. **Not the same trigger:** no disagreement between peers or between pre-message and post-message candidates. |
| **Adaptive read-only probes** | After suspicions are fixed, the model can inspect existing observations or issue non-mutating actions; it continues testing as observations arrive. | **Direct overlap:** targeted, potentially sequential probes to resolve generated hypotheses. **Difference:** the probes test registered falsifiers of one action; the paper does not specify choosing probes to separate two candidate actions or maximize their discrimination. |
| **Negative twins / explicit alternative candidates** | `expect` states what the pending action should accomplish; `suspect` describes ways that claim could be false. A replacement action is drafted only after a suspicion is confirmed. | **No explicit negative twin:** there is no paired, matched alternative action, counterfactual “without this message” candidate, or direct comparison of two proposed actions. Suspicions are negative hypotheses about one action, which is related but not equivalent. |
| **Accept / reject / abstain** | Each suspicion receives `true`, `false`, or `deferred`. A confirmed suspicion withholds the write; if none is confirmed, the write runs—including when some suspicion is deferred. | **Strong functional overlap** with accept/block/uncertain outcomes. But `deferred` is not a general abstention policy: it does not prevent execution. |
| **Selective communication** | The method intercepts state-mutating writes and runs verification; it does not route, suppress, or selectively transmit peer messages. | **Not in BLACKSWAN.** A write-triggered verification gate is selective intervention, not selective inter-agent communication. |
| **Equal-rank peers** | The core method is a language-model agent verifying its own proposed action. ACCORD has a separate grounding-agent role, but that agent grounds/approves or rejects the pending code; it is not presented as an equal-rank peer proposing a competing next action. | **Not the same architecture.** The paper does not study peer parity or message-induced changes in another agent’s proposal. |
| **Shared cost budget** | BLACKSWAN sets per-verification limits, including up to 50 read-only probes, but does not describe a shared budget allocated across peers or a cost-sensitive probe-selection rule. | **Not present as proposed.** Bounded probing itself is already present; shared budget allocation is a different feature. |
| **No hidden evaluator online** | BLACKSWAN’s test stage uses model-generated suspicions and environment observations. The paper does not use an online hidden evaluator to judge each action. | **Not a differentiator from this paper.** AppWorld’s benchmark tests score results offline; they are not the runtime verifier. |

## Closest algorithm in the paper

The closest match is **BLACKSWAN’s expect–suspect–test algorithm**, Section 3 (PDF pp. 3–5), with its implementation in Algorithm 1 (Appendix A, PDF p. 15).

1. **Expect:** Before collecting new evidence, predict the proposed write’s action-local intended effect:
   \[
   \kappa_t \sim \pi(\cdot\mid c_{t-1},a_t)
   \]
   The paper emphasizes that this expectation is made before new observations, so it cannot be tailored to the test evidence. (§3.1, Eq. 1)

2. **Suspect:** Generate specific potential falsifiers from the prior context, action, and expected effect:
   \[
   S_t=\{s_1,\ldots,s_k\}\sim\pi(\cdot\mid c_{t-1},a_t,\kappa_t).
   \]
   BLACKSWAN keeps these suspicions fixed before probing—its preregistration-like step—and ties each suspicion to a concrete code element. (§3.2, Eq. 2)

3. **Test:** Resolve each suspicion from existing observations or new **non-mutating** actions. Testing can take further probe steps before the model returns a verdict. (§3.3, Eq. 3)

4. **Gate or revise:** Execute the proposed action if every suspicion is dismissed or deferred; withhold and draft a replacement if any suspicion is confirmed. (§3.3, Eqs. 4a–4b)

This yields a particularly close overlap with HiveFlow’s proposed *generated/adaptive tests*: **the tests are generated from a candidate action and then probed adaptively, but the hypotheses—not the observations—are fixed before probing.** The important difference is what generates them and what they discriminate: BLACKSWAN starts from a single pending write and asks what would refute it, rather than starting from two peer candidates and asking what public observation would distinguish them.

The five named falsifier types include wrong target, incomplete set, wrong value/operation, hidden state, and mismatch with the task’s words (Table 5, Appendix B.1, PDF p. 16). In the implementation, the verifier can inspect the action’s variable bindings, API calls, and parameters; it is not limited to a generic safety checklist (Appendix A, PDF p. 15).

**A consequential implementation detail:** the implementation limits blocked-action redrafts to three; Algorithm 1’s line 13 says the *last draft runs even if blocked*. Thus, the paper’s bounded procedure is not an unconditional guarantee that a confirmed suspicion prevents every eventual write.

## Assumptions and signals

**Directly stated in the paper:** BLACKSWAN is designed for agents acting through executable code and APIs, and focuses on actions that invoke state-mutating APIs. It assumes read-only observations or probes can be obtained from the environment. Its verifier’s evidence consists of the task and previous trajectory, the pending action and its code anatomy, the expected effect, registered suspicions, and observations returned by probes (§3, §§3.1–3.3; Appendix A).

**Inference for the comparison:** HiveFlow’s distinctive signal would be *message-induced change*: a recipient’s action before the message differs from its action after the message. BLACKSWAN has no message variable or recipient-level before/after candidate pair, so it does not use that signal. Its analogous trigger is the existence of a pending write, and its analogous contrast is between that write’s expected effect and possible falsifiers—not disagreement between peers.

Likewise, BLACKSWAN’s probes are selected to gather evidence relevant to registered suspicions, but the paper does not describe a formal objective such as expected information gain between candidate actions, nor a shared cost-allocation policy. Its test-time choices are model-driven under probe-count and prompt limits.

## Evaluation, controls, costs, and failure modes

**Evaluation and models.** The main AppWorld comparison uses Qwen3.5-27B FP8. Table 1 uses one in-context example and reports three-run mean ± standard deviation, with thinking on and off. BLACKSWAN reaches **84.7 TGC / 72.4 SGC** on the challenge split with thinking on, and **81.5 / 65.0** with thinking off. The paper also tests Qwen3-4B-Thinking-2507, MiniMax M2.7, and GLM-5.3-Flash; it evaluates transfer on WebShop and ALFWorld (§4.1–4.2, Tables 1–2).

**Controls are informative, but not equal-compute controls.** The paper compares against REACT, ACE, and ACCORD, varies the number of demonstrations, and ablates refutation versus confirmation and explicit versus implicit suspicions (Table 3). The ablation supports the combination of refutation and fixing suspicions before testing. However, the paper does **not** establish equal compute or equal tool-probe budgets between methods. It reports costs relative to REACT on the same backbone; BLACKSWAN’s higher completion comes with higher token/API cost. For example, on Qwen3.5-27B’s challenge split, Table 8 reports 84.7 versus REACT’s 58.4 TGC, at 6.4× generated tokens and 9.4× the paper’s common-price cost measure (§5, Figure 5; Appendix E, Table 8). Comparisons involving ACCORD also need care: the authors reimplemented it because no implementation was available, and its original demonstration count is unspecified (Appendix C, Table 7).

**Failure modes matter for HiveFlow’s framing.** The paper says omission—never proposing a required change—is the most frequent error and is hard for write-triggered verification to catch. The implementation adds a task-completion check, but omissions remain (§5; Appendix A). Other measured errors include collateral changes, wrong values, and incomplete required changes. The authors also report a verification burden: BLACKSWAN makes more new reads than ACCORD, while their analysis finds that a read sometimes fails to reach the faulted application. Finally, the paper’s stated limitation is genuine ambiguity: recurring unresolved suspicions can raise verification cost, and the authors suggest escalating such cases to the user (§5–6).

**Assessment:** HiveFlow should not claim novelty for action-conditioned falsifier generation, adaptive read-only evidence gathering, or accept/block decisions; those are already substantially covered here. Its narrower distinction from BLACKSWAN is a **message-conditioned, peer-relative comparison**: detect that a message changed the recipient’s proposed action, probe specifically to distinguish the two candidate actions, and decide about the message/action change under an explicit shared budget, including a meaningful abstention option. Whether that is novel beyond this paper requires checking the surrounding peer-agent, communication, and active-testing literature; this paper alone cannot establish that broader claim.

### Graphic locations

Figure 1 diagrams the propose–expect–suspect–test pipeline. It is useful for seeing the closest algorithmic overlap: suspicions are tested with read-only probes, and confirmed suspicions lead to withholding and reframing the action.  
[REGION: page=3, bbox=85,156,439,845]

Figure 2 shows an example of code-grounded suspicions: a proposed answer based on one order is challenged with testable concerns such as another relevant order or a missing item date. It illustrates action-specific falsifiers, rather than a pair of peer-generated candidate actions.  
[REGION: page=4, bbox=685,557,929,845]

Table 1 reports AppWorld normal/challenge TGC and SGC for REACT, ACE, ACCORD, and BLACKSWAN with thinking on and off; Figure 3 varies demonstrations from zero to three. These are the main outcome and supervision controls, not compute-matched controls.  
[REGION: page=6, bbox=82,352,384,845]

Figure 3 plots AppWorld TGC against number of in-context demonstrations (0–3), with thinking off. BLACKSWAN’s performance varies little across demonstration counts, whereas some baselines—especially ACCORD on challenge—improve with more demonstrations.  
[REGION: page=6, bbox=92,156,437,845]

Table 2 reports additional backbones and WebShop/ALFWorld results. It is relevant to the breadth of evaluation, though it does not test peer communication or candidate-discriminating probes.  
[REGION: page=7, bbox=83,156,379,844]

Table 3 compares refutation/confirmation with explicit/implicit suspicions; it reports the strongest ablation evidence for fixed, preregistered falsifiers.  
[REGION: page=8, bbox=741,565,913,846]

Figure 5 compares relative cost and completion on AppWorld challenge; Figure 6 breaks down error types per 100 tasks, including missing required changes. Together they show why higher performance should not be described as compute-matched and why omissions remain a limitation.  
[REGION: page=8, bbox=84,155,349,846]

Figure 6 compares error counts for collateral changes (“extra”), required changes left undone (“missing”), both, and wrong values. BLACKSWAN lowers these errors relative to the baselines, but missing changes remain its largest listed error category.  
[REGION: page=8, bbox=325,178,542,842]

Algorithm 1 and Table 4 give the implementation loop and its limits, including up to 50 read-only probes per verification, up to five suspicions, and bounded redrafts. Algorithm 1 also states that the last draft runs even if blocked.  
[REGION: page=15, bbox=186,156,475,844]

Tables 9 and 10 provide qualitative examples contrasting BLACKSWAN with ACCORD: one finds an overlooked meeting cancellation; the other catches a product-category match missed by name matching. They illustrate refutation of a single proposed action, not peer disagreement.  
[REGION: page=43, bbox=82,156,761,844]  
[REGION: page=44, bbox=0,0,1000,1000]

---

[Dai26b]:
## Bottom line

**Within this paper, several broad ingredients of the HiveFlow proposal are already present:** a competing counterfactual action (“negative twin”), selective invocation of a verifier, pairwise comparison of the original and alternative, and a conservative accept-or-preserve decision. A novelty claim framed only as *“generate an alternative, compare it against the proposed action, and intervene selectively”* would therefore overlap substantially with TWINCHECK.

**The paper does not, however, describe HiveFlow’s central proposed procedure:** peer messages that change a recipient’s next action trigger the selection of bounded, read-only probes specifically chosen to distinguish the two actions, under a shared cost budget. TWINCHECK constructs an alternative from a fixed trace-local error certificate and asks a verifier to judge the two actions; it does not choose or execute diagnostic tests to resolve their disagreement. This is a comparison of the two described methods, not a claim that the narrower idea is novel against the wider literature.

## Closest algorithmic overlap

### What TWINCHECK does

The paper’s procedure, reconstructed from Sections 4.1–4.4 (PDF pp. 3–5), is:

1. **Check for a fixed, trace-local certificate.** The three eligibility conditions are:
   - a lexical inverse-action match with no user request for the inverse;
   - a repeated tool call with the same arguments after a failure, unless a later successful tool record suppresses the condition;
   - a uniquely stale scalar argument, where the latest user message supplies exactly one distinct value of the recognized type.  
   
   These are operational eligibility predicates, not proof that an action is semantically wrong or that the system has recovered the user’s intent (Sections 2 and 4.1).

2. **Construct an alternative (“twin”).** A unique stale argument gets a deterministic value replacement; an inverse-action match may authorize deleting the matched call. Otherwise, a low-effort model call can generate an alternative, including for repeat-after-error cases. The generator receives trace, relevant tool schemas, and certificate evidence, but not the serialized actor action itself (Section 4.2).

3. **Validate the alternative.** Tool calls must satisfy the JSON schema. Action kind and call count are preserved unless the certificate authorizes structural change. Without such authorization, the alternative must be within a specified serialized-action distance of the actor action; newly introduced non-Boolean scalars in same-kind generated tool calls must be grounded in the serialized evidence (Section 4.2).

4. **Judge the same pair in both orders.** The verifier sees actor and twin as unlabeled A/B candidates in both orientations, scores them on five rubric dimensions, and labels fatal errors. Equation 4 defines normalized quality, including a 0.45 fatal-error penalty. Equation 5 gives a nonzero switch score only if **both** orientations prefer the twin, mark the actor fatal and the twin nonfatal, and meet confidence and quality-margin thresholds of at least 0.98 and 0.50, respectively.

5. **Switch conservatively or preserve the actor.** Equation 6 sets a frozen threshold from a separate shadow calibration; in the reported calibration, the threshold remains at the prespecified floor, 0.50. At most one action is replaced per trajectory. Otherwise the actor’s action is retained. Exact replay fixes the evaluator-visible actor sequence up to the first accepted switch (Sections 4.3–4.4).

Figure 1 depicts the two-order comparison and the conservative switch gate: the twin is used only after it passes the evidence and structural gates and both verifier orientations meet the stated conditions. It is the clearest visual summary of the closest overlap with HiveFlow’s accept/reject/abstain step.  
[REGION: page=4, bbox=71,156,521,846]

### Direct overlap versus difference

| HiveFlow proposal | What this paper directly describes | Audit |
|---|---|---|
| Two candidate next actions | Actor proposal and trace-grounded twin are compared as a pair. | **Direct overlap** at the candidate-comparison level. |
| A “negative twin” or counterfactual alternative | The paper explicitly calls its alternative a *negative twin*, constructed to address a trace-grounded hypothesis rather than as an arbitrary corrupted action (Introduction; Sections 4.1–4.2). | **Direct terminology and conceptual overlap.** Its twin is a proposed replacement action, not a diagnostic test. |
| Selective communication / selective use of model calls | The wrapper invokes twin generation and verification only after certificate and structural checks; at most two eligible decision points reach the verifier per trajectory. | **Limited analogy.** It is selective verifier/generator invocation, not selective peer-to-peer message exchange. |
| Probe selection based on candidate disagreement | TWINCHECK’s certificate triggers alternative construction; the verifier then judges the pair using trace and rubric. | **Not described.** No algorithm chooses a probe to distinguish the candidates, nor uses probe outcomes to update their relative support. |
| Bounded, read-only public probes | A generated twin may be a tool call; Figure 5 shows a read-only product-details call after a failed write. But read-only/public status is not a general gate on candidate construction or execution. | **Example-level resemblance only**, not the proposed bounded-probing policy. |
| Shared cost budget | TWINCHECK limits verifier decision points and switches per trajectory. | **Not described as a shared budget.** The paper reports no common budget allocated across peers or probes. |
| No hidden evaluator online | TWINCHECK’s verifier is given the trace and evidence, not the official evaluator’s judgments. | **Compatible in the online decision loop**, with an important qualification: benchmark outcomes are used offline for evaluation and calibration. |

The Figure 5 example is the closest visible resemblance to a “probe”: after a repeated failed write, the proposed twin is an evidence-gathering product-details call instead of another write. But Appendix B explicitly presents it as a schematic construction, not an evaluation result; it does not say the call was chosen to discriminate between two candidate actions, or that the tool must be read-only or public.  
[REGION: page=12, bbox=76,155,525,845]

## Assumptions and decision signals

**Directly specified in the paper:**

- The wrapper has access to the latest user request, trace prefix, tool schemas, and observed tool outputs. Its evidence ledger retains parsed calls, including calls without outputs, with position and inferred outcome (Sections 3–4.1).
- Eligibility is based on exactly three fixed certificate families: inverse-action, repeat-after-error, and unique-stale-argument. Certificate severity must be at least 0.90 (Section 4.1).
- The detector’s continuous anomaly score ranks failures but cannot authorize an intervention by itself. The certificate, structural checks, and pairwise verifier gate are distinct from that ranking signal (Sections 4.1–4.3).
- The verifier sees the same pair in both orders; reversal checks order sensitivity, and is not treated as an independent vote (Sections 2 and 4.3).
- The calibration threshold depends on actor outcomes in a task-ID-disjoint shadow run. The reported calibration had 17 successful actor trajectories and maximum successful-trajectory switch score 0, so the threshold was 0.50 (Section 4.4).
- The BFCL evaluator supplies task-success outcomes for evaluation, but “never receives judgments from TWINCHECK” (Section 5). Thus, the paper does not describe evaluator judgments as an online signal for deciding whether to switch. It does use outcomes in offline evaluation and calibration.

**Inference about the HiveFlow comparison:** If HiveFlow’s proposed probe policy depends only on peer messages, candidate actions, public tool results, and a cost rule—not on a hidden evaluator—then its *online evidence source* is distinct from TWINCHECK’s certificate-plus-verifier signal. TWINCHECK nevertheless assumes that its trace predicates are informative enough to authorize candidate construction and uses an offline evaluator-derived calibration step; the paper does not establish that its predicates or threshold transfer to a peer-message setting.

## Evaluation, controls, costs, and failure modes

### What was evaluated

The paper evaluates four stateful multi-turn BFCL V4 categories. For the primary analysis, it reports **159 complete exact-replay pairs**; it also reports a completed-primary sensitivity set of 160 tasks and a conditional 160-task extension (Section 5). On the primary pairs, success rose from 45.3% to 58.5%, with 21 rescues and no observed harms. On the completed-primary sensitivity, the reported gain is 13.1 percentage points; on the extension it is 10.0 points (Section 6).

The category tables give the task-success differences and uncertainty intervals, while Figure 2 gives failure-ranking curves and switch-selection statistics. These are useful for judging TWINCHECK’s results, but they do **not** evaluate a probe-selection mechanism.  
[REGION: page=6, bbox=562,155,725,849]  
[REGION: page=6, bbox=707,155,861,845]  
[REGION: page=7, bbox=72,155,355,847]

### Models and controls

- The actor, pairwise verifier, and model-based twin generator use GPT-5.6 Sol; actor effort is high, verifier effort medium, and generator effort low (Section 5).
- The controls are trigger-matched selective self-revision and a selective absolute verifier, compared with the full protocol on the completed-primary sensitivity. The reported gains are smaller than the full protocol’s, but the paper does **not** describe these as compute-matched controls or provide a token, latency, or monetary cost comparison (Sections 5–6.2; Table 3).
- The paper reports at most two eligible decision points per trajectory reaching the verifier, at most one replacement, and 3,665 recorded action decisions overall. It does not report a shared probe budget or the incremental cost of verifier, twin-generation, and tool calls (Sections 5–6.1).

Table 3 is the direct source for the trigger-matched comparison: it reports success, gain, accepted replacements, and rescue/harm counts, not inference cost.  
[REGION: page=7, bbox=760,155,916,845]

### Failure modes and limitations reported

The policy can select a failed actor trajectory without repairing it: across the reported sets it accepted 71 interventions, of which 37 rescued the task and 34 left it unsuccessful. The paper observed no intervention turning an actor success into failure, but explicitly limits interpretation of that observation to the evaluated benchmark and policy (Section 6.1). Structural failure or verifier parse problems default to retaining the actor action, with a retry for certain invalid verifier responses (Sections 4.2–4.3). The authors also note one actor/verifier model family, one stored actor trajectory per task, and limited generalization evidence (Section 7).

These are relevant cautions for HiveFlow by analogy, not demonstrated HiveFlow failure modes: a selective gate can avoid some harmful switches without ensuring that accepted alternatives actually solve the problem, and bounded calls alone do not establish cost effectiveness.

## What is already covered, and the narrow gap

**Already covered by this paper:** selective intervention around an agent action; a trace-grounded counterfactual alternative called a negative twin; pairwise judging with order reversal; explicit accept-versus-preserve gating; bounded verifier invocation and replacement; and at least one schematic example where the alternative is an information-gathering tool call.

**Not covered by this paper:** equal-rank peers whose communication changes a recipient’s proposed action; deciding whether that change warrants investigation; choosing *which* read-only public probe best distinguishes the two actions; adapting subsequent probes to earlier probe results; enforcing a shared cost budget across those probes; or evaluating that policy without an online hidden evaluator. The paper neither claims to solve those steps nor supplies an experiment that would establish them.

**Narrowest defensible gap relative to this paper:** a policy that takes a message-induced pair of competing next actions and selects, under a shared budget, **discriminative read-only probes** whose observed results determine whether to accept the changed action, reject it, or abstain. The distinctive element is not merely “a negative twin plus a verifier”—that pairing is already present here—but using *adaptive diagnostic probes to resolve candidate disagreement* under the stated operational and budget constraints.

---

[Siv25]:
## Bottom line

**DART already contains the central pattern “detect disagreement → recruit targeted external evidence → use that evidence to revise or choose an answer.”** That is substantial algorithmic overlap with HiveFlow’s disagreement-triggered probing idea.

But the paper does **not** describe the more specific HiveFlow loop: a received peer message changes a recipient’s proposed *next action*; the system then generates bounded, read-only probes expressly to discriminate between those two actions; and the recipient accepts, rejects, or abstains under a shared cost budget. I found no reported DART mechanism for paired “negative twins,” recipient-specific selective communication, explicit shared-budget allocation, or accept/reject/abstain decisions.

Thus, **the broad adaptive-disagreement-and-evidence-retrieval framing is not novel over DART**. A narrower gap remains around *action-flip-triggered, contrastive probe generation and budgeted decision/abstention*—but that is a comparison with this paper only, not a claim about the wider literature.

## Closest algorithm in DART

**Direct text evidence:** Sections 2.1–2.5 (PDF pp. 3–4) describe this sequence:

1. Each VLM produces an initial answer, reasoning chain, and self-reported confidence. DART groups unique answers and their supporting agents/reasoning.
2. A recruitment LLM examines disagreements in the agents’ answers and reasoning, then chooses suitable vision tools and their inputs. The recruiter is given each tool’s accepted input type and use cases. Tool inputs can be empty, a text query, or a list of text queries.
3. The selected tools process the image and return outputs.
4. An agreement-scoring LLM compares each agent’s answer/reasoning with each invoked tool output. The paper gives the per-agent score as
   \[
   S_i=\frac{1}{|E|}\sum_{E_j\in E}s_{ij},\qquad s_{ij}\in\{0,1\},
   \]
   where \(s_{ij}\) is the binary agreement judgment for agent \(i\) and tool output \(j\).
5. Agents discuss and revise using the grouped answers, tool outputs, and agreement scores. The aggregator then selects a final answer from the post-discussion outputs and tool information.

**Faithful schematic paraphrase—not paper pseudocode:**
```text
for each image-question:
    collect each agent's (answer, reasoning, self-confidence)
    group the distinct answers and their reasoning

    conflicts = recruiter(grouped answers and reasoning)
    selected_tools, tool_inputs = recruiter.choose_tools(conflicts)
    tool_outputs = run_selected_tools(image, tool_inputs)

    for each agent i:
        for each invoked tool output j:
            s[i,j] = LLM_judges_alignment(agent_i answer/reasoning, tool_output_j)
        S[i] = mean_j(s[i,j])

    revised_answers = agents_discuss_and_revise(
        grouped answers, tool_outputs, agreement scores
    )
    return aggregator(revised_answers, tool_outputs, recalculated scores)
```
The paper does **not** specify this as a formal executable algorithm with a search procedure over candidate actions or probes. The schematic above only restates its described stages.

**Graphic pointer:** Figure 2 lays out the complete five-stage pipeline—initial answers, disagreement-driven tool recruitment, tool agreement scoring, discussion, and aggregation. It is the most direct visual reference for the algorithmic overlap described above.  
[REGION: page=4, bbox=68,98,425,903]

## Overlap and differences against HiveFlow

| HiveFlow element | What DART actually describes | Audit |
|---|---|---|
| **Disagreement triggers intervention** | The recruiter identifies disagreements in initial agents’ answers and reasoning and selects tools to address them (Section 2.2, PDF p. 3). | **Strong overlap at the high level.** |
| **Probe/test is selected or generated to resolve the conflict** | DART recruits from a predefined pool of visual tools and supplies their inputs. The recruiter prompt asks it to identify the disagreement and justify how a tool would address it (Section 2.2; Appendix E, PDF pp. 3, 16). | **Partial overlap.** It is targeted tool recruitment, but the paper does not describe generating a new test or paired diagnostic probes to distinguish two alternatives. |
| **Intervention is triggered by a received message changing the recipient’s proposed next action** | The stated trigger is disagreement among initial answers/reasoning—not a measured change in a recipient’s next action after receiving a particular message (Sections 2.1–2.2). | **Not described.** |
| **Candidate-action discrimination** | Tool outputs are compared with agent answers/reasoning, and agents are instructed to prioritize expert outputs (Sections 2.3–2.4). | **Related, but not the same objective.** DART checks alignment with expert outputs; it does not explicitly construct a probe whose outcomes discriminate between two proposed actions. |
| **Negative twins / matched counterfactual probes** | No such mechanism is described in the method or experiments. NaturalBench has adversarial VQA pairs as a benchmark property (Section 3.1, PDF p. 4), not system-generated “negative twins.” | **No reported overlap on this specific mechanism.** |
| **Selective communication among peers** | DART groups agent solutions and gives grouped information to agents during discussion; it does not describe routing a message only to selected recipients or selecting peer messages to communicate (Sections 2.1 and 2.4). | **Not described.** DART selectively recruits tools, not peers/messages. |
| **Accept / reject / abstain** | The agreement scorer returns binary alignment values; the discussion stage revises answers; the aggregator chooses a best answer (Sections 2.3–2.5). | **No explicit accept/reject/abstain protocol.** A binary tool-alignment score is not an abstention decision. |
| **Shared cost budget and bounded probing** | No shared budget, query-cost accounting, budget allocation rule, or stopping condition tied to such a budget is specified. | **Not described.** |
| **Read-only public tools** | The paper’s tools are vision models for grounding, detection, OCR, spatial reasoning, captioning, attribute detection, and reasoning (Section 3.1, PDF p. 5). It does not characterize them as public read-only tools. | **Not specified; different task/tool framing.** |
| **No hidden evaluator online** | DART uses a recruiter LLM and an agreement-scorer LLM, plus expert-tool outputs; it does not use benchmark gold answers in the runtime pipeline described. Gold answers are used for offline evaluation. | **Compatible in the limited sense that no hidden-label evaluator is described.** But DART does use model-based evaluators of *alignment* and an aggregator, so it is not “evaluator-free” in every sense. |

A useful distinction is that DART’s agreement score is **tool-relative**: the scorer judges whether an agent aligns with tool output. It is not an online check against ground truth. The paper itself also cautions against treating tool agreement as intrinsically reliable: in Appendix D, raw tool-based confidence has ECE 0.4901, worse than self-reported confidence alone at 0.4581, whereas using tool scores alongside self-reported confidence during discussion yields 0.3859 (Table 6, PDF p. 13).

## Assumptions and signals in DART

**Direct text evidence:**

- **Signals used to trigger recruitment:** distinct initial answers and disagreements in reasoning chains (Section 2.2, PDF p. 3). The initial agent outputs also include self-reported confidence (Section 2.1).
- **Signals used after tool calls:** the recruited tools’ outputs and binary agent–tool agreement scores, averaged per agent (Section 2.3).
- **Core reliability assumption:** specialized tools are expected to be stronger in their respective skills, so agents agreeing more with them are treated as more likely to have perceived the image correctly (Section 2.3).
- **Discussion instruction:** agents are told to give high priority to expert outputs, and to assume a vision tool is correct when its information contradicts agent solutions (Section 2.4).
- **No explicit cost constraint:** the method describes recruitment based on usefulness for disagreements, but gives no shared-budget or cost-sensitive selection rule (Sections 2.2–2.5).

**Inference for the comparison:** DART’s “test” is best characterized as a call to a selected visual expert (with a conflict-related input), followed by an LLM judgment of answer–tool consistency. HiveFlow’s proposed probe is narrower and more explicitly diagnostic: it is chosen because it distinguishes two action candidates after a message-induced change. That distinction should be stated as a difference in the *specified mechanism*, not as proof that the two systems have no conceptual connection.

## Experimental evidence, models, controls, and costs

### Benchmarks and results

The paper evaluates A-OKVQA, MMMU, NaturalBench, and M3D-VQA (Section 3.1, PDF p. 4; dataset sizes in Appendix C, PDF p. 13). On the first three, DART reports:

- **A-OKVQA:** 68.9, versus 65.5 for multi-agent debate with a judge.
- **MMMU:** 65.5, versus 63.1.
- **NaturalBench:** 82.5, versus 81.3.

These are **3.4, 2.4, and 1.2 percentage-point differences**, respectively, from the table values (Table 1, PDF p. 5). DART also compares with single-agent, debate, and tool-calling baselines.

For M3D, Table 2 reports DART at 57.8 average and QwenVL at 56.4, a **1.4-point difference by the displayed table values**. The paper’s prose/abstract gives slightly different gains (including 1.3% and 1.5%); the table arithmetic does not exactly match those claims. DART adds MedGemma 4B to the tool pool for the medical evaluation (Section 3.1, PDF p. 5).

**Graphic pointer:** Table 1 reports results for tool-calling, single-agent, and multi-agent baselines alongside DART on A-OKVQA, MMMU, and NaturalBench. Its key comparison is DART’s 68.9/65.5/82.5 against debate-with-judge’s 65.5/63.1/81.3.  
[REGION: page=5, bbox=70,98,583,902]

### Models and tools

The answering agents are Qwen2.5-VL, MiniCPM-o 2.6, and Ovis2; LLaVA-1.6 is also evaluated as a single-agent baseline. Qwen2.5 7B is used for recruitment and agreement scoring. The pool includes GroundingDINO, YOLOv11, OCR-Qwen, SpaceLLaVA, and InternVL-2.5 MPO for captioning, attribute detection, and reasoning (Section 3.1, PDF p. 5; configurations in Appendix A, PDF p. 12).

### Controls and ablations

The paper does test components relevant to HiveFlow’s broad idea, but **does not report a HiveFlow-like action-flip or contrastive-probe control**:

- Removing diverse answerers lowers A-OKVQA from 68.9 to 65.3; removing tool agreement scores gives 67.8; removing expert tool outputs gives 65.7 (Table 4, PDF p. 7).
- Replacing specialized tools with a single VLM, or removing tool categories, lowers performance in the reported ablations (Table 5, PDF p. 7; Table 12, PDF p. 15).
- A single-model DART configuration has fewer disagreements than diverse-model DART—reported means 0.49 versus 1.32—and lower accuracy (Section 3.3, PDF pp. 7–8).
- DART’s multi-round results show the largest improvement after the first round; later rounds stagnate, with under 2% gains between rounds 1 and 3 (Appendix D, PDF pp. 13–14).

These experiments support the value of diverse disagreement, expert information, and discussion in DART’s VQA setting. They do **not** isolate whether a probe is useful because it distinguishes candidate actions, because it adds generally useful visual information, or because of some other part of the pipeline.

### Compute and cost evidence

Appendix D reports average generated tokens and system efficiency (Tables 10–11, PDF p. 14). DART generates 928.5 average tokens, compared with 1,031.8 for debate with consensus and 1,196.8 for debate with a judge; single agents are far cheaper in tokens. Reported runtime/TFLOPs/latency are:

- **DART:** 10.52 total hours, 158.15 TFLOPs, 32.75 s latency.
- **Debate with consensus:** 7.97 hours, 215.66 TFLOPs, 21.84 s.
- **Debate with judge:** 8.88 hours, 236.83 TFLOPs, 27.92 s.

The authors state that DART uses fewer FLOPs than the multi-agent baselines but has higher runtime and latency. These are system-efficiency measurements, **not a shared per-query tool budget**, and the paper does not present a budget-matched comparison for targeted versus non-targeted probes.

**Graphic pointer:** Tables 10 and 11 report generated-token totals and runtime, TFLOPs, and latency. They show DART’s lower token count than the two debate baselines, lower reported TFLOPs, but higher runtime and latency. This is relevant to HiveFlow’s cost-bounded-probing claim, while also showing that DART does not implement a shared budget.  
[REGION: page=14, bbox=328,498,538,902]  
[REGION: page=14, bbox=512,493,680,900]

## Failure modes and limits visible in the paper

The authors explicitly find that later rounds tend to stagnate and that tool information must be sufficiently good and relevant; additional rounds can resolve minor disagreements that distract from the question (Appendix D, PDF pp. 13–14). The method also relies on an assumption of expert-tool reliability and instructs agents to defer to tool output in conflicts (Sections 2.3–2.4). Its costs are materially higher than single-agent methods in the reported measurements.

A qualitative example illustrates the useful case: disagreement about text on a meter leads the recruiter to call OCR, whose output resolves the conflict (Figure 5, PDF p. 18). This demonstrates targeted disagreement-triggered tool use, but not generated contrastive tests, action-change detection, or budgeted accept/reject/abstain.

**Graphic pointer:** Figure 5 shows three agents disagreeing about parking-meter hours, followed by OCR recruitment and resolution to weekdays, yielding “weekends” as the days off. It is a concrete example of DART’s closest overlap with disagreement-triggered external probing.  
[REGION: page=18, bbox=216,98,790,882]

## Novelty conclusion, carefully scoped

**What DART has already solved, relative to the proposal:** In multimodal VQA, it already operationalizes disagreement-triggered, conflict-relevant expert-tool calls; uses tool outputs to inform subsequent agent discussion; and scores agents by their agreement with those outputs before aggregation.

**What remains distinguishable in HiveFlow, relative to this paper:** The paper does not specify the trigger as a *message-induced change in a recipient’s next action*, does not generate bounded contrastive tests to distinguish the old and new action, does not use paired negative twins, does not selectively route peer messages, and does not implement accept/reject/abstain under a shared cost budget.

**Inference, not a paper claim:** A defensible narrow contribution would therefore need to be framed around that more specific decision protocol—not around disagreement-triggered tool recruitment or evidence-informed revision in general. The paper contains no direct empirical comparison with HiveFlow, and this audit does not establish novelty relative to work outside the paper.

---

[Zha26n]:
## Bottom line

**The closest overlap is substantial at the level of the selection-and-verification loop:** BoE fixes a pool of competing candidates, extracts claims that candidates may share with opposing stances, and adaptively spends a limited evidence budget on checks scored by their expected effect on the eventual selection, per cost. A single factor observation can help some candidates and hurt others.

**But the paper does not describe HiveFlow’s peer-communication setup or its specific trigger and contract.** It does not have equal-rank agents exchanging messages, a recipient changing its proposed next action in response, or probes explicitly constructed to distinguish that action from its alternative. Its “shared evidence” is a verifier observation reused across candidates—not selective communication among peers. It also does not require public tools or make accept/reject/abstain a terminal protocol.

So, relative to this paper, the broad idea of *adaptive, budgeted evidence gathering to choose among competing proposals* is already present. A narrower distinction is an explicitly communication-triggered, pairwise action-discrimination procedure using bounded read-only public probes, with no hidden evaluator online. This comparison is only against this paper; it does not establish novelty against the wider literature.

## Direct evidence in the paper

### Closest algorithmic overlap

BoE’s setup and controller (Sections 2–3, especially pp. 3–5; Appendix A.2 and Algorithm 1, pp. 16–18) work as follows:

1. **Fix a candidate pool.** The generator samples \(K\) candidates, which remain unchanged during verification (Eq. 1, §2.1).
2. **Extract shared claims and stances.** A signed matrix records whether each candidate asserts, denies, or is unrelated to a canonical claim: \(B_{ij}\in\{-1,0,+1\}\) (Eqs. 4–5, §2.2). Confirming a claim supports assertors and contradicts deniers; rejection reverses the effects (§2.2, p. 4).
3. **Create a costed action menu.** Actions can target claims or complete responses, and are limited to views of the task record rather than latent truth or the benchmark reference (§2.3, Eq. 6; Appendix A.1).
4. **Select checks adaptively by selection value per cost.** The ideal Bayesian controller uses EVSI—the expected change in the value of selecting the best candidate—divided by action cost (Eqs. 8–9 and 22). In the implemented replay, the controller evaluates possible outcomes, applies hypothetical score updates, and ranks actions by plug-in expected best score gain divided by cost (Eqs. 10–11; Algorithm 1).
5. **Reuse each factor outcome across candidates.** A factor observation is acquired once and propagated along the signed graph; it may update different candidates in different directions (Appendix A.1, p. 15).

The closest mechanism to a “test that distinguishes two proposals” is therefore: candidates disagree in stance on a canonical claim; a check of that claim may shift their relative scores. But the paper’s controller values its effect on the **best candidate among the pool**, not specifically on a named pair of actions.

An important qualification: the paper’s **implemented** replay is not an exact Bayesian test planner. Its outcome masses are pooled by dataset–channel group, not conditioned on the current history, and its score \( \tilde{s}_i \) is explicitly uncalibrated; \(\kappa\) is a candidate-discrimination index, not a factor-truth accuracy or likelihood parameter (Section 3.2, p. 5; Appendix A.2, pp. 16–18).

### Comparison to the HiveFlow elements in the question

| HiveFlow element | What this paper actually contains |
|---|---|
| Equal-rank LLM peers exchanging messages | **Not described.** BoE samples candidates from a generator and uses an evidence judge; the judge returns observations and “does not rank candidates” (§5.1, pp. 7–8). There is no peer-message protocol. |
| A message changes a recipient’s proposed next action | **Not described.** Candidate claims and stances are extracted from a fixed pool. No message-induced action change is the trigger for verification. |
| Tests specifically distinguish two proposed actions | **Partial conceptual overlap, not the same procedure.** Signed factors can contrast candidates with opposing claims, and decision relevance is central. But checks target canonical claims or whole responses; the algorithm does not explicitly generate a pairwise diagnostic for two action alternatives. |
| “Negative twins” or deliberately paired opposite proposals | **No explicit method.** The signed graph represents assert/deny stances when they occur in the candidate pool. The paper does not prescribe generating paired candidates or counterfactual “twins.” |
| Selective communication | **Not described as communication.** One observation is reused across candidates through graph edges. That is shared evidence propagation, not selective sending or withholding of peer messages. |
| Bounded, read-only public tool probes | **Some access-model overlap, but not that tool specification.** Actions may inspect crops, regions, metadata, structured lookups, or the same record by human inspection; they cannot query latent utility or the benchmark reference (§2.3, Eq. 6; Appendix A.1). “Public” tools and HiveFlow’s precise read-only restriction are not specified. |
| Accept, reject, or abstain | **Not the stated terminal protocol.** BoE updates scores and returns a selected candidate plus an evidence log (Algorithm 1). Its threshold stops further acquisition; it is not an accept/reject/abstain decision over a peer’s proposed action. |
| No hidden evaluator online | **Not established in HiveFlow’s exact sense.** Deployable replay policies do not see evaluation utilities, but channel indices and outcome frequencies are fitted from the same ledger used for replay; the paper says this is a mechanism analysis, not held-out calibration (Section 5.1, p. 8; Appendix B.4, p. 26). |

### Closest equations and pseudocode

- **Ideal budgeted selection objective:** Eq. 7, §2.3, p. 4: maximize expected utility of the best posterior-mean candidate after budget-feasible evidence.
- **Ideal one-step value of a check:** Eqs. 8–9, §3.1, p. 5: expected post-check best-selection value minus current best-selection value.
- **Closest practical algorithm:** Eqs. 10–11, §3.2, p. 5, and **Algorithm 1**, Appendix A.2, pp. 16–18. The score update is  
  \[
  \operatorname{logit}\tilde{s}_i(t\oplus(e,o))
  =\operatorname{logit}\tilde{s}_i(t)+\alpha_{ie}(o)\operatorname{logit}\kappa(e),
  \]
  where the outcome’s signed effect \(\alpha_{ie}(o)\) can differ across candidates. Actions are chosen by plug-in expected best-score improvement per cost.
- **Closest account of why shared tests help:** Eqs. 12–13, §4.1, p. 6, and formal Eqs. 25–29, Appendix A.3, pp. 18–19. The paper says graph degree alone is insufficient: shared evidence is useful when it has signal and separates candidates near the decision boundary. This is a local explanatory model; the replay controller does **not** estimate its decision-weight matrix or effective-reuse quantity.

## Experiments, controls, costs, and limits

The main benchmark uses four medical-VQA cells: VQA-Med (2,334 questions), PathVQA (9,903), option-hidden PMC-VQA (10,000), and MedXpertQA-MM (2,000). For each, the generator is **Qwen3-VL-30B-A3B**, the evidence judge is **Qwen3-VL-235B-A22B**, \(K=16\), and sampling temperature is 1.1 (§5.1, pp. 7–8; Appendix B.1–B.2, pp. 24–25).

At budget \(C=16\), the comparisons include raw majority, random factor acquisition, whole-response judging, BoE, and a label-guided factor allocator. The label-guided allocator uses evaluation labels and is explicitly **non-deployable**, not an upper bound. The comparison of BoE with random factor acquisition is not fully menu-matched: BoE may buy whole-response checks, while random acquisition is factor-only. A factor-only BoE comparison is reported for MedXpertQA-MM separately (Appendix B.7, p. 27).

Costs are **synthetic design costs**, not measured runtime or monetary costs: structured/metadata checks cost 1; VLM factor and grounded-VLM checks cost 4; whole-response judgments cost 8. The authors say they did not measure wall-clock, token, or monetary costs, and report no cost-ratio sensitivity analysis (Section 5.1, p. 8; Appendix B.1, p. 24).

The reported outcome is modest and qualified: BoE is 0.26–0.58 percentage points above raw majority across the four cells at \(C=16\), but only VQA-Med has a BoE–random interval excluding zero; the other BoE–random intervals include zero (Table 2, §5.2, p. 9). The paper also reports that on MedXpertQA-MM, 706 of 1,333 raw-majority failures lack any correct candidate in the pool, so no selector can repair them (§5.2, p. 9; Appendix B.6, p. 27).

**Failure modes and caveats stated in the paper:**

- Evidence may be weak, near chance, or even anti-correlated; unresolved/inapplicable claims yield no signal (Sections 3.2 and 5.2; Table 3, pp. 5, 9–10).
- Evidence cannot fix a pool with no correct candidate; noisy, redundant, or incorrectly grounded claims also limit recovery (Conclusion/Limitations, p. 11).
- The controller is myopic and plug-in; it may miss complementary multi-step evidence sequences, and the authors identify learned or multi-step policies and stronger calibration as future directions (p. 11).
- Calibration and policy evaluation use the same ledger; there is no held-out calibration estimate. Results condition on one candidate-generation seed, omit candidate-pool and calibration-estimation variability, and are described as exploratory (Appendix B.4 and B.6, pp. 26–27).
- The entropy-shaped score proxy is explicitly **not** information or an estimate of the paper’s residual evidence capacity (Section 5.1, p. 8).

## Narrow gap suggested by this comparison

**Inference, not a claim made by the paper:** The clearest difference to test for HiveFlow is not “adaptive verification among disagreeing proposals” in general—that is close to BoE. It is the specific **trigger and object of verification**: a peer message changes a recipient’s proposed action, then the system selects a bounded public probe designed to discriminate between those two action choices, with an explicit accept/reject/abstain outcome and no hidden evaluator online.

To distinguish that procedure from BoE, an evaluation would need to operationalize those differences—particularly the message-caused action switch, pair-specific probe selection, and read-only public-tool constraint—rather than rely on “negative twins” or budgeted verification alone. The paper does not evaluate that protocol. Whether it is novel beyond this paper requires a broader literature audit.

## Useful figures and tables

Figure 1 depicts BoE’s fixed candidate pool, signed candidate–factor graph, budgeted acquisition, and score update; it is useful for seeing the closest architectural overlap and the absence of a peer-communication stage.  
[REGION: page=1, bbox=572,96,911,906]

Figure 3 compares rescue rates on raw-majority failures (left) and full-set selected-candidate accuracy (right) at \(C=16\); it shows that gains are limited and vary by dataset.  
[REGION: page=8, bbox=67,96,381,905]

Table 2 gives the paired BoE–raw and BoE–random intervals, discordant counts, and McNemar tests; it supports the qualified interpretation that BoE is not consistently separated from random factor acquisition.  
[REGION: page=9, bbox=278,96,459,905]

Table 9 reports the MedXpertQA-MM matched-menu comparison: factor-only BoE is 0.15 points above random, while full-menu BoE is 0.35 points above random; the paper calls the matched gap descriptive. Table 10 shows the budget sweep and its non-monotonic BoE–random gap.  
[REGION: page=27, bbox=526,96,685,906]
[REGION: page=27, bbox=750,97,920,906]

Region format: page is 1-indexed; bbox=top,left,bottom,right, normalized 0-1000 from top-left.
