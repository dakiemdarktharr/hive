# ConfRAG original-source reread opportunity: development screen

**29 November 2026. Status: source-access diagnostic, not a workflow result.** The frozen screen in [CONFRAG_REREAD_OPPORTUNITY_PLAN.md](CONFRAG_REREAD_OPPORTUNITY_PLAN.md) ran on the author's Colab Pro+ CPU runtime. It used the 200 prepared ConfRAG development cases: 100 marked conflict and 100 ordinary. Only the manifest and 400 development public/gold files were extracted from the preparation archive. The 200 confirmation cases remained unextracted and unopened.

## Provenance and execution

- Account: `daethphate@gmail.com`; notebook: `HiveFlow_ContraQA_Source_Audit_2026-11-29.ipynb` (the existing Colab source-audit notebook); backend: Google Compute Engine Python 3 CPU.
- Prepared archive in authorized Drive: `My Drive/HiveFlow/2026-11-29-confrag-prep/archive/hiveflow-confrag-prep-2026-11-29.tar.gz`, 23,932,179 bytes, SHA-256 `2bd8c5ca7d934c7e769eba526940d364c840ee8be837f80c64cba4fd52127aa0` (read back on Colab).
- Prepared manifest digest: `760c0a3cf09248489c7d4b6727dc23024323c693034e71a49f4c037ec6f1a502`. All public and development-gold file hashes were checked by the driver against this manifest.
- Executed source commit: `6f6b2df267dd791e5f2a9be899bcb979f0d6c6a4`. Full suite on that commit: **198 passed, 2 skipped**, in 2.84 seconds on Colab CPU. A prior attempt on `c36971f5a18305eb9d510e5916591dc09cc97c03` failed pytest collection because the new script imported a sibling module without the `scripts.` package prefix. The failure remains in the notebook output; commit `6f6b2df` fixed it.
- Command from the repo root in Colab: `PYTHONPATH=src:. python scripts/confrag_reread_opportunity.py --root . --prepared /content/confrag-prepared --out /content/confrag-reread-opportunity-v0.json`.
- Complete numeric per-case raw result: `My Drive/HiveFlow/2026-11-29-confrag-reread-opportunity/confrag-reread-opportunity-v0.json`, 270,724 bytes, SHA-256 `a2c237773140a8a600ffe22ea3170094f1d2253bd0b0b2278bdbe53b5fa4fb98`, result digest `43918ded7a1e1d42d127213c4ab2d364e17eadc4026138ea2e89d308011730fa`. `screen-execution.log` in the same folder records the driver exit code and stdout. The Drive copy was read back and checksum-matched on Colab.

## Results

The `prose` selector exposed at most three 1,100-character windows per website, with 100-character overlap. A *full-only site* contains at least one gold answer keyword somewhere in its full original source, but none in those initial windows. Matching was case-folded and whitespace-normalized; it was literal substring matching, not semantic entailment.

| Measure | Conflict | Ordinary | All |
| --- | ---: | ---: | ---: |
| Cases | 100 | 100 | 200 |
| Websites | 500 | 500 | 1,000 |
| Cases with at least one full-only site | **47** | **50** | **97** |
| Full-only sites | 67 | 66 | 133 |
| Sites with any keyword in full source | 254 | 250 | 504 |
| Sites with any keyword in initial windows | 187 | 184 | 371 |
| Keyword hits in full source | 377 | 394 | 771 |
| Keyword hits in initial windows | 248 | 262 | 510 |
| Full-only keyword hits | 129 | 132 | 261 |
| Keywords shorter than four characters | 6 | 4 | 10 |

The opportunity is **not enriched in the conflict stratum** under this literal criterion: 47/100 conflict cases versus 50/100 ordinary cases. This falsifies a simple premise for a conflict-only reread gate. It does not show that generic rereading helps either stratum, because keyword presence can be irrelevant or misleading, and useful evidence can lack the keyword. The denominator also includes websites with no literal answer keyword anywhere in their full text. No LLM ran and no peer workflow or centralized control was compared in this screen.

## Paper-readiness and next release gate

Paper readiness remains **no**. The existing four-case reader pilot was weak and used a central synthesizer; the present screen establishes only that initial bounded reading misses literal cues. No result supports a quality, cost, reliability, or novelty advantage for equal-rank peers. The 200 confirmation cases remain sealed.

The next release must first audit a frozen sample of development source spans for actual claim support, including both full-only and non-full-only cases. Then implement a shared reread service and the equal-rank peer protocol alongside a capable central adaptive silo reader, ReadAgent-style restoration, card-only peer challenge, and an exact central emulator. Match source access, call/token budgets, selected cases, model revision, decoding and keyed output contract; keep failed calls and invalid outputs. Run a development pilot on Colab, report paired quality and realized cost across both strata, and stop the peer proposal if it cannot beat the strong central control on a meaningful frontier. Freeze a distinct confirmation schedule only after that decision and a new prior-art challenge.
