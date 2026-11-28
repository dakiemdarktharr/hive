# HiveFlow v0.1 preparation status

Updated 28/11/2026. This report will be updated with Colab evidence before release completion.

| Evidence | Observed status |
|---|---|
| Source static parsing | Python sources parse; no local experiment/test run |
| Named PDF | Compiled, two pages; exact sole-author name present |
| Anonymous PDF | Compiled, two pages; author name absent from text and author metadata |
| Colab contracts | 24/24 pass on first fixed bootstrap; later changes await rerun |
| Process smoke | 8/8 valid runs per topology in the fixed-bootstrap rerun; synthetic timed jobs |
| Model smoke | 8/8 scheduled, 0 pipeline errors, 0/8 task success; quality gate fails |
| Official AppWorld | Adapter prepared, preflight pending |
| Confirmation | Not started |

The first model campaign has no superiority evidence: each of four methods at each topology scored 0/1 on the same single task/seed. RICE consumed 4,038 tokens/episode and no-message 2,617. Process median makespans including spawn were 0.659 s (peer) and 1.123 s (centralized), across eight mixed cells per topology; dispatcher faults are inapplicable to peer mode. Do not interpret this aggregate as an unbiased topology effect. Raw evidence and fixes are recorded in [attempts](ATTEMPTS.md).

Strengths: common infrastructure for both topologies, source/schedule freezes, retained failures, cost ledger, independent final evaluation interface, and explicit unknown outcomes.

Weaknesses: single VM/store/GPU, serial model execution, weak diagnostic solver not yet assessed, public-check blindness, whole-state binding rather than selective dependency reuse, experimental external adapter. The process lab uses synthetic timed jobs.

Paper readiness: **insufficient**. High novelty, external task quality, generalization and a useful quality/cost tradeoff remain to be established. [Reproducible commands](../README.md#reproduce-in-colab), [roadmap](ROADMAP.md), [next release](NEXT.md).
