# Research checkpoint, 28 November 2026

Status: active development and novelty audit. No verified novel workflow advantage; no held-out confirmation or new result-bearing manuscript.

| Evidence | Result | Implication |
|---|---|---|
| Compact decoder readiness, e5a8f6e | 103/103 hosted tests in 4.670 s; three real Qwen-tokenizer fixtures pass without weights | Structural readiness did not prevent the subsequent semantic regression |
| Native decoder attempt 1, fe09635 | 117/117 tests pass but a real tokenizer fixture rejects a legal third rationale sentence | Failure retained; no GPU run at this source |
| Native decoder attempt 2, 25f3bee | 117/117 hosted tests in 4.89 s; seven tokenizer fixtures pass without weights | Restored full-label schema structurally ready; no new quality result |
| Completed external panel, 221bb6c | All 128 episodes retained over 32 training blocks; direct/worker F1 0.3793/0.3692, both 9/32 complete | No worker advantage; refine/vote cost more and protocol errors remain |
| Compact recapture, e5a8f6e | All 128 episodes retained; direct/worker F1 0.1887/0.2400, complete 5/12 of 32 | Semantic quality regressed despite zero protocol errors |
| Original native scorer | 792/792 per-claim/pooled comparisons match on each completed 128-prediction panel | Reproduces recorded scores, not an online correctness guarantee |
| Gold-only fragment audits | Original completed/partial ceilings 26/27 of 32; compact 19/19 including 14 empty-gold; zero tasks require multiple captured methods | False-positive pruning is a strong control, not evidence that multi-agent composition is necessary |
| Exact diagnostic with persistent-model control | 2,872 weighted cases, 496 peer/emulator matches; classical control fixes 0.25→0.20 rectangularity loss, tying Bayesian | No external LLM gain or new algorithm; silent reversal still stable-wrong with probability 0.95 |
| Historical 7B ordinary fixture | Single 1/1 at 723 tokens, refinement 1/1 at 2,435, RICE 1/1 at 2,545, per topology | RICE costs 3.52× for identical observed quality; not independent repeated evidence |

Strengths: equal peer rights, shared tools/budgets/format repair, immutable source/model/data/schedule pins, retained raw failures and actual costs, native scoring, gold separation and a working hosted Colab pipeline. Weaknesses: only 32 unique new external development claims plus six old preflight claims, one model/seed, no validated adaptive A2A method, no learned calibrated model set, no generalization/confirmation, serial one-GPU execution and substantial prior-art overlap. Both decoder readiness failures remain public. A syntactically valid answer still can be scientifically wrong.

The [common compact-output recapture](SCIFACT_COMPACT_CAPTURE_REPORT.md) completed and failed its quality gate. The [original-format constrained protocol](SCIFACT_NATIVE_READINESS_REPORT.md) passed CPU readiness but has no new predictions. Every arm gets the same pinned decoder; restoring the old prompt tests whether quality recovers without compact shorthand. This is shared infrastructure, not a contribution. Do not pool repeated task variants as independent observations or present a serial GPU time difference as a peer-network gain.

Next: run the frozen six-arm original-format development pilot, compare quality/costs and audit false-positive filtering. A new peer verification/acquisition mechanism must beat capable single-agent pruning, fixed and adaptive controls with the same observations and tools, and survive central emulation. Generic portfolios, dependence awareness, minimax planning, shared state and equal workers alone fail the novelty gate. Undermind prior-art audits are in [research sources](sources/undermind-response-portfolio-audit-2026-11-28.md). Further focused research follows the measured failure mechanism.

[Latest readiness receipt](../evidence/native-protocol-2026-11-28/attempt2-receipt.json), [full compact capture report](SCIFACT_COMPACT_CAPTURE_REPORT.md), [native protocol report](SCIFACT_NATIVE_READINESS_REPORT.md), [fragment report/commands](SCIFACT_FRAGMENT_AUDIT.md), [architecture/graphs](ARCHITECTURE_STATUS.md), [all attempts](ATTEMPTS.md), [persistent-model controls](FIXED_MODEL_CONTROL.md), [prepared GPU notebook](../notebooks/Colab_SciFact_Native_Pruning_Pilot.ipynb). Full prompts/claim text and gold-only task choices remain private on D:. No new LaTeX results draft has been compiled; the author must supply initial manuscript prose under the checked venue policy.
