# MuSiQue-Full readiness and retrieval diagnostic — 29 November 2026

**Decision:** MuSiQue-Full is suitable for the next *development* pilot of a missing-hop, source-sharded workflow. This release establishes the dataset contract and a large retrieval gap, not a HiveFlow advantage. The central question-only BM25 control is ahead of the initial peer top-one policy. No LLM method, official dev/test case, or result-bearing paper draft was run.

## Hosted receipts

| Item | Observed receipt |
| --- | --- |
| Code | `06131a1f2690fd36be24fefd20b4658e2a98f880` for the corrected policy projection; `48dab4f3d2ddb6a8f60c6c0b776cce3fa8b696fc` is the pre-correction preparation candidate |
| Colab contracts | 192 passed, 2 skipped on the corrected source; a subsequent private-view contract source passed 193 tests, 2 skipped |
| Official data | MuSiQue v1.0 zip, SHA-256 `98f839bf2fd5319f5c688aed77901a6d5c30b3b9f9f691ab9a8ecafb045ee0cd`; only `data/musique_full_v1.0_train.jsonl` opened, member SHA-256 `b1cd998f7e0e2838d6fda024e4ad1eb0e7fc3edefdadb0bd9b5b10b0907f2034` |
| Source contract | 39,876 train rows, 19,938 distinct group IDs with one answerable and one unanswerable row each; 0 answerable support/decomposition set mismatches |
| Selection | 120 groups per 2/3/4-hop stratum, 360 groups and 720 variants; frozen ID ranking salt `hiveflow-musique-full-development-v0`; no gold-support-based selection |
| Corrected manifest/profile | Manifest hash `5671037a86388a34b0ee4b6cf11cb1842314cb7d14cac3ac88f36a5c0b5bcabe`; profile hash `d26a4db51684ed8cc5d8aad65b24b731b37d1a23d099188f874b37f25f903206` |
| Private Drive archive | `My Drive/HiveFlow/2026-11-29-musique-readiness/hiveflow-musique-full-train-development-v1.tar.gz`, 4,014,451 bytes, read-back SHA-256 `1d080b2cbf65149f93e78cf97fcac3e0a8da281efde27ba4a2ab39a884dc0ef1`, 1,444 members, no official dev/test or confirmation |
| Private peer-view audit | Source `61f43e950b136053bba4fab0e777e12443561069`; 720 cases, 2,880 peer views, 2,864 initial paragraphs and 16 empty views; audit hash `aab0fea8147bd7fa7736d364065d8071a5f40bb05ebb96d3e52c685f4c0ce722`; Drive JSON 414 bytes, read-back SHA-256 `3ed1374bef61360a392d746c9a99a8a2f6885c3c948ea5c1a413522f348b4c24` |

The [executed Colab notebook](https://colab.research.google.com/drive/1jvcZ5JFYWa2O4m_wTgYLUS2y2rpmDHlg?authuser=1) shows the source checkout, tests, preparation/profile output, the policy-field contract and the Drive read-back receipt. Its older cells also contain the preceding ContraQA audit. The private archive has 720 policy files, 720 scorer-only gold files, manifest and per-case profile. The first `v0` archive was retained, not silently overwritten: it exposed an opaque group ID and hop stratum in public policy input. No model was run against it. The corrected `v1` policy file has exactly `case_id`, `question`, `peer_count` and `paragraphs`; each paragraph carries index/title/text/holder/root, not support or answer labels. A subsequent hosted audit of the corrected code checked **2,880** peer views over 720 cases: 2,864 initially surfaced one locally held paragraph, 16 had no local paragraph, and every view respected its holder. This verifies the view constructor; the future LLM runner must still use it consistently.

## Numerical comparison: retrieval only

Case-local BM25 scores title plus paragraph text against question tokens. `peer top-one` chooses one highest-ranked paragraph from every nonempty private holder store. `global top-K` chooses the same number of highest-ranked paragraphs from all stores using the same BM25 scores. Both are **question-only, zero-LLM** diagnostics; complete support-set coverage is a necessary source condition, not proof of an answer or semantic understanding.

| Stratum | Cases | Peer top-one has all annotated supports | Global top-K has all annotated supports | Gold supports in ≥2 holders | Cross-peer + peer top-one missing ≥1 support |
| --- | ---: | ---: | ---: | ---: | ---: |
| Answerable | 360 | 33 (9.2%) | 47 (13.1%) | 327 (90.8%) | 294 (81.7%) |
| Unanswerable | 360 | 110 partial-support sets | 139 partial-support sets | 127 partial-support sets | 101 partial-support sets |

The unanswerable rows do **not** have a complete answer chain even when every annotated partial support paragraph is retrieved; do not interpret their 110/139 figures as answerable completion. **302/360** unanswerable variants retain at least one annotated supporting paragraph. Across all 720 cases, the peer selection hits 717/1,592 annotated support paragraphs and covers 143 support sets; global top-K hits 805/1,592 and covers 186. The 2/3/4-hop pooled cases have 65/143/187 cross-peer missing-support cases out of 240 each; this rises with hop complexity but includes unanswerable variants and cannot be used as downstream accuracy.

The full train is imbalanced by hop (28,752 rows 2-hop; 8,774 3-hop; 2,350 4-hop). The balanced 360-group development subset is intentional for a pilot; report both stratum-weighted and natural-distribution estimates later. The earlier ad hoc whole-train lexical diagnostic found a large missing-hop rate, but it used a different unpublished ranker. This fixed BM25 profile supersedes it for reproducible selection and numeric claims.

## Benchmark and novelty limits

[MuSiQue](https://arxiv.org/html/2108.00573) was built to reduce disconnected reasoning shortcuts and supplies deliberately paired answerable/unanswerable questions. The [official repository](https://github.com/StonyBrookNLP/musique) has the evaluator and warns that its seed single-hop questions may overlap pretraining data. Its support is **paragraph-level**; there are no natural contradictory-source labels or sentence-offset ground truth. The four holders are a reproducible *synthetic* sharding of one context, not independent real institutions. Exact source hashes test provenance, not semantic support.

The [Undermind benchmark search](https://app.undermind.ai/projects/ac6a3582-5439-405e-aa89-26eba586dfdd?path=/Verified%20long%20source%20evidence%20benchmarks%20after%20ContraQA%20audit) returned 231 papers and recommended MuSiQue with QASPER as a complementary long-document test; that synthesis is based on abstracts and metadata. Full-text checks of [XpandA](https://arxiv.org/html/2505.20625) show question-guided exploration and selective replay; [SPD-RAG](https://arxiv.org/html/2603.08329) has document-specific agents with a coordinator. A [matched-thinking-token study](https://arxiv.org/html/2604.02460) finds a single agent typically at least competitive on MuSiQue 4-hop. These are serious disconfirmation controls. Undermind full-PDF reads were still rate-limited until 00:00 UTC, so the intended narrower novelty check remains open.

**Strength:** a large annotated missing-hop development pool, paired insufficiency controls, official scorer, pinned source bytes, and a gold-blind policy projection. **Weakness:** initial peer retrieval is worse than global BM25, sharding is simulated, and no agent interaction or model answer has been tested. **Paper readiness:** below the IJCAI novelty and result gates; no reason to open confirmation or compile new result-bearing LaTeX yet.

## Reproduce and next version

Run the following on hosted Colab using the official zip downloaded by its `download_data.sh`; the commands intentionally read the train member only. Set `PYTHONPATH=src:.` for this source checkout. The private archive can be used to reproduce the profile without redownloading, after verifying its SHA-256. Do not give the policy the `gold_sealed_until_scoring` directory.

```bash
git clone https://github.com/dakiemdarktharr/hive.git /content/hive-repro
cd /content/hive-repro
git checkout --detach 06131a1f2690fd36be24fefd20b4658e2a98f880
PYTHONPATH=src:. python -m pytest -q tests
PYTHONPATH=src:. python scripts/musique_prepare.py --root . --zip /content/musique_v1.0.zip --out /content/musique-prepared-v1
PYTHONPATH=src:. python scripts/musique_profile.py --prepared /content/musique-prepared-v1 --out /content/musique-profile-v1.json
git fetch origin main
git checkout --detach 61f43e950b136053bba4fab0e777e12443561069
PYTHONPATH=src:. python scripts/musique_peer_view_audit.py --root . --prepared /content/musique-prepared-v1 --out /content/musique-peer-view-audit.json
```

Next version: enforce each peer's private initial view, implement typed obligation/request/response and bounded-search receipts, freeze a development model pilot with central adaptive, XpandA/ReAgent adaptations, no-message and exact-emulator controls. Measure official answer/support/sufficiency, answerability, source coverage, calls, tokens, bytes and failures; keep initially sufficient ordinary controls and all unanswerable variants. Repeat the Undermind full-text novelty audit after quota reset. Promote only a genuine cost-quality advantage over strong non-emulator controls with exact-emulator parity and a sealed confirmation plan.
