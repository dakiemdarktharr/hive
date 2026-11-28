# SciFact original-format pruning pilot: complete development result

**Decision: no paper-ready HiveFlow advantage.** The original output format restores the earlier direct and peer-union quality, but fixed pruning trades away true evidence to improve empty-answer behavior. Peer-prune offers no complete-success advantage over the matched direct-prune control, costs more tokens, and has two budget failures. These are six baseline arms; no new adaptive peer-interaction algorithm was tested.

## Frozen run and validation

The [pre-outcome plan](SCIFACT_NATIVE_PILOT_ANALYSIS_PLAN.md) fixed 32 previously used SciFact **training** claims × six methods, one seed (197), and the full schedule before scores were inspected. The model was Qwen2.5-7B-Instruct, revision `a09a35458c702b33eeacc393d103063234e8bc28`, NF4 on one Colab Pro+ Tesla T4, temperature 0.5, maximum 384 new tokens and 16,384 context. Every arm had BM25 top-three retrieval, at most four model calls, 24,000 reserved tokens and eight tool attempts. Original full-label JSON output used the shared LMFE 0.11.3 constrained decoder. Training labels were unavailable to the workflow and loaded only after all raw predictions were saved. This is a **serial logical-agent** run on one GPU, not a multi-machine fault or network-partition experiment.

Capture source [`25f3bee`](https://github.com/dakiemdarktharr/hive/commit/25f3beef0ee675c7c7f78c9ff286c5d07df11200), freeze `aaa2d9fa368b198283c9ede473977e9fff7ea24da657de94ba18371ea76cc96b`. All **192/192** scheduled result, score and progress files are present. Hosted same-source contracts passed **117/117** in 3.703 s; the real Qwen tokenizer/decoder fixtures passed **7/7** before inference. The 230,848-byte private Colab archive has SHA-256 `c6e6fc92a6369dafc47da079cc87d126e60bdb2676ae41aef7dc88da4c225391`; its prompts, source abstracts and generated text remain private. The [public numerical capture and receipt](../evidence/native-pruning-pilot-2026-11-28/attempt1-receipt.json) retain all six arms and their failures.

The pinned official SciFact scorer matched the native scorer in **1,188/1,188** final metric comparisons and **12/12** pre-pruning metric comparisons, with zero mismatches. The evaluator-only audit source was [`b30105b`](https://github.com/dakiemdarktharr/hive/commit/b30105b58e0a759f14fa9515fcdfecda52f24cbd); the private audit archive is 333,424 bytes, SHA-256 `621a088e32a9f3c8307214d429738ccbda7ded47eab2e86746521d0bcb944b8d`. Its [public numerical audit](../evidence/native-pruning-pilot-2026-11-28/attempt1-audit-receipt.json) includes scorer parity, paired outcomes and pruning transitions. The 32 direct extraction prompt hashes match the older original-format capture exactly; all 32 direct-prune initial packets match direct, and all 32 peer-prune initial packets match peer-union. This isolates the *within-run* keep/drop transition, while the old-versus-new run still differs in decoding and stochastic execution.

## Results on the 32 reused claims

“Complete” requires the original rationalized abstract answer and no runtime error. Fourteen claims have no gold evidence. Tokens include input and output; wall time sums serial episode durations. Pooled F1 values use aggregate scorer counts, not a mean of per-claim F1.

| Method | Abstract F1 | Sentence F1 | Complete /32 | Empty-gold complete /14 | Nonempty complete /18 | Errors | Model calls | Total tokens | Wall s |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Direct | 0.3729 | 0.2595 | 10 | 3 | 7 | 0 | 32 | 58,173 | 244.9 |
| Direct refine | 0.2951 | 0.2044 | 7 | 3 | 4 | 0 | 64 | 119,738 | 441.6 |
| Direct vote | 0.3333 | 0.2388 | 8 | 3 | 5 | 0 | 97 | 176,207 | 719.0 |
| Peer union | 0.3692 | 0.2390 | 9 | 4 | 5 | 0 | 98 | 79,106 | 246.1 |
| Direct prune | 0.3429 | 0.3529 | 14 | 11 | 3 | 0 | 60 | 106,248 | 303.3 |
| Peer prune | 0.3784 | 0.3291 | 14 | 11 | 3 | 2 | 123 | 122,562 | 310.5 |

Task-paired complete outcomes show direct-prune versus direct: **9 wins, 5 losses, 5 both, 13 neither**; peer-prune versus peer-union: **9 wins, 4 losses, 5 both, 14 neither**. Peer-prune versus direct-prune is **3 wins and 3 losses**, with 11 both and 15 neither. Peer-prune adds **16,314 tokens** and **63 completed model calls** over direct-prune. The net complete gains are concentrated in empty-gold claims: direct pruning changes 3→11 empty successes and 7→3 nonempty successes; peer pruning changes 4→11 and 5→3. Its two failures are `model_call_budget_exhausted` after the peer extraction consumed the common four-call limit. No error was dropped from the table.

The reviewer removed many false packets, but also true ones. Direct-prune kept **6 correct / 8 incorrect** packets and removed **5 correct / 19 incorrect**; pooled abstract F1 moved **0.3729→0.3429**. Peer-prune kept **7 correct / 9 incorrect**, removed **5 correct / 21 incorrect**, and left two packets unresolved after budget errors; pooled abstract F1 moved **0.3692→0.3784**. Its sentence F1 rose more clearly, **0.2390→0.3291**, while nonempty complete accuracy fell. “Correct” here means original SciFact rationalized abstract correctness, not unrestricted scientific truth.

A follow-up evaluator-only audit at source [`4c28bd9`](https://github.com/dakiemdarktharr/hive/commit/4c28bd9aa395f2e3be22c1a8893288fb3f41fe9b) split those outcomes by proposed label. It passed **117/117** hosted contracts and repeated **1,188/1,188 + 12/12** official metric matches on the *same frozen predictions*. All ten correct packets removed across both arms are `CONTRADICT`; no correct `SUPPORT` packet was removed. Direct-prune removed **5 correct and 12 incorrect** contradiction packets, keeping **1 correct and 0 incorrect**. Peer-prune removed **5 correct and 17 incorrect**, keeping **1 correct and 1 incorrect**; one further contradiction packet and one support packet had no review verdict after budget failure. This is a specific, testable false-veto pattern, not proof that contradiction-specific appeals will work. The [label-audit receipt](../evidence/native-pruning-pilot-2026-11-28/attempt1-label-audit-receipt.json) pins its public aggregate; the 334,248-byte private packet-level archive, SHA-256 `e16d8c0c7ec41a7e60264cc137e5c076a719f5b7d4dd2e10e384c275d2d31931`, preserves every adjudicated and unresolved packet.

The offline gold-guided oracle completes **26/32** tasks from captured whole outputs or partial packets within the captured budget envelope; **zero** task requires combining two captured methods. Fourteen of the 26 are free empty-evidence answers. Fifteen of 18 nonempty claims have all gold abstracts in the retrieved top three; the other three have an acquisition ceiling under this fixed retrieval view. The oracle uses hidden gold and cannot be an online routing or pruning policy.

For context, the older original-format 32-claim capture had direct F1 **0.3793** and peer-union **0.3692**; the compact-format capture regressed to **0.1887** and **0.2400**. The present format restores roughly the original performance; the exact direct prompt hash match alone does not attribute the difference to a specific decoder or representation change.

## Strength, weakness and next release

**Strength:** the full-label protocol runs without extraction format errors in direct, refinement and direct-prune; identical initial packets make the pruning transitions interpretable. Fixed pruning helps reject unsupported evidence and improves empty-evidence and sentence-label scores. The official scorer and source pins are checked independently.

**Weakness:** pruning removes five correct packets in each branch, halves nonempty complete success for direct (7→3), and leaves peer-prune with budget failures. Its nominal F1 edge over direct is 0.0055 on one reused development seed, with more than twice the tokens and no matched-central advantage. The apparent 14/32 complete rate includes 11 empty-gold claims. One T4, one model and one seed do not establish generality, uncertainty coverage, or IJCAI competitiveness. Neither fixed review nor equal peer identity is a novel contribution.

**Next version:** use these training errors to design a source-grounded, contestable keep/drop obligation, with explicit attention to unsupported versus genuine `CONTRADICT` packets. A peer should request a new source only when it can specify an unresolved evidence gap; 15/18 nonempty claims already have all gold abstracts in the initial top three. Preserve equal permissions among peers. Freeze an explicit activation rule using public signals, then implement a capable centralized HA policy with the same prompt, source access, tools, decoder and budget, plus single-agent contestation and fixed pruning controls. Compare matched task outcomes, full quality/cost Pareto curves, correct contradiction rescue versus false contradiction retention, retrieval-miss cases and ordinary claims over repeated independent runs. Distinguish model abstention from rule-imposed abstention and runtime failure, as motivated by [Pavlíček et al.](https://arxiv.org/html/2611.29697v1). Lock a genuinely untouched split before any confirmatory test. A new results manuscript and LaTeX/PDF remain gated on a positive held-out effect that survives these comparisons and the targeted novelty search.

### Reproduce the completed evidence steps

The hosted [pilot notebook](../notebooks/Colab_SciFact_Native_Pruning_Pilot.ipynb) contains the frozen inference commands. To repeat the official audit on Colab, check out `b30105b58e0a759f14fa9515fcdfecda52f24cbd`, install `requirements-colab.txt`, then run the following in that Colab runtime. The input ZIP and its SHA-256 are immutable; use a new output directory.

```bash
python scripts/colab_contracts.py --source-ref b30105b58e0a759f14fa9515fcdfecda52f24cbd --out /content/NEW_AUDIT_CONTRACTS
python scripts/scifact_fragment_audit.py --data /content/hiveflow-scifact-data --out /content/NEW_NATIVE_PRUNING_AUDIT --readiness /content/NEW_AUDIT_CONTRACTS/manifest.json --package-ref 866a30ac316ce2ee51e116d61f7f5f2f1c49edbc --package-sha256 b959779c6d67f02f882d72642b284d3bebf008b3678331081277d8b59057e41f --package-path evidence/native-pruning-pilot-2026-11-28/attempt1-numerical.zip --freeze-hash aaa2d9fa368b198283c9ede473977e9fff7ea24da657de94ba18371ea76cc96b
```

The local commands below only recover and package **already executed** artifacts; they do not run scoring or inference. The original hosted audit log is in the private archive, while the [public audit receipt](../evidence/native-pruning-pilot-2026-11-28/attempt1-audit-receipt.json) pins its source and input package.

```powershell
python scripts/recover_colab_archive.py --notebook D:\hive\results\hiveflow\native-pruning-pilot-executed.ipynb --archive D:\hive\results\hiveflow\native-pruning-pilot-attempt1.tar.xz --extract-dir D:\hive\results\hiveflow\native-pruning-pilot-attempt1 --artifact hiveflow-scifact-native-pruning-pilot.tar.xz
python scripts/publish_scifact_evidence.py --raw-dir D:\hive\results\hiveflow\native-pruning-pilot-attempt1\evidence --raw-archive D:\hive\results\hiveflow\native-pruning-pilot-attempt1.tar.xz --destination evidence\native-pruning-pilot-2026-11-28 --stem attempt1
python scripts/publish_scifact_audit.py --extracted D:\hive\results\hiveflow\native-pruning-audit-attempt1 --raw-archive D:\hive\results\hiveflow\native-pruning-audit-attempt1.tar.xz --destination evidence\native-pruning-pilot-2026-11-28 --stem attempt1-audit
```

The publishers refuse to overwrite existing receipts; use fresh destinations when repeating a run.
