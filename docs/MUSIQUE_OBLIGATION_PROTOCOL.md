# MuSiQue obligation protocol: development design, 29 November 2026

**Status:** historical candidate, vetoed as an IJCAI method claim after the [29 November prior-art audit](MUSIQUE_NOVELTY_VETO_2026-11-29.md). The first hosted release prepared data and measured retrieval only. No LLM peer protocol or confirmation run has been executed. [MuSiQue's official repository](https://github.com/StonyBrookNLP/musique) supplies paragraph support, answerability and an evaluator. Its unanswerable contrasts are constructed by removing support, so they test missing evidence rather than natural contradiction ([paper](https://arxiv.org/html/2108.00573)).

**Mechanism correction:** the [first bridge-offer screen](MUSIQUE_BRIDGE_SCREEN_DEV_REPORT.md) improved on static BM25 but lost to matched central adaptive (96 versus 108 answerable complete-support cases at β=1 and six surfaced paragraphs). Entity-term routing fails the promotion gate. Certify, ExecutionRAG and CROWN-QA also cover the core obligation, closure and negative-evidence ideas. The design below is retained for audit, not scheduled for an LLM pilot.

## Scientific question

Can equal-rank source holders spend a fixed reread budget on an **open evidence obligation**: a specific missing relation and bound entity needed to finish a multi-hop chain? A request asks another holder to search paragraphs not yet shown to the requester. The response carries a source-backed candidate or a bounded-search receipt. The hoped-for effect is better answer and support quality on genuinely missing-hop cases while avoiding extra rereads on initially sufficient and ordinary cases. The exact centralized emulator must reproduce the method; an intrinsic quality advantage over an ideal emulator is not claimed.

The phrase “proof” below means an **auditable claimed chain**, not formal semantic entailment. Exact hashes and offsets prove byte provenance only. An `unresolved` or `not_found_within_budget` receipt does not prove that the answer is absent from the source or the world.

## Architecture

```mermaid
flowchart LR
    Q[Question and frozen paragraph-owner map] --> P0[Peer 0]
    Q --> P1[Peer 1]
    Q --> P2[Peer 2]
    Q --> P3[Peer 3]
    P0 <--> L[Append-only obligation and evidence ledger]
    P1 <--> L
    P2 <--> L
    P3 <--> L
    P0 --> V[Deterministic byte and budget validator]
    P1 --> V
    P2 --> V
    P3 --> V
    V --> L
    L --> F[Deterministic final serialization of peer proposals]
    F --> S[External scorer, never seen by policy]
```

All four peers execute the same code, have the same model, token cap, private-store search API and right to initiate, answer or contest an obligation. A paragraph has one holder, assigned by a frozen hash of case group and paragraph index. One Colab process simulates the peers; this is **not** a network-partition or privacy-security experiment. The byte/budget validator and final serializer use no LLM and have no authority to decide semantic truth. The scorer alone sees answers, answerability, supporting paragraph flags and decomposition. The public policy file excludes pair identity and hop count. The harness sends each peer only its own initial top-ranked paragraph in the first model prompt; subsequent own-store reads and cross-peer replies are logged and budgeted.

### Peer internals and state

| Component | Input | Output / invariant |
| --- | --- | --- |
| Local index | Own paragraphs and question | BM25 ranking; only one question-ranked paragraph initially surfaced. Local store may be searched later under the common read cap. |
| Chain sketcher | Question and currently seen evidence | Candidate answer, intermediate entity/relation slots, cited source indices, `supported/partial/unresolved` status. Gold decomposition is never supplied. |
| Obligation proposer | Open slot plus current chain | Typed request: bound entity, missing relation, suggested retrieval query, source roots already read, max reads and expiry. No target label or gold-derived routing. |
| Local responder | Request and own unread paragraphs | Up to the request cap of exact source excerpts with paragraph index, root and byte offsets; or `not_found_within_budget` plus searched index IDs and scores. No semantic absence certification. |
| Receipt reviewer | Cross-peer response and local chain | `accept/reject/unresolved` with reason. A byte-valid citation can still be semantically irrelevant. |
| Proposal writer | Append-only ledger and own private observations | Candidate answer, cited paragraph IDs, answerability decision, unresolved obligations and confidence flag. Every peer can propose; no permanent leader/judge. |

The harness validates each excerpt against the owner paragraph's UTF-8 bytes and pinned SHA-256, enforces request/response/read/token caps, records rejected outputs and freezes deterministic message order. It never upgrades a peer's semantic-support assertion to verified truth. A receipt lists *what was searched*, so a scorer can distinguish an unattempted hop from a failed bounded search. It is not a closed-world completeness certificate.

### Interaction and stopping rule to implement

1. Each peer receives the question and its own question-only BM25 top one paragraph. A peer with no paragraph still participates and may ask/answer with `no_local_source`.
2. Peers independently emit a tentative chain sketch. The shared ledger deduplicates identical `(bound entity, relation, already-read roots)` obligations without merging distinct meanings.
3. An open slot is broadcast to every other holder with the same per-holder read limit; replies are processed in a frozen order. The initiating peer may also reread its own unseen paragraphs under the same cap. This prevents a peer from being privileged by a lucky holder ordering.
4. Peers review exact receipts and update their own chain sketches. At most two rounds are planned for the first pilot; every call, read and reply byte is counted. `not_found_within_budget` keeps the obligation open unless all specified local searches have actually been attempted. It never by itself makes a question unanswerable.
5. Every peer emits a final proposal. The initial serializer records all proposals and uses a prespecified rule for the answer field; disagreement yields `unresolved`/abstention. The chosen rule must be frozen on development before confirmation and compared with central synthesis and confidence-based alternatives.

## What is and is not different from prior work

| Prior work | Overlap / required control |
| --- | --- |
| [XpandA](https://arxiv.org/html/2505.20625) | Question-guided explorers, an unsolved-problem tracer and selective chunk replay already exist. Its Decider chooses replay, so “ask then reread” is not novel. Adapt its tracer/replay under the same read and model budget. |
| [SPD-RAG](https://arxiv.org/html/2603.08329) | Document-scoped agents and focused retrieval exist, with a coordinator and synthesis layer. Equal rank alone is an architectural difference, not a useful algorithmic gain. |
| [LongAgent](https://aclanthology.org/2024.emnlp-main.912/) and [ReadAgent](https://arxiv.org/abs/2402.09727) | Member discussion and selective original-source retrieval exist. Their source-read policies need adapted controls. |
| [ReAgent](https://arxiv.org/abs/2503.06951) | Multi-hop decomposition and verifier-driven re-query/rollback already exist. A new method must beat a matched reversible adaptive reader, not static BM25 only. |
| [Equal-token single-vs-multi-agent study](https://arxiv.org/html/2604.02460) | Single agents usually match or beat multi-agent systems on MuSiQue 4-hop under matched thinking-token budgets. This makes equal-token and equal-call controls essential. |

The former contribution candidate, **typed, source-owned obligation closure with auditable bounded negative-search receipts and independent peer review**, is vetoed for a strong novelty claim by [Certify](https://arxiv.org/html/2610.34684), [ExecutionRAG](https://arxiv.org/html/2610.21184) and [CROWN-QA](https://arxiv.org/html/2608.04591). The completed Undermind search found 231 related papers from abstracts/metadata; full-PDF follow-up was pending quota reset at this decision. See the [veto and next gate](MUSIQUE_NOVELTY_VETO_2026-11-29.md).

## Fair pilot and gates

The development split is 360 frozen train groups, each with answerable/unanswerable variants, balanced 120 per 2/3/4-hop stratum. Start with a small predeclared subset from these groups for prompt/solver validation, preserving both variants. The full 360-group set remains development, not confirmation. Official dev/test members stay unopened until method, controls, schedule and analysis are frozen.

**Arms:** question-only local top-one; global BM25 with the same initial paragraph count; global BM25 plus matched reread count; central adaptive with the same shard-aware index, prompts/model calls and total token/read caps; XpandA-like question tracer/replay; ReAgent-like adaptive decomposition; proposed peer protocol; no-message/flat-message/negative-receipt and review ablations; exact central emulator of the proposed protocol. The emulator should tie by construction. A full-context central arm is an upper-resource reference, with its extra input tokens reported.

Primary downstream metrics use the official MuSiQue evaluator: answer F1, support F1, answer sufficiency and support sufficiency on MuSiQue-Full. Report answerability and answerable/unanswerable variants separately, plus answer EM where applicable. Diagnostic retrieval support-set coverage is **not** answer correctness. Record prompts, model outputs, source reads, messages, rejected receipts, calls, tokens, wall time, all failures, hashes and scheduled IDs. Keep run/task clusters as the statistical units. Break down by hop, initial support coverage, cross-peer support, and unanswerable partial support; these strata are development diagnostics until frozen for confirmation.

**Stop / revise:** a model at floor, a bad source/evaluator contract, an exact emulator mismatch, or a peer gain caused only by extra calls stops promotion. Do not open confirmation or compile result-bearing LaTeX. A positive development signal needs better answer/support quality or a prespecified useful cost-quality frontier against the **best non-emulator** adaptive control, with ordinary cases retained. A confirmation claim needs a frozen held-out schedule, uncertainty and no hidden-label tuning.
