# Candidate: contestable contradiction vetoes

**Status: the first typed-appeal replay ran and failed its development gate.** The [complete negative report](SCIFACT_CONTESTABLE_VETO_REPLAY_REPORT.md) retains all 192 raw episodes, the original post-inference scorer failure, the separate audit and every arm's scores. Peer typed appeal rescued 0/5 correct rejected packets in both branches; 39 typed JSON outputs were truncated at the 384-token cap. The earlier [readiness report](SCIFACT_CONTESTABLE_VETO_READINESS_REPORT.md) remains a historical record of preparation. The [frozen six-arm development pilot](SCIFACT_NATIVE_PRUNING_PILOT_REPORT.md) found that the reviewer removed all five correct `CONTRADICT` packets it discarded in each pruning arm, alongside 12 or 17 incorrect contradiction packets. The design below was the original hypothesis, not an established contribution. These are 32 reused SciFact training claims, not a discovered held-out subgroup.

## Equal-peer architecture

Each peer has the same model revision, action-specific prompt policy, tool permissions, source access and per-call budget. A peer may temporarily propose, review or appeal depending on a public hash of the claim and the current work item. The driver enforces ordering and budgets but does not choose a scientific label. A centralized HA *exact emulator* with the same worker-visible messages, tools and admission rules is expected to match the logical workflow; a real difference must come from an algorithmic intervention, not the topology label.

```mermaid
flowchart LR
    C[Public claim and retrieved abstracts] --> B[(Versioned public board)]
    B --> P1[Peer A: propose packet]
    B --> P2[Peer B: propose or inspect]
    B --> P3[Peer C: propose or inspect]
    P1 --> B
    P2 --> B
    P3 --> B
    B --> V[Rotating peer: review K/N]
    V --> B
    B -->|N on a contradiction packet| Q[Origin peer: source-bound appeal]
    Q --> B
    B --> R[Rotating peer: answer appeal]
    R --> B
    B --> O[Deterministic output assembly and audit]
    C --> T[Shared retrieval and source inspection tools]
    T --> P1
    T --> P2
    T --> P3
    T --> V
    T --> Q
    T --> R
```

The boxes denote **temporary actions**, not permanent agent classes. One GPU executes model calls serially. The board stores source IDs, sentence IDs, source hashes, packet versions, messages, decisions and tool costs. It never stores gold labels online. Every peer can issue or answer a challenge in another claim. The reviewer cannot silently replace a packet or become a global judge.

The current replay implements only the existing-source appeal and response path. Quote hashes, conditional acquisition and a durable multi-agent board remain design targets. In direct-prune cases the appeal actor is assigned after the direct extractor; peer versus self appeal uses the same model and differs in role framing. Do not interpret a replay gain as proof of independent peer knowledge or of the complete graph above.

## Proposed interaction contract

1. **Proposal:** keep the original full-label per-document extractor. Each proposal carries the source document ID, one-to-three rationale sentence IDs, and the model's `SUPPORT` or `CONTRADICT` label.
2. **Review:** use the current common K/N prompt and preserve the pre-review packet. A `K` or `N` is a model decision, not a certificate. Empty proposals skip review exactly as before.
3. **Appeal trigger:** only a public `N` on a `CONTRADICT` packet is eligible in the first development prototype. This trigger is fixed before the next run. An appeal is budgeted; no appeal may run after exhaustion. Eligibility does not imply the veto was wrong.
4. **Typed appeal:** the originating peer must point to exact sentence IDs and quote hashes from the already visible source, name the particular claim proposition that those sentences oppose, and state the rival interpretation under which they would *not* oppose it. A missing-source request is separate and must identify an unresolved evidence gap and a query; ordinary appeals first inspect the existing source.
5. **Admission:** deterministic code validates only reference ranges, exact source hashes, version and duplicate-free JSON. It cannot certify entailment or independence. Malformed appeal or unavailable budget remains an explicit failure/denial.
6. **Response:** the rotating reviewing peer sees the original packet, its own `N`, the typed appeal and the same source, then returns `K`, `N` or `UNRESOLVED` with a source-span reference. A `K` reinstates the *original* packet; it cannot invent a new label or rationale. `UNRESOLVED` leaves the original veto in force and is counted as a rule-imposed drop, separately from a model-generated empty answer. All messages and reservations are retained.

This is a candidate workflow, not a novelty claim. [DebateCV](https://arxiv.org/abs/2507.19090) already has opposing debaters and a moderator; [Tool-MAD](https://arxiv.org/abs/2601.04742) has debate-driven retrieval; [Fact-Ablated Evaluation](https://arxiv.org/abs/2609.08943) tests counterfactual evidence removal. The [completed Undermind full-text audit](sources/undermind-contested-veto-fulltext-2026-11-28.md) further shows that challenge-aware retrieval, progressive RAG and equal-peer targeted advice are prior art. The remaining question is whether the *typed, reciprocal, source-bound veto appeal with conditional acquisition* yields a measured advantage after matching these components and a capable single-agent implementation. Its exact priority remains unproven.

## Development and benchmark gates

- Start with an **isolated replay** of the frozen 32-claim train capture: hold proposals and first K/N decisions fixed, run only appeal and response calls on Colab, and compare packet rescue/false restoration against repeat review and a single-agent appeal with identical source and prompt access. This locates the mechanism but is neither an end-to-end run nor confirmation.
- For this small **development** replay, a predeclared practical gate is at least 3/5 correct contradiction vetoes rescued and no more than two incorrect contradiction packets restored *per original branch*. It is a filter for further work, not statistical confirmation. Compare against the best matched single-agent or repeat-review action before interpreting a pass.
- If replay passes that utility gate, run a fresh, preregistered **end-to-end** schedule on new training claims. All arms get the same model, decoder, retrieval/corpus, maximum call/token/tool budgets, and source material. Include direct, direct-prune, peer-prune, direct self-appeal, a centralized HA alternative with the same infrastructure and capabilities, an exact centralized emulator of the proposed policy as a parity check, and ablations without typed source references or without peer exchange. Report realized resources, not only caps.
- Define mechanism-active cases from *public workflow events* (`N` on a proposed contradiction), then report both that slice and all scheduled claims. Also report empty-evidence, support, contradiction, full-source-present and retrieval-miss strata using gold **after** the run. Do not build the test set by selecting known gold errors.
- Primary outcomes: pooled original SciFact rationalized abstract F1 and task-paired complete success, split into nonempty and empty gold. Secondary outcomes: sentence F1, correct contradiction rescues, false contradiction restorations, unresolved and failed appeals, model versus rule abstentions, calls/tokens/tools/wall time and VRAM. A gain must survive a strong centralized *alternative* and single-agent control under a meaningful cost comparison; the exact emulator should tie.
- Keep all failures and repeated seeds as runs, with originating claims paired within each run. Freeze source/config/data/schedule hashes before inference. Use untouched SciFact dev claims, then a second domain or harder source condition only after the rule and benchmarks are locked. A development-only gain or a positive special slice with worse ordinary-claim performance does not pass the IJCAI gate.

**Go/no-go:** if the appeal merely reintroduces false contradictions, if a single-agent appeal matches it at lower cost, or if the Undermind audit finds the exact protocol already studied, stop this candidate and retain the result as a control. No new results paper or LaTeX/PDF is warranted until a positive held-out workflow result survives these checks.
