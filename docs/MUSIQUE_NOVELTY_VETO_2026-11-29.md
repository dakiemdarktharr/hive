# MuSiQue mechanism novelty veto — 29 November 2026

**Decision:** do not promote the equal-rank evidence-obligation/negative-search-receipt design to the IJCAI method claim or spend a model campaign on it in its current form. This is a mechanism-level prior-art veto, not a proof that no peer method can work. The corrected MuSiQue data and retrieval traces remain useful development assets.

## Why the proposed mechanism is too close

| Proposed ingredient | Closest full-text prior work | Consequence |
| --- | --- | --- |
| Track missing multi-hop relations, search for them, answer or abstain when requirements close | [Certify, October 2026](https://arxiv.org/html/2610.34684) builds a requirement hypergraph, searches per requirement, links passages after entity checks and uses Horn closure to produce a sufficient-evidence certificate or an abstention naming open requirements. It evaluates MuSiQue and evidence-deleted unanswerable twins. | An open-obligation ledger plus a closed-chain decision is not a new contribution by itself. |
| Maintain pending/resolved requirements and steer the next retrieval | [ExecutionRAG, October 2026](https://arxiv.org/html/2610.21184) keeps an explicit requirement register grounded in seed evidence, searches an open item, updates only affected items and answers when the register clears. It evaluates MuSiQue. | A typed missing-hop request and bounded reread must show a different decision mechanism, not just distribute the register across peers. |
| Treat a failed search as scoped uncertainty rather than evidence of global absence | [CROWN-QA, August 2026](https://arxiv.org/html/2608.04591) separates certified negative from unknown using query scope, evidence coverage and a certificate prompt. | A `not_found_within_budget` receipt is useful accounting, but its negative-evidence semantics are not a new algorithmic claim. |
| Route messages among peers with incomplete evidence | [Consilience, August 2026](https://arxiv.org/abs/2608.20564) calibrates adaptive communication actions under hidden-profile evidence; [ScaleMAS, October 2026](https://arxiv.org/abs/2610.16120) provides bounded asynchronous message search and persistence under agent failure. | Equal rank, a shared ledger and selective exchange need a specific, tested advantage against these communication controls. These two sources were checked at abstract level here; full text remains to audit. |

This veto is based on the linked primary papers' method and evaluation sections. The completed [Undermind search](https://app.undermind.ai/projects/ac6a3582-5439-405e-aa89-26eba586dfdd?path=/Verified%20long%20source%20evidence%20benchmarks%20after%20ContraQA%20audit) returned 231 related papers from abstracts and metadata. Its requested full-PDF reads had not completed at this decision point; do not count them as full-text evidence.

## Empirical gate that also failed

The [hosted MuSiQue bridge screen](MUSIQUE_BRIDGE_SCREEN_DEV_REPORT.md) retained all 720 train-development variants and its private raw trace. On 360 answerable cases with six surfaced paragraphs, peer-start bridge routing at β=1 covered all annotated supports in **96**, static global BM25 in **70**, and the matched central adaptive rule in **108**. At β=4 central adaptive reached **115**. For 360 unanswerable variants, the β=1 peer rule covered **145** partial support sets versus **170** for central adaptive. The equal-rank retrieval rule therefore has no positive quality evidence against the strongest tested control. These counts are retrieval coverage, not answer accuracy, support F1, or an LLM result.

**Strength:** a gold-blind, paired, reproducible development adapter and a fairer matched control exposed the weak mechanism before a costly model run. **Weakness:** even this central rule is only a retrieval proxy; no model used the proposed obligation protocol, and no nonstationary or multi-machine behavior has been tested. **Paper readiness:** no high-novelty method or positive HiveFlow result has been established; official MuSiQue dev/test remains sealed and result-bearing LaTeX is not compiled.

## Next research gate

1. Finish the Undermind full-PDF review when its quota resets and audit any replacement method against Certify, ExecutionRAG, CROWN-QA, Consilience, ScaleMAS, XpandA, ReAgent and exact centralized emulation.
2. Choose a **different causal intervention** or task failure mode with a measurable peer-specific advantage; write a falsifiable mechanism, failure cases and matched central/single-agent controls before implementing it. Do not relabel the existing bridge rule or obligation ledger as new.
3. Keep the frozen MuSiQue train-development set for diagnostics; use official dev/test only after the method and analysis plan are locked. Run model inference only in the author's Colab Pro+ cloud browser, preserve raw outputs on the authorized private Drive, and report ordinary as well as favorable cases.
4. If no distinct method and positive matched-control development signal emerges, stop the IJCAI superiority claim. Do not create a result-bearing manuscript from retrieval proxies.

To reproduce the current numerical result, follow the exact commit, archive hashes and hosted commands in the [bridge screen report](MUSIQUE_BRIDGE_SCREEN_DEV_REPORT.md). No new run was performed for this literature veto.
