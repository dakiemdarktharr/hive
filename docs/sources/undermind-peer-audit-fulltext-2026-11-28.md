[Mao26]:
## Bottom line

**The paper already describes the core idea of an equal-rank LLM-agent workflow that shares verified state and uses a task queue—especially when combined with a programmatic reasoner.** In Section 5, the authors explicitly say the DeLM–RLM hybrid has “no main-agent/sub-agent hierarchy” and uses “equally ranked RLM instances” coordinating through shared state. That is a close prior-art disclosure for a proposal whose novelty is simply *equal-rank agents + shared state + queued work + verification*.

But the paper **does not establish** the more specific claim of an efficient workflow for **stateful tools under serialized inference on one GPU**. It reports neither a one-GPU setup nor serialized execution, and it does not control or report all of total calls, tokens, tool calls, context, and hardware across the comparisons. Those constraints could still define a narrower contribution, but they are not evaluated here.

## What the method does

### State, messages, and coordination

DeLM has two shared structures (Sections 3 and 3.1, pp. 4–6):

- **Task queue \(T\):** pending subtasks, with dependency information in the detailed implementation.
- **Shared context \(C\):** compact “gist” entries for accumulated findings, failed hypotheses, constraints, partial solutions, and—in long-context tasks—source evidence.

An agent claims a ready task, reads a snapshot of \(C\), reasons locally, and proposes an update. The update is **not** a peer-to-peer message or raw trace broadcast: it is compressed and checked before being admitted to \(C\). Later workers can read admitted entries and build on them.

The high-level loop is:

1. Initialize the queue from the task and optional source context.
2. Run ready subtasks with agents.
3. Compress completed results and verify the proposed updates.
4. Add verified gists to the shared context.
5. When the queue is exhausted, generate further subtasks if needed; otherwise finalize.

For long source units, the paper describes a hierarchy **raw source \(\rightarrow\) reference-grounded summary \(S_i\) \(\rightarrow\) compact gist \(G_i\)**. The shared context holds the gist; the more detailed summary and raw text remain in backing stores and can be selectively unfolded. The verifier checks support and fidelity before updates are admitted (Sections 3.2 and Appendix A.1–A.3, pp. 6, 21–23).

The systems appendix says completed results can be compressed and verified concurrently; admission itself is synchronized, with backing content written before the gist is atomically published. Agents read snapshots, so a newly admitted entry appears in a later snapshot. It also describes a dependency-aware queue, a lock for the queue-empty subtask-generation step, and KV-cache reuse from a stable shared-context prefix (Appendix A.4, p. 23).

**Pointer:** Figure 3 diagrams initialization, queued tasks, parallel workers, verified gist admission, task regeneration, and finalization. Its key point is that useful progress is meant to become shared state rather than being synchronously merged and rebroadcast by a main agent.
[REGION: page=5, bbox=80,90,571,910]

**Pointer:** Figure 5 depicts the long-context mechanism: source-to-summary-to-gist compression, selective unfolding, and verification before admission. It is relevant to distinguishing shared gist state from the detailed evidence available on demand.
[REGION: page=21, bbox=119,91,362,909]

### Is there a central planner or judge?

**Not a central orchestrator for every worker interaction, but not an absence of centralized functions either.**

- In ordinary DeLM, an initial step generates tasks. When the queue empties, the most recently completed agent—or, in the systems description, one agent acquiring a queue lock—can request more tasks or terminate. A final answer is produced when no more subtasks are needed (Sections 3 and 3.1; Appendix A.4).
- Updates pass through a **verification gate** before becoming shared state. This is a judging function, although the paper does not describe it as a judge comparing final competing answers. For long source units, verification checks summary and gist support; for reasoning trajectories, it checks whether the gist faithfully captures the result (Section 3.2; Appendix A.3).
- In the **DeLM–RLM hybrid**, an initial RLM call creates a work plan; workers are described as equally ranked; verification remains a gate; and the system generates further subtasks and finalizes when appropriate (Section 5, p. 14).

Thus, the paper’s “decentralized” claim concerns the coordination of workers through shared state and a queue, not the elimination of planning, verification, queue-management, or finalization roles.

## What was tested, and what the numbers show

### SWE-bench Verified

The paper describes this as real GitHub issues with human-verified specifications and tests, and scales across attempts because work within a coding trajectory is largely sequential. It reports Avg.@1, Pass@2, and Pass@4. **The number of SWE-bench tasks used is not stated in the supplied paper text.** The two base models are Gemini 3 Flash and Claude Opus 4.6 (Sections 4.1–4.2, pp. 7–8).

| Model | Method | Avg.@1 | Pass@2 | Pass@4 | Cost/task |
|---|---|---:|---:|---:|---:|
| Gemini 3 Flash | mini-SWE-agent | 54.7% | 65.6% | 75.1% | $0.26 |
|  | Claude Code | 49.3% | 57.1% | 66.3% | —* |
|  | AOrchestra | 55.2% | 64.5% | 73.2% | $0.24 |
|  | AOrchestra-Parallel | 56.4% | 63.2% | 71.8% | $0.25 |
|  | **DeLM** | **65.7%** | **72.9%** | **77.4%** | **$0.12** |
| Claude Opus 4.6 | mini-SWE-agent | 76.9% | 79.8% | 81.7% | $0.61 |
|  | Claude Code | 76.1% | 79.5% | 81.3% | $0.69 |
|  | AOrchestra | 74.7% | 78.3% | 80.1% | $0.70 |
|  | AOrchestra-Parallel | 75.2% | 78.1% | 79.7% | $0.73 |
|  | **DeLM** | **78.0%** | **80.7%** | **82.5%** | $0.63 |

\*The paper’s footnote says Claude Code cost depends on whether the upstream provider honors Anthropic-format cache-control blocks; without cache reuse, Gemini 3 Flash is estimated at around $1/task. **Table 1, p. 8.**

The authors say methods use the same test-time scaling budget, with \(X\in\{2,4\}\), but the methods spend it differently. Independent attempts start from scratch; AOrchestra-Parallel routes parallel workers through a main agent; DeLM shares verified context across parallel threads. The paper highlights DeLM’s 9.3-point Avg.@1 improvement over AOrchestra-Parallel with Gemini and its lower reported cost. The gain is smaller with Opus (Section 4.2, p. 8).

**Adverse result:** with Gemini, AOrchestra-Parallel has higher Avg.@1 than AOrchestra but lower Pass@2 and Pass@4. The authors suggest central coupling may reduce exploration diversity. DeLM’s gains are also described as smaller with the already-strong Opus model.

**Pointer:** Table 1 gives the two-model SWE comparison, all three success metrics, and cost/task. It is the main quantitative evidence for test-time scaling and cost claims.
[REGION: page=8, bbox=80,113,453,887]

### LongBench-v2 Multi-Doc QA

The paper evaluates **125 samples**: Financial 15, Government 23, Multi-News 23, Legal 14, Academic 50. It reports mean ± standard deviation across **three independent runs**. Models are GPT-5.4, Claude Sonnet 4.6, Gemini 3 Flash, and DeepSeek-V4-Pro (Sections 4.1 and 4.3; Table 2, pp. 7, 10–11).

| Model | Base | Claude Code | ReadAgent | DeLM |
|---|---:|---:|---:|---:|
| GPT-5.4 | 53.9 ± 4.9 | 54.4 ± 3.1 | 53.0 ± 3.3 | **60.1 ± 1.2** |
| Claude Sonnet 4.6 | 53.3 ± 1.9 | 51.7 ± 2.4 | 54.5 ± 3.8 | **59.8 ± 1.5** |
| Gemini 3 Flash | 57.1 ± 3.3 | 49.5 ± 2.2 | 54.9 ± 1.1 | **61.5 ± 0.6** |
| DeepSeek-V4-Pro | 63.9 ± 1.3 | 58.0 ± 0.9 | 46.8 ± 1.8 | **67.5 ± 1.2** |

The full table also provides each method’s domain-specific scores. The authors report DeLM’s gain over the strongest baseline for each model as **5.7, 5.3, 4.4, and 3.6 percentage points**, respectively. These are accuracy results; the paper does **not** give a matched cost comparison for these LongBench methods in Table 2.

**Null/robustness findings:** the GPT-5.4 average is 60.1% with the default setup, 58.3% at 50-token gists, and 60.3% at 150-token gists; different gist summarizers yield 60.1%, 60.4%, and 59.9%. The paper therefore finds little benefit from extending gists beyond 100 tokens or using the more costly summarizers. Some individual domain cells are not best for DeLM—for example, GPT-5.4 Academic is 56.0% for DeLM versus 60.7% for Claude Code; Gemini Legal is tied at 71.4% between Base and DeLM (Table 2, p. 11; Figure 4, p. 12).

**Pointer:** Table 2 reports the five domain scores and average for each method and model. It also shows that DeLM’s average lead does not mean it wins every model–domain cell.
[REGION: page=11, bbox=80,91,615,910]

**Pointer:** Figure 4 compares the verification and hierarchical-summary ablations, gist lengths, and summarizers. The clearest result is the drop from 60.1% to 55.2% without verification and to 57.7% without hierarchical summaries; gist length and summarizer choice have much smaller effects.
[REGION: page=12, bbox=72,89,354,912]

### OOLONG and the RLM hybrid

Section 5 uses **GPT-5 with medium reasoning**; RLM uses GPT-5-mini for subcalls and recursion depth 1. The paper does not state the OOLONG sample population in the supplied text.

| Benchmark | Method | Accuracy | Cost/task |
|---|---|---:|---:|
| OOLONG | RLM | 56.0% | $0.43 |
|  | DeLM | 53.3% | $0.47 |
|  | **DeLM+RLM** | **64.0%** | **$0.40** |
| LongBench-v2 Multi-Doc QA | RLM | 55.8% | $0.29 |
|  | DeLM | 57.9% | $0.30 |
|  | **DeLM+RLM** | **60.3%** | **$0.24** |

**Adverse result:** vanilla DeLM loses to RLM on OOLONG in both accuracy and cost. The paper attributes this to OOLONG’s exact row-level counting, filtering, comparison, and tie handling, where code-mediated execution is useful. The hybrid is best on both reported accuracy and cost in this comparison (Section 5; Table 3, p. 14).

**Pointer:** Table 3 contrasts RLM, DeLM, and the hybrid on OOLONG and LongBench-v2, reporting both accuracy and cost/task. It is the paper’s direct evidence for complementarity with a programmatic reasoner.
[REGION: page=14, bbox=72,477,352,912]

## What is and is not a matched comparison

**What the paper does say:** for SWE-bench, methods are compared under the authors’ stated test-time scaling budget based on \(X=2\) or \(4\) attempts. DeLM and AOrchestra use the same agent harness, while AOrchestra-Parallel is the centralized parallel variant. The paper also gives costs per task. For the OOLONG/RLM experiment, it reports accuracy and cost per task.

**What it does not establish:** the supplied paper does not report a controlled match across **total model calls, total generated and input tokens, tool calls, effective context exposure, wall-clock time, or hardware**. Nor does it report a **single-GPU serialized-inference** experiment. LongBench Table 2 reports accuracy but not costs. SWE’s “same test-time scaling budget” is not accompanied by a detailed call/token accounting that would establish equality across every resource named in the question. The reported dollar costs are useful, but do not by themselves demonstrate matched calls, tools, context, and hardware. The paper also does not specify the hardware used.

So the results support the paper’s measured comparisons, but **do not isolate decentralization as the cause under the stricter resource-matching conditions in the question**. In particular, the paper does not compare a centralized system that uses the same shared-state policy, admission gate, queue semantics, and worker budget.

## Novelty-disconfirmation assessment

**Could a capable centralized multi-worker system implement the same policy?**
Yes, as a matter of implementation. A centralized service could maintain the queue and shared store, let workers read snapshots and submit updates, and apply the same verification/admission rules. Such a system might remain *centrally implemented* while reproducing the same worker-visible policy. If “centralized” means a main LLM agent must decide every assignment and merge/rewrite every result, then it is not the same policy; if it means a coordinator or service manages shared infrastructure while workers operate against shared state, it can be. The paper compares DeLM to centralized orchestration and AOrchestra-Parallel, but not to this closest centralized shared-state implementation.

**What proposed novelty does the paper already invalidate?**
A broad claim to be the first to use **equal-rank LLM workers on a task queue, coordinating through shared state, with verified shared updates**, particularly when attached to an RLM-style programmatic reasoner, is not novel over this paper’s description. Section 5 explicitly describes equally ranked RLM instances, a task queue, shared context, and verification; Section 3 and the appendices provide the general mechanism. The paper also discusses related blackboard systems, so an unqualified “agents share a board” claim would need an even more specific distinction (Section 6, pp. 14–16).

**What remains open, without overclaiming:** the paper concretely supports a potentially useful direction—**adding shared, verified coordination to programmatic reasoning systems**—through the DeLM+RLM gains on both reported benchmarks. But it does not show that this works better under serialized one-GPU execution, with stateful tools as the central test setting, or against a centralized system implementing the same policy. Those are plausible follow-on evaluation targets, not results established by this paper.

The authors’ stated future directions are lighter-weight verification, adaptive splitting/merging/termination of subtasks, and model-tailored prompts; they also point to automated research workflows as a possible application (Section 7, p. 16). The paper does not empirically validate the automated-research application, and it does not make a hardware-specific claim that would settle the one-GPU question.

---

[Xu26g]:
## Audit verdict

**The paper does not study the exact system in your question.** It studies whether a *homogeneous* multi-agent workflow—agents share one base LLM but have different prompts/roles—can be run by one LLM instance through sequential turns, and whether that execution can reuse a KV cache. It does **not** test an equal-rank agent team, a stateful shared-tool coordination policy, or a controlled comparison on a specified single GPU with matched calls, tokens, tools, and context.

So the paper is relevant to, but does not by itself settle, a novelty claim about **serialized execution of an equal-rank workflow on stateful tools**. It does challenge a narrower novelty claim: that sequentially having one LLM enact the roles of a *homogeneous* workflow is itself a new execution idea, or that separate model instances are inherently required to reproduce such a workflow.

## What the paper’s workflow and simulator actually do

**As described in the paper:** A workflow is a directed graph \(G=(N,E)\) (Preliminary, §2, PDF pp. 2–4). Each agent is \((b_i,p_i,\tau_i)\): a base model, role/system prompt, and tool set. The graph’s edges encode communication and control flow, including conditional routing and loops.

At each step, the workflow’s routing policy selects an agent and possible tool action from the prior history. The selected agent’s base model is queried using its prompt and the visible history; tool results are appended, and execution continues according to the graph. In the single-LLM implementation (§§3.1–3.2, PDF pp. 4–5), one conversation state is maintained: it starts with the task and global instructions, role delimiters are inserted, the next role prompt is appended to the existing history (the paper says it is effectively treated as a user message), the same base model is called, tools are run if needed, and their outputs are added to the history.

The proposed efficiency mechanism is **shared KV-cache reuse across turns**, not a new tool-state protocol. The authors’ formal simulation proposition (§3.1) assumes deterministic tool side-effects given inputs, routing based only on visible history and tool outputs, and deterministic decoding or shared randomness. Under these assumptions they claim the single-agent simulator and separate instances induce the same transcript distribution. The paper also suggests optional context compaction, provided routing decisions are preserved.

**Coordinator or judge:** The runtime workflow has graph-encoded routing/control logic; the paper does not posit a separate central LLM planner or judge as a necessary runtime component. OneFlow does use a **Creative Designer** and **Critical Reviewer**, but these are *design-time meta-LLMs*: they modify and evaluate candidate workflow code during MCTS search. The reviewer is not described as a judge that centrally adjudicates each task at runtime (§3.3; Appendix A.2–A.3).

**Stateful tools and equal rank:** Tools are part of the formal setup, and TravelPlanner is a tool-use benchmark. But the paper does not define or experimentally isolate a shared, evolving stateful-tool environment, nor compare equal-rank agents against a centralized controller. Its agents are differentiated by prompts and graph positions; “equal-rank” is not an evaluated property.

## What is—and is not—matched in the comparisons

The paper does compare a workflow’s ordinary multi-agent execution with a **single-agent execution of that workflow**. That makes the same workflow design the intended object of comparison. But the evidence is **not** a fully controlled comparison under matched total calls, tokens, tools, context, and hardware:

- The paper does not report a budget-matched experiment that fixes all of those quantities across execution modes. In particular, it does not report a matched-call or matched-token protocol as the basis for the main performance comparisons.
- Closed-model experiments use GPT-4o-mini via APIs. For the single-agent KV-cache cost estimates, the paper says it **simulates ideal KV-cache costs** from final conversation states and tokenization, rather than measuring actual API-side cache reuse (§4.1, PDF p. 7).
- The open-weight Qwen-3 8B experiment uses vLLM with KV cache enabled and reports latency/throughput, but the paper does not specify the GPU model/count or establish a hardware-matched multi-worker comparison (§4.2.4, PDF p. 9; Table 4).
- A single-agent turn sequence and multiple stateless calls can differ in how much history is presented, how input tokens accumulate, and whether cache reuse is available. The paper reports some of these differences; it does not hold them all constant.

Thus, the results support the narrower empirical claim that these particular single-agent executions often retain performance and can reduce reported/estimated cost. They do **not** establish that centralized and equal-rank systems have equivalent behavior under a common, fully matched stateful-tool and hardware budget.

## Benchmarks, models, and reported results

The public-benchmark test populations are HumanEval **131**, MBPP **341**, MATH **486**, GSM8K **1,055**, HotpotQA **800**, DROP **800**, and TravelPlanner **180** (Appendix A.7, PDF p. 21). Shopping-MMLU uses **10** selected shopping questions, chosen from 33 because Claude 3.5 Sonnet scored below 80% on them. The experiments generally report means over three runs. OneFlow’s workflow search uses 20 optimization rounds; the default executor is GPT-4o-mini, with Claude-4.0-Sonnet as optimizer. Additional executor results use Claude-3.5-Haiku and Qwen-3 8B (§4.1, PDF p. 7).

For Table 1, the task metrics are pass@1 for code, solve rate for math, and F1 for QA; columns below are HumanEval / MBPP / GSM8K / MATH / HotpotQA / DROP:

| Method (GPT-4o-mini executor) | Results |
|---|---|
| AFlow, multiple-agent execution | 90.1 / 78.8 / 93.6 / 55.6 / 72.1 / 83.1 |
| OneFlow, multiple-agent execution | 91.6 / 81.1 / 93.0 / 53.4 / 73.5 / 81.1 |
| AFlow, single-agent execution | 91.1 / 78.8 / 92.9 / 53.8 / 68.4 / 81.1 |
| OneFlow, single-agent execution | 92.1 / 81.4 / 93.3 / 54.1 / 73.5 / 81.7 |

These values are percentages; Table 1 gives standard deviations as well. The authors characterize single-agent execution as matching or slightly exceeding its workflow counterpart overall, but that is not true on every task—for example, AFlow single-agent execution has HotpotQA F1 **68.4**, versus **72.1** for AFlow multiple-agent execution. (Table 1, §4.2.1, PDF p. 7.)

Table 2 reports inference cost in USD, in the same dataset order:

| Method | Costs |
|---|---|
| AFlow, multiple-agent execution | 0.198 / 0.393 / 1.134 / 2.343 / 1.438 / 0.771 |
| OneFlow, multiple-agent execution | 0.026 / 0.070 / 0.623 / 0.819 / 0.278 / 0.322 |
| AFlow, single-agent execution | 0.198 / 0.283 / 0.697 / 2.039 / 0.530 / 0.345 |
| OneFlow, single-agent execution | 0.020 / 0.063 / 0.387 / 0.677 / 0.278 / 0.284 |

These are the paper’s costs, not evidence of a matched hardware or token-budget comparison. For example, OneFlow single-agent execution reports the same HotpotQA cost as OneFlow multiple-agent execution (0.278), while its MATH cost is lower (0.677 vs. 0.819). (§4.2.2, PDF p. 8.)

Table 1 compares accuracy/F1/solve rate for the two execution modes across six public benchmarks; its key finding is close results, but not uniform equality—AFlow’s single-agent HotpotQA score is lower.
[REGION: page=7, bbox=669,155,938,845]

Table 2 reports USD cost for the same six datasets and execution modes; it is relevant to the efficiency claim, with several lower single-agent costs, but some equal costs and no matched-budget guarantee.
[REGION: page=8, bbox=284,155,473,845]

### Heterogeneous baseline

Table 3 compares executors and includes an AFlow heterogeneous workflow using GPT-4o-mini and Claude-3.5-Haiku. Its scores, in the same dataset order, are **87.0 / 80.0 / 93.6 / 55.7 / 75.1 / 85.5**. For comparison, the homogeneous OneFlow rows are:

- GPT-4o-mini: **91.6 / 81.1 / 93.0 / 53.4 / 73.5 / 81.1**
- Claude-3.5-Haiku: **91.6 / 84.4 / 93.0 / 51.3 / 74.7 / 87.5**

The heterogeneous workflow does not uniformly beat the homogeneous alternatives. It does, however, exceed the listed homogeneous results on MATH (55.7) and HotpotQA (75.1), so “largely bounded” should not be read as a strict per-benchmark upper bound (§4.2.3, PDF pp. 8–9). The paper’s central limitation is that a single-LLM implementation cannot share KV cache across different base models.

Table 3 contains GPT-4o-mini, Claude-3.5-Haiku, and heterogeneous AFlow results; it matters because heterogeneity is the relevant exception to the single-model cache-sharing argument.
[REGION: page=8, bbox=576,155,820,845]

### Open-weight latency/throughput result

On HumanEval with Qwen-3 8B, Table 4 reports:

| Method | pass@1 | Avg latency (s) | Throughput (samples/s) | Avg input tokens | Avg output tokens |
|---|---:|---:|---:|---:|---:|
| AFlow, multiple stateless API calls | 86.8% | 54.98 | 0.17 | 2,302 | 1,753 |
| AFlow, single-agent execution | 90.5% | 53.53 | 0.18 | 3,269 | 1,739 |
| OneFlow, multiple stateless API calls | 87.0% | 4.31 | 2.47 | 920 | 148 |
| OneFlow, single-agent execution | 87.4% | 4.83 | 1.70 | 1,288 | 159 |

This is useful evidence for cache-enabled open-weight execution, but it also contains an adverse efficiency result: **OneFlow single-agent execution is slower and has lower throughput** than its multiple-stateless-call counterpart, while using more input tokens. Its pass@1 is similar (87.4% vs. 87.0%). The AFlow single-agent row is faster by a small amount and has slightly higher throughput than AFlow multiple calls. The authors attribute increased input tokens in multi-turn histories to accumulated context and note longer Qwen responses as an offset to efficiency gains (§4.2.4, PDF p. 9).

Table 4 reports Qwen-3 8B HumanEval score, latency, throughput, and token counts; it shows that single-agent execution retains performance, but also that OneFlow’s measured latency/throughput do not improve.
[REGION: page=9, bbox=285,155,443,845]

### Additional benchmark results

For TravelPlanner, the authors report that single-agent execution matches the task success rate of its corresponding homogeneous workflow while lowering inference cost; the plotted values show OneFlow near 60% success at substantially lower cost than AFlow. The figure is a Pareto plot, not a matched-call experiment (§4.2.5, PDF pp. 9–10).
[REGION: page=10, bbox=88,155,443,845]

For Shopping-MMLU, Table 7 gives OneFlow accuracy across 10 tasks as **0.678, 0.777, 0.775, 0.569, 0.756, 0.567, 0.756, 0.783, 0.609, 0.718**. AFlow scores **0.638, 0.752, 0.769, 0.521, 0.736, 0.530, 0.761, 0.713, 0.550, 0.698**. OneFlow is higher on nine of the ten tasks, with Brand lower (0.756 vs. 0.761). Table 8 reports lower OneFlow costs than AFlow for most tasks, but Brand is an exception (0.32 vs. 0.23 USD). These tables evaluate OneFlow against baselines; they are **not** a direct equal-rank or single-agent-versus-multi-agent test (Appendix A.4, PDF p. 16).

Table 7 reports accuracy for the 10 selected Shopping-MMLU tasks, including the Brand exception to OneFlow’s generally higher scores.
[REGION: page=16, bbox=147,155,380,845]

Table 8 reports USD costs on those tasks; OneFlow is usually cheaper than AFlow, though not on Brand.
[REGION: page=16, bbox=362,155,519,845]

## Central qualifications, limitations, and disconfirmation

**Stated by the paper:** The simulation result is conditional on assumptions about determinism, visible-history routing, and shared model behavior. The paper says cache savings are expected when homogeneous agents have overlapping context; it also acknowledges that heterogeneous agents cannot share KV states. Its API-based GPT-4o-mini cache cost is theoretical, while the Qwen experiment supplies measured latency/throughput. The paper’s pilot heterogeneous workflows are automatically generated and “not perfectly optimized.” The conclusion presents better end-to-end single-agent execution and principled heterogeneous composition as future directions.

**Audit implications (my inference):**

1. A capable centralized controller with multiple workers **could implement the same graph policy in principle** if it preserves the same prompts, history, routing, tool ordering/results, and decoding conditions. That is a consequence of the policy being graph- and history-defined; it is not an experiment in this paper about equal-rank workers. If tools have hidden mutable state or nondeterministic side effects, the paper’s stated equivalence assumptions may not hold unless that state and ordering are handled consistently.
2. The paper does **not** invalidate novelty that specifically depends on equal-rank coordination, stateful shared-tool semantics, or a measured single-GPU serialization protocol. It does invalidate—or at least makes insufficiently novel on its own—a proposed contribution whose core is simply: “one same-base-model agent can sequentially take different workflow roles, preserve their conversation history, and exploit shared KV cache rather than running separate homogeneous model instances.”
3. The concrete unsolved opportunity the paper supports is **effective heterogeneous composition**: using models with different strengths/costs while managing coordination cost and the absence of shared KV cache. It also identifies training a single agent to execute complex workflows end-to-end as a direction, but provides no such training result.

Overall, this is a strong baseline and disconfirmation for **homogeneous sequential role simulation**. It is not a direct prior demonstration of an equal-rank, stateful-tool, serialized-on-one-GPU system under the matched resource constraints in the question.

---

[Kha26c]:
## Bottom line: the proposed setup is not the setup this paper studies

**Paper facts.** CooperBench evaluates two coding agents working on related features from the same repository state, in **separate workspaces**, with optional natural-language messaging and asynchronous tool use. It does **not** describe equal-rank agents using stateful tools in serialized inference on one GPU. Nor does it report a comparison matched on total calls, tokens, tool access, context, and hardware.

**Audit consequence.** The paper is relevant evidence about coordination failures in one particular peer-agent coding setup. It cannot by itself establish the outcome of a single-GPU, serialized, centrally managed multi-worker system—or rule out such a system as a policy.

## What the agents actually do

In §2.1 and §3 (PDF pp. 4, 6), a task pairs two compatible-but-potentially-conflicting features from a feature pool. Each agent receives **only its own feature** and starts from the same repository state. The agents work in isolated Docker-based environments; each has local file/terminal tools and, in the Coop condition, a communication tool. They can act asynchronously rather than taking synchronized turns. A sent message is immediately available to the recipient in that agent’s next prompt. The stated action cap is 100 actions per agent.

This is a description of a flexible interaction protocol, not a step-by-step coordination algorithm. Agents may decide what to say, what to inspect or edit, and when to act. The paper does not describe a shared live code state or a central controller that assigns subproblems, reconciles plans during work, or directs turns. An “Implementation Plan” field appears in the prompt reproduced in Appendix D (PDF p. 26), but the paper does not describe a central planner that produces or manages those plans.

After the agents finish, their patches are merged and evaluated (§2.2, PDF pp. 4–5). Standard merging is attempted; a small learned model can resolve trivial textual conflicts if needed. The merged repository is then tested against both features’ tests. That resolver is **post-run merge infrastructure**, not a runtime teammate or judge. GPT-5 is also used as an LLM judge for large-scale failure-symptom annotation (§6.1); that is analysis of trajectories, not a runtime coordination role.

## What is—and is not—matched

The central comparison is **Solo versus Coop**: one agent is assigned both features in Solo; two agents each receive one feature in Coop (§4). This holds the **task workload** broadly comparable, but it is not a matched-compute experiment.

- **Total calls/actions:** The paper gives a cap of 100 actions per agent, not a total-call-matched budget. Two agents can therefore have more combined action capacity than one agent.
- **Tokens/context:** No token-matched or context-matched comparison is reported.
- **Tools:** Agents use local computer tools in both settings; Coop additionally has a communication channel, which is removed in the “no comm” ablation. The paper does not establish a fully tool-matched comparison across all conditions.
- **Hardware/inference:** Agents run in cloud virtual machines with isolated workspaces. The models are served through different arrangements—Qwen via vLLM, GPT-5 and MiniMax through their APIs, and Claude through GCP (§3, PDF p. 7). The paper does not report serialized inference on one GPU or a hardware-matched study.

So, **none** of the four-way match—total calls, tokens, tools, context, and hardware—is demonstrated. What is genuinely compared is task-level Solo versus two-agent performance in the authors’ framework, plus an ablation of whether those two agents can message each other.

## Benchmark, models, and results

The benchmark contains 652 feature-pair tasks across 12 repositories and four languages. Table 3 reports 34 PRs, 199 features, and 652 task pairs; Appendix A.2 says the features are grouped into 52 task sets. The paper reports that 77.3% of tasks have overlapping/conflicting gold solutions despite being jointly implementable (§2.1, PDF p. 4). The five evaluated models are GPT-5, Claude Sonnet 4.5, MiniMax-M2, Qwen3-Coder-30B-A3B-Instruct, and Qwen3-30B-A3B-Instruct-2507 (§3, PDF p. 7).

The headline result is lower success in Coop than Solo. Figure 4 reports approximate Solo/Coop rates of **48%/28% for GPT-5, 47%/26% for Claude, 36%/14% for MiniMax, 22%/13% for Qwen Coder, and 6%/5% for Qwen**. The authors call this the “coordination gap”; they say it reaches about 50% for the leading models (§4). The abstract’s “around 30% lower” and the introduction’s “around 50% lower” summarize results differently; the figure’s model-specific rates are the more precise reference.

Figure 4 compares Solo and Coop success by model and plots the gap against task difficulty; the gap is largest on middle-difficulty tasks, not the easiest or hardest ones.
[REGION: page=7, bbox=92,83,456,919]

Appendix C reports **AUC retention**—the share of Solo success-curve AUC retained in Coop—as 0.64 for GPT-5, 0.60 for Claude, 0.46 for MiniMax, 0.63 for Qwen Coder, and 0.68 for Qwen; pooled retention is 0.59, corresponding to 41% of Solo capability lost (Table 5, PDF p. 25; discussion and Figure 7, PDF p. 24). This metric is difficulty-stratified and is distinct from the raw success rates above.

Table 3 gives the repository, language, feature, PR, and task-pair distribution; it totals 12 repositories, 34 PRs, 199 features, and 652 task pairs.
[REGION: page=21, bbox=526,83,900,917]

## Communication: useful for one failure mode, not enough for success

The communication ablation is an important adverse/null result: **the paper reports no statistically significant Coop-success improvement from making communication available** (§5, PDF pp. 8–9). Communication does reduce naïve merge conflicts for several models, but avoiding textual conflicts is not equivalent to implementing both features correctly. Agents spend up to 20% of execution events communicating (Figure 5).

The paper’s more detailed merge table shows how the apparent benefit changes with merge handling. Table 6 reports final merge success after the listed merge stages, not the same metric as task success after both test suites. The communication effect in its final column is near zero or negative for most models: average **−0.5 percentage points**; GPT-5 −0.1, Claude −1.4, MiniMax −0.9, Qwen Coder −1.4, and Qwen +1.2 (Appendix E, PDF p. 27). The table supports the authors’ point that communication’s reduction in naïve conflicts does not translate into a reliable end-to-end advantage.

Figure 5 separates success rate, conflict rate, and communication overhead: messaging lowers conflicts, but the success-rate bars do not show a statistically significant improvement.
[REGION: page=8, bbox=92,83,397,917]

Other communication findings (§5, PDF p. 9): successful conflict-avoiding trajectories have a higher Plan:Question ratio (2.04 versus 1.31); a first-turn plan is associated with a lower conflict rate (29.4% versus 51.5%); and successful trajectories mention more line numbers and file paths. These are reported associations with avoiding conflicts, not evidence that those behaviors alone improve overall task success.

Figure 6 breaks down detected communication errors—including repetition, unresponsiveness, and hallucination—by model.
[REGION: page=10, bbox=89,83,303,916]

## Failure analysis and adverse findings

The paper distinguishes **observable symptoms** from manually inferred causes:

- Across failed Coop trajectories, Table 1’s most frequent symptoms are work overlap (**33.2%**) and divergent architecture (**29.7%**), followed by repetition (**14.7%**) and unresponsiveness (**8.7%**) (§6.1, PDF p. 11).
- In a manual review of **50 failed traces**, Table 2 assigns causes as expectation failures (**42%**), commitment failures (**32%**), and communication failures (**26%**) (§6.2, PDF p. 12). These are the authors’ categories from that reviewed sample, not a directly measured rate for every possible agent workflow.

Table 1 lists the failure symptoms and their reported percentages; the dominant categories are duplicate/overlapping work and incompatible designs even when the merge is clean.
[REGION: page=11, bbox=85,84,513,915]

Table 2 summarizes the three inferred capability gaps. The percentages come from the paper’s manual review of 50 failed traces.
[REGION: page=12, bbox=81,83,369,919]

There are further negative findings. In a small experiment over 46 tasks from three task sets, success decreases as the number of cooperating agents rises: **68.6% with two, 46.5% with three, and 30.0% with four** (§4, PDF p. 8). The paper says prompt optimization brought only marginal improvements (§6.3, PDF p. 13; Appendix D documents prompt iteration). These results argue against assuming that more agents, more communication, or prompt wording alone will solve the reported problem.

## Centralized multi-worker system: what can be concluded?

**Paper fact:** CooperBench does not test a central planner, central judge, shared workspace, serialized single-GPU execution, or a centralized multi-worker system. It therefore does not compare that design against its peer-agent setup.

**Inference:** A capable centralized system could plausibly implement the same basic *work policy*—assign two features to workers, relay or structure messages, maintain a shared representation of plans/commitments, then integrate and test their changes. But adding a central planner, shared state, or judge changes the information and control available to the workers; it is not the same condition the paper evaluates. Whether it would outperform the tested setup, particularly under a fixed total compute budget, remains an empirical question.

## Novelty-disconfirmation: what this paper does and does not undermine

**Supported opportunity, stated by the authors:** improve coordination under partial observability, especially reliable modeling of partner state, verifiable commitments, cross-branch integration reasoning, and semantic agreement about what to implement—not merely where to edit (§6.3, PDF pp. 12–13; §5 and Appendix I, PDF pp. 9, 31–33). They also propose lightweight mechanisms such as shared signatures, insertion-point contracts, and integration checks (§6.3, PDF p. 13). These are concrete directions motivated by the observed failures, but the paper does not demonstrate that any one of them solves the problem.

**What a broad novelty claim would need to reckon with:** claims that peer-agent coding collaboration is automatically beneficial, that adding a communication channel is enough to improve success, or that this kind of isolated-workspace coordination has not been benchmarked are in tension with CooperBench’s results and stated benchmark contribution. The paper explicitly presents CooperBench as a benchmark for cooperative coding with partially overlapping features, isolated workspaces, and natural-language coordination (§2, pp. 3–6; §7, pp. 14–15).

**What cannot be declared invalidated from this paper alone:** no specific proposed method was supplied in the question, and the paper does not test the matched-budget, serialized single-GPU centralized workflow described there. I therefore cannot identify a particular novelty claim as disproven. The defensible conclusion is narrower: CooperBench is prior evidence that *the tested free-form two-agent workflow* has substantial coordination costs, and that communication alone does not reliably remove them.

---

[Kim25b]:
## Bottom line

**Kim et al. already test several broad components of the proposed workflow:** equal-model multi-agent configurations, peer-to-peer debate, agent interaction with benchmark tools, and state-dependent planning in PlanCraft. So the paper would undercut a novelty claim based only on *“equal-rank LLM agents collaborate on tool-using tasks”* or *“decentralized agents can help on agentic benchmarks.”*

**It does not, however, establish that it tested the exact workflow you describe.** The paper does not specify serialized inference on one GPU, a particular turn-taking/action-arbitration policy for a shared mutable tool state, or matched total LLM calls. Its descriptions of messages, state synchronization, and scheduling are too abstract to identify its implementation with that specific policy.

## What algorithm and coordination mechanism does the paper describe?

The paper formalizes an agent system as agents, a shared environment, a communication topology, and an orchestration policy (Section 3.1, pp. 6–8). Agents act in an iterative action–observation loop and maintain histories; the formalism says agents operate in a shared environment. It does **not** give a detailed protocol for resolving simultaneous or conflicting tool actions, assigning turns, or synchronizing mutable state.

Its tested architectures are:

- **Independent:** Three agents run without cross-communication; an aggregator concatenates their outputs (“synthesis only”), with no analytical comparison, cross-validation, or majority vote.
- **Centralized:** An orchestrator coordinates three sub-agents, decomposes work, and synthesizes/checks their outputs. This is the architecture with a central coordinator; the paper attributes some error checking to the orchestrator.
- **Decentralized:** Three agents communicate peer-to-peer in debate rounds, with consensus/majority-voting language used in the architecture description. No central orchestrator is part of the stated topology.
- **Hybrid:** An orchestrator plus limited peer communication.

The implementation appendix gives the principal settings: SAS has up to 10 iterations; Independent uses 3 agents; Centralized uses 3 sub-agents plus 1 orchestrator, up to 5 orchestration rounds and 3 iterations per agent per round; Decentralized uses 3 agents and 3 debate rounds, with 3 iterations per round (Appendix E.2, p. 36). It does not provide a precise message schema or an executable action-selection algorithm.

**Stateful tools:** PlanCraft is explicitly state-dependent: a crafting action changes inventory, and later actions depend on that state. The paper uses this to explain why multi-agent decomposition can hurt. But it does not establish that its decentralized agents take turns mutating one shared live environment under a specified serial scheduler. Nor does it describe a central “judge” for the decentralized policy. There is an orchestrator in Centralized and Hybrid; Independent has an output aggregator; Decentralized is described as peer debate/consensus.

The paper’s PlanCraft example contrasts a short single-agent recipe lookup → move item → craft sequence with a centralized decomposition into recipe research, inventory check, and execution. It argues that this decomposition can waste tokens when the task is inherently sequential (Section 4.2, p. 13).

## What was actually matched—and what was not?

The authors say they controlled prompts, tool interfaces, and computational budgets, and matched total reasoning tokens across SAS and MAS; Section 4.4 reports a mean of **4,800 reasoning tokens per trial** (pp. 12, 19). They also say the systems were given the same tool-call access and used consistent context-window management/truncation policies (Sections 4.1 and Appendix E.4, pp. 12, 37).

That is **not the same as matching total LLM calls or turns**:

- Table 5 reports mean turns of **7.2 for SAS**, versus **11.4 Independent, 26.1 Decentralized, 27.7 Centralized, and 44.3 Hybrid**.
- The paper’s reported “overhead” is 0%, 58%, 263%, 285%, and 515%, respectively. These percentages track the increase in turns in Table 5; they should not be read as evidence that total calls were held equal.
- The paper says MAS receives a matched computational budget through parallel processing, with fewer iterations per agent and more reasoning rounds for SAS (Section 4.1, p. 12). It does **not** claim equal numbers of API/model invocations.
- The paper does not report a one-GPU or serialized-inference hardware condition. It therefore does not compare serialization on a single GPU against parallel execution.
- Context policies are described as consistent, but the paper does not demonstrate that per-agent context histories, communication compression, or state visibility were identical to those in a proposed serialized shared-state implementation.

**Audit conclusion:** The paper supports “matched token budget/tool access/prompting” as experimental controls. It does not support “matched total calls, tokens, tools, context, and hardware” as a joint comparison. In particular, total turns/calls and hardware were not matched or specified.

## Benchmarks, models, and reported outcomes

The four benchmark populations are listed in Appendix E.4 (p. 37): **Finance Agent: 50 instances; BrowseComp-Plus: 100; WorkBench: 100; PlanCraft: 100.** Table 5 reports 15,750 total instance runs across the configurations.

The nine main-study models span Intelligence Index 42–71 (Section 4.1, p. 12; Appendix A, Table 6, p. 32):

- OpenAI: GPT-5-nano, GPT-5-mini, GPT-5
- Google: Gemini 2.0 Flash, Gemini 2.5 Flash, Gemini 2.5 Pro
- Anthropic: Claude Sonnet 3.7, 4.0, 4.5

The reported benchmark-level MAS changes versus SAS are strongly task-dependent (Section 4.2, pp. 13–14; Figure 2, p. 11):

- **Finance Agent:** Centralized **+80.8%** (0.631 vs. SAS 0.349); Decentralized **+74.5%**; Hybrid **+73.1%**. Independent is reported as +57% in Figure 2.
- **BrowseComp-Plus:** Decentralized **+9.2%**; Centralized **+0.2%**. Independent performs poorly overall in Figure 2 (−35%).
- **PlanCraft:** all tested MAS variants degrade: Independent **−70.1%**, Centralized **−50.3%**, Decentralized **−41.5%**, Hybrid **−39.1%**.
- **Workbench:** small effects: Decentralized **+5.7%**; Centralized and Hybrid about **−1.2%**; Figure 2 reports a range from −11% to +6%.

Aggregated across the study, Table 5 (p. 20) reports success rates of **0.466 SAS, 0.370 Independent, 0.477 Decentralized, 0.463 Centralized, and 0.452 Hybrid**. Thus, the aggregate result is not “more agents reliably help”; the average masks large domain-specific gains and losses.

The paper’s scaling model has **cross-validated R² = 0.524** (Table 3, p. 19; Table 4, p. 20), and reports **87% architecture-selection accuracy on held-out configurations** (Section 4.3, p. 19). Its highlighted interactions include a negative efficiency × tool-count effect (β = −0.267, p < 0.001) and a negative single-agent-baseline × log(agent-count) effect (β = −0.404, p < 0.001); the authors interpret the latter as diminishing/negative MAS returns above an empirical single-agent baseline near 45% (pp. 17–19).

For out-of-sample model validation, GPT-5.2 is evaluated on **BrowseComp-Plus**, not a new benchmark domain. Table 7 (p. 32) reports MAE = **0.071**; Table 8 (p. 33) says four of five findings generalize, with Decentralized and Centralized tied at 0.48. The paper also notes a substantial SAS over-prediction and that architecture-selection accuracy does not carry over cleanly to this higher-capability model (pp. 33–34).

The figure below compares the SAS and four MAS variants across all four benchmarks. Its central result is that Finance Agent improves under every MAS variant, PlanCraft degrades under every variant, and the other two benchmarks have smaller or mixed effects.

[REGION: page=11, bbox=87,83,867,918]

The architecture table lays out the five topologies and their stated differences in calls, sequential depth, communication overhead, and coordination pattern. It is useful for comparing the paper’s named architectures, but it is not a detailed executable protocol for shared-state tool arbitration.

[REGION: page=10, bbox=218,84,525,916]

The coordination-metrics table gives the aggregate success, turns, overhead, efficiency, and error-amplification figures. In particular, it makes clear that the study matched token budgets while observing very different turn counts and overheads across architectures.

[REGION: page=20, bbox=547,82,798,882]

## Adverse and null findings; limitations relevant to novelty

The adverse results are material, not peripheral: **all MAS variants degrade PlanCraft**, and Independent is particularly poor on BrowseComp-Plus. Table 5 also shows much lower success per 1,000 tokens for MAS than SAS: 67.7 for SAS, compared with 42.4 Independent, 23.9 Decentralized, 21.5 Centralized, and 13.6 Hybrid (p. 20).

The paper’s error-amplification summary gives 17.2× for Independent versus 4.4× for Centralized (Section 4.3, pp. 17–18; Table 5, p. 20). But the paper also reports that, **after controlling for other coordination metrics**, the main effect of error amplification and its interaction with tool count are not statistically significant (p. 17; Table 4, p. 20). That qualification matters: the headline amplification figures are descriptive architecture-level differences, not evidence that error amplification independently explains the model’s performance differences.

The authors list limitations including only four benchmarks, no architecture-specific prompt optimization, limited exploration of larger teams, and unresolved costs of token consumption and latency (Section 5, pp. 24–25). They specifically identify tool-heavy tasks as a failure mode and suggest future work on **tool-access scheduling, capability-aware routing, hierarchical tool delegation, sparse communication, and early exits** (pp. 24–25). The paper also reports coordination failures, including higher failure rates for Hybrid, and discusses state synchronization errors as a MAS failure category (Section 4.4, p. 22).

A further scope limitation: although the paper says its model has no dataset-specific parameters and reports held-out-configuration prediction, the reported cross-validation is not a test on an entirely unseen benchmark domain. GPT-5.2 validation is on BrowseComp-Plus, a benchmark already in the study. So the paper’s prediction claims should not be read as a demonstrated evaluation on a new stateful-tool domain.

## Does this invalidate the proposed novelty?

**What it already disconfirms:** novelty claims at the level of “first equal-rank peer agents,” “first multi-agent debate on agentic/tool-using tasks,” “first to compare centralized and decentralized coordination,” or “first to show multi-agent systems can help on tool-using tasks” would be contradicted by the paper’s stated scope and experiments. The paper explicitly tests decentralized peer communication and benchmarked tool-using agents, and reports both positive and negative results.

**What it does not disconfirm:** a more specific contribution centered on **a defined serialized one-GPU policy for turn-taking among equal-rank agents acting on shared mutable tool state**. This paper does not specify or test that exact combination. The overlap is conceptual and architectural, not a demonstrated match to the same algorithm, state-handling rules, scheduling policy, or hardware setting.

**Could a capable centralized multi-worker system implement the same policy?** As an implementation possibility, yes: a central process could schedule equal-rank workers and relay peer messages while leaving task decisions to the workers. But if the central process decomposes work, chooses actions, or judges outputs, that changes the policy into something more like the paper’s Centralized architecture. The paper does not test whether such a centralized *broker* can faithfully reproduce a particular decentralized serialized policy. That is an inference about implementability, not a result established by Kim et al.

**Concrete opportunity supported by the paper:** evaluate and design coordination for tool-intensive, stateful workflows under constrained execution—especially explicit tool-access scheduling and state synchronization—while reporting call/turn, token, latency, and hardware costs. The paper’s PlanCraft degradation, tool-overhead interaction, and listed future-work directions support that as an open problem. A specific locking, transaction, or turn-allocation algorithm would be a proposed research direction; it is **not** something the paper already supplies or evaluates.

**Source:** Yubin Kim et al., “Towards a Science of Scaling Agent Systems,” arXiv:2512.08296v2, 17 Dec. 2025.

Region format: page is 1-indexed; bbox=top,left,bottom,right, normalized 0-1000 from top-left.
