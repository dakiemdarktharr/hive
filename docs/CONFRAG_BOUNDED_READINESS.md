# ConfRAG bounded research split: Colab readiness — 29 November 2026

This is **dataset preparation, not a model result**. The split tests whether a source-partitioned workflow can preserve conflicting answers while keeping ordinary answers. It does not yet establish a HiveFlow advantage or method novelty. The [V3 development result](PROSPECTIVE_CHALLENGE_V3_DEV_REPORT.md) remains negative against flat exchange.

## Verified capture

| Item | Evidence |
| --- | --- |
| Pinned dataset | `OracleY/ConfRAG`, revision `529e760a78a58791d0387fe469e0732377a6d94d`, `ConfRAG.jsonl`, 374,948,722 bytes, SHA-256 `8d56a4ba91718089c2b4112d6c051ea20efcaa807987c2baf8d6316c2e2df39a` |
| Preparation source | Git commit `52e1005a01b68df79043b3a98ab696d623237362` |
| Hosted contracts | 168/168 passed on Colab T4 at that source |
| Preparation manifest | SHA field `760c0a3cf09248489c7d4b6727dc23024323c693034e71a49f4c037ec6f1a502`; split digest `de0abcbfcd94e42f9f8f00ae43b015a059091f47a9c9f59839399655f1493064` |
| Selection | Five websites per question, chosen by a fixed hash without answer labels; structural eligibility then stratified hash split |
| Eligible | 457 conflicting and 422 ordinary cases |
| Excluded | 841 sites lacking a complete selected partition, 68 conflicts no longer visible in five selected sites, 25 cases with too few websites, one duplicate normalized question |
| Prepared | Development: 100 conflict + 100 ordinary; sealed confirmation: 100 conflict + 100 ordinary |
| Private archive | `My Drive/HiveFlow/2026-11-29-confrag-prep/archive/hiveflow-confrag-prep-2026-11-29.tar.gz`; 23,932,179 bytes, 1,225 members, SHA-256 `2bd8c5ca7d934c7e769eba526940d364c840ee8be837f80c64cba4fd52127aa0` |

The archive contains the selected source texts, development and sealed confirmation gold, public/official-style variants, manifest, hosted contract evidence, logs, and the first failed preparation log. It was copied to the author's mounted Drive, read back, and hash-verified. Research-use dataset content remains private. The first attempt failed when Python `splitlines()` treated a U+2028 character inside a valid JSON string as a row break; the fixed parser splits only on LF. Both attempts remain recorded. The [Colab notebook](https://colab.research.google.com/drive/1CWxr-e4oXGbLpFnzVVCl3qhE_oGZiTxE?authuser=1) shows the run and archive receipt.

The subsequent eight-case baseline diagnostic has completed and is reported in [CONFRAG_BOUNDED_V0_DEV_REPORT.md](CONFRAG_BOUNDED_V0_DEV_REPORT.md). Its failure and cost profile does not support a HiveFlow advantage.

## Measurement boundary

The dataset's five websites are long: a public development sample contained sites of roughly 8,000–49,000 characters, and all 200 development public files total about 20.8 million characters. The next diagnostic therefore uses a **shared, label-free, bounded original-source window selector** for every arm and records window offsets and bytes. The single-call central control and five-reader map-reduce control receive the same selected evidence. Neither is the proposed method.

The [official ConfRAG scorer](https://github.com/XaiverYuan/ConfRAG/blob/bc6421f3f1d6dbb9c18182e34990b51276555c7a/analysisResult/grade.py) defines NMI, answer score, and reason score. NMI is zero for a perfect one-cluster ordinary case because its entropy denominator is zero; ordinary cases also need partition exactness and answer/reason scores. The original [five-site selector](https://github.com/XaiverYuan/ConfRAG/blob/bc6421f3f1d6dbb9c18182e34990b51276555c7a/generateResult/generateIndex.py) excludes one-cluster questions and uses answer groups while constructing its challenge set. This HiveFlow split selects websites without answer labels, includes ordinary cases, and uses bounded windows. Scores from it **cannot be compared directly** with published ConfRAG model rows.

Exact normalized-question duplicates were removed. Semantic topic overlap between development and confirmation has **not** been audited, so topic-disjoint generalization cannot yet be claimed. Some public questions are bare topics or depend on missing multiple-choice options; they remain in the frozen split. A preparation count is not an experimental success count.

## Reproduce preparation on Colab

At the pinned preparation commit, after installing `requirements-colab.txt` and the package, run:

```bash
python scripts/colab_contracts.py --source-ref 52e1005a01b68df79043b3a98ab696d623237362 --out /content/confrag-contracts-new
python scripts/confrag_prepare.py --root /content/HiveFlowConflict --out /content/confrag-prep-new
```

Use fresh output paths; the scripts reject overwrites. A new download is a new capture and must not be relabeled as the historical archive. The [frozen split configuration](../configs/confrag-bounded-research-split.json) and [preparation script](../scripts/confrag_prepare.py) give the exact selection rule. GPU inference must run on the author's Colab Pro+ account; these commands only prepare data and test contracts.

## Next development gate

Run the [bounded baseline diagnostic](../scripts/confrag_bounded_baselines.py) on eight development cases first. Keep failures in the denominator, independently audit official-score parity, and inspect source-span entailment before designing a peer admission rule. Later test against a central adaptive retriever, cost-matched controls, and a central exact emulator. Leave confirmation unopened until a method-level novelty audit and a multi-run development comparison warrant promotion. A result-bearing IJCAI draft remains premature.
