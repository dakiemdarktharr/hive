# HiveFlow

Equal-rank agents share a durable work graph. The research candidate, RICE, compares a recipient's next action with and without a peer message using public checks before committing an effect. The code is a research prototype. Public validity is not task correctness; extra branches can cost more and discard useful messages.

**Current status:** code prepared for Colab validation; official benchmark confirmation has not started. Read the [roadmap](docs/ROADMAP.md), [release status](docs/RELEASE.md), and [next steps](docs/NEXT.md). Model inference and tests are intended for the author's hosted Colab Pro+ account, not local hardware or rented GPUs.

[Open smoke notebook](https://colab.research.google.com/github/dakiemdarktharr/hive/blob/main/notebooks/Colab_Smoke.ipynb) · [Development notebook](notebooks/Colab_Study.ipynb)

## Reproduce in Colab

Select a T4 runtime and run the smoke notebook in order. It clones this repository, prints the exact commit, installs the pinned inference dependencies, runs contract tests and process experiments, then freezes and executes eight small-model episodes. Download the evidence archive and executed notebook. A failed test stops inference; failed episodes remain in the results.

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
- AppWorld has an experimental structured-API adapter with explicit replay/evaluator preflight. It has not yet been validated. Authored inventory/booking/expense tasks are diagnostics, not independent benchmarks.
- Dependency revalidation is an ATR-style control, not claimed as a new algorithm. FullScan, VersionAbort and NoCheck expose the tradeoff and omission risks.

The raw record includes schedule/source hashes, prompts, outputs, branches, public checks, hidden final evaluation, all observed model costs, failures, queue events, and effect receipts. Process experiments cover one VM, not physical host or network failure. No fixture result is reported as LLM evidence.

## Paper scaffold

The sole author is **Lưu Anh Khôi, UEH**. `paper/named.tex` and `paper/anonymous.tex` use the official IJCAI 2027 kit. On Windows with Tectonic:

```powershell
./scripts/build_paper.ps1
```

The PDFs are a scaffold, with tasks for the author and audited result tables. They do not contain an AI-written initial manuscript. The [current CFP](https://2027.ijcai.org/ijcai-2027-call-for-papers-main-track/) permits AI research assistance and polishing author-written text, but prohibits AI-generated initial paper text. Record assisted experiments/analysis and recheck the policy before submission.

Novelty is unproven. The [literature audit](docs/sources/undermind-fulltext-audit.md) identifies close prior art. Acceptance and broad superiority are not implied by a passing smoke test.
