# MuSiQue bridge-offer retrieval screen — development only, 29 November 2026

**Decision:** reject the bridge-offer retrieval rule as a standalone HiveFlow advantage. It improves annotated support coverage over static BM25 at the same number of surfaced paragraphs, but a matched **central adaptive** rule is better. No model answered a question; no official MuSiQue dev/test item was opened. The result narrows the next method question to bounded answerability/evidence obligations rather than entity-term retrieval alone.

## Hosted evidence and scope

| Item | Receipt |
| --- | --- |
| Source for matched control | `de2007511062b61c78c3aa57c4420e6950d055cf` |
| Colab contracts | 196 passed, 2 skipped |
| Prepared data | [MuSiQue-Full train development v1](MUSIQUE_READINESS_DEV_REPORT.md), manifest hash `5671037a86388a34b0ee4b6cf11cb1842314cb7d14cac3ac88f36a5c0b5bcabe`; 360 paired groups, 720 variants |
| Frozen screen | [`configs/musique-bridge-screen.json`](../configs/musique-bridge-screen.json): two extra surfaced paragraphs, 24 entity terms, β grid 0/0.5/1/2/4, all variants retained; confirmation disabled |
| Raw v1 | `My Drive/HiveFlow/2026-11-29-musique-readiness/musique-bridge-screen-v1.json`, 11,064,684 bytes, read-back SHA-256 `e437a9bae7500cfdb78077c91e544d3af434f3b4a3f3ec41c562aa8c6c80d835`, result hash `d5e9e6f235bfa3bb0cf3ce660f0d748ffba4c177b87f0e3b360625114fdd0764` |
| Prior first screen | Source `200f2bb3b913278ec0b0cfb90e565ea493e7398a`; all β and cases retained in `musique-bridge-screen-v0.json`, 5,650,286 bytes, SHA-256 `0b3408ffee37db6ea63d96f57df8951d5addc77f5635b0b853968a93320a27d2` |

The [executed Colab notebook](https://colab.research.google.com/drive/1jvcZ5JFYWa2O4m_wTgYLUS2y2rpmDHlg?authuser=1) contains both screens, tests, concise paired output and Drive SHA receipts. The screen verifies every prepared public/gold file against the manifest. The retrieval policy takes public text only; gold is loaded for scoring afterward. This is still a single-process simulation of four equal-rank holders, not an LLM or physical distributed-system result.

## Matched comparison

All arms use the same question BM25 index over the case's 20-ish paragraphs. `peer_initial` surfaces top one from each nonempty holder; `global_same_k` surfaces the same count from the whole case. Plus-two arms surface exactly two more paragraphs per case. Bridge requests contain up to 24 capitalized entity/year terms extracted only from initially surfaced text. Each holder scores its unseen candidates and offers at most two IDs/scores; the shared deterministic rule admits the top two. Central adaptive uses the same rule and β, but starts from global top-K. The **exact central emulator of the peer start** has identical selected indices by construction; it is a parity control, not an independent win.

For the 360 answerable variants, `all supports` means *every annotated supporting paragraph surfaced*. It is not answer accuracy, and a paragraph can be surfaced without the model understanding it.

| Retrieval arm | All supports / 360 | Support paragraphs hit / 1,080 | Surfaced paragraphs / 360 cases |
| --- | ---: | ---: | ---: |
| Peer initial top-one/holder | 33 | 467 | 1,432 |
| Global BM25 same K | 47 | 516 | 1,432 |
| Global BM25 K+2 | 70 | 618 | 2,152 |
| Peer offer, β=0 | 67 | 610 | 2,152 |
| Peer offer, β=0.5 | 92 | 635 | 2,152 |
| Peer offer, β=1 | 96 | 636 | 2,152 |
| Peer offer, β=2 | 93 | 633 | 2,152 |
| Peer offer, β=4 | 93 | 634 | 2,152 |
| Central adaptive, β=0.5 | 102 | 656 | 2,152 |
| Central adaptive, β=1 | 108 | 670 | 2,152 |
| Central adaptive, β=2 | 112 | 670 | 2,152 |
| Central adaptive, β=4 | 115 | 681 | 2,152 |

At β=1 versus global K+2, peer covers all supports in 44 cases only peer wins and 18 cases only global wins. Versus matched central adaptive β=1, the paired discordance reverses: **19** only peer versus **31** only central. The β grid was inspected on development, so selecting the best β afterward is exploratory. Central β=4 scores highest on this retrieval measure, but the downstream answerability/cost effect is unknown.

For the 360 unanswerable variants, `all annotated supports` refers only to **partial** support sets, not an answerable proof. Global K+2 covers 162 partial sets and hits 331/512 annotated partial supports. Peer β=1 covers 145 and hits 311; central adaptive β=1 covers 170 and hits 345. That difference could affect abstention in either direction and must be tested with model outputs and the official evaluator. The screen has no model calls or token use; it did not measure message bytes, inference latency or semantic support. Do not record those as zero-cost comparative wins.

## Interpretation, readiness and next release

**Strength:** the source-backed diagnostic is paired, budget-matched for surfaced paragraph count, gold-blind at retrieval time, archived with per-case selections and shows that bridge terms can recover supports beyond static question BM25. **Weakness:** the equal-rank peer start is worse than global initial retrieval and loses to the same adaptive rule from a central start. Entity overlap may select irrelevant passages, and it provides no answerability or semantic proof. **Paper readiness:** no positive peer workflow result; this candidate fails promotion against the best matched non-emulator control. The [protocol design](MUSIQUE_OBLIGATION_PROTOCOL.md) remains a hypothesis, and LaTeX result sections remain uncompiled.

Reproduce on hosted Colab after preparing MuSiQue train v1 as in the [readiness report](MUSIQUE_READINESS_DEV_REPORT.md):

```bash
git clone https://github.com/dakiemdarktharr/hive.git /content/hive-repro
cd /content/hive-repro
git checkout --detach de2007511062b61c78c3aa57c4420e6950d055cf
PYTHONPATH=src:. python -m pytest -q tests
PYTHONPATH=src:. python scripts/musique_bridge_screen.py --root . --prepared /content/musique-prepared-v1 --out /content/musique-bridge-screen-v1.json
```

Next release: read the close Undermind full texts when the free quota resets; determine whether bounded negative-search receipts and independent peer admission are methodologically distinct from XpandA/ReAgent and related source agents. Build a model pilot only if the mechanism can plausibly change answerability/support decisions beyond entity-term routing. The pilot must keep central adaptive, a compute-matched single agent, exact emulator, ordinary initially sufficient cases and both MuSiQue-Full variants; freeze its schedule and score with the official evaluator. If it loses again, record the negative result and change the research question instead of opening confirmation.
