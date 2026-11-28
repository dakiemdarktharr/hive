# Contestable contradiction veto: replay readiness, no effectiveness result

**Decision on 2026-11-28: ready to attempt the frozen development replay on Colab T4; no new HiveFlow advantage or paper result has been measured.** Colab Pro+ twice returned “No backend with GPU available” for the T4 notebook. The CPU fallback was declined. The replay notebook has not executed its inference cell, so no rescue rate, false-restoration rate, F1 or complete-success result exists for the new policy.

## What is implemented

The [prototype](../src/hiveflow/scifact_appeal.py) reuses the 32 SciFact **training** claims and their already frozen direct-prune and peer-prune proposal/review states. Each branch selects the lowest numeric document ID among publicly vetoed `CONTRADICT` packets; it never selects an error using gold. For each branch and claim, three scheduled arms run with two additional model calls and at most 12,000 reserved tokens: a typed appeal framed as coming from another equal peer, the same typed appeal framed as self-reconsideration, and two repeated K/N reviews. The responder can restore only the original packet. Every arm receives the same full source abstract and original review state. The driver orders calls and enforces the budget; it does not choose labels. These are serial logical agents on one hosted GPU, not independent machines.

The typed JSON carries source sentence IDs, a claim facet, a contradiction explanation and a plausible reason for the veto. Deterministic validation checks schema, duplicate keys, sentence ranges and source hash. It cannot check semantic entailment. This prototype does **not** yet implement quote hashes, new-source acquisition, persistent agent memory, or an end-to-end centralized HA comparison. On direct-prune states the appeal actor is a newly assigned logical peer; it is not the original direct extractor. The peer and self arms use the same model weights and source, so any difference in this replay is a role-framing effect, not proof of independent agent knowledge.

The [config](../configs/scifact-appeal-replay.json) pins Qwen2.5-7B-Instruct revision `a09a35458c702b33eeacc393d103063234e8bc28`, NF4, temperature 0.5, 384 new tokens, 16,384 context and LMFE 0.11.3. The public pilot package SHA-256 is `b959779c6d67f02f882d72642b284d3bebf008b3678331081277d8b59057e41f`; SciFact archive SHA-256 is `11c621288d41ac144d29b13b0f8503b3820b7d6e8b1f6ff24dff335c196d76be`. The CPU preparation produced freeze `7ecf8e88008151269508e1f2453d679cf2aa007461c46ac848ae5f930218466e`: **192 scheduled episodes**, comprising 32 claims × two prior branches × three replay arms. The public trigger activates on 17 direct-prune and 18 peer-prune states; two peer-prune base states have prior budget errors. All 192 remain scheduled. This CPU freeze is a preparation audit; the T4 notebook creates its own fresh same-source freeze before inference.

## Hosted readiness and retained failures

At source [`5d4791b`](https://github.com/dakiemdarktharr/hive/commit/5d4791b4089587ef5d1aa0308dc402184f802efe), hosted CPU contracts passed **127/127**, but the real Qwen tokenizer plus LMFE rejected one legal appeal fixture at token 41 (`'.","'`) where a free-text sentence ended. This is a decoder fixture failure, not a model or task failure. The source was amended to avoid that particular tokenization in the fixture; the schema and runtime model generation were not proved safe for every possible string.

At source [`a0145a3`](https://github.com/dakiemdarktharr/hive/commit/a0145a3cf0122661442800ca7eee2c4c79bd8a97), hosted CPU contracts again passed **127/127** (4.10 s reported by pytest), all **4/4** real-tokenizer JSON fixtures admitted every token and EOS, and preparation verified the pilot package, SciFact archive, retrieval order and complete 192-case schedule. No model weights were loaded in these checks. The [receipt](../evidence/contestable-veto-readiness-2026-11-28/attempt1-receipt.json) pins both attempts and both private archives. The complete readiness archive is `D:\hive\results\hiveflow\appeal-readiness-attempt1.tar.xz` (31,840 bytes, SHA-256 `32b4b61eef795900524fbe21250226540c6b656db147674830d19bfafd9c27c4`); the first decoder failure and token trace are `D:\hive\results\hiveflow\appeal-readiness-failure-attempt1.tar.xz` (604 bytes, SHA-256 `cf4b24b06012de0649563141d0afa62aebe84b832cc240105d422ee493ce29c7`). Both were recovered from the executed Drive notebook and checked against the Colab checksums. The private preparation archive includes retrieved source text and is not published in the public repository.

## Numerical context, strengths and weaknesses

The only effectiveness numbers still belong to the preceding [six-arm pilot](SCIFACT_NATIVE_PRUNING_PILOT_REPORT.md) on the same 32 reused training claims:

| Prior arm | Abstract F1 | Sentence F1 | Complete /32 | Nonempty complete /18 | Errors | Calls | Tokens |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Direct | 0.3729 | 0.2595 | 10 | 7 | 0 | 32 | 58,173 |
| Direct prune | 0.3429 | 0.3529 | 14 | 3 | 0 | 60 | 106,248 |
| Peer union | 0.3692 | 0.2390 | 9 | 5 | 0 | 98 | 79,106 |
| Peer prune | 0.3784 | 0.3291 | 14 | 3 | 2 | 123 | 122,562 |
| New appeal replay | **not run** | **not run** | **not run** | **not run** | **not known** | **not known** | **not known** |

The prior reviewer removed five correct contradiction packets per pruning branch, alongside 12 and 17 incorrect contradiction packets. **Strength:** the new replay tests whether a bounded source-grounded appeal can separate those errors while retaining all inactive and failed cases. **Weakness:** the prior peer-prune has no complete-success edge over direct-prune, costs more and loses nonempty cases; the new peer/self contrast is only role framing on one model. Four tokenizer fixtures and structural tests establish launch readiness, not model behavior or scientific novelty. The earlier pilot also lacks a capable centralized HA alternative. The [Undermind full-text audit](sources/undermind-contested-veto-fulltext-2026-11-28.md) finds substantial overlap with debate, challenge-aware retrieval, progressive RAG and equal-peer advice. IJCAI readiness is **no**.

## Next release and decision gate

1. When a Colab Pro+ T4 is available, run the [single-cell notebook](../notebooks/Colab_SciFact_Contestable_Veto_Replay.ipynb) from an unchanged checkout. Archive every raw prediction, prompt, attempt, cost, error and source/manifest hash. Do not replace failed episodes or switch to local GPU/model APIs.
2. Compare peer typed appeal, self typed appeal and repeat review on all 32 claims and the public trigger slice, with paired complete success, pooled abstract/sentence F1, correct-veto rescue, false restoration, errors and realized calls/tokens/wall time. The frozen development filter requires at least **3/5** correct rescues and at most **2** false restorations per branch; a pass must also beat the matched self and repeat controls at a defensible cost. This is only a development filter.
3. If the mechanism passes, freeze a new end-to-end training schedule with a capable centralized HA alternative, an exact centralized emulator, matched access/budgets, quote-hash and acquisition ablations, and repeated runs. If it does not pass, keep the negative result and redesign the mechanism before touching an untouched split.
4. Only after a prespecified held-out result is positive on ordinary and mechanism-active cases, and weaknesses are disclosed, revise and compile the result-bearing single-author LaTeX/PDF.

### Reproduce the hosted readiness gate

Run in a **new hosted Colab runtime** with `requirements-colab.txt` installed, at source `a0145a3cf0122661442800ca7eee2c4c79bd8a97`. Each output directory must be new.

```bash
python scripts/colab_contracts.py --source-ref a0145a3cf0122661442800ca7eee2c4c79bd8a97 --out /content/NEW_APPEAL_CONTRACTS
python scripts/scifact_appeal_decoder_audit.py --out /content/NEW_APPEAL_DECODER.json --readiness /content/NEW_APPEAL_CONTRACTS/manifest.json
python scripts/scifact_appeal_replay.py prepare --root /content/HiveFlowEvidenceDiagnostics --pilot-zip /content/HiveFlowEvidenceDiagnostics/evidence/native-pruning-pilot-2026-11-28/attempt1-numerical.zip --data /content/hiveflow-scifact-data --out /content/NEW_APPEAL_REPLAY
```

The T4 [notebook](../notebooks/Colab_SciFact_Contestable_Veto_Replay.ipynb) runs the same gate and then `run` with its own same-source readiness manifest. To recover the already executed CPU archive locally without scoring or inference:

```powershell
python scripts/recover_colab_archive.py --notebook D:\hive\results\hiveflow\appeal-readiness-executed.ipynb --archive D:\hive\results\hiveflow\appeal-readiness-attempt1.tar.xz --extract-dir D:\hive\results\hiveflow\appeal-readiness-attempt1 --artifact hiveflow-appeal-readiness-2026-11-28.tar.xz
```
