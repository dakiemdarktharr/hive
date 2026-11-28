# Research checkpoint, 28 November 2026

Status: active development and novelty audit. No verified novel workflow advantage; no held-out confirmation or new result-bearing manuscript.

| Evidence | Result | Implication |
|---|---|---|
| Hosted CPU readiness, e5a8f6e | 103/103 tests in 4.670 s; three real Qwen-tokenizer prefix/EOS fixtures pass without weights | Shared compact decoder is ready for a development capture; no semantic guarantee |
| Completed external panel, 221bb6c | All 128 episodes retained over 32 training blocks; direct/worker F1 0.3793/0.3692, both 9/32 complete | No worker advantage; refine/vote cost more and protocol errors remain |
| Original native scorer | All 792 per-claim/pooled metric comparisons match | Scores reproduced on recorded predictions, not a leaderboard or universal correctness claim |
| Gold-only fragment audit | Completed/partial ceilings 26/27 of 32; direct-only/worker-only pruning 24/25; zero tasks require multiple methods | False-positive pruning is a strong control, not evidence that multi-agent composition is necessary |
| Exact diagnostic with persistent-model control | 2,872 weighted cases, 496 peer/emulator matches; classical control fixes 0.25→0.20 rectangularity loss, tying Bayesian | No external LLM gain or new algorithm; silent reversal still stable-wrong with probability 0.95 |
| Historical 7B ordinary fixture | Single 1/1 at 723 tokens, refinement 1/1 at 2,435, RICE 1/1 at 2,545, per topology | RICE costs 3.52× for identical observed quality; not independent repeated evidence |

Strengths: equal peer rights, shared tools/budgets/format repair, immutable source/model/data/schedule pins, retained raw failures and actual costs, native scoring, gold separation and a working hosted Colab pipeline. Weaknesses: only 32 unique new external development claims plus six old preflight claims, one model/seed, no validated adaptive A2A method, no learned calibrated model set, no generalization/confirmation, serial one-GPU execution and substantial prior-art overlap. The initial compact-format fixture failure (102 pass, one fail) remains public; its corrected same-source hosted run passes.

The [common compact-output recapture](SCIFACT_COMPACT_PROTOCOL.md) has started with 128 scheduled episodes on those same 32 training tasks. Every arm gets the pinned decoder. Gold is scored after all predictions, with errors and regressions retained. This is shared infrastructure, not a contribution. Do not pool repeated task variants as independent observations or present a serial GPU time difference as a peer-network gain.

Next: finish that capture, compare quality/costs and audit false-positive filtering. A new peer verification/acquisition mechanism must beat capable single-agent pruning, fixed and adaptive controls with the same observations and tools, and survive central emulation. Generic portfolios, dependence awareness, minimax planning, shared state and equal workers alone fail the novelty gate. Undermind prior-art audits are in [research sources](sources/undermind-response-portfolio-audit-2026-11-28.md). Further focused research follows the measured failure mechanism.

[Latest readiness receipt](../evidence/compact-protocol-2026-11-28/attempt2-receipt.json), [full capture report](RESPONSE_PANEL_REPORT_2026-11-28.md), [fragment report/commands](SCIFACT_FRAGMENT_AUDIT.md), [architecture/graphs](ARCHITECTURE_STATUS.md), [all attempts](ATTEMPTS.md), [persistent-model controls](FIXED_MODEL_CONTROL.md), [GPU notebook](../notebooks/Colab_SciFact_Compact_Panel.ipynb). Full prompts/claim text and gold-only task choices remain private on D:. No new LaTeX results draft has been compiled; the author must supply initial manuscript prose under the checked venue policy.
