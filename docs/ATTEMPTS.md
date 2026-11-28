# Colab attempts

## Attempt 1 — source 5e4d43f9d315b9e067bd9a4709a6070b46248a6e

Execution notebook: [HiveFlow smoke](https://colab.research.google.com/drive/1Lpim5J4GNHWZx1QtF7RsvRdFcCUjQP6m). Account: the author's requested Colab Pro+ account. Runtime: hosted T4. The notebook revision containing the failure was pinned before editing.

Observed: **24 tests passed in 0.64 s**. The process command returned successfully, but its individual correctness records still need inspection. The notebook then raised `ModuleNotFoundError: No module named 'hiveflow'` at `from hiveflow.experiments import revalidation_cells`. Model smoke cells did not run.

Cause: editable installation writes a `.pth` file for new Python processes; the already-running notebook kernel does not automatically reload that path. Fix: add the source directory to that kernel's `sys.path` after installation. Add an explicit readiness flag so running the model cell independently cannot bypass readiness. Exclude generated `.egg-info` from source freezes.

This was a notebook integration failure, not a measured solver outcome. It remains separate from the eight scheduled LLM episodes.

## Attempt 2 — source fe7668f6c37bccc3cf331ce797cf27f0fa6f1c67

Observed in hosted Colab Tesla T4: **24/24 tests pass in 0.45 s**. The process rerun finished 16/16 cells: peer-pull 8/8 valid runs; centralized HA 8/8. Median wall times including process spawn were 0.659 s and 1.123 s across the mixed smoke cells. These numbers do not establish steady-state latency or physical fault tolerance.

The Qwen2.5-Coder-0.5B-Instruct campaign completed **8/8 scheduled episodes, 0 pipeline errors, 0/8 task successes**. Frozen model revision: `ea3f2471cf1b1f0db85067f1ef93848e38e88c25`; freeze hash: `19ade1a2ddc9981b6f8bd580bffea134fdf3d366d6a2e44b1292376b1c8ae093`. RICE used 4,038 input+output tokens per episode versus 2,617 for no-message in this one task/seed; both had zero success. Neither result supports superiority.

Raw evidence ZIP: 257,326 bytes, SHA256 `74e3135367a904f5bfd91111634853a2b0ca1f582fc39cf1fd4495919f4ab6cc`. It contains 118 entries, including both process attempts, model prompts/outputs, manifests, tests and SQLite records. A lossless copy was embedded in the execution notebook, fetched through Drive, checksum-verified and extracted to the parent workspace's `results/hiveflow/` directory.

Diagnosis: recipient output often echoed the input packet, with truncated code-fenced JSON. A separate contract bug allowed a commit before inspection. The next smoke uses clearer action-only prompts, accepts only a single complete JSON object (optionally fenced), and enforces inspection in both public and final checks. All arms receive those changes. The original eight outcomes remain in the record; a new campaign directory and source freeze are required.
