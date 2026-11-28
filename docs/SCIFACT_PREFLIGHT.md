# SciFact solver preflight

This is a development input/output and model-quality gate, not the proposed evidence-allocation experiment. It compares a direct model call over all retrieved abstracts, a direct self-refinement control, and independent identical workers whose per-abstract predictions are united. The worker arm has no adaptive peer communication or uncertainty-aware acquisition. None is called the new HiveFlow algorithm.

## Data and boundaries

Use the original Ai2 archive from the official SciFact repository, pinned to 3,115,079 bytes and SHA256 `11c621288d41ac144d29b13b0f8503b3820b7d6e8b1f6ff24dff335c196d76be`. [Primary schema](https://github.com/allenai/scifact/blob/68b98a56d93e0f9da0d2aab4e6c3294699a0f72e/doc/data.md), [primary scoring contract](https://github.com/allenai/scifact/blob/68b98a56d93e0f9da0d2aab4e6c3294699a0f72e/doc/evaluation.md). The data are CC BY-NC 2.0; retain full source text and prompt traces in the author's archive, and publish IDs, hashes, numerical results and attribution separately from MIT code.

Original JSONL rows represent unique claims. The Hugging Face flattened configuration can produce multiple rows per claim/evidence pairing; do not count those as independent tasks. Train/dev have annotations; official test labels are unavailable locally. This entry point permits **train only**. It cannot silently become confirmation.

Six training claim IDs were selected by a fixed hash order before inspecting their labels or retrieval quality. Public documentation example IDs 3, 52, 84, 123 and 263 are excluded as recorded audit exposure. No task is removed for retrieval misses, unknown evidence, malformed output or model failure. The first attempt is retained in full. The revised output-contract preflight deliberately reuses those six development claims; it is a repair check, not fresh evaluation. Seed, source/model/data hashes, budgets and each new randomized schedule are frozen before inference.

Model-facing claims contain only `id` and `claim`. The `evidence` and `cited_doc_ids` fields are removed in a separate public-view file. BM25 searches the entire abstract corpus, then the same top-three documents are read and charged in all arms. No gold document shortcut, gold sentence selection or hidden evaluator feedback is used online.

SciFact labels concern evidence in each abstract, not the claim's universal truth. The native output is a mapping from document ID to SUPPORT or CONTRADICT plus rationale sentence numbers; it can be empty. Independent workers also have NOT_ENOUGH_INFO, which contributes no document to the native output. This preserves insufficient-evidence cases rather than filtering them to force a binary task. The finite binary ambiguity kernel is **not** used by this preflight and will require an appropriate observation/outcome model before external integration.

## Costs and scoring

All arms receive the same public tools and maximum envelopes: four model calls, 24,000 input-plus-output tokens and eight tool attempts per episode. Direct uses one initial call; direct self-refinement makes a fixed additional review from the same public abstracts; independent workers make up to three initial calls. All use the same per-document schema and one bounded structural repair per generation, charged against the same global envelope. Repair is triggered only by public format/reference errors, never hidden correctness. Report repair requests, attempts and completed calls separately. Report realized costs rather than implying they are equal. All source reads, failures, raw outputs, malformed packets and timings are retained. Single-GPU inference is serial.

The internal model output is a `predictions` list with exactly one record per supplied document, including explicit NOT_ENOUGH_INFO records. Every arm uses that contract. Valid records are converted to the unchanged native evidence mapping. An empty root object is not silently treated as a correct empty answer. The existing complete-code-fence normalization remains unchanged; JSON string content is never globally unescaped and a convenient substring is never salvaged. After at most one structural repair, any malformed answer or unsupported reference fails the episode. Each selected document may name at most three rationale sentences. A failed worker makes the episode a pipeline failure; preceding worker reports remain in the raw trace, but are not salvaged into an apparently successful partial answer.

Labels are loaded for scoring only after **all** scheduled predictions are saved. Record pooled abstract and sentence counts/precision/recall/F1, complete abstract successes, exact abstract-label sets, correct empty outputs, retrieval recall, pipeline errors, model/tool attempts, tokens and time. A label-set match is not called a full rationale match. The scorer follows the published example, including complete evidence sets and the first-three-sentences abstract rule; reference-scorer parity is still required before leaderboard claims. No confidence interval is warranted for six preflight tasks.

## Commands, hosted Colab only

```bash
python -m hiveflow.cli scifact-prepare --data /content/hiveflow-scifact-data --out /content/scifact-preflight
python scripts/colab_contracts.py --source-ref EXACT_COMMIT --out /content/scifact-contracts
python -m hiveflow.cli scifact-preflight --data /content/hiveflow-scifact-data --out /content/scifact-preflight --readiness /content/scifact-contracts/manifest.json
```

The preparation command does not load a model. Run its archive/schema gate on CPU first. Inference requires passing contracts from the same source, immutable data and source hashes, and a fresh output directory/driver lock. Interrupted or failed attempts remain intact. A post-inference scoring failure should be repaired and reanalyzed from saved predictions, not used as a reason to regenerate model outputs.

SciFact has no native costed provenance-query action. It can validate extraction, retrieval and the eventual uncertainty core; it cannot by itself establish the full metadata-versus-new-evidence acquisition claim. Keep that contribution gate open. Next, use the observed model failures and retrieval coverage to build a development-calibrated observation model, add strong refinement/retrieval and Bayesian controls, and freeze a separate prospective policy pilot. A positive preflight arm difference is not confirmation and does not trigger the new LaTeX draft.

R2 (`ce6ec8e`, freeze `aaf64f6d728d47999ea0b75a847c832a4c5c06dcae8cdca2fd8347485da693bb`) completed all 18 episodes after 81 passing Colab contracts. Independent workers/direct/self-refinement have abstract F1 0.50/0.40/0.40 and 14,812/13,058/22,807 tokens. Their complete abstract successes are 3/2/2 of six; protocol failures are 0/1/1. Direct and self-refinement fail the same claim's sentence references after the common charged repair. Do not count that error's empty fallback as a successful no-evidence answer. R2 reuses development cases and changes prompts; its difference from R1 is not independent replication.
