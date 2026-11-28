# Prospective SciFact development response panel

This capture supplies real-model observations for the missing model-set construction. It is not the proposed HiveFlow policy, a provenance-acquisition benchmark or confirmation. The finite binary kernel cannot yet represent native SciFact output quality. A candidate-correctness abstraction must preserve full rationale correctness and explicit abstention before it can be used in a controller.

Freeze 32 training claims by the existing public-ID hash ordering, excluding the five documented examples and all six prior development claims. Do not filter labels, difficulty or retrieval success. Use one generation seed and four method arms: direct, direct self-refinement, three-sample full-context voting, and independent per-document workers. This gives 128 scheduled episodes and **32 originating task blocks**, not 128 independent tasks. Full outputs are captured so eventual observation-model fitting does not rely only on selectively queried/easy cases.

All arms use the same top-three BM25 corpus retrieval, four charged retrieval/read calls per episode, public per-document schema, one charged repair per invalid generation, and maximum 4 model calls/24,000 model tokens/8 tool calls. Voting and independent workers each request three primary generations. All attempted calls, including failed repairs and budget cutoffs, remain in the ledger. A cutoff fails the episode rather than voting over a convenient subset. Vote by document label; a three-way tie selects NOT_ENOUGH_INFO. For a winning positive label, use its most frequent complete submitted rationale, with sample order breaking a tie. No evaluator or privileged model judges a vote.

The common model is the general instruction checkpoint `Qwen/Qwen2.5-7B-Instruct`, revision `a09a35458c702b33eeacc393d103063234e8bc28`, NF4, context 16,384, maximum 384 new tokens, temperature 0.5. The immutable revision and Apache-2.0 metadata were verified through the model publisher's Hugging Face API before the panel. This differs from the previous Coder checkpoint/temperature; do not pool the old six cases as replications of this panel or claim a model improvement before observing results. The general checkpoint is a declared control choice, not an assertion of better scientific accuracy.

Model-facing inputs contain no gold or cited-document shortcuts. Save **all** scheduled predictions before loading training gold for offline native scoring. Preserve claims without retrieved evidence and malformed generations. Gold correctness masks for fitting belong only to offline training artifacts. Online policies may receive public packet features and tool observations; they must never receive which candidate is correct. Fixed prompts/source views make these composite response queries history-isolated. A future adaptive live workflow must validate its replay assumptions; a post-hoc selection over complete panels is not already a deployed-policy result.

Use the panel to check: nontrivial correctness diversity, how often errors coincide across contexts, structural-repair overhead, retrieval misses versus extraction errors, native sentence/abstract scores, possible selective coverage and realistic token costs. Fit any model-set/point-model controls on disjoint development blocks, preserving the full native output contract. Do not infer statistical independence from different document IDs or agent names. Free evidence-ID/provenance controls remain mandatory where fields are already available; this panel has no native paid provenance action.

Hosted Colab commands:

```bash
python scripts/colab_contracts.py --source-ref EXACT_COMMIT --out /content/panel-contracts
python -m hiveflow.cli scifact-panel-prepare --data /content/hiveflow-scifact-data --out /content/scifact-response-panel
python -m hiveflow.cli scifact-preflight --data /content/hiveflow-scifact-data --out /content/scifact-response-panel --readiness /content/panel-contracts/manifest.json
```

Expect 288 primary model generations before shared repairs, versus 37 actual calls in the old six-task R2 preflight. Stop on a failing same-source contract; never regenerate missing observations into an existing locked attempt. The hosted notebook retains an archive even on failure. Raw prompts/documents stay in the private author archive; publish source/model/data hashes, frozen schedule, sanitized predictions and numerical metrics.

The frozen capture (`221bb6c`, hash `95db716afe4ee76b951ab76e043238261cd536a349ce163963018d97670173e0`) completed all 128 episodes on Colab T4 after 90 passing same-source tests. [Full development report, negative findings and next gates](RESPONSE_PANEL_REPORT_2026-11-28.md). Workers did not establish an advantage over direct; do not treat this as proposed-policy confirmation.

The separate `response_panel` analysis reads only saved scored rows after the complete frozen schedule. It does not load a model or a gold/corpus file. It reports the attainable selection ceiling, all-wrong tasks, candidate quality diversity, errors/costs and empirical error associations. Its oracle upper bound is never an online method. Quality masks and full-panel equality tables are marked offline-calibration-only; the online encoder accepts only a received native prediction/public error and already observed packets. It rejects quality/score fields and never assigns an ID using unqueried outputs. Sentence order is normalized only for equality of already observed, validated native packets.

Always include a separate valid empty-evidence answer with zero model calls as a control. Its native abstract/sentence F1 is zero, but it correctly answers gold-empty tasks. It is not abstention and must not be conflated with an invalid model's empty fallback. The analyzer reports this baseline and the oracle ceiling both with and without that free candidate. This prevents an apparent candidate-selection accuracy gain from concealing an easy no-evidence class or an omitted zero-cost option.

Run after the capture completes:

```bash
python scripts/analyze_scifact_panel.py --raw-dir COMPLETE_RAW_ARCHIVE_DIRECTORY --out NEW_ANALYSIS_DIRECTORY
```

The analyzer first passed hosted contracts at source `3e4c81f`: 94/94 tests in 2.182 s, including invalid-fallback accounting, complete-schedule enforcement, hidden-field rejection and identical-output score consistency. The free-empty-evidence control subsequently passed at source `eeecb0a`: 95/95 in 2.197 s. [Earlier receipt](../evidence/response-panel-2026-11-28/analysis-contracts-attempt1-receipt.json), [95-test receipt](../evidence/scifact-reference-2026-11-28/attempt1-receipt.json). These checks did not rerun inference or the mechanism benchmark. The T4 capture remains pinned to source `221bb6c`; later post-capture analysis changes do not alter it. Explicit UTF-8 was then added for Windows archive reading; the primary analysis is pinned to `036802b` and its numerical outputs are retained.

After capture, first audit the data and strong controls. If oracle selection leaves little room over a fixed method, improving the agents' reasoning or observation actions takes priority over adding a complicated selector. The [closest portfolio/cascade audit](sources/undermind-response-portfolio-audit-2026-11-28.md) keeps the high-novelty gate open. No positive policy claim or new LaTeX results draft follows automatically from collecting more responses.
