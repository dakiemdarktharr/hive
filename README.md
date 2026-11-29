# HiveFlow

**Current research status (29 November, later audit):** [full-text prior-art review](docs/PROSPECTIVE_FRAGMENT_PRIOR_ART_AUDIT_2026-11-29.md) vetoed generic wrong-answer process salvage and dependency-closed reasoning-state patching; a broader Undermind search has not identified a defensible high-novelty replacement. A saved Colab CPU output verifies one run of the [WBU checkability packet builder](scripts/wbu_checkability_pack.py), but its [blind audit and private Drive archive](docs/WBU_CHECKABILITY_COLAB_RUNBOOK.md) are pending. Even a passing checkability audit will not reopen the vetoed algorithm. Existing MuSiQue and v3 comparisons remain negative; there is no confirmed positive holdout or new result-bearing LaTeX draft. [Next work](docs/NEXT.md).

**Latest research gate (29 November):** the [MuSiQue bridge-offer retrieval diagnostic](docs/MUSIQUE_BRIDGE_SCREEN_DEV_REPORT.md) found 96/360 answerable cases with all annotated supports surfaced by the peer-start rule at six paragraphs, versus 70/360 for static global BM25 and **108/360 for matched central adaptive** at the same β and budget. The peer rule fails its strong-control gate. A [full-text novelty veto](docs/MUSIQUE_NOVELTY_VETO_2026-11-29.md) also finds that Certify, ExecutionRAG and CROWN-QA already cover the proposed obligation/negative-evidence mechanism. This is retrieval coverage only; no model answer, positive HiveFlow result or result-bearing paper exists. All 720 variants and failures are in a SHA-verified private Drive archive.

**Latest development gate (29 November):** the [MuSiQue-Full train readiness profile](docs/MUSIQUE_READINESS_DEV_REPORT.md) froze 360 paired groups (720 variants), passed 192 hosted tests, and archived corrected gold-blind inputs on the author's private Drive. On 360 answerable cases, one question-ranked paragraph per peer covered every annotated support in 33 cases; global BM25 with the same paragraph count covered 47. In 294 cases, supports span peers and the initial peer selection misses at least one. This is a retrieval opportunity and a negative initial comparison, **not** a model or HiveFlow advantage. The [equal-rank obligation design](docs/MUSIQUE_OBLIGATION_PROTOCOL.md) is historical and unimplemented for model inference. Official dev/test stay sealed; no result-bearing manuscript has been compiled.

**Benchmark correction:** a [strict ContraQA cross-peer screen](docs/CONTRAQA_PAIR_SCREEN_DEV_REPORT.md) left only 21/99 conflict development cases with exact witnesses in two peer stores and one hidden span. A fixed six-case excerpt check found several apparent answer/evidence mismatches, so ContraQA conflict labels are paused as the primary evaluation target. A replacement benchmark with official supporting facts and missing-hop structure is being vetted; no positive workflow result is established.

**Latest data gate:** a [ContraQA development-only source audit](docs/CONTRAQA_SOURCE_AUDIT_DEV_REPORT.md) passed 185 hosted contracts (2 skipped) and found 63/315 cases with at least one exact answer-linked evidence span beyond the first 1,100 source characters (38 conflict, 25 ordinary). It also found 21 broken zero-based evidence references in 20 conflict cases and substantial raw-wiki/cleaned-evidence alignment work. The private Colab Drive archive was SHA-verified; confirmation and model inference remain untouched. This is a feasibility screen, not a positive workflow result.

**Latest reader pilot:** [v2 on four fresh ConfRAG development cases](docs/CONFRAG_READER_V2_DEV_REPORT.md) raised local-formula NMI (.268 vs .165) and answer score (.292 vs .125) for five source readers plus central synthesis over a one-call central reader, but lost exact partitions (0/4 vs 1/4), required 24 vs four model calls, and had no verified source-span support. This is not a peer-workflow or paper-ready advantage.

**Latest reader viability result:** the [four-case, eight-episode Colab pilot](docs/CONFRAG_READER_V1_DEV_REPORT.md) failed the source-reading gate. Central keyed reading reached NMI .384 and answer .129 with four calls; five source readers plus central synthesis reached NMI .242 and answer .072 with 24 calls. Both had zero exact partitions. A peer rereading method has not yet been run.

**Current ConfRAG direction (29 November 2026):** the [bounded baseline pilot](docs/CONFRAG_BOUNDED_V0_DEV_REPORT.md) found no reliable workflow advantage. A [32-case retrieval diagnostic](docs/CONFRAG_RETRIEVAL_V1_DEV_REPORT.md) improved a literal answer-term proxy from .270 to .296 at matched source-window width, without model inference or a semantic-support claim. The [Undermind novelty audit](docs/CONFLICT_HANDOFF_NOVELTY_AUDIT.md) rules out card-only reciprocal review as a strong contribution. A peer-triggered original-source rereading protocol remains an unvalidated candidate; confirmation remains sealed.

HiveFlow studies workflows with equal-rank agents. The source-rereading and [counter-warrant protocol](docs/COUNTERCLAIM_PROTOCOL.md) are historical development candidates; the latter implements logical peers and exact source-window receipts, but its ranker failed the development gate. Earlier RICE, CMT and evidence-ambiguity designs are also retained as research history; [architecture and algorithm scope](docs/ADR-003-evidence-ambiguity.md). No replacement algorithm is currently selected for an IJCAI claim.

**Verified status:** the [v3 prospective-challenge development pilot](docs/PROSPECTIVE_CHALLENGE_V3_DEV_REPORT.md) captured **48/48** Colab Pro+ T4 episodes, passed **163/163** hosted contracts and independently rescored all outputs with zero disagreements. `adaptive_gate` tied simpler `flat` on exactness (0.125 each), scored lower on answer F1 (0.6042 versus 0.6098), and used 38 rather than 32 model calls. Its gate closed twice without protecting an initially correct answer. A private Drive archive was hash-verified. The [v2 span-ID pilot](docs/COUNTERCLAIM_V2_DEV_REPORT.md), [v1 diagnostic](docs/COUNTERCLAIM_DEV_PILOT_REPORT.md), [Hotpot pilot](docs/HOTPOT_OBLIGATION_PILOT_REPORT.md), [SciFact native pruning pilot](docs/SCIFACT_NATIVE_PRUNING_PILOT_REPORT.md) and [typed-appeal replay](docs/SCIFACT_CONTESTABLE_VETO_REPLAY_REPORT.md) retain unfavorable results. **No novel workflow advantage or paper-ready result is established.** [Architecture/integration](docs/ARCHITECTURE_STATUS.md), [active roadmap](docs/ROADMAP.md).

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

- The current counter-warrant diagnostic has four logical peers with identical code and permissions; the receiving role rotates by case hash. Older workflow prototypes used three peers.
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

Binary RICE fails the strong [novelty gate](docs/NOVELTY_GATE.md). The [CMT prototype](docs/ALGORITHM_SPEC.md) and ADR-003 evidence-ambiguity kernel are historical candidates, not validated IJCAI methods. The published v0.1 results do not include CMT. Acceptance and broad superiority are not implied by smoke tests.
