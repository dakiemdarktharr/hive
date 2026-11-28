# Colab attempts

## Attempt 1 — source 5e4d43f9d315b9e067bd9a4709a6070b46248a6e

Execution notebook: [HiveFlow smoke](https://colab.research.google.com/drive/1Lpim5J4GNHWZx1QtF7RsvRdFcCUjQP6m). Account: the author's requested Colab Pro+ account. Runtime: hosted T4. The notebook revision containing the failure was pinned before editing.

Observed: **24 tests passed in 0.64 s**. The process command returned successfully, but its individual correctness records still need inspection. The notebook then raised `ModuleNotFoundError: No module named 'hiveflow'` at `from hiveflow.experiments import revalidation_cells`. Model smoke cells did not run.

Cause: editable installation writes a `.pth` file for new Python processes; the already-running notebook kernel does not automatically reload that path. Fix: add the source directory to that kernel's `sys.path` after installation. Add an explicit readiness flag so running the model cell independently cannot bypass readiness. Exclude generated `.egg-info` from source freezes.

This was a notebook integration failure, not a measured solver outcome. It remains separate from the eight scheduled LLM episodes.
