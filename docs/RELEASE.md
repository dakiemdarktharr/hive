# HiveFlow v0.1: preparation release

28/11/2026. [Public repository](https://github.com/dakiemdarktharr/hive). Tests and inference ran in hosted Colab through the cloud browser on the requested Pro+ account. No local benchmark/inference, rented GPU or paid model API was used. Local work covered source preparation, static checks, evidence analysis and LaTeX compilation.

| Gate | Verified evidence |
|---|---|
| Contracts | 31/31 pass in 0.68 s at source `3ddbe3b`; final source `984b232` rerun 31/31 in 0.86 s on CPU Colab |
| Fresh process smoke | 16/16 valid runs, peer 8/8 and centralized HA 8/8 |
| 7B workflow smoke | 6/6 scheduled, zero pipeline errors, 6/6 task successes |
| AppWorld | Discovery, error isolation, completion-marker replay and evaluator passed on one dev task; no LLM campaign |
| LaTeX | Named and anonymous scaffold compiled with official 2027 kit; sole author Lưu Anh Khôi, UEH |
| Confirmation | Not started |

Model comparison: Qwen2.5-Coder-7B-Instruct, revision `c03e6d358207e414f1eca0bb1891e29f1db0e242`, NF4, T4, temperature 0.2, seed 173. One authored inventory/ordinary task; maximum three steps, nine calls, 32,000 tokens. Each method/topology has **one observation**.

| Method | Peer success | Centralized success | Input + output tokens/episode |
|---|---:|---:|---:|
| Single agent | 1/1 | 1/1 | 679 + 44 = 723 |
| Self-refine, adapted | 1/1 | 1/1 | 2,190 + 245 = 2,435 |
| Binary RICE | 1/1 | 1/1 | 2,296 + 249 = 2,545 |

RICE used **3.52×** the single-agent tokens for the same observed success. This is a cost disadvantage on the fixture, not a quality gain. The two logical schedulers serialize inference on one GPU; episode latency cannot establish a topology effect. No confidence interval is justified here.

Fresh process smoke: 24 synthetic timed jobs/run, three workers and two centralized dispatchers; parallel/serial workloads crossed with no fault, worker crash, dispatcher crash and an 80 ms database write lock. All 16 runs produced 24 valid effects and no duplicates. Scheduled worker crashes and centralized dispatcher crashes were observed; dispatcher failure is inapplicable to peers. Mixed-cell medians including startup were **0.893 s peer / 1.390 s centralized**. Extra dispatcher startup, synthetic waits and one observation/cell limit interpretation. This is process failure on one VM, not machine/network failure. Authority unavailability and steady-state throughput remain untested.

The final CPU verification repeated the same process schedule: 16/16 valid, medians **0.820 s peer / 1.632 s centralized**. Report it separately from the T4-hosted run; it is not an independent task population or a confidence interval. Final AppWorld preflight used SDK source `42b5bcf3cd334fee33f0c37c02070a9f5807add5`, Pydantic 2.12.5, Python 3.13.18 and dev task `0d8a4ee_1`. Ten API invocations including replay were charged. A documentation read plus completion marker did not solve the task; the official evaluator correctly reported false. Data hashes cover 14,885 files; 57 dev task IDs were recorded. [Content-free receipt](../evidence/appworld-preflight-2026-11-28/attempt-8-receipt.json). Protected official task/evaluator content remains in the author's raw archive.

Earlier negative evidence is retained: two 0.5B grids scored 0/8 each; the initial 7B grid 0/6; phase sanity 0/1; repaired schema sanity 1/1. Do not pool different revisions/models into one estimate or report only the successful retry. [Attempts](ATTEMPTS.md).

Model freeze: `b12487256b51d55fc29c79b2b01b3028a1c868395f5bb87c65c167d44766531d`. Archive: 612,295 bytes, SHA256 `0c68ad3d4eb2a87dc9070fa22e8811c2865061a062674816ea0465dd0e98c580`, in `evidence/colab-smoke-2026-11-28/attempt-8-raw.zip`. It retains schedules, source hashes, prompts, outputs, costs, tests, process records and SQLite traces. [Evidence index](../evidence/README.md).

Strengths: equal peer permissions, shared infrastructure and capable centralized controls, frozen schedules, retained failures/unknowns, budget reservation before inference, separate public checks/final evaluation and raw traces. SDK setup pins source/Pydantic, handles LFS/data roots and records package/data hashes.

Weaknesses: one authored task/seed, shared task mechanics, one common history and serial inference. Natural subtask-local knowledge transfer is not implemented. Fresh-world API replay is not a full Python-kernel snapshot. General writes, long trajectories, external solver quality, second benchmark/model cohort and statistical power remain unestablished. Process child RSS is cumulative high-water, not per-run peak memory.

**Paper readiness: insufficient.** Two Undermind audits and eight targeted full-text readings show substantial overlap. Binary RICE fails the strong novelty gate. [CMT](ALGORITHM_SPEC.md) is a narrow research candidate, **not implemented or proven highly novel**. This tested foundation is not all future paper experiments; the [registry](../configs/experiment_registry.json) makes missing work explicit. No acceptance probability is defensible.

[Reproducible Colab commands](../README.md#reproduce-in-colab) · [Final roadmap](ROADMAP.md) · [Next release](NEXT.md). PDFs are scaffolds with tables and author TODOs; the sole author writes initial manuscript prose under the current IJCAI policy.
