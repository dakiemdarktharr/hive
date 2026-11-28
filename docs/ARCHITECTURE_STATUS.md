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
| Shared compact constrained decoder | Source e5a8f6e: 103 hosted tests, 128/128 GPU episodes; direct/worker F1 regressed to .189/.240 | Existing LMFE infrastructure for every arm; no semantic guarantee |
| Restored full-label constrained decoder | Source 25f3bee: 117 hosted tests and seven Qwen tokenizer fixtures pass; 792 scorer comparisons on old compact outputs match | No new model inference, quality or advantage measured |
| Fixed source-scoped pruning | Source b644aca: 109 hosted tests pass; matched direct/peer controls and rotating transient reviewer | Six-arm original-format model pilot pending; fixed fallible review, no adaptive A2A policy |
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

The completed first panel gives little whole-output selector room: 10/32 model-only versus best fixed 9/32. Gold-only pruning ceilings improve to direct-only 24/32 and worker-only 25/32 including free empty, with zero tasks requiring multiple captured methods. The completed compact recapture regresses in rationalized F1; its gold-guided completed-packet ceiling falls to 19/32, with no task requiring multiple methods. This motivates stronger fixed pruning controls and the restored original-format prompt before an adaptive mechanism. A selector cannot synthesize absent evidence. Any peer critique/synthesis action must also be available to centralized and single-agent controls under matched budgets. Novelty remains governed by the [portfolio audit](sources/undermind-response-portfolio-audit-2026-11-28.md) and [fragment admission audit](sources/undermind-fragment-admission-audit-2026-11-28.md).

The executable fixed-pruning **control** has the following structure. Arrows describe serial Python calls and packet handoffs, not autonomous concurrent networking. The driver has no model-based planning or privileged agent role.

```mermaid
flowchart LR
  T[Public claim and BM25 top three] --> D[Serial driver and shared ledgers]
  D --> P1[DocumentPeer 1: extraction]
  D --> P2[DocumentPeer 2: extraction]
  D --> P3[DocumentPeer 3: extraction]
  P1 --> V[Public validation and proposal packets]
  P2 --> V
  P3 --> V
  V --> R[Rotating peer duty: full-source K/N review]
  R --> F[Keep/drop original packets and retain receipts]
  D --> G[Same charged Qwen gateway and decoder]
  R --> G
  F --> O[Saved native output or retained failure]
  O -. only after entire prediction schedule .-> E[Offline evaluator]
```

The direct-prune comparator replaces the three extraction calls with one direct full-context call and gets the identical review action. The reviewer may inspect every source but can only retain/drop proposed packets. A separate reviewer identity is not an independence assumption. This operational control has no learned model set, new acquisition planning, persistent peer learning or semantic certificate. [Contracts, budget rules and pilot commands](SCIFACT_PRUNING_CONTROLS.md).

[Current numerical checkpoint](RESEARCH_CHECKPOINT_2026-11-28.md), [response capture and commands](SCIFACT_RESPONSE_PANEL.md), [persistent-model results](FIXED_MODEL_CONTROL.md), [original candidate and graphs](ADR-003-evidence-ambiguity.md).
