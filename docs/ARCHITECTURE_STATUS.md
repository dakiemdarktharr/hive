# Architecture status and next integration gate

This distinguishes executable components from the intended full workflow. Do not copy a planned block into a paper figure as implemented. The current evidence kernel is not yet a complete LLM hive workflow; the SciFact worker/portfolio capture is a separate baseline pipeline.

| Component | Executable status | Limit |
|---|---|---|
| Equal-rank logical peers | `EvidencePeer` and `EvidenceBoard` | Same proposal/finalization rights; serial in-process harness |
| Public observation board | Immutable event copies, revisions, hash chain, charged query attempts | No cross-host/network-partition validation |
| Joint dependence planning | Finite binary-outcome pool and rectangular robust/Bayesian controls | Pool supplied; not learned from actual LLM outcomes |
| Persistent-model planning | Bounded Pareto loss-vector solver and committed contingent branches | Classical control; deterministic policies only; no live model-set revision |
| LLM extraction | Same `DocumentPeer` class for per-abstract SciFact extraction | Independent-worker baseline, not integrated adaptive peers |
| Strong single-context controls | Direct, self-refinement, full-context three-sample vote | Shared model, data, validation/repair and budgets |
| Native packet contract | Public per-document validation and native abstract/sentence scoring | Structural validity is not semantic correctness |
| Offline response diagnostics | Complete-panel audit, quality masks, equality/error/cost counts | Masks/full-panel information must stay offline |
| Public online encoding | Received native prediction/error, equality only to observed packets | Does not prove that the coarsening is sufficient for a learned model |
| Calibrated joint model-set construction | **Not implemented** | Must learn useful uncertainty without future outputs or gold online |
| Adaptive LLM A2A collaboration | **Not integrated** | No claim of real-model knowledge transfer or novel synergy yet |
| Unseen-task confirmation and new results paper | **Not reached** | Current results are development/preflight or authored diagnostics |

The intended online integration preserves equal rank. Every peer uses one common class, model, public contract and global resource ledger. Extraction, review and challenge are temporary actions available to every peer, not privileged agent identities. A deterministic shared kernel can be neutral infrastructure; it is not a manager LLM. A centralized emulator must execute the same policy and receive the same packets, metadata and caching improvements.

```mermaid
flowchart LR
  P1[Peer 1: same class and rights] <--> B[Public evidence board and shared budget]
  P2[Peer 2: same class and rights] <--> B
  P3[Peer 3: same class and rights] <--> B
  B --> K[Current finite planning controls]
  K --> C[Committed query or final action]
  C --> B
  B -. integration pending .-> L[Shared charged LLM observation gateway]
  L -. validated native packets .-> B
  D[Offline completed training panels] -. fitting pending .-> M[Calibrated joint model set]
  M -. frozen statistics only .-> K
```

The offline panels contain candidate quality masks and full-panel equalities for fitting and diagnostics. None of those task-specific hidden fields may pass along the model-set edge as deployment data. Only fitted statistics, the declared model family, uncertainty assumptions and provenance/config hashes may cross that boundary.

One peer's intended internal structure is below. The extraction gateway and planner exist separately; their unified learned integration is pending.

```mermaid
flowchart TB
  I[Public task and observed receipt inbox] --> H[Peer-local context]
  H --> E[Same model: extract, review or challenge]
  E --> V[Shared public structural validator]
  V --> O[Native packet and charged call receipt]
  O --> U[Public observation encoding]
  U -. learned integration pending .-> K[Joint model-set acquisition policy]
  K --> A[Proposal referencing budget revision and commitment]
  A --> B[Neutral board checks and publication]
```

Interaction rules for the next integration:

1. A peer requests an observation under the current budget revision. Identical rights apply to every peer.
2. The shared gateway reserves/charges real model/tool resources and retains malformed outputs and failures. A query is not free because its output is ignored.
3. Valid packets reference actual source/receipt IDs. Another peer can compare an already observed packet or request a charged review; it cannot mark its own answer independent or use evaluator ancestry.
4. Public packet equality is computed only after receiving the packets. Do not assign equivalence IDs from a completed future panel and expose them early.
5. A persistent-model policy follows its committed branch. A model-set/source/prompt change invalidates the old assumption/commitment; live revision behavior requires a new explicit contract.
6. Final selection and abstention are different actions. An abstention or protocol-error fallback must not become a correct empty answer in the paper's quality/coverage endpoint.

The pending capture determines whether candidate selection has enough room to matter. If all candidates fail on many tasks, the next iteration must improve evidence reading or add a genuinely useful charged observation action. A selector cannot synthesize a correct answer absent from its candidate pool. Any new peer critique/synthesis action must also be available to the centralized and single-agent controls under matched budgets. Novelty remains governed by the [portfolio audit](sources/undermind-response-portfolio-audit-2026-11-28.md), not by adding boxes or renaming ordinary planning primitives.

[Current numerical checkpoint](RESEARCH_CHECKPOINT_2026-11-28.md), [response capture and commands](SCIFACT_RESPONSE_PANEL.md), [persistent-model results](FIXED_MODEL_CONTROL.md), [original candidate and graphs](ADR-003-evidence-ambiguity.md).
