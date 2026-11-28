# Fragment ceilings and the next common-protocol gate

Hosted Colab CPU source `a9a310c036216cfe190d0768bfda5ed1d854e1b9` passes 95 tests in 2.110 s. The pinned original SciFact scorer matches **792/792** per-claim/pooled precision/recall/F1 comparisons on all 128 saved response-panel predictions. There is no inference rerun. This completes the panel-specific parity gate; it does not certify arbitrary future annotation configurations.

| Evaluator-only candidate pool | Complete tasks, unlimited | Complete tasks, captured four-call/24k-token/eight-tool envelope |
|---|---:|---:|
| Choose a whole completed output, plus free empty answer (previous audit) | 20/32 | Not separately optimized in that audit |
| Select/drop document packets from completed outputs | 26/32 | 26/32 |
| Also use accepted packets whose parent episode later failed | 27/32 | 27/32 |
| Also combine same-label sentence fragments | 27/32 | 27/32 |

Every oracle includes the free valid empty-evidence answer; 14 tasks have empty gold. Only 15 of the 18 nonempty tasks have every annotated abstract retrieved. Feasible pools buy whole captured method runs, charge their actual failed/repair costs and check prompt-plus-maximum-generation reservations before each call. No component has an incomplete recorded cost. This is not a universal ceiling on cheaper document actions, caching, new retrieval or new synthesis.

Crucial interpretation: inspecting the recorded minimum-cost oracle choices shows the 12 nonempty successes from completed packets each need only **one** captured method (ten direct, two worker-union). The extra partial-packet success uses one voting parent. Thus the aggregate ceiling is not evidence that multi-agent evidence composition is necessary. Gold-guided false-positive pruning inside an existing output can explain the improvement. The prospective singleton breakdown at source `e5a8f6e` confirms completed-packet pruning ceilings of direct 24, refinement 22, vote 22 and worker 25 of 32; accepted partial packets raise the vote ceiling to 26. The count of tasks requiring multiple captured methods is zero for all three oracle variants. These singleton ceilings also include the free empty answer. [Detailed summary](../evidence/compact-protocol-2026-11-28/attempt2-oracle-summary.json). Never use the gold choices, quality flags or oracle predictions as online agent inputs.

Strengths: original scorer agreement over the full capture; retained invalid parents and valid partial traces; explicit reservation/cost checks; nested oracle sanity guards; no model regeneration. Weaknesses: oracle uses gold labels/rationales and drops false positives freely, only 32 reused training tasks and one model/seed, no deployed filtering policy, no multi-agent necessity or novel method advantage. Paper readiness remains insufficient.

Next release: give all four controls the same pinned structural decoder and compact public-ID format, retain native post-validation and all costs, then freeze a new development capture on the same 32 tasks. This is a shared infrastructure repair, not the proposed contribution. Compare gold-free filtering/verification with strong direct pruning and refinement before designing an adaptive peer protocol. Further novelty research must target a concrete mechanism that survives those controls.

```bash
# Colab only; pandas 2.2.3, passing contracts from the same source.
python scripts/scifact_fragment_audit.py --data /content/hiveflow-scifact-data --out /content/NEW_FRAGMENT_AUDIT --readiness /content/CONTRACTS/manifest.json
```

[Oracle summary](../evidence/fragment-audit-2026-11-28/attempt1-oracle-summary.json), [792 parity comparisons](../evidence/fragment-audit-2026-11-28/attempt1-parity.json), [receipt/member hashes](../evidence/fragment-audit-2026-11-28/attempt1-receipt.json), [reproducible notebook](../notebooks/Colab_SciFact_Fragment_Audit.ipynb), [full capture report](RESPONSE_PANEL_REPORT_2026-11-28.md). Raw archive 184,372 bytes, SHA256 `14617e97480bf0aa58f905c5a7f46ea173129ebecc0b278379f1bbb802b5707c`, verified and retained privately with full source text and evaluator-only choices.
