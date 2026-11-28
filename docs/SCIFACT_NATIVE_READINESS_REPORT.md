# Original-format decoder readiness — 28 November 2026

**Status:** source `25f3beef0ee675c7c7f78c9ff286c5d07df11200` passed hosted CPU readiness. It has produced no new model predictions or quality gain. The prior compact regression remains part of the comparison.

The first native attempt passed 117 tests but failed a real Qwen-tokenizer fixture: LMFE 0.11.3 blocked a valid third rationale sentence under nested `maxItems: 3`. The complete [failed attempt](../evidence/native-protocol-2026-11-28/attempt1-receipt.json) is retained. The repaired schema leaves the one-to-three rationale check to the original native post-validator. It still restricts public document/sentence references and requires the original full-label JSON shape. The original v2 extraction prompt is byte-identical in code; GPU prompt hashes remain to be checked on actual calls.

| Hosted CPU check at the repaired source | Result |
|---|---:|
| Same-source contract tests | 117/117 passed, 4.89 s |
| Qwen tokenizer/LMFE prefix and EOS fixtures | 7/7 passed, including three documents and a 25-sentence abstract; tokenizer setup 9.376 s |
| Original pinned SciFact scorer on completed compact predictions | 792/792 comparisons match; 0 mismatches |
| Model weights or inference in this audit | None |

The official-scorer recheck uses the immutable 128-prediction compact package, SHA256 `e10b04175e42abd9507ab0e12c431dbed4b809b36e388805288ba05e4bc88d0a`, freeze `eeb4fedc260b5ee3d167b4ffc53e99ccf97cd328d8b6cb7794f7f5f62affdb61`. It does **not** rescore outputs from the repaired native protocol. Its gold-guided offline ceiling, including a free valid empty answer, is 19/32 for completed packets, accepted partial packets and same-label sentence union, within or without the captured budget. Fourteen of those tasks have empty gold; zero successful tasks require combining captured methods. The best single captured method after gold-only pruning reaches 19/32. This is a ceiling using forbidden online knowledge, not workflow performance.

| Same 32 training claims, one seed | Original full-label, unconstrained capture | Compact v3 capture | Repaired full-label constrained protocol |
|---|---:|---:|---:|
| Direct rationalized abstract F1 | 0.3793 | 0.1887 | No model run |
| Worker-union rationalized abstract F1 | 0.3692 | 0.2400 | No model run |
| Direct / worker complete success | 9 / 9 of 32 | 5 / 12 of 32 | No model run |
| Direct / worker protocol errors | 1 / 0 | 0 / 0 | No model run |
| Gold-guided completed-packet ceiling, including 14 empty cases | 26/32 | 19/32 | No model run |

The compact prompt, representation and decoder changed together, so this table does not isolate the cause of the semantic regression. Restoring the old prompt while retaining constrained sampling is the next controlled test. The shared validator still rejects duplicates, overlong rationales and inconsistent empty labels; decoder compliance cannot be counted as scientific correctness. The two K/N reviewer schemas passed an exploratory hosted-tokenizer probe, but that probe is not a frozen effectiveness result.

**Strength:** the original scorer and format now have a reproducible Colab readiness gate, with the decoder failure retained. **Weakness:** one model, one seed and reused training claims; no adaptive peer collaboration, quality recovery or held-out evidence. The current workflow is not IJCAI-ready. Equal-rank peers and shared infrastructure remain design constraints, not measured advantages.

## Next release

Run the frozen 32-claim × six-arm original-format pilot: direct, self-refine, vote, worker union, direct-prune and peer-prune. Both pruning arms receive the same full sources, review schema, model, decoder and budgets. Save all 192 outcomes, repairs, failures, calls, prompt hashes, tokens, time and memory before evaluating gold. Compare paired complete-task and native F1 outcomes; separate false-positive removals from lost true evidence. Check the native extraction prompt hashes against the old v2 capture. A positive fixed-pruning result would still require a new adaptive agent-to-agent mechanism and a capable centralized emulator before unseen-task confirmation.

Reproduce the CPU gate in [Colab notebook](../notebooks/Colab_SciFact_Native_Protocol_Checks.ipynb) at source `25f3bee`; it invokes `scripts/colab_contracts.py`, `scripts/scifact_decoder_audit.py` and `scripts/scifact_fragment_audit.py` with pinned package/freeze hashes. The prepared [GPU pilot notebook](../notebooks/Colab_SciFact_Native_Pruning_Pilot.ipynb) is separate. [Public numerical archive and receipt](../evidence/native-protocol-2026-11-28/attempt2-receipt.json) preserve the tokenizer checks, scorer parity, oracle aggregates and hashes. Complete raw audit archive stays on D: (221,180 bytes, SHA256 `57d2f68fe50052876c31ec981d85694a8f9cc3c4d766843e678db9523451e9c1`) because it contains gold-guided choices and full corpus-derived scorer inputs.
