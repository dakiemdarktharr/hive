# Native scorer and source-attribution audit

The reference audit runs only the original scorer modules from AllenAI's pinned SciFact source `68b98a56d93e0f9da0d2aab4e6c3294699a0f72e`. It never runs the repository's model/download pipeline. Module Git-blob hashes are verified before import, SHA256 hashes and the source licence are retained, and pandas is pinned to 2.2.3. Tests must pass from the same audit-source commit before execution.

Use the already frozen six-task R2 predictions: 18 rows from source `ce6ec8e`, public numerical package SHA256 `1693fb43b279d160df9fd15123924f5b0dc18b8e1559242554dcfb046bdd192b`. Filter evaluator gold to those six old claim IDs. Compare per-claim and pooled precision/recall/F1. HiveFlow's `abstract_f1` maps to **abstract_rationalized**, and `sentence_f1` maps to **sentence_label**. Label-only and sentence-selection metrics are different endpoints and must not be substituted. A mismatch requires reanalysis of saved outputs, not regenerated model calls.

```bash
python scripts/colab_contracts.py --source-ref EXACT_COMMIT --out /content/reference-contracts
python scripts/scifact_reference_parity.py --data /content/hiveflow-scifact-data --out /content/reference-parity --readiness /content/reference-contracts/manifest.json
```

Source-attribution correction: earlier manifests and notes described SciFact as CC BY-NC 2.0. The inspected **pinned native repository licence** instead declares claims/evidence CC BY 4.0, abstracts under S2ORC's ODC-By 1.0, and code Apache 2.0. The new manifest records those terms and the exact licence URL. Old frozen manifests and raw archives remain untouched; this note corrects their metadata interpretation. Keeping full prompts/corpus text private remains an artifact-minimization choice, not a claim that the pinned licence prohibits redistribution. Numerical outputs, source/data hashes and appropriate attribution remain public.

Current status: reference-audit code statically parsed; hosted execution pending. The ongoing 32-task capture remains pinned to its original source and is not modified by this offline audit. Reference parity on the old six tasks would not automatically certify the larger panel or every possible annotation configuration.
