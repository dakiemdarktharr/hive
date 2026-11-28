# Source-bound obligation pilot (development candidate)

**Status:** completed negative development probe; see the [48-episode report](HOTPOT_OBLIGATION_PILOT_REPORT.md). The peer and source-blind arms made identical source selections and final predictions on all eight cases, so this title/root router is retired as a research candidate. The [full-text audit](sources/undermind-postnegative-scope-2026-11-28.md) finds major overlap with Consilience, CAMA, Preregistered Belief Revision Contracts and RIRS. A receiver-bound witness check and iterative metadata routing both exist in prior work.

## Agent and workflow contract

```mermaid
flowchart LR
  Q[Question and public source catalog] --> P0[Peer 0]
  Q --> P1[Peer 1]
  Q --> P2[Peer 2]
  Q --> P3[Peer 3]
  P0 <-->|obligation / bounded witness| P1
  P0 <-->|obligation / bounded witness| P2
  P0 <-->|obligation / bounded witness| P3
  P1 <-->|same protocol when receiver| P2
  P1 <-->|same protocol when receiver| P3
  P2 <-->|same protocol when receiver| P3
```

All four peers use one class, model, source-retrieval and verification functions. A deterministic hash of the task ID chooses the receiving peer for that task; it conveys no higher rank or permanent judge role. Each peer holds 2–3 of the ten HotpotQA distractor paragraphs, assigned by a hash of task ID and title without reading support labels. The current Colab implementation simulates these logical peers serially on one T4, so it does not test network partitions, physical distribution or parallel HA.

Each peer has a private source store, a title/root catalog, a local answer state and a message interface. The receiving peer emits an obligation bound to its task ID, question, current answer, requested missing subquestion and known source-root digests. Another peer returns at most three verbatim indexed sentences from a selected paragraph. The receiver checks the task/recipient binding, sender, root, cited indices and exact bytes. A changed answer is admitted only if it cites a newly admitted external span. This guard **does not check semantic entailment or source truth**. A recorded root digest detects identical paragraph copies; it does not establish that two different reports are statistically independent.

The initial routing probe scores unseen catalog titles by token overlap with the question and the receiver's missing subquestion, adds a fixed small bonus for an unseen root, and slightly penalizes long sources. The source-blind control omits the root novelty rule. This heuristic is simple and overlaps established retrieval techniques. It is intended to test whether the experimental environment exposes a useful source-acquisition signal, not to serve as the final algorithm.

## Frozen pilot and controls

The [pilot config](../configs/hotpot-obligation-pilot.json) selects eight HotpotQA **training** examples from 90,447 using a fixed offset seed, then runs all six arms on each: `no_message`, `self_reflect`, `source_blind`, `peer_obligation`, `full_info`, and `full_info_reflect`. Source and schedule hashes, all raw errors and prompts, model revision and GPU metadata must be retained. Gold answers and support spans are stored separately and loaded only after the 48 raw predictions have been written. The author [dataset card](https://huggingface.co/datasets/hotpotqa/hotpot_qa) and [original benchmark site](https://hotpotqa.github.io/index.html) describe the ten-paragraph distractor setting. The pinned Hugging Face Parquet revision is `1908d6afbbead072334abe2965f91bd2709910ab`.

Both peer arms and self-reflection use the same local initial prompt, model, decoding schema, two-call cap and token ceiling. The two full-information arms see all ten paragraphs and are strong centralized references; the second receives an extra model call. `full_info` is an upper-access control, not cost-matched to a single local peer. A central process executing the exact peer-obligation policy should give the same decisions and is an implementation-equivalence check, not a weaker baseline. Before paper confirmation, a capable centralized HA system must receive the same shared source infrastructure and policy improvements.

Pilot metrics: answer exact match/F1, supporting-fact exact match/F1, joint scores, initial-to-final beneficial/harmful change, gold supporting-title coverage by admitted witnesses, errors, rejected witnesses, model calls, tokens and inference time. Eight training cases constitute one development run, so no confidence interval or IJCAI competitiveness claim follows. Cases with all needed evidence local, missing metadata, copied roots or misleading witnesses remain in the denominator; constructed perturbations must be reported separately from original HotpotQA.

The pilot is discarded as an algorithm candidate if it cannot improve over source-blind routing and same-compute reflection while preserving ordinary cases. The numeric thresholds in the config are **triage thresholds only**, not a paper-ready statistical gate. If the pilot exposes a real signal, the next version must replace title overlap with a decision-contingent fact/holder/cost rule that is distinguishable from Consilience, CAMA, PBRC, RIRS and ReAgent; use repeated runs, stronger adaptive central baselines, adverse variants and untouched validation data. If it does not, record the failure and change mechanism rather than extending a weak result into a manuscript.
