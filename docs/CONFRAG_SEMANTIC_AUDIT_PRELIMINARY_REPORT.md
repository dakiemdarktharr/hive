# ConfRAG source-span audit: preliminary assistant review

29 November 2026. **Development-only diagnostic; no workflow or model comparison.** This report records the first review of the frozen 16-case pack described in [the audit plan](CONFRAG_SEMANTIC_AUDIT_PLAN.md). The reviewer was Codex, not an independent human annotator. It read the displayed initial windows and one keyword-centered excerpt per selected source, not every full source. These labels must not be treated as ground truth or as an estimate of population prevalence.

## Execution and preserved artifacts

- Runtime: the author's `daethphate@gmail.com` Colab Pro+ Google Compute Engine Python 3 **CPU** session, through the cloud browser. Notebook: `HiveFlow_ContraQA_Source_Audit_2026-11-29.ipynb`. Google Drive was mounted with the author's explicit authorization. No local GPU, rented GPU, or paid model API was used.
- Source commit for packet construction: `002f547dbf1f0a876ebc67028b107c20fabb7f03`. Complete Colab test suite on this commit: **200 passed, 2 skipped**. The earlier collection failure and repair are reported in the [screen report](CONFRAG_REREAD_OPPORTUNITY_REPORT.md).
- Command from repo root in Colab: `PYTHONPATH=src:. python scripts/confrag_semantic_audit_pack.py --root . --prepared /content/confrag-prepared --screen /content/confrag-reread-opportunity-v0.json --out /content/confrag-semantic-audit-v0`.
- Private packet: `My Drive/HiveFlow/2026-11-29-confrag-semantic-audit/review_blind.json`, 102,768 bytes, SHA-256 `90c158995c15260990662734c6821f47590ebe1698d6fd3ddd56d99fcd5ef7ec`, internal digest `b5a4ea6ff8976f70f6dac2534f25e43019a20382e607e717c3276a6e539459a4`. Separate reveal map: `reveal.json`, 20,704 bytes, SHA-256 `58ff372217f7f532ccfc6c823b1d7c772d3be60f704bea23bca7a4facee85eb5`, internal digest `f94393f99ab15ae67518d1e81cf898046d7713c7c635194fe49f332d5f1a18b0`.
- Preliminary labels were saved **before** the reveal map was opened: `assistant_preliminary.json` in the same Drive folder, 6,285 bytes, SHA-256 `5d5c22d241a1ee90e8d4ba9b863c7f09bcc7813ba12057c3f173683912ee9fa2`. The Colab copy was read back and checksum-matched with Drive. The file identifies the reviewer, the packet digest, each blind ID, every label and the ambiguity note. The blank `human_labels` fields in the original packet remain unchanged. `pytest-002f547.log` and `pack-execution.log` are preserved beside the packet.
- The 200 confirmation cases were not extracted or opened. Benchmark questions, gold answers, source text, and preliminary per-case labels remain in the private Drive archive rather than this public repository.

## Preliminary observations

The hash-selected sample contains four cases in each `conflict/ordinary` × `full-only case yes/no` cell. Labels allowed `yes`, `no`, `partial`, and `unclear`; a `yes` for a challenge means the reviewer saw a plausible *source-access opportunity*, not that a peer actually retrieved or used it.

| Review question | Yes | No | Partial | Unclear |
| --- | ---: | ---: | ---: | ---: |
| Displayed source evidence supports the gold answer | 10 | 1 | 4 | 1 |
| Initial bounded windows already support the answer | 8 | 3 | 4 | 1 |
| Keyword-centered outside-window excerpt supports it | 4 | 7 | 3 | 2 |
| A discriminating challenge could plausibly find a useful new span | 2 | 9 | 0 | 5 |

Only **2/16** cases received an unambiguous preliminary `initial=no`, `outside=yes`, `challenge=yes` combination. Both were in the **ordinary, full-only** cell: **2/4** there; **0/4** in each other sampled cell. One outside span quoted the Full Faith and Credit Clause; another explicitly stated Ireland's 1949 Commonwealth exit. The other apparent full-only keyword hits often occurred in a link title, a repeated passage that was already visible, or an excerpt that did not entail the annotated answer. Some cases exposed a question/gold mismatch. Thus the earlier **97/200** literal full-only screen is an upper-level lexical signal, not 97 semantically actionable misses.

The two positive labels cannot support an effect size, a conflict-specific benefit, or a paper claim. They are assistant judgments on short excerpts, sampled using gold keywords for *audit construction*. A deployed retrieval rule cannot use those keywords. There was no independent second reviewer, no adjudication, no source-pair relation labeling, no model answer, and no centralized comparator in this diagnostic.

## Decision, strengths, weaknesses, and next gate

The **conflict-triggered reread premise remains vetoed**. The literal screen found 47/100 full-only conflict cases versus 50/100 ordinary cases, and this small semantic review found no clear conflict-cell opportunity. The plausible niche is narrower: original-source evidence omitted by bounded initial windows even when the source cards do not disagree. That niche is still not a novelty claim; centralized adaptive rereading and targeted communication are strong prior art. The two ordinary examples only justify a carefully controlled development feasibility test.

Strength: the audit preserved the frozen sample, negative and ambiguous labels, provenance, and separate reveal timing, and it corrected an over-interpretation of lexical hits. Weakness: one non-independent reviewer saw excerpts rather than all source text; the sampled 16 cases have no statistical precision; the proposed peer protocol has not been run. Existing HiveFlow comparisons are still unfavorable to strong controls: MuSiQue complete-support retrieval was **96/360** for peer bridge beta 1 versus **108/360** for matched central adaptive beta 1, and the v3 answer F1 was **0.6042** for adaptive exchange versus **0.6098** for flat exchange with higher cost. These are different tasks and cannot be pooled with the ConfRAG audit.

The next release should (1) obtain independent source-level annotation on the frozen sample, inspecting full original sources and retaining disagreements; (2) measure whether a **label-free** challenge retrieves the two plausible missed spans and how often it causes irrelevant rereads in all four cells; (3) give the same reread tool, source access, budget, model, output contract, and failure accounting to a capable central adaptive reader, ReadAgent-style restoration, card-only peer exchange, and an exact centralized emulator; (4) freeze a development schedule before running and compare paired correctness and realized cost with runs as statistical units. If the peer policy does not improve the quality-cost frontier against the strong central reader, stop this candidate. A positive development pilot would still require a separate novelty gate and sealed confirmation before result-bearing LaTeX. **IJCAI readiness: no.**
