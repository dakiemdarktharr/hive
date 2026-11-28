# ConfRAG reader viability v1 — development pilot, 29 November 2026

**Decision: stop before peer rereading on this input.** A complete source-local reading and central synthesis arm was worse than a one-call central reader on four new development cases while using six times the model calls. Neither arm produced an exact five-source answer partition. The source-card layer was especially weak on conflict cases. This is an eight-episode integration and viability pilot, not evidence that a new HiveFlow workflow helps.

## Frozen scope and audit receipt

| Item | Captured value |
| --- | --- |
| Source | `1c9116a85a96c9b18b2d4cccadebfb323f4ba638` |
| Freeze hash | `e7043f9a5dce0196308895ce890d24f9a3d316b774ff527bdf3c5fd90614a4c8` |
| Schedule | 2 conflict and 2 non-contradicts development cases, indices 20–21 of each frozen stratum, outside earlier eight-case baseline and 32-case retrieval schedules; both arms on every case, one seed each |
| Common input/output | Five hash-selected websites, prose-ranked three original 1100-character windows per website; fixed five-source keyed JSON partition and deterministic formatter |
| Model | Qwen2.5-7B-Instruct revision `a09a35458c702b33eeacc393d103063234e8bc28`, NF4, temperature 0, 1024 new-token cap, LM Format Enforcer 0.11.3; one Colab Pro+ T4 process |
| Hosted checks | 183/183 tests passed before inference; 8/8 raw, 8/8 Drive mirrors with matching per-file SHA-256, 8/8 scores; no failed episode omitted |
| Private archive | `My Drive/HiveFlow/2026-11-29-confrag-reader-v1/hiveflow-confrag-reader-v1-attempt1.tar.gz`, 161,281 bytes, read-back SHA-256 `ef430b2ebeb070d5d031a2417143b4fa3ee89793c4ba6047d3ed12f5114cbe46` |

The [executed Colab notebook](https://colab.research.google.com/drive/1CWxr-e4oXGbLpFnzVVCl3qhE_oGZiTxE?authuser=1) records the hosted commands, stdout and archive check. The private archive includes the manifest, source/model receipt, all raw outputs and prompts, failed card validations, ledger, score rows, test XML and package list. Development gold was opened by `score` only after all eight raw episodes and mirrors existed. The 200-case confirmation split remains unopened. Research-use source text and gold are not in GitHub.

## Numerical comparison

Both arms used the same retrieval and final output contract. `central_keyed` read up to 15 windows in one call. `silo_keyed` made five source-reader calls, then one **central LLM synthesis** call. It is a baseline architecture, not the proposed equal-rank workflow. Both had a six-call cap per case; realized calls differ. Inference times are summed sequential T4 model time, not parallel latency.

| Arm / stratum | Cases | Exact partitions | NMI | Answer | Reason | Invalid final | Calls | Total tokens | Inference seconds |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Central keyed / all | 4 | 0/4 | .384 | .129 | .000 | 0/4 | 4 | 20,181 | 178.3 |
| Silo keyed / all | 4 | 0/4 | .242 | .072 | .000 | 0/4 | 24 | 26,332 | 306.0 |
| Central keyed / conflict | 2 | 0/2 | .396 | .000 | .000 | 0/2 | 2 | 9,780 | — |
| Silo keyed / conflict | 2 | 0/2 | .000 | .000 | .000 | 0/2 | 12 | 12,039 | — |
| Central keyed / non-contradicts | 2 | 0/2 | .371 | .258 | .000 | 0/2 | 2 | 10,401 | — |
| Silo keyed / non-contradicts | 2 | 0/2 | .485 | .144 | .000 | 0/2 | 12 | 14,293 | — |

Scores are from our [local implementation of the pinned ConfRAG formula](../src/hiveflow/confrag_metrics.py), with separate exact-partition checks. Original scorer execution parity for answer/reason remains unverified. The ordinary-stratum NMI for silo reading is higher on only two cases, while its answer score is lower. The overall central advantage is descriptive, with no uncertainty interval or generalization claim from four cases.

Of 20 `silo_keyed` source-reader cards, **4 were `supported` and 16 `unknown`**. All ten cards on conflict cases were `unknown`; four supported cards occurred in one non-contradicts case. Eight cards failed the application-level card contract. Raw inspection found they were syntactically valid model JSON with `status=unknown`, an empty answer, an explanatory reason, and a nonempty span ID. The code retained the failed raw calls and substituted an explicit unknown card for synthesis. This inconsistency is a contract-design issue; it does not imply that the model had a supported answer.

A post-hoc, gold-assisted *literal term* diagnostic found six `unknown` cards whose selected windows contained at least half the answer terms absent from the question. Some sources had high full-text overlap; other sources and windows had low or zero overlap. Term occurrence cannot establish that the source **semantically answers** the question. The 20 source rows are private at `My Drive/HiveFlow/2026-11-29-confrag-reader-v1/posthoc-lexical-source-diagnostic.json`, 6,806 bytes, SHA-256 `89b3ff3a7d96833f54ad8160bca25c87d110b79b74a4a57c00ce4507282ef70c`. This addendum was written after the archive and has its own hash.

## Strengths, weaknesses, and paper readiness

The fixed keyed format eliminated final structural failures in this pilot, and all arms received the same original-source windows and output format. That is useful infrastructure. Semantic answer and reasoning quality remain near the floor; the local-card arm loses both quality and cost to the central control. Its `supported` label has not been human-validated. A source window's exact offset certifies provenance only. The dataset's global `contradicts` flag and answer groups do not certify pairwise source entailment. No inter-agent challenge, reread, physical decentralization or high-availability test happened here. **There is no positive HiveFlow result, IJCAI-ready method claim, or basis to open confirmation or compile a result-bearing draft.**

## Reproduce on the author's Colab

Restore the private pinned [ConfRAG preparation archive](CONFRAG_BOUNDED_READINESS.md) to the dataset path, select a T4, mount the authorized Drive, and use fresh output/mirror directories. This script refuses overwrites. The commands reproduce the schedule and scoring process at the frozen source; model outputs may vary across sessions despite seeds.

```bash
git checkout --detach 1c9116a85a96c9b18b2d4cccadebfb323f4ba638
python scripts/colab_contracts.py --source-ref 1c9116a85a96c9b18b2d4cccadebfb323f4ba638 --out /content/new-reader-contracts
PYTHONPATH=src python scripts/confrag_reader_viability.py prepare --root . --dataset /content/hiveflow-confrag-prep-2026-11-29-attempt2/dataset --out /content/new-reader-pilot
PYTHONPATH=src python scripts/confrag_reader_viability.py run --root . --out /content/new-reader-pilot --readiness /content/new-reader-contracts/manifest.json --mirror /content/drive/MyDrive/HiveFlow/new-reader-mirror
PYTHONPATH=src python scripts/confrag_reader_viability.py score --out /content/new-reader-pilot
```

## Next release gate

1. Audit original source and selected span support on a frozen development sample, with explicit `supported`, `partial`, `not_supported` and `source_unanswerable` labels. Keep disagreements and distinguish retrieval misses from model abstention. The post-hoc lexical rows select diagnostic examples only and cannot substitute for semantic annotation.
2. Split source output into **candidate answer** and **support judgment**, allowing an uncertain candidate and explanatory span without pretending it is supported. Make the revised schema available to every central and peer arm. Test a prompt/contract repair on fresh development cases, with unsupported-answer rate as well as coverage.
3. If source-level support remains too sparse, stop using this ConfRAG slice as the primary mechanism benchmark. Audit a benchmark with explicit answer-bearing conflicting and ordinary evidence, then freeze a new split before any method comparison; do not discard this negative result.
4. Only after viable source cards, implement [peer-triggered rereading](PEER_REREAD_PROTOCOL_V0.md) and compare with central adaptive, card-only, ReadAgent-style, Tool-MAD-style, LongAgent-style and compute-matched controls. Expect exact-emulator parity. Keep confirmation sealed until positive development evidence, semantic audit and full-text novelty challenge all pass.
