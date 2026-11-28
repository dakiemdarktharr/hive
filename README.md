# HiveFlow

HiveFlow studies workflows with equal-rank agents. The current development candidate allocates evidence queries under uncertain dependence: a finite model pool compares investigating provenance with obtaining another observation. Its bounded kernel and serial peer/emulator harness are implemented; model-set elicitation and the external acquisition workflow remain unfinished. [Architecture and algorithm scope](docs/ADR-003-evidence-ambiguity.md). RICE and CMT remain historical communication controls.

**Verified status:** source `3e4c81f` passes 94/94 contracts in 2.182 s on hosted Colab CPU. The [32-task response capture](docs/SCIFACT_RESPONSE_PANEL.md) is running separately on T4 at source `221bb6c` after 90 same-source tests; no final panel result is available yet. All 2,872 exact diagnostic cases completed previously; the [persistent-model control](docs/FIXED_MODEL_CONTROL.md) fixes a conservative-planning counterexample but matches Bayesian there. Abstention and silent-misspecification limits remain. The six-claim SciFact preflight has worker/direct/self-refine abstract F1 0.50/0.40/0.40 at 14,812/13,058/22,807 tokens. No new adaptive-policy superiority or confirmation result is established. [Current checkpoint](docs/RESEARCH_CHECKPOINT_2026-11-28.md), [active gates](docs/RESEARCH_RESET.md).

[Evidence kernel CPU contracts](https://colab.research.google.com/github/dakiemdarktharr/hive/blob/main/notebooks/Colab_Evidence_Contracts.ipynb) · [7B workflow smoke](https://colab.research.google.com/github/dakiemdarktharr/hive/blob/main/notebooks/Colab_Solver_Smoke.ipynb) · [AppWorld CPU preflight](notebooks/Colab_AppWorld_Preflight.ipynb) · [New architecture graphs](docs/ADR-003-evidence-ambiguity.md#agent-and-workflow-architecture)

## Reproduce in Colab

Select a T4 runtime and run the smoke notebook in order. It clones this repository, prints the exact commit, installs the pinned inference dependencies, runs contract tests and process experiments, then freezes and executes eight small-model episodes. Download the evidence archive and executed notebook. A failed test stops inference; failed episodes remain in the results.

Use the 7B notebook for the repaired six-episode workflow smoke. The 0.5B model failed solver-quality gates and remains a pipeline diagnostic. Tests/inference use hosted Colab through the cloud browser. No local inference, rented GPU or paid model API is needed; local static checks, evidence analysis and LaTeX compilation are supported.

```bash
python -m pip install -e . -r requirements-colab.txt
python -m pytest -q tests --junitxml=/content/tests.xml
python -m hiveflow.cli process-smoke --out /content/process-smoke
python -m hiveflow.cli freeze --config configs/smoke.json --out /content/freeze.json
python -m hiveflow.cli run --freeze /content/freeze.json --out /content/campaign
python -m hiveflow.cli report --out /content/campaign
```

Run those commands in Colab. The default development grid is much larger; do not start it until the readiness report and CU estimate pass the roadmap gates. A campaign lock prevents two live drivers from taking over the same output directory. Resume retains interrupted runs as failures and labels missing cost data.

## Scope and controls

- Three peers have identical code and permissions. Donor/recipient functions rotate.
- `single_agent`, `no_message`, `blind_share`, `public_gate` (adapted), `self_check`, `self_refine`, `rice`, and `rice_budgeted` are mechanism controls. Maximum budgets are common; realized costs are reported.
- `peer_pull` and `centralized_ha` share storage, leases, fencing and worker capabilities. The LLM episode uses serial inference on one GPU. A separate process lab measures scheduling over synthetic timed jobs.
- AppWorld's structured-API adapter passes discovery, API error isolation, completion-marker replay and evaluator preflight on one dev task. Long trajectories, arbitrary app writes and LLM task solving remain unvalidated. Authored inventory/booking/expense tasks are diagnostics, not independent benchmarks.
- Dependency revalidation is an ATR-style control, not claimed as a new algorithm. FullScan, VersionAbort and NoCheck expose the tradeoff and omission risks.

The raw record includes schedule/source hashes, prompts, outputs, branches, public checks, hidden final evaluation, all observed model costs, failures, queue events, and effect receipts. Process experiments cover one VM, not physical host or network failure. No fixture result is reported as LLM evidence.

## Paper scaffold

The sole author is **Lưu Anh Khôi, UEH**. `paper/named.tex` and `paper/anonymous.tex` use the official IJCAI 2027 kit. On Windows with Tectonic:

```powershell
./scripts/build_paper.ps1
```

The PDFs are a scaffold, with tasks for the author and audited result tables. They do not contain an AI-written initial manuscript. The [current CFP](https://2027.ijcai.org/ijcai-2027-call-for-papers-main-track/) permits AI research assistance and polishing author-written text, but prohibits AI-generated initial paper text. Record assisted experiments/analysis and recheck the policy before submission.

Binary RICE fails the strong [novelty gate](docs/NOVELTY_GATE.md). The [CMT prototype](docs/ALGORITHM_SPEC.md) is historical; ADR-003 is the current candidate. Neither is established as highly novel. The published v0.1 results do not include CMT. Acceptance and broad superiority are not implied by smoke tests.
