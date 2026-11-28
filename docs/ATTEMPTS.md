# Colab attempts

## Attempt 1 — source 5e4d43f9d315b9e067bd9a4709a6070b46248a6e

Execution notebook: [HiveFlow smoke](https://colab.research.google.com/drive/1Lpim5J4GNHWZx1QtF7RsvRdFcCUjQP6m). Account: the author's requested Colab Pro+ account. Runtime: hosted T4. The notebook revision containing the failure was pinned before editing.

Observed: **24 tests passed in 0.64 s**. The process command returned successfully, but its individual correctness records still need inspection. The notebook then raised `ModuleNotFoundError: No module named 'hiveflow'` at `from hiveflow.experiments import revalidation_cells`. Model smoke cells did not run.

Cause: editable installation writes a `.pth` file for new Python processes; the already-running notebook kernel does not automatically reload that path. Fix: add the source directory to that kernel's `sys.path` after installation. Add an explicit readiness flag so running the model cell independently cannot bypass readiness. Exclude generated `.egg-info` from source freezes.

This was a notebook integration failure, not a measured solver outcome. It remains separate from the eight scheduled LLM episodes.

## Attempt 2 — source fe7668f6c37bccc3cf331ce797cf27f0fa6f1c67

Observed in hosted Colab Tesla T4: **24/24 tests pass in 0.45 s**. The process rerun finished 16/16 cells: peer-pull 8/8 valid runs; centralized HA 8/8. Median wall times including process spawn were 0.659 s and 1.123 s across the mixed smoke cells. These numbers do not establish steady-state latency or physical fault tolerance.

The Qwen2.5-Coder-0.5B-Instruct campaign completed **8/8 scheduled episodes, 0 pipeline errors, 0/8 task successes**. Frozen model revision: `ea3f2471cf1b1f0db85067f1ef93848e38e88c25`; freeze hash: `19ade1a2ddc9981b6f8bd580bffea134fdf3d366d6a2e44b1292376b1c8ae093`. RICE used 4,038 input+output tokens per episode versus 2,617 for no-message in this one task/seed; both had zero success. Neither result supports superiority.

Raw evidence ZIP: 257,326 bytes, SHA256 `74e3135367a904f5bfd91111634853a2b0ca1f582fc39cf1fd4495919f4ab6cc`. It contains 118 entries, including both process attempts, model prompts/outputs, manifests, tests and SQLite records. A lossless copy was embedded in the execution notebook, fetched through Drive, checksum-verified and extracted to the parent workspace's `results/hiveflow/` directory.

Diagnosis: recipient output often echoed the input packet, with truncated code-fenced JSON. A separate contract bug allowed a commit before inspection. The next smoke uses clearer action-only prompts, accepts only a single complete JSON object (optionally fenced), and enforces inspection in both public and final checks. All arms receive those changes. The original eight outcomes remain in the record; a new campaign directory and source freeze are required.

## Attempt 3 — source 40faf4148c66cfb091da4995c34a52ba0b8df9fd

**27/27 Colab tests pass in 0.54 s**. Process evidence was reused only after its runtime and common-source hashes matched the previously tested files. The model campaign completed 8/8 episodes with zero pipeline errors and **0/8 task success** again. RICE used 2,944 tokens/episode and no-message 1,900 on this task/seed. These are descriptive development cells, not independent repetitions or evidence for an improvement.

Raw archive: 349,627 bytes, SHA256 `b8050f0272dd014b8a2595f8eea7ad9f9e27056a000d34a44d1a6ab8e625bcae`. Freeze: `3c0fb3e5c9d190c4d2d671c53440f8ca53e5302b656395d799f2dc2e2f479abe`.

The 0.5B model still emits unsupported actions or duplicate JSON keys and never completes inspection. Reject duplicate keys explicitly. Next, use six bounded episodes with the roadmap's intended 7B NF4 model to check solver/API compatibility. This changes model capacity, so it cannot isolate the prompt's effect or establish architectural superiority. No large external campaign has started.

## AppWorld CPU preflight, attempt 1

The hosted CPU notebook failed while seeding pip in a new venv: `ensurepip` returned status 1. No SDK data download, benchmark task or model call started. Raw failure archive: 1,141 bytes; SHA256 `14d738084b6d388eb8cb583c1b27661ca264162228803f186d7164efae74aa46`. The notebook and log were preserved.

Fix uses the documented `venv --without-pip` and parent `pip --python <venv>` path. Each retry writes a fresh evidence directory, so a prior failure cannot be overwritten or mistaken for the current result. [Official pip documentation](https://pip.pypa.io/en/stable/topics/python-option/).

## Attempt 4 — source 168a0d1e912b0ad9e540f0deb05471e839a03c7f

Hosted T4, Qwen2.5-Coder-7B-Instruct NF4, model revision `c03e6d358207e414f1eca0bb1891e29f1db0e242`. **27 tests pass in 0.82 s**. Six episodes (single-agent, self-refine and RICE at two topologies) completed with zero pipeline errors and **0/6 successes**. The single agent repeatedly returned `inspect`; its observations already included all required item data. The final goal remained uncommitted.

Tokens/episode on this task/seed: single-agent 1,003; self-refine 3,566; RICE 3,791. This negative result is not a topology comparison or a reason to discard the task. Remove the repeated read-action example from the prompt and expose the public workflow phase explicitly. Probe one episode before another grid.

Raw archive: 418,711 bytes, SHA256 `d6b541bab9ce852ffc95ca199e14f436b12fbda0eafd350a30b9f39645752ca9`. Freeze: `0c77e651d68e9e5c3a774ff3b3f9f787e95f7b46040825dd4821c744ba717e0e`.

## Attempt 5 — source badb43db97fa888804e8eb4b3f001b2b7dda1347

Hosted T4, same pinned 7B NF4 model. **28 tests pass in 1.65 s**. One single-agent episode completed without a pipeline error but failed the task (0/1): it inspected, then twice selected the optimal item while omitting the required `version` field. Both commits were rejected by the unchanged public schema. Cost: 950 input + 60 output tokens. This is a solver/schema integration failure, not evidence against or for peer coordination.

Raw archive: 441,722 bytes, SHA256 `4b273402cc15bb199d8350becdfd392981cc1009266738eec77b86e73681bf4f`. Freeze: `062097bb9947be6a05be914dfa45117743007e39b50d67960a5705b21a7d3842`. Next probe states required fields and version type explicitly and returns schema repair details. Every arm receives the same contract; the validator and final success rule are not relaxed.

## AppWorld CPU preflight, attempt 2

Hosted CPU Python 3.13.18. Venv creation and editable HiveFlow installation succeeded. Installing the pinned SDK succeeded, but `appworld install` failed on import: its private Pydantic patch has the two-argument `match_type(self, obj)` signature, whereas the inherited runtime calls a three-argument form. No official task or LLM campaign ran.

Archive: 6,112 bytes; SHA256 `c95faf52a64e7953f5e908aae93eec9b7819b6991faeb48350904240e5c5941a`. Next attempt pins Pydantic 2.12.5, which satisfies the SDK's declared `>=2.12.0` requirement and has the expected signature. This is a compatibility hypothesis pending Colab validation, not a completed fix.

## Attempt 6 — source b23799f61ca18b6f179d18bd2656f1415abb4311

Hosted T4, same pinned 7B NF4, same authored ordinary task/seed. **28 tests pass in 0.65 s; one single-agent episode succeeds (1/1), no pipeline error**, with 679 input + 44 output tokens. This only demonstrates basic inspect/commit progression; it is not a performance estimate. Freeze `799aec2b8ecaecdd835d3c6adeb6049fa0ac56dae1bf4f870cd2d763347635dc`. Archive 464,203 bytes, SHA256 `c08732f68e45a70b6eff126845f1be6ba91da3548b0379d0579b697a71efbc5c`.

## AppWorld CPU preflight, attempts 3 and 4

Attempt 3 failed before setup: an existing clone had not fetched the new pinned commit, so checkout returned 128. The executed notebook is retained in the parent workspace. Fix fetches the requested commit before checkout and moves bootstrap operations inside the logged try/finally block.

Attempt 4 fetched source b23799f successfully. Setup then failed in `require_colab`: importing `google.colab` initialized its shell against the SDK overlay's newer IPython (`TermColors.Green` absent). No official task ran. Archive 2,872 bytes, SHA256 `77794293e2d526e5dd87f701059edf6c7081184e5dea9f208f83fc98afca6690`. Fix checks the installed module spec and `/content` without initializing an interactive shell. This remains an accidental-local-execution guard, not security attestation. The notebook parent still runs hosted Colab, unchanged.

## Attempt 7 readiness guard; AppWorld CPU attempt 5

Source 02b6be8a779de808703a7bf7bcc7154361ecc115: 28 Colab tests pass in 0.93 s. The custom notebook's process-evidence reuse guard detected a changed common source hash and stopped readiness; inference did not start. This is a correct rejection, but the notebook should run fresh process readiness instead of assuming reusable evidence. The standard generated notebook does run a fresh process schedule; use it for the retry.

CPU attempt 5 passed the Colab detection and Pydantic import stage with 2.12.5. `appworld install` then found a Git LFS pointer instead of `apps.bundle`. No official task ran. Archive 5,607 bytes, SHA256 `3d41e4d7ba0af206ece4f54f8ba025991daba1a3c9a0ca6af0c28f7054d692c0`. Follow the official source-installation instructions: install/initialize Git LFS before fetching the SDK, and reinstall its source bytes if the prior package contains pointers. Retain package inventory on failure as well as success.

## AppWorld CPU attempt 6

SDK installation/unpacking and data download succeeded, but the CLI's default `--root .` overrode the intended data root. The SDK then looked for tasks under `APPWORLD_ROOT` and failed before opening a task. Fix passes `--root` explicitly to the documented `download data` subcommand. Archive 11,493 bytes; SHA256 `1c2d80026520361f8d5cac4b46247107baa7bdb9166421cff3c1f7e829539151`. Download/install completion is not benchmark execution.

## Attempt 8 — successful bounded workflow smoke

Source `3ddbe3b465210e05c3ecc07238144bbb08f8800f`. 31 tests pass in 0.68 s. Fresh process schedule completes 16/16 with 24 valid effects/run; peer 8/8, centralized 8/8. Mixed startup-inclusive medians 0.893/1.390 s, with no topology inference from this tiny mixed schedule.

Pinned 7B NF4 on T4: all six episodes complete and succeed, zero pipeline errors. Same authored inventory/ordinary task and seed 173. Each topology: single-agent 1/1 at 723 tokens, self-refine 1/1 at 2,435, binary RICE 1/1 at 2,545. No success advantage; RICE uses 3.52× the single-agent tokens. Freeze `b12487256b51d55fc29c79b2b01b3028a1c868395f5bb87c65c167d44766531d`. Raw archive 612,295 bytes, SHA256 `0c68ad3d4eb2a87dc9070fa22e8811c2865061a062674816ea0465dd0e98c580`.

## AppWorld CPU attempts 7 and 8 — compatibility passed

Attempt 7, source `ddbfbc3`, passes discovery read/replay/evaluator on dev task `0d8a4ee_1`. Raw archive 315,179 bytes, SHA256 `949bee266aa80fbb68425db3d15dc172f9f4f4ca4f67d28c625d8ec386b19e52`.

Attempt 8, final core source `984b2321d6032bebdfd4380be45c6d0142938c95`, additionally passes missing-API error isolation and completion-marker replay. All nine pipeline commands exit 0. Tests 31/31 in 0.86 s; fresh process schedule 16/16, medians 0.820/1.632 s. No LLM inference. Ten API invocations including replay. The task remains unsolved: documentation read/completion marker alone yields official evaluator false, as expected. This is not an external solver result or general app-write validation.

Raw archive 399,009 bytes, SHA256 `1f8b9aca9082041e6cbabb285b36b4d1be0d38f4c98e57590209176c792dadc3`, retained in author workspace with the executed notebook. Official task/evaluator content is excluded from public redistribution; the public package includes a content-free receipt and a separate contracts/process archive. SDK source `42b5bcf3cd334fee33f0c37c02070a9f5807add5`, Pydantic 2.12.5, hosted CPU Python 3.13.18. Package inventory, all 57 dev IDs and hashes for 14,885 data files are retained.

## CMT CPU attempts 1 and 2 — protocol contracts, no effectiveness claim

Attempt 1, source `78c6dad7b55cc857ef90e06d7b5b4db0194b18d5`: 52/52 tests passed in 1.49 s. The updated AppWorld preflight passed structured output, documented GET probe, write rejection, error isolation, discovery replay and completion-marker replay. The task was not solved, as expected from this compatibility-only trace. Fresh synthetic process readiness completed 16/16 valid runs; mixed startup-inclusive medians were 0.891/1.247 s for peers/centralized HA. These tiny mixed cells are not effect estimates. Raw archive 400,072 bytes, SHA256 `99285eedf55b6c24eae5d47e02e7d3217b440ddc2a88145f423d0ad995d2c6a9`.

Attempt 2, source `689d07ac576c24376262481a70071ec7c6b4b702`: 56/56 tests passed in 1.47 s on hosted CPU Colab, including memory-factor analysis and bounded row predicates. The SDK preflight was reused after adapter hash equality; the unchanged process experiment was not rerun. No model inference. Raw archive 314,464 bytes, SHA256 `c9415041324c43f2d302fe70613d56d1c40baf5f55ff570ae99109cae31a7e28`. [Content-free receipt](../evidence/cmt-2026-11-28/cpu-attempt2-receipt.json). Both private archives and executed notebooks are retained; public packages omit protected SDK task/evaluator content.

These are implementation checks. No CMT real-model quality/cost gain or high novelty has been demonstrated. The [research reset](RESEARCH_RESET.md) is the current scope.

## Evidence ambiguity CPU attempt 1 — contracts passed

Source `6baa8a6098f8f648b664985d536be35e41cdcf8e`: 70/70 tests pass in 1.866 s on hosted CPU Colab through the restored cloud browser. Fourteen new tests cover the finite joint-model kernel, Bayesian model reweighting, dependent report outcomes, rare-event numerical stability, planning limits, misspecification, query-cost choice, failed-query accounting, stale proposals, identical peer rights and central-emulator policy equality. No model inference or effectiveness experiment. The public raw archive contains bootstrap/source/package records, source hashes, test logs/XML and manifest: 11,869 bytes, SHA256 `28edb7ab50227a31fb4b90312040dadc33750779c2937e3621c9279bfc1747db`. [Receipt](../evidence/evidence-ambiguity-2026-11-28/cpu-attempt1-receipt.json).

## SciFact attempt 1 — external solver preflight, weak direct output contract

Source `e16a7e7f0468ae0da4db7f3f7648f40d3cf6a2c1`. CPU Colab passes 78/78 in 2.498 s; the official archive matches its checksum and contains 809 unique training claims, 300 dev, 300 unlabeled test and 5,183 abstracts. Freeze `2c30e920ca81e909de0558271b0cb618b0a4d4ff4bda3443d5924db797dc1a99` schedules six hash-selected training claims (41, 199, 244, 562, 927, 1386) × direct/independent-worker arms, seed 197. No label/retrieval-quality filter. Public documentation example IDs are excluded as audit exposure.

Tesla T4, Qwen2.5-Coder-7B-Instruct `c03e6d358207e414f1eca0bb1891e29f1db0e242`, NF4, temperature 0.2, maximum 256 new tokens; Torch 2.14.1+cu130 and Transformers 4.57.3. All 12 episodes produce retained results. Direct: 4/6 protocol errors, abstract F1 0, sentence F1 0, 6 calls and 9,458 total tokens. Independent-worker union: 0/6 pipeline errors, abstract F1 0.5714, sentence F1 0.2667, 18 calls and 11,759 tokens. Both arms retrieve all four gold evidence abstracts across the six claims; each has 24 charged retrieval/read attempts. Worker union has 4/6 complete abstract successes, including two empty-gold cases. This is not a proposed-policy comparison or confirmation.

Every direct protocol error is a Markdown JSON fence containing an empty object, not the required native evidence mapping. A code-point audit confirms ordinary newline characters and correct fence handling by the existing parser; the initial diagnostic note misread the displayed string representation as literal backslashes. The actual failure is the missing `evidence` wrapper. Raw data and original scores are unchanged. The apparent worker advantage cannot establish novelty or peer synergy against this weak direct protocol. Next: use one per-document output contract and shared structural repair for both arms, and add a direct self-refinement control before a policy study. Do not reclassify the original failures or regenerate them silently.

Raw archive: 183,860 bytes, SHA256 `389a56d63410b2c1bbed8f1a9da7e3729aaeac943f9f1d692065387148046881`, retained privately because prompts include SciFact source text. [Public numerical receipt](../evidence/scifact-2026-11-28/gpu-attempt1-receipt.json) and sanitized numerical archive preserve the full schedule, counts, failures, costs and source/model/data pins without republishing the corpus. No new result-bearing LaTeX was compiled.

## SciFact attempt 2 — shared schema and stronger direct control

Source `ce6ec8e37d3f3c9ce11b82a9ca980bb8724bbdc1`, freeze `aaf64f6d728d47999ea0b75a847c832a4c5c06dcae8cdca2fd8347485da693bb`. Same six development claims, model/data pins and seed as R1, now all arms use a per-document schema and one charged structural repair. A direct self-refinement control was added. Tests 81/81 in 1.458 s on hosted Colab T4. All 18 scheduled episodes were retained.

| Baseline | Abstract F1 | Sentence F1 | Complete successes | Protocol errors | Calls | Total tokens | Sum episode seconds |
|---|---:|---:|---:|---:|---:|---:|---:|
| Direct | 0.4000 | 0.1600 | 2/6 | 1/6 | 7 | 13,058 | 61.892 |
| Direct self-refinement | 0.4000 | 0.1600 | 2/6 | 1/6 | 12 | 22,807 | 101.194 |
| Independent-worker union | 0.5000 | 0.2353 | 3/6 | 0/6 | 18 | 14,812 | 59.247 |

All arms retrieved the four gold abstracts and used 24 retrieval/read attempts each. Both direct controls failed claim 199 with an invalid sentence reference even after repair; the error's empty fallback is not counted as a successful empty answer. Each invoked one repair request/attempt/completed call. Worker union used none. Shared infrastructure improved direct scores from R1, while worker complete successes fell from four to three; keep the regression. These six reused training cases and one seed cannot establish generalization, statistical significance, a topology advantage or novelty. Workers are independent, not the proposed ambiguity policy. The elapsed sums are serial episode times, not a multi-host latency result.

Private raw archive: 291,677 bytes, SHA256 `859645800e93fe651db5c2248df6ae70cb6e8bf165fd31634384df940acad408`. [Public numerical receipt](../evidence/scifact-2026-11-28/gpu-attempt2-receipt.json), [numerical archive](../evidence/scifact-2026-11-28/gpu-attempt2-numerical.zip): 37,200 bytes, SHA256 `1693fb43b279d160df9fd15123924f5b0dc18b8e1559242554dcfb046bdd192b`. Full prompts/outputs remain private. No new LaTeX results draft was compiled.

## Evidence mechanism attempt 1 — complete, contribution gate not passed

Source `d1fcc1ae5d201dae33140c58842696f0933a63dc`, hosted CPU Colab: 84/84 contracts in 2.344 s. Freeze `44a4428d7ee326badd1ea6a5c5cdc1dcfd2faebc795aab27c4f7e39570ca0860`, 2,376/2,376 scheduled probability-weighted cases, 500 summary cells, 248 peer/emulator comparisons and zero mismatches. Nine authored families, budgets 1/3 and query-loss multipliers 0.01/0.1. These are exact integrations, not independent repeated research runs. The [report](MECHANISM_REPORT_2026-11-28.md) includes ordinary/adverse cases and next gates. Robust's copy-family worst-case reduction is entirely abstention; Bayesian is better under the distinct generator. Both have 0.95 probability of a stable wrong answer under silent reversal. A persistent-model control is needed for the observed rectangularity loss. No new paper contribution or LLM policy effectiveness has been established.

Colab hid the oversized ZIP output in the downloaded notebook. File-pane download produced no download event. The existing evidence was repackaged, with no rerun, into gzip and then xz; every regular-file hash matches across both downloaded bundles. Complete public xz archive: 466,464 bytes, SHA256 `129d7bfbd496cffc447e815db75c7420e82d16e0922e856e0efaed036032c815`. [Receipt and all member hashes](../evidence/evidence-diagnostics-2026-11-28/attempt1-receipt.json). The original runtime ZIP display reports 2,584,015 bytes, SHA256 `22c844b372cfcb4d1005e75ddd3843c8dda54d3465255b2487e6ba064c2381c7`; that ZIP was not the successfully downloaded format. All frozen source hashes were also checked against the pinned Git blobs and matched. No LaTeX results draft was compiled.

## Evidence mechanism attempt 2 — persistent-model baseline validated

Source `9cca9bfa6127bc8b28ae997735e66469ecc22506`, hosted Colab CPU: 88/88 tests in 2.188 s. Freeze `6e4b2dd3d19cae52685039098c66cdbeec1c7606dd2fd96cb69a61a90c89b3aa` completed 2,872/2,872 weighted cases, 604 cells and 496 peer/emulator comparisons with zero mismatches, in 35.630 s. The new deterministic persistent-model minimax control fixes the rectangularity counterexample (0.20 loss versus 0.25, each model), matching Bayesian. It retains the initial contingent policy rather than locally changing it after a query. This is a bounded classical planning control, not the novel final method. All 500 original summary cells are numerically unchanged; every adverse condition remains. No planning failure occurs on this grid. Silent reversal still has stable-wrong probability 0.95.

Complete public archive: 616,440 bytes, SHA256 `b9725df86b607645c0833c2f9d153692096ba15946ee3e569061a44183686ee9`. [Receipt and hashes](../evidence/evidence-diagnostics-2026-11-28/attempt2-receipt.json), [full-grid results and limits](FIXED_MODEL_CONTROL.md), [reproducible notebook](../notebooks/Colab_Evidence_Commitment.ipynb). Frozen source hashes match pinned Git blobs. No external LLM policy advantage or confirmation was established, and no new LaTeX results draft was compiled.

## Response panel analyzer contracts — passed while capture continues

Source `3e4c81f085ef241a92f1c46840a28339c3261550`, hosted Colab CPU: 94/94 tests in 2.182 s. This checks the new offline analyzer/public packet interface, not inference or another mechanism benchmark. A failed answer's empty fallback cannot become a successful candidate; partial schedules and inconsistent quality for identical valid native outputs are rejected. Full-panel truth masks/equalities are offline calibration data, never future-output features for an online agent. Archive 10,844 bytes, SHA256 `5006f2ba5b9fb62fd88f72aee580f1a1d52679f80dc24b4f4e16ac3b78efb083`. [Receipt](../evidence/response-panel-2026-11-28/analysis-contracts-attempt1-receipt.json).

The separate prospective T4 capture is pinned to source `221bb6c4b412638eba6fee8c73aa3bf401531f25`, freeze `95db716afe4ee76b951ab76e043238261cd536a349ce163963018d97670173e0`, after 90 same-source tests. It schedules 32 new training tasks × four baseline arms, not a proposed-policy comparison. Final results are pending; do not infer an arm ranking from live progress or treat the newer analyzer source as the inference source.

## Response capture attempt 1 — complete, no worker advantage

The above frozen T4 schedule completed all 128 episodes. Direct/self-refine/vote/worker complete successes are 9/6/6/9 of 32, protocol errors 1/3/11/0, rationalized abstract F1 0.3793/0.3214/0.3750/0.3692, total tokens 66,505/131,848/202,281/79,977. Whole-output model oracle covers 10/32; the valid free empty answer covers 14/32 at F1 zero, and the oracle including that option covers 20/32. The [full report](RESPONSE_PANEL_REPORT_2026-11-28.md) keeps native-contract limitations, protocol failures, all-wrong cases and the next gates explicit. These data are not confirmation or a proposed-policy advantage.

Private complete raw archive 177,332 bytes, SHA256 `e8992b4f0bbc050c5278faa21a1e0c3d3bfb925315b5ebf80de2ce430d77bde7`. [Public numerical receipt](../evidence/response-panel-2026-11-28/capture-attempt1-receipt.json), numerical ZIP 163,490 bytes, SHA256 `b998d460d98e1945cc580196dca692cf01d657ad00e844a92944f6f1f48ec0bf`. The primary data-only analysis is source `036802b`; an import-path/default-encoding problem on Windows was corrected with explicit UTF-8. Old analysis directories are retained; committed-source reanalysis has identical numerical values. No inference was rerun or failed tasks discarded.

## Native scorer audit attempt 1 — old six-task parity passed

Source `eeecb0a`, hosted CPU Colab: 95/95 tests in 2.197 s. The original hash-verified SciFact scorer matches all 126 per-claim/pooled precision/recall/F1 comparisons on the 18 frozen six-task R2 predictions. No model rerun. [Audit receipt](../evidence/scifact-reference-2026-11-28/attempt1-receipt.json), [exact metric mappings and limits](SCIFACT_SCORER_AUDIT.md). Raw audit archive 61,756 bytes, SHA256 `aba09a98971f86dfa1ed29c761dbff5bfec3afe125c20a644854e59dc7876414`, kept privately with old claim text and original Apache-2.0 scorer files. This does not yet certify the 32-task panel. The pinned source licence also corrected earlier CC BY-NC metadata; frozen evidence bytes remain untouched.

## Fragment audit attempt 1 — full native parity passed, oracle only

Source `a9a310c`, hosted CPU Colab: 95/95 tests, 2.110 s; 792/792 metric comparisons match for the complete 128-prediction panel. No model calls. Gold-guided completed-packet/partial-packet/sentence-union ceilings are 26/27/27 of 32, both unlimited and within the captured common budget. All include 14 free valid empty-gold answers. Successful nonempty minimum-cost choices each use one captured method; no need for cross-method composition is demonstrated. Gold-only pruning is a diagnostic, never a deployed HiveFlow result. [Full report and next gates](SCIFACT_FRAGMENT_AUDIT.md), [receipt](../evidence/fragment-audit-2026-11-28/attempt1-receipt.json). Raw archive 184,372 bytes, SHA256 `14617e97480bf0aa58f905c5a7f46ea173129ebecc0b278379f1bbb802b5707c`, verified privately.

## Shared decoder contracts attempt 1 — failed before inference

Source `6316f06`, Colab CPU: 102 passed, one failed in 6.110 s. The new fixture incorrectly used sparse sentence IDs 0,2; native SciFact validation correctly rejects sentence 2 for a two-sentence document. The fix makes the fixture native-valid and explicitly rejects non-contiguous public IDs before a model call. Tokenizer audit, singleton oracle rerun and GPU capture did not execute. [Retained failure archive and receipt](../evidence/compact-protocol-2026-11-28/attempt1-receipt.json). No failed result was discarded or converted into a positive result.

## Shared decoder contracts attempt 2 — readiness passed

Source `e5a8f6e`, hosted Colab CPU: 103/103 tests in 4.670 s. Three pinned Qwen tokenizer prefix/EOS fixtures pass without weights (11.479 s setup). The full native audit again matches 792 comparisons. Singleton completed-output pruning oracles are direct/refine/vote/worker 24/22/22/25 of 32 including free empty; accepted partial vote reaches 26. Zero tasks require multiple methods under the gold-only oracle. [Receipt](../evidence/compact-protocol-2026-11-28/attempt2-receipt.json). No inference in this CPU audit. A separate frozen 128-episode T4 common-decoder recapture has started; results pending.

## Fixed pruning contracts attempt 1 — passed

Source `b644aca`, Colab CPU: 109/109 tests in 4.310 s. New direct/peer fixed pruning controls share source access, decoder, review prompt and budget accounting; tests include drop-only outputs and denied repair calls. No new inference or scorer execution. [Receipt](../evidence/pruning-controls-2026-11-28/cpu-attempt1-receipt.json). The preceding 128-episode compact-output capture continues at pinned source `e5a8f6e`; the six-arm pruning pilot has not launched.

## Compact capture attempt 1 — complete, semantic quality gate failed

Source `e5a8f6e`, freeze `eeb4fedc260b5ee3d167b4ffc53e99ccf97cd328d8b6cb7794f7f5f62affdb61`, T4: 128/128 retained after 103 tests. Direct/refine/vote/workers abstract F1 .1887/.1786/.1887/.2400, complete counts 5/5/5/12, protocol errors all zero; tokens 53,806/109,981/161,408/69,176. Direct/worker F1 regresses versus original .3793/.3692. The [report](SCIFACT_COMPACT_CAPTURE_REPORT.md) keeps this failure and empty-answer dominance explicit. Whole-output model oracle is 13/32; with free empty it is 17/32. The original compact six-arm pruning prototype is not launched after this quality regression. Raw private xz 177,156 bytes SHA256 `f7d7520e931d187c29a749c81626ebc26b493b8e2cda535c4ad95423e10c86ea`; [public receipt](../evidence/compact-protocol-2026-11-28/capture-attempt1-receipt.json). No new positive-results manuscript or PDF.

## Original-label constrained decoder attempt 1 — failed before scoring or inference

Source `fe096356373909e6b6668ea6af7092dc1f7bc50e`, hosted Colab CPU: 117/117 contracts pass in 5.29 s, then the real Qwen-tokenizer/LMFE fixture rejects a legal third rationale sentence under nested `maxItems: 3`. The official 128-prediction compact rescoring and native six-arm model pilot did not execute. [Failure receipt and complete logs](../evidence/native-protocol-2026-11-28/attempt1-receipt.json): 11,716 bytes, SHA256 `35bf2d431852f5265489963fcbf4b69234ca16259f09a3996f6c45407e72c8dc`. A hosted exploratory probe isolates the decoder behavior; the next source removes this array maximum and retains the three-rationale native post-validator. This is not a quality improvement or a passed readiness gate.

## Original-label constrained decoder attempt 2 — readiness passed, no new predictions

Source `25f3bee`, hosted Colab CPU: 117/117 contracts in 4.89 s, seven real Qwen-tokenizer/LMFE fixtures pass with no weights, and the pinned original SciFact scorer matches all 792 comparisons on the previous compact 128-prediction package. Its gold-guided completed/partial/union ceilings are all 19/32, including 14 empty-gold tasks; best single method also reaches 19/32. No native-format model inference has run. [Readiness report and next goals](SCIFACT_NATIVE_READINESS_REPORT.md), [public numerical receipt](../evidence/native-protocol-2026-11-28/attempt2-receipt.json). Private raw archive 221,180 bytes, SHA256 `57d2f68fe50052876c31ec981d85694a8f9cc3c4d766843e678db9523451e9c1`.

## Original-format fixed pruning pilot attempt 1 — complete, novelty gate not passed

Source `25f3bee`, freeze `aaa2d9fa368b198283c9ede473977e9fff7ea24da657de94ba18371ea76cc96b`, Colab Pro+ T4: 192/192 six-arm episodes, 117/117 same-source contracts, seven real-tokenizer fixtures. Direct/refine/vote/peer-union/direct-prune/peer-prune pooled rationalized abstract F1 is .3729/.2951/.3333/.3692/.3429/.3784; complete counts 10/7/8/9/14/14. Peer-prune has two model-call-budget failures. Both pruning arms remove five correct packets and reduce nonempty complete success. The follow-up hosted audit at source `b30105b` matches 1,188/1,188 final and 12/12 pre-pruning official metrics; offline oracle 26/32 includes 14 empty-gold cases and needs no combination of captured methods. [Release report, limitations and next goals](SCIFACT_NATIVE_PRUNING_PILOT_REPORT.md), [capture receipt](../evidence/native-pruning-pilot-2026-11-28/attempt1-receipt.json), [audit receipt](../evidence/native-pruning-pilot-2026-11-28/attempt1-audit-receipt.json). Private raw capture 230,848 bytes SHA256 `c6e6fc92a6369dafc47da079cc87d126e60bdb2676ae41aef7dc88da4c225391`; private audit 333,424 bytes SHA256 `621a088e32a9f3c8307214d429738ccbda7ded47eab2e86746521d0bcb944b8d`. No new adaptive peer policy or held-out confirmation; no result-bearing LaTeX/PDF.

## Contradiction-veto diagnostic attempt 1 — completed on frozen pilot output

Source `4c28bd9`, Colab CPU: 117/117 contracts, 1,188/1,188 final and 12/12 pre-pruning official metric comparisons match. All **5/5** correct packets dropped by direct-prune and **5/5** dropped by peer-prune have the `CONTRADICT` label. The same reviews also drop 12 and 17 incorrect contradiction packets, so unconditional restoration is not supported. Two peer-prune packets remain unresolved after budget failure. This evaluator-only diagnostic did not rerun the model or alter the 192-episode schedule. [Label-audit receipt](../evidence/native-pruning-pilot-2026-11-28/attempt1-label-audit-receipt.json), [release report](SCIFACT_NATIVE_PRUNING_PILOT_REPORT.md); private raw archive 334,248 bytes SHA256 `e16d8c0c7ec41a7e60264cc137e5c076a719f5b7d4dd2e10e384c275d2d31931`.

## Contestable-veto replay readiness attempts 1 and 2 — no inference

Source `5d4791b`: 127/127 hosted CPU contracts passed, then the real Qwen-tokenizer/LMFE audit rejected a legal appeal fixture at token 41. The failure log and trace are retained in a 604-byte private archive, SHA256 `cf4b24b06012de0649563141d0afa62aebe84b832cc240105d422ee493ce29c7`. Source `a0145a3`: 127/127 hosted CPU contracts and 4/4 tokenizer/LMFE fixtures passed; dataset/package/retrieval validation created a 192-episode development schedule, freeze `7ecf8e88008151269508e1f2453d679cf2aa007461c46ac848ae5f930218466e`. Its 31,840-byte private readiness archive has SHA256 `32b4b61eef795900524fbe21250226540c6b656db147674830d19bfafd9c27c4`. Colab Pro+ returned no available T4 backend on two allocation attempts; the CPU fallback was declined, so the new model inference count is **zero**. The [readiness report](SCIFACT_CONTESTABLE_VETO_READINESS_REPORT.md), [receipt](../evidence/contestable-veto-readiness-2026-11-28/attempt1-receipt.json), [notebook](../notebooks/Colab_SciFact_Contestable_Veto_Replay.ipynb), reproducible commands and next-version gate state the exact limits. No positive result or new manuscript/PDF.

## Contestable-veto replay attempt 1 — complete negative development result

The later T4 allocation allowed source `9437c3b` to run the frozen schedule `70b7f1c0719d1d2e8eb8837f346c2f43cea6c9a363060391f7314282a6b394ba`: **192/192** raw SciFact train replay episodes were recorded. The capture passed 127/127 Colab contracts and four real-tokenizer fixtures. Its scorer then failed on a null inactive repeated-review secondary prediction; four partial scored files remain unused. The evaluator-only audit at source `7c7dacc`, committed before score inspection, passed 128/128 hosted contracts and scored all 192 predictions, with 29 declared inactive-repeat normalizations. Peer typed appeal rescued **0/5** correct rejected packets on both initial branches. Thirty-nine typed responses were truncated at exactly 384 output tokens; the original policy did not meet its development gate. Repeated review rescued 3/5 but restored 9/12 or 11/13 incorrect packets. No paper or held-out advantage is claimed. [Full report](SCIFACT_CONTESTABLE_VETO_REPLAY_REPORT.md), [content-free numerical package](../evidence/contestable-veto-replay-2026-11-28/attempt1-numerical.zip), [receipt](../evidence/contestable-veto-replay-2026-11-28/attempt1-receipt.json). Private capture: 124,592 bytes, SHA-256 `9126712e90c4aa4ec9c7d769955f05f13ff7d0393bc8a601d6058a5e42b57162`. Private audit: 107,392 bytes, SHA-256 `ffee99b36926775a8e2cf2970c847b115eb8d47058f6d0d6e67fdc0414fdddce`.

## HotpotQA source-obligation pilot attempt 1 — mechanism gate failed

Source `bcc04bc`, freeze `793c5602b2104a27af6bb5fd0f87fad5c6f0631a65ca40ef5536f7d63b15c6d4`: 48/48 HotpotQA train episodes and 133/133 hosted contracts. Separate official-formula audit at `65ddaae` scored all 48, found one original joint-F1 formula mismatch and passed 137/137 hosted contracts. Peer-obligation and source-blind routing selected the same sources and produced the same predictions on **8/8** cases; answer F1 was **0.4875** for both. Full-information reached **0.6894** answer F1 and **0.3797** joint F1 versus **0.2250** joint F1 for either peer arm. Two initial JSON errors per local arm remain; four peer cases had no witness. Publisher correction at `a3ff15e` passed 138/138 Colab contracts and did not affect inference or scoring. [Full report, limitations and next goals](HOTPOT_OBLIGATION_PILOT_REPORT.md), [all 48 public numerical rows](../evidence/hotpot-obligation-pilot-2026-11-29/numerical.zip), [receipt](../evidence/hotpot-obligation-pilot-2026-11-29/receipt.json). Private capture SHA-256 `431a09dfc0aaa8167a515285250b990e76290af1b0aa1b49b08f6e694a7d9d1e`; audit SHA-256 `87fc62154ada26b5b54488241c8ec94c78bbdb50a18e28b4ef6cf5e40f9861d6`. One development run, no held-out inference, no paper/PDF update.
