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

Current status: source statically parsed; hosted contracts and the panel are pending. After capture, first audit the data and strong controls. Then decide whether a useful model-set construction and observable acquisition workflow is feasible. No positive policy claim or new LaTeX results draft follows automatically from collecting more responses.
