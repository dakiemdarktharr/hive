# Exact evidence-allocation mechanism diagnostics

This is a bounded disconfirmation gate for ADR-003, not a paper benchmark. It uses nine authored finite families: ordinary independent evidence, uncertain copies, ideal resolving metadata, unaffordable metadata, uninformative metadata, complementary XOR evidence, observable off-support observations, silent channel reversal, and charged tool failure. Perfect ancestry in the favorable families is an ideal structural channel. It is not an implemented external metadata API or proof of independent errors.

First execution completed on Colab: 84/84 tests, 2,376/2,376 weighted cases, zero peer/emulator mismatches in 248 comparisons. [Results, weaknesses and next control](MECHANISM_REPORT_2026-11-28.md). No high-novelty or external-effectiveness gate passed.

The frozen envelope has budgets 1 and 3, query-loss multipliers 0.01 and 0.1, and abstention loss 0.25. Report each setting separately; a pooled average over these authored families has no natural-population interpretation. Every generating atom is integrated using its exact probability. Atoms, policies and repeated settings are not independent replications and receive no confidence interval.

Controls use the same public model pool, query outcomes and costs: robust lookahead, Bayesian model averaging, robust myopic, every named point model, metadata-first, observation-first, random order, full affordable acquisition and the centralized robust emulator. Fixed-order controls use the Bayesian terminal decision, with all priors disclosed; no generating-model truth is passed to a policy. The point controls cover every supplied model rather than selecting the favorable one after scoring. Full acquisition deliberately spends its affordable envelope. Fixed orders stop on a non-abstaining posterior. These policy definitions are different controls, not equal realized expenditure.

Freeze the config, source hashes, complete generator definitions and randomized schedule before executing. Retain each trace, failed query, probability, loss, cost and duration. Compare peer/emulator histories, decisions and costs exactly; equality is expected. The silent-reversal family must demonstrate that conditional stability can be confidently wrong when assumptions fail. It must not be hidden by reporting only detectable zero-likelihood events.

Run only in hosted Colab, after passing same-source contracts:

```bash
python scripts/colab_contracts.py --source-ref EXACT_COMMIT --out /content/evidence-contracts
python -m hiveflow.cli evidence-diagnose --out /content/evidence-diagnostics --readiness /content/evidence-contracts/manifest.json
```

The favorable-family win follows from supplied assumptions and the robust objective; it cannot establish a novel LLM mechanism. If there is only an objective-dependent tradeoff against Bayesian/point controls, state that explicitly. The next research contribution still requires a calibrated model-set construction, an observable external acquisition interface, realistic strong controls and unseen-task confirmation. Structured Bayesian query aggregation and active pairwise clustering are close foundations ([targeted full-text audit](sources/undermind-active-covariance-fulltext-2026-11-28.md)); neither absence from one abstract nor a generic robust recursion establishes novelty.
