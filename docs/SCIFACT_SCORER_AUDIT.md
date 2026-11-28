# Native scorer and source-attribution audit

The reference audit runs only the original scorer modules from AllenAI's pinned SciFact source `68b98a56d93e0f9da0d2aab4e6c3294699a0f72e`. It never runs the repository's model/download pipeline. Module Git-blob hashes are verified before import, SHA256 hashes and the source licence are retained, and pandas is pinned to 2.2.3. Tests must pass from the same audit-source commit before execution.

Use the already frozen six-task R2 predictions: 18 rows from source `ce6ec8e`, public numerical package SHA256 `1693fb43b279d160df9fd15123924f5b0dc18b8e1559242554dcfb046bdd192b`. Filter evaluator gold to those six old claim IDs. Compare per-claim and pooled precision/recall/F1. HiveFlow's `abstract_f1` maps to **abstract_rationalized**, and `sentence_f1` maps to **sentence_label**. Label-only and sentence-selection metrics are different endpoints and must not be substituted. A mismatch requires reanalysis of saved outputs, not regenerated model calls.

```bash
python scripts/colab_contracts.py --source-ref EXACT_COMMIT --out /content/reference-contracts
python scripts/scifact_reference_parity.py --data /content/hiveflow-scifact-data --out /content/reference-parity --readiness /content/reference-contracts/manifest.json
```

Source-attribution correction: earlier manifests and notes described SciFact as CC BY-NC 2.0. The inspected **pinned native repository licence** instead declares claims/evidence CC BY 4.0, abstracts under S2ORC's ODC-By 1.0, and code Apache 2.0. The new manifest records those terms and the exact licence URL. Old frozen manifests and raw archives remain untouched; this note corrects their metadata interpretation. Keeping full prompts/corpus text private remains an artifact-minimization choice, not a claim that the pinned licence prohibits redistribution. Numerical outputs, source/data hashes and appropriate attribution remain public.

The old-six audit completed at source `eeecb0a`: 95/95 hosted tests in 2.197 s and 126/126 precision/recall/F1 comparisons matched, over 18 frozen prediction rows. No inference rerun. [Comparison records](../evidence/scifact-reference-2026-11-28/attempt1-comparison.json), [source-file hashes](../evidence/scifact-reference-2026-11-28/attempt1-official-source.json), [receipt](../evidence/scifact-reference-2026-11-28/attempt1-receipt.json), [reproducible notebook](../notebooks/Colab_SciFact_Native_Scorer.ipynb). Raw audit archive 61,756 bytes, SHA256 `aba09a98971f86dfa1ed29c761dbff5bfec3afe125c20a644854e59dc7876414`, retained privately with old claim text and original scorer files.

The 32-task capture remains pinned to its original source. Its separate hosted audit at `a9a310c` now matches all **792/792** per-claim/pooled metric comparisons for 128 saved predictions. [Full-panel parity records](../evidence/fragment-audit-2026-11-28/attempt1-parity.json), [receipt](../evidence/fragment-audit-2026-11-28/attempt1-receipt.json). No inference was rerun. Agreement on these tasks does not certify every possible annotation configuration.
