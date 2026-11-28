# Evidence allocation mechanism report, 28 November 2026

The current kernel does not establish a competitive new paper contribution. It correctly represents joint outcomes and detects impossible observations, but its worst-case advantage can come entirely from abstention. The stronger Bayesian control matches its useful acquisitions in the favorable authored cases. A plausible-looking stability record can still be wrong under silent model misspecification.

Source `d1fcc1ae5d201dae33140c58842696f0933a63dc` passed 84/84 tests in 2.344 s on hosted Colab CPU. Freeze `44a4428d7ee326badd1ea6a5c5cdc1dcfd2faebc795aab27c4f7e39570ca0860` completed 2,376 scheduled probability-weighted cases in 28.845 s. These are exact integrations of nine authored finite families, not 2,376 independent experimental runs. All 500 summary cells, all traces and all adverse conditions remain available. There were zero mismatches in 248 peer/central-emulator comparisons; the identical policy is expected to tie across those serial schedulers.

The table below shows budget 3 and query-loss multiplier 0.01, with abstention loss 0.25. Loss includes wrong answers, abstentions and attempted query costs. Both generating models are shown where their distinction matters; the full budget/cost grid and every point/fixed/random control are in the linked CSV.

| Authored condition | Robust loss | Bayesian loss | Robust answer probability | Bayesian answer probability |
|---|---:|---:|---:|---:|
| Ordinary independent reports | 0.07500 | 0.07500 | 0.820 | 0.820 |
| Copy uncertainty, shared generator | 0.25000 | 0.27000 | 0.000 | 1.000 |
| Copy uncertainty, distinct generator | 0.25000 | 0.17625 | 0.000 | 0.625 |
| Ideal resolving metadata, either model | 0.11000 | 0.11000 | 1.000 | 1.000 |
| Metadata too expensive, either model | 0.25000 | 0.25000 | 0.000 | 0.000 |
| Uninformative metadata, either model | 0.07500 | 0.07500 | 0.820 | 0.820 |
| Complementary XOR observations | 0.02000 | 0.02000 | 1.000 | 1.000 |
| Observable off-support observation | 0.26000 | 0.26000 | 0.000 | 0.000 |
| Silent channel reversal | 0.96000 | 0.96000 | 1.000 | 1.000 |
| Charged tool failure | 0.26000 | 0.26000 | 0.000 | 0.000 |

The robust policy improves worst-generating-model loss in the copy family from 0.27 to 0.25, while answering nothing and losing the useful distinct-source regime. That is a conditional risk/coverage tradeoff, not a broad superiority result. Both policies select the useful metadata in the ideal resolving family. This is a supplied structural channel, not an operational provenance tool. Lookahead solves XOR at loss 0.02; robust myopic abstains at 0.25, while an observation-first control also achieves 0.02. No novel planning effect is established.

Silent reversal is decisive for interpretation: both methods return a stable but wrong answer with probability 0.95. Detecting zero-likelihood observations does not detect every incorrect dependence/reliability assumption. Do not present decision stability as a safety or truth guarantee.

Sensitivity is material. At multiplier 0.1, the copy family has no robust/Bayesian difference: both abstain at loss 0.25. In the uninformative-metadata family, robust also abstains at 0.25 while Bayesian asks one observation and achieves 0.20 under **each** supplied generating model. The current recursion explicitly permits the worst model to change across branches. This conservative rectangular surrogate can lose to a policy evaluated under one persistent model. A fixed-model commitment-aware minimax control is required before attributing this loss to irreducible uncertainty or claiming an acquisition improvement. That control is a classical planning baseline, not a new IJCAI contribution.

Strengths are complete adverse-case retention, exact expectation accounting, strict tool budgets, explicit assumption limits, and matched topology controls. Weaknesses are ideal authored provenance, no learned model set, conservatism from rectangularity, silent misspecification, and no external adaptive-policy experiment. SciFact separately has only a six-claim development baseline preflight; its independent workers are not this policy.

Next development goals:

1. Add the persistent-model planning control and a committed contingent-policy execution contract; verify it on the observed rectangularity counterexample without deleting this attempt. Bound its frontier/search resources and report abstention on resource failure.
2. Specify an external observation interface that can be executed without hidden ancestry or gold. Include free evidence-ID/provenance controls whenever that metadata is already available; do not manufacture a paid-query advantage by hiding cheap fields.
3. Construct and calibrate model sets on disjoint development task blocks. A supplied favorable model pool cannot be the final method. Validate both support and silent misspecification, selective coverage and actual model/tool costs.
4. Only after a useful prospective development pilot, freeze unseen confirmation tasks and strong policy controls. Keep all negative results and ordinary cases. No new result-bearing LaTeX draft until verified positive evidence and author-written initial manuscript prose.

[Raw archive](../evidence/evidence-diagnostics-2026-11-28/attempt1-raw.tar.xz), [receipt and member hashes](../evidence/evidence-diagnostics-2026-11-28/attempt1-receipt.json), [all 500 cells](../evidence/evidence-diagnostics-2026-11-28/attempt1-cells.csv), [Colab commands and protocol](EVIDENCE_DIAGNOSTICS.md), [reproducible notebook](../notebooks/Colab_Evidence_Diagnostics.ipynb), [architecture](ADR-003-evidence-ambiguity.md).
