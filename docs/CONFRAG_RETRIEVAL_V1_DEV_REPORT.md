# ConfRAG retrieval v1 — development diagnostic, 29 November 2026

**Decision: small infrastructure improvement, no HiveFlow advantage.** On 32 previously uninspected development questions, removing navigation and URL-heavy chunks from the *ranking calculation* raised a lexical answer-term proxy at essentially the same source-window character budget. This does not establish that a window semantically supports the answer, that a model will use it, or that peer communication helps. The 200-case confirmation split remains sealed.

## Frozen scope and receipt

| Item | Value |
| --- | --- |
| Source commit | `4de70922a1ac2f26a2a346a79a080975d1e85f6a` |
| Schedule freeze | `5ab7359e1bb4a774c70c657d516a2b54fafb861bdd123ce1dbfaffd2f5140fe9` |
| Hosted validation | 181/181 Colab contracts passed; 32/32 public window packets prepared; assessment exited successfully |
| Dataset | Pinned ConfRAG research split; 16 `contradicts=True` and 16 `contradicts=False` development questions beyond the first four cases in each stratum used by the earlier pilot; five selected websites each |
| Runtime | Author's Colab Pro+ notebook, T4 session; this deterministic diagnostic did not run model inference |
| Raw archive | `My Drive/HiveFlow/2026-11-29-confrag-retrieval-v1/hiveflow-confrag-retrieval-v1-2026-11-29-attempt1.tar.gz`, 336,918 bytes, SHA-256 `41d54981158b755c58e05300f06b412e759108a8cf76a8b7f3ff57fb421399e8` |

The archive was copied to mounted Drive and read back for SHA-256 verification. It contains the frozen manifest, 32 original-source window packets, 160 source-level rows, aggregate assessment, and receipt. Window selection used the public question and source text only. Development answer annotations were opened **after** all windows were saved and checked. Source text and annotations remain in the private archive rather than the public repository. The executed [Colab notebook](https://colab.research.google.com/drive/1CWxr-e4oXGbLpFnzVVCl3qhE_oGZiTxE?authuser=1) records the hosted commands and outputs.

## Numerical comparison

The proxy removes question terms from the gold answer and measures their set overlap with each selected window. All 160 sources are retained. It measures literal coverage only; paraphrases and irrelevant mentions can both distort it. `prose` removes markdown links and URLs *for ranking*, rewards prose-like lines, and returns unmodified original spans with byte-restorable offsets. `bm25` is the previous shared selector. All arms can use either selector.

| Selector | Mean overlap, all 160 | Conflict 80 | Non-contradicts 80 | Sources with overlap ≥ .8 | Window chars, 160 sources | Windows |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Full selected source, ceiling proxy | .576 | .592 | .559 | — | — | — |
| BM25 720 × 2 | .270 | .274 | .266 | 12/160 | 229,218 | 320 |
| Prose 720 × 2 | .296 | .304 | .287 | 13/160 | 227,824 | 320 |
| Prose 960 × 2 | .337 | .370 | .304 | 17/160 | 301,920 | 320 |
| Prose 1100 × 3 | .393 | .424 | .362 | 21/160 | 512,817 | 476 |

At matched 720 × 2 width, prose ranking improves this proxy by .0259 with 0.6% fewer selected characters. Wider profiles improve overlap but consume 32% and 125% more characters than prose 720 × 2, respectively. Even the widest profile reaches only .393 versus .576 for full sources. The `contradicts=False` stratum may still contain multiple distinct answer groups, so it is not a single-answer control.

## Strengths, weaknesses, and paper readiness

The selector keeps original-source offsets, uses no gold in ranking, and is shared by every future workflow and centralized baseline. Its cost-matched lexical gain is modest and the 13/160 high-coverage count shows that selection remains a bottleneck. No model answers, source-level semantic judgments, inter-agent transfers, official ConfRAG scores, or uncertainty interval were measured here. One exploratory four-source spot check in the [baseline report](CONFRAG_BOUNDED_V0_DEV_REPORT.md) found partial or missed answer-bearing text, but was neither blinded nor an adjudicated error audit. This diagnostic cannot support an IJCAI method claim or a superiority claim.

## Reproduce on Colab

Restore the private pinned [preparation archive](CONFRAG_BOUNDED_READINESS.md) to a new dataset directory first. Run on the named source commit with a fresh output directory; `prepare` rejects overwrites and `assess` is one-shot.

```bash
git checkout --detach 4de70922a1ac2f26a2a346a79a080975d1e85f6a
python scripts/colab_contracts.py --source-ref 4de70922a1ac2f26a2a346a79a080975d1e85f6a --out /content/new-retrieval-contracts
PYTHONPATH=src python scripts/confrag_retrieval_diagnostic.py prepare --root . --dataset /content/hiveflow-confrag-prep-2026-11-29-attempt2/dataset --out /content/new-retrieval-v1
PYTHONPATH=src python scripts/confrag_retrieval_diagnostic.py assess --out /content/new-retrieval-v1
```

## Next release gate

1. Blindly annotate a frozen development sample for whether each *original span* supports its source answer, including unsupported and partial sources. Report reviewer disagreements and retrieval failure separately from agent failure.
2. Make the fixed five-source keyed output contract and the selected retrieval profile available to every arm. Run central single, central source-by-source adaptive, and peer arms under matched model/call/token budgets; keep invalid outputs in denominators.
3. Implement the falsifiable [peer challenge-triggered rereading candidate](CONFLICT_HANDOFF_NOVELTY_AUDIT.md) with card-only, LongAgent-like existing-chunk exchange, Tool-MAD-style adaptive query, ReadAgent-style central lookup, and exact-emulator controls. The exact emulator is expected to tie.
4. Freeze a new development schedule and source hashes before inference. Advance to untouched confirmation or a result-bearing paper only after a robust advantage against **distinct** strong controls and a positive semantic-support audit.
