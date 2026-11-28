# Conflict handoff: provisional novelty audit (29 November 2026)

Status: research notes, **not** a paper contribution claim. The ConfRAG baseline diagnostic is running on the frozen development schedule. This audit must be revisited with Undermind and full-text comparisons before choosing the next algorithm. The sealed confirmation set remains closed.

## What the recent literature removes from scope

| Prior work | Established result or mechanism | Consequence for HiveFlow |
| --- | --- | --- |
| [MADAM-RAG / RAMDocs](https://arxiv.org/html/2504.13079v2) | Multi-agent debate and aggregation for ambiguous and conflicting retrieved evidence. | Multi-agent conflict debate is not the contribution. |
| [GAVEL](https://aclanthology.org/2026.findings-acl.1789/) | Atomic evidence contracts, source-span validation, a scrutinizer, and a judge. | Claim-level evidence binding and span checks are not new. |
| [StateFuse](https://arxiv.org/html/2607.05844v1) | Deterministic conflict-preserving replicated memory, explicit conflict objects, projection-time resolution. | A durable conflict ledger alone is not new. |
| [CoMMA](https://aclanthology.org/2026.aacl-long.88/) | Provenance-aware claims, conflict clusters, and read-time answer/clarify/abstain decisions. | Conflict clustering and answer-mode selection alone are not new. |
| [MemGov](https://aclanthology.org/2026.aacl-long.246/) | Pairwise must-link/cannot-link constraints and deterministic certified repair over retrieved memory objects. | Pairwise constraints and a certificate alone are not new. |
| [Grounded Debate Protocol](https://arxiv.org/abs/2606.08457) | Agents commit to named facts and take explicit stances on peers' claims. | Asking peers to state agreement or disagreement is not new. |
| [ConfRAG](https://aclanthology.org/2026.acl-long.11/) | Real web references with answer grouping and coverage metrics. | Use as an external task, not a new benchmark claim. |
| [Multi-Agent Memory Inconsistency](https://arxiv.org/html/2611.22245v2) | With mandatory delegation, pooled pair recall rises at source reads (50.2% to 68.7%) while conflict detection falls (16.2% to 13.2%); worker-to-lead handoff loses many split claims. | The *measured failure* suggests an intervention target, but measuring handoff loss is itself established. |
| [DuQUAD](https://aclanthology.org/2026.emnlp-main.1656/) | Local/global evidence reading and quality-aware pruning for multi-document QA. | Local reading plus a global stage is not new. |
| [AOD](https://arxiv.org/html/2610.41378v1) | Targeted peer requests, evidence-grounded replies and an outcome/cost-trained help-seeking gate. | Conditional peer requests are not new. |
| [SPLICE](https://arxiv.org/abs/2610.40186) | Inserts an information-gap edge, replays affected nodes and learns when to adopt the new answer. | Dynamic communication edges and adoption checks are not new. |
| [ProvenanceGuard](https://arxiv.org/abs/2606.18037) | Routes atomic claims to their attributed sources and checks semantic support and attribution. | Source-specific claim verification is not new. |

These studies address related but different tasks. Their published numbers are **not** baselines for our bounded ConfRAG split. A method-level comparison must examine their actual mechanisms and outputs, not just abstracts. In particular, an apparent gain from five local source readers over one central call is insufficient because the stronger central baseline can perform the same source-by-source inspection.

## Candidate question worth testing

Can an equal-rank, source-partitioned group preserve *both endpoints of a split conflict* through a bounded peer exchange, then make a correct semantic conflict decision, without collapsing compatible but distinct non-contradictory answer groups or relying on a privileged leader? ConfRAG's `contradicts=False` cases may still have multiple gold groups; a binary conflict/no-conflict rule cannot solve its grouping task.

Provisional protocol: each source owner emits a source-local claim card with an answer, an uncertainty state, and byte-restorable evidence. A deterministic public router identifies potentially incompatible card pairs from **only the cards**, without reading gold. For a routed pair, both peers receive the two claims and their original evidence and independently return a typed relation: same answer, incompatible answer, scope difference, or insufficient evidence. Both relation records and original cards remain visible in an append-only record. Any final grouping must explain every joined or separated pair; unresolved or asymmetric pair judgments remain explicit. Every agent runs the same code and may be a source owner or a peer reviewer; a deterministic formatter, not an LLM judge, produces the final object.

The possible research contribution would have to be a **specific source-to-source routing and reciprocal decision rule** that measurably prevents loss between source-local reading, peer receipt, pair decision, and final answer. The card schema, pairwise constraints, certificate, debate, or replicated record by themselves do not pass the novelty gate. The method should expose a falsifiable bound on communication/calls and an auditable condition for when it merges or preserves groups. Current description is a hypothesis, not an original algorithm claim.

## Required disconfirmation controls

1. Single-call central reader with exactly the same bounded windows.
2. Strong central source-by-source reader and synthesizer, with the same model and windows.
3. Central *exact emulator*: same cards, routed pairs, prompts, and call budget, but one controller conducts the exchanges. This isolates any advantage attributed to peer topology.
4. Flat all-to-all cards, ungated pair review, and a random/card-shuffled routing ablation, each with the same candidate evidence.
5. Equal-call and equal-token central adaptive reading. Report realized cost as well as caps.
6. A no-conflict ordinary stratum, missing-answer cases, majority/minority answer imbalance, and retrieval misses. Include failures and abstentions in all denominators.

Measure stage-wise presence of both gold endpoints, source-span **semantic** support (human-audited sample), answer partition exactness, official ConfRAG NMI/answer/reason scores, communication bytes, calls, tokens, runtime, and paired uncertainty across cases and repeated seeds. Byte-exact offsets establish provenance only, not entailment. For one-cluster gold, ConfRAG's NMI degenerates to zero; inspect partition exactness and answer/reason metrics there. The current eight-case, single-seed diagnostic is only for integration and error analysis.

## Gate

Do not promote this candidate until (a) Undermind full-text disconfirmation finds a mechanism-level distinction from the works above and AOD/SPLICE/ProvenanceGuard; (b) a preregistered development comparison shows an advantage against the central exact emulator or a clearly bounded cost-quality tradeoff; (c) retrieval and semantic-evidence audits rule out an artifact; and (d) an untouched, topic-audited confirmation schedule reproduces the advantage. If the central exact emulator ties, the claim must be about a useful workflow protocol under a stated constraint, not intrinsic multi-agent superiority.
