# Next release goals

1. Finish Colab contract/process/model smoke and retain every attempt, including fixes and failed runs.
2. Validate AppWorld API discovery, replay equality, error handling and official evaluator in a dependency-isolated Colab environment.
3. Improve solver quality on dev until it can execute useful tool chains; keep final task IDs unopened.
4. Run the 12-task external dev pilot, cost it, choose the strongest non-oracle control, and freeze confirmation N/endpoints/analysis before holdout.
5. Use paired handoff continuations to measure useful and harmful message effects; keep altered-message diagnostics separate from natural tasks.
6. Measure verifier blindness/noise and compute-matched alternatives. Stop the algorithmic novelty claim if these controls explain its gains.
7. Add an independent benchmark/model cohort only after Colab compatibility passes; disclose every unsupported environment.

No large confirmation campaign is scheduled automatically by opening the smoke notebook. Current implementation status for each experiment is in `configs/experiment_registry.json`.
