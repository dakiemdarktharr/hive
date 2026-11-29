# Peer-triggered original-source rereading: candidate protocol v0

**Status: design for falsification, not a implemented or validated HiveFlow release.** The [novelty audit](CONFLICT_HANDOFF_NOVELTY_AUDIT.md) found that peer debate, signed relations, minority retention, source ownership, and adaptive retrieval have already appeared separately or in close combinations. The only candidate distinction worth testing here is a *peer's discriminating question causing another peer to read an original span it did not report initially*, followed by reciprocal, source-cited relation judgments. This coupling may still fail novelty or effectiveness review.

The subsequent [200-case development screen](CONFRAG_REREAD_OPPORTUNITY_REPORT.md) found literal full-source-only answer keywords in 47/100 conflict cases and 50/100 ordinary cases. This is source-access headroom in both strata, not evidence that conflict-triggered rereading is preferentially useful. Any implementation should allow a challenge from an `unknown` card even without answer disagreement, and must measure both strata. The screen did not test this protocol or establish semantic support.

The [preliminary 16-case semantic audit](CONFRAG_SEMANTIC_AUDIT_PRELIMINARY_REPORT.md) was less favorable: its assistant reviewer found only two clear new-span opportunities, both ordinary full-only cases. These are not independent human labels or model results. The conflict-specific hypothesis remains rejected; the protocol below is conditional on an independent source-level audit and a label-free retrieval feasibility check.

A later [full-text prior-art gate](DISTRIBUTED_EVIDENCE_NOVELTY_GATE_2026-11-29.md) found that query-first evidence selection has already been studied under private and public query visibility, while per-document agents, distributed-information question asking, and decentralized peer routing have close existing systems. This v0 protocol is archived as a falsification design. It must not be presented as a high-novelty IJCAI algorithm or used for a result-bearing confirmation run without a new, distinct mechanism.

## Agents, shared services, and messages

Five identical source peers own one selected ConfRAG website each. Ownership assigns work, not rank. Each can challenge, answer a challenge, inspect the shared record, and vote. A deterministic router, budget meter, source-span validator, and formatter are shared infrastructure; none is an LLM manager or judge. A central exact emulator receives the same private views, prompts, seeds, schedules, and source access to verify that topology alone changes no result.

```mermaid
flowchart LR
  S1[Original source 1] --> P1[Peer 1]
  S2[Original source 2] --> P2[Peer 2]
  S3[Original source 3] --> P3[Peer 3]
  S4[Original source 4] --> P4[Peer 4]
  S5[Original source 5] --> P5[Peer 5]
  P1 & P2 & P3 & P4 & P5 <--> B[(Append-only card and challenge record)]
  B --> R[Deterministic candidate router]
  R --> P1 & P2 & P3 & P4 & P5
  B --> F[Deterministic vote and partition formatter]
```

Each peer has the same modules: (1) local original-source store; (2) public-question window selector; (3) source-card writer; (4) discriminating-question writer; (5) challenge-scoped rereader; (6) typed relation reviewer; (7) five-source partition voter. A source peer cannot inspect another peer's unreported full text. Its challenge is delivered through the append-only record. The challenged source owner may read its own original text, return an exact new span and revised card, and can issue the reciprocal challenge. The shared services log every request, empty result, refusal, and failed model call.

## State machine and admission rule

1. **Initial reading.** Every peer reads up to three 1100-character windows selected without gold and writes an `answer | reason | status | span_id` card. `unknown` is explicit. An exact source-span ID establishes provenance, not entailment.
2. **Candidate routing.** The public router sees cards only. It ranks unknown-versus-supported and differing-supported pairs, selects at most two source pairs, and logs all ten pair priorities, exclusions and ties. It never inspects gold, full sources, or a model confidence score.
3. **Reciprocal challenge.** Each endpoint writes one short question that would distinguish its live claim from the other endpoint's claim. It names the alternative outcomes and the requested *other* source. Questions are frozen before any new source span is read. Empty or generic questions are logged as failures.
4. **Original-source acquisition.** The receiving owner uses the challenge as a label-free retrieval query over its own original source. It may expose one 1100-character window that was not among its initial windows, or an explicit miss. The validator checks exact offsets and enforces a per-source reread cap. The owner revises or retains its card with an evidence span ID. A returned span is not silently accepted as support.
5. **Relation and admission.** Both endpoints independently label `same`, `incompatible`, `compatible_distinct`, or `unresolved`, citing their own and received original spans. A pair record is *admitted* only if both labels agree and every cited span is exact; disagreement or missing semantic support in a later human audit remains unresolved. Neither endpoint overwrites the other's card.
6. **Final partition.** Each peer votes on a complete five-source keyed assignment using only initial cards and admitted pair records plus its own source. The deterministic formatter merges a pair only with at least four of five same-group votes and no admitted `incompatible` relation. It records the five raw votes, pairwise merge decisions, transitivity repairs and abstentions. This conservative rule is a testable design choice, not a correctness guarantee.

With two routed pairs, the cap is five initial calls, up to four challenge calls, four reanswer calls, four relation calls, and five final votes: **22 calls per case**, excluding failed attempts from neither the cap nor the ledger. Actual calls, input/output tokens, exposed characters, bytes transmitted, and wall time are reported. If routing finds no useful pair, the protocol still pays five initial and five final calls; a lower-cost no-challenge arm is required. Calls can be serialized on one Colab GPU; no parallel-speedup claim follows.

## Controls and tests that could disconfirm the candidate

| Control | Matched information and purpose |
| --- | --- |
| Central exact emulator | Execute identical private-source views, message order, prompts, seeds and quotas under one controller. It should tie exactly; divergence is a bug or schedule effect. |
| Central adaptive silo reader | Same five initial source cards, then one controller chooses the same number of source-specific follow-up questions and windows; use the same final output contract and model budget. Tests whether peer-generated questions add value. |
| ReadAgent-style central lookup | A single controller restores original spans on demand from summaries, with the same reread-char cap. |
| Tool-MAD-style query update | Reformulate follow-up queries from another reader's response, with identical source access and rounds. |
| LongAgent-style exchange | On disagreement, forward already-read chunks and reanswer; no new original span. |
| SIGMA-like card-only challenge | Directed challenge and relation judgment over existing cards/quotes only. Isolates the effect of unreported-span acquisition. |
| Flat and no-message | All original cards shared without challenge, or no transfer. Expose overhead and harm. |
| Compute-matched central self-consistency | Spend up to 22 calls and the same token envelope on central source rereads/votes. Blocks an extra-compute explanation. |

Every arm receives the same selected source set, retrieval selector, model revision, decoder, keyed final contract, and maximum call/token/source-character limits. Report realized cost; a maximum cap alone does not make costs equal. Cross-examination is worth keeping only if a preregistered development comparison improves a substantive task measure or establishes a useful cost-quality frontier against **distinct strong controls**, while the exact emulator ties. A win only against static single-call reading is insufficient.

## Evaluation schedule and stopping rules

First finish the [reader viability pilot](../configs/confrag-reader-viability-v1.json). If the source cards remain mostly unknown or the five-source output remains inaccurate, repair shared reading/output infrastructure before evaluating inter-agent transfer. Then manually audit a frozen, blinded development sample for source-span semantic support and identify whether relevant unreported spans exist. Annotate compatible-distinct versus incompatible source pairs independently; ConfRAG's global `contradicts` flag is not a pairwise label. Keep annotation disagreements.

Only then freeze a new development schedule with conflict and non-contradicts strata, sparse minority answers, unknown-source cases and retrieval misses. Primary measures should include partition exactness and source-pair relation accuracy; report ConfRAG-formula NMI, answer and reason scores, invalid outputs, hallucinated support, calls, tokens, bytes and latency. The run/case, not a message or pair, is the statistical unit. Repeat seeds and use paired intervals over cases. Keep the 200-case confirmation split unopened until the algorithm, baselines, quotas, prompts, model and analysis plan are fixed. Do not compile a result-bearing IJCAI draft from this candidate without an independently replicated positive result and a further full-text prior-art challenge.
