# ConfRAG reader viability v2 — development pilot, 29 November 2026

**Decision: a useful diagnostic, not a HiveFlow advantage.** Separating a source's candidate answer from its claimed support removed source-card contract errors on four fresh development cases. Five local readers plus central synthesis scored higher on the local ConfRAG-formula NMI and answer measures than one central call, but made **zero exact partitions versus one**, lost an ordinary-case partition, and used six times the calls. The candidate was tuned after inspecting v1 development failures; v1 and v2 use different cases and cannot be compared as a paired effect. No peer challenge or reread ran.

## Freeze and archive

| Item | Recorded value |
| --- | --- |
| Source | `727b3a56906425a1bbe12d91c2d103adab664fe2` |
| Freeze hash | `583fbceffd25ae2f6b2cad21332070ef8359bd819697291adb0932b0b4983377` |
| Schedule | 2 conflict and 2 non-contradicts development cases at frozen stratum indices 22–23; both arms, one seed each, 8/8 raw and 8/8 scored |
| Shared input/output | The same five selected websites, prose-ranked up to three 1100-character original spans per source, fixed five-source keyed JSON format, and deterministic partition formatter |
| Model/runtime | Qwen2.5-7B-Instruct revision `a09a35458c702b33eeacc393d103063234e8bc28`, NF4, temperature 0, 1024 new-token cap, LM Format Enforcer 0.11.3, serial Colab Pro+ T4 |
| Hosted gate | 185/185 contract tests passed before inference; 8/8 raw outputs mirrored to Drive with matching per-file SHA-256; no result or failed call omitted |
| Private archive | `My Drive/HiveFlow/2026-11-29-confrag-reader-v2/hiveflow-confrag-reader-v2-attempt1.tar.gz`, 185,392 bytes, read-back SHA-256 `b83e4a6662d2556898983801dedd8d29ba715056907cbb46b4e512f2a52283c5` |

The [executed Colab notebook](https://colab.research.google.com/drive/1CWxr-e4oXGbLpFnzVVCl3qhE_oGZiTxE?authuser=1) contains source checkout, test output, freeze, inference log, all eight raw/mirror checks, scoring, per-case analysis, and archive receipt. The archive includes manifest, raw prompts and responses, source windows, model/ledger metadata, score rows, tests and packages. Development gold was opened only after all raw/mirrors existed. The 200-case confirmation split remains unopened.

## Results on the same four cases

`central_keyed` used one call to read all bounded windows. `silo_keyed` used five source-specific calls plus a **central LLM synthesizer**. The latter is not an equal-rank peer workflow. Both were allowed six calls/case; realized calls and tokens are reported. Times below sum sequential model inference, not wall time for a parallel system. Scores use our local implementation of the pinned ConfRAG grading formula; execution parity with the original answer/reason scorer is not yet established.

| Arm / stratum | Cases | Exact | NMI | Answer | Reason | Invalid final | Calls | Tokens | Inference seconds |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Central keyed / all | 4 | 1/4 | .165 | .125 | .088 | 0/4 | 4 | 20,743 | 164.4 |
| Silo keyed / all | 4 | 0/4 | .268 | .292 | .147 | 0/4 | 24 | 33,384 | 396.3 |
| Central keyed / conflict | 2 | 0/2 | .330 | .250 | .177 | 0/2 | 2 | 10,946 | — |
| Silo keyed / conflict | 2 | 0/2 | .453 | .583 | .295 | 0/2 | 12 | 17,839 | — |
| Central keyed / non-contradicts | 2 | 1/2 | .000 | .000 | .000 | 0/2 | 2 | 9,797 | — |
| Silo keyed / non-contradicts | 2 | 0/2 | .082 | .000 | .000 | 0/2 | 12 | 15,545 | — |

The four cases expose why no single metric settles this. In a one-cluster gold case, central reading grouped all five sources together and achieved exact partition despite answer score zero; ConfRAG's NMI convention for one gold cluster is zero. Silo reading split the sources and lost exactness. On two conflict cases, silo reading improved NMI and answer-formula score but still assigned some sources to the wrong groups. Some short answer strings resemble article headlines or broad claims; formula keyword matches are not a semantic-support audit. Two cases per stratum, one seed and no strong adaptive central control are insufficient for an advantage claim.

The v2 source schema preserved `candidate_answer` separately from `support=direct|partial|none`, with a cited original span where available. Across 20 silo source cards, the model self-labeled **7 direct, 10 partial and 3 none**; all 20 passed application-level validation. These are *model claims*, not verified entailment. This structural improvement over v1's eight rejected cards occurred on **different cases** and cannot be interpreted as a paired quality gain. The cost of local readers remained high: 24 calls and 33,384 tokens versus four calls and 20,743 tokens.

## Strengths, weaknesses and paper readiness

The run demonstrates that the revised candidate/support format works without parser or final-structure failures on these cases and preserves uncertain candidates for later analysis. It also makes the tradeoff visible: better conflict-stratum formula scores may accompany worse exactness and ordinary performance. No human reviewer has checked the new `direct` claims, and no matching 24-call central adaptive or compute-matched control has run. The [Undermind benchmark audit](SOURCE_BENCHMARK_ALTERNATIVE_AUDIT.md) also shows that ConfRAG lacks gold source-span entailment and the ready alternative datasets each omit part of the proposed task. **There is no validated positive HiveFlow effect, high-novelty algorithm result, or basis for confirmation or a result-bearing IJCAI draft.**

## Reproduce on Colab

Restore the pinned private [ConfRAG preparation archive](CONFRAG_BOUNDED_READINESS.md), select a T4, mount the author's authorized Drive, and use fresh output/mirror paths. The source and schedule are frozen; new model outputs may vary across sessions. The code refuses overwritten attempts.

```bash
git checkout --detach 727b3a56906425a1bbe12d91c2d103adab664fe2
python scripts/colab_contracts.py --source-ref 727b3a56906425a1bbe12d91c2d103adab664fe2 --out /content/new-reader-v2-contracts
PYTHONPATH=src python scripts/confrag_reader_viability.py prepare --root . --dataset /content/hiveflow-confrag-prep-2026-11-29-attempt2/dataset --out /content/new-reader-v2 --config configs/confrag-reader-viability-v2.json
PYTHONPATH=src python scripts/confrag_reader_viability.py run --root . --out /content/new-reader-v2 --readiness /content/new-reader-v2-contracts/manifest.json --mirror /content/drive/MyDrive/HiveFlow/new-reader-v2-mirror
PYTHONPATH=src python scripts/confrag_reader_viability.py score --out /content/new-reader-v2
```

## Next release gate

1. Annotate a frozen development sample for whether the cited span *actually* supports each candidate, with source-unanswerable and retrieval-miss categories. Check ordinary false splits as carefully as conflict recall. Preserve reviewer disagreements.
2. Verify the already prepared ContraQA v1.0 release and repair its Boolean/free-text output contract. Use its pairwise incompatible/compatible labels for a distinct feasibility test; keep its topic-disjoint confirmation set sealed. Report the 855-versus-677 paper/release difference.
3. On semantically answerable long-source cases, implement the [equal-rank peer reread protocol](PEER_REREAD_PROTOCOL_V0.md) and **central adaptive, MoDS-style, LongAgent-style, Tool-MAD-style, card-only, compute-matched and exact-emulator** controls. Share retrieval, decoder, final format, model and maximum budgets; report realized costs and errors.
4. Predeclare a larger paired development schedule and ordinary non-inferiority requirement. Advance to confirmation only for a credible advantage against distinct strong controls that survives semantic audit; compile the result-bearing LaTeX only after sealed replication and author-written initial prose.
