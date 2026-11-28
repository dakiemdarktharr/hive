# Bounded ConfRAG baseline diagnostic — development report, 29 November 2026

**Decision: no HiveFlow advantage and no paper result.** This was an eight-case integration diagnostic, not a proposed HiveFlow method. The five-reader control has one structurally correct partition, but its answer coverage is lower than the one-call control and it uses six times as many calls. Both controls fail output validation often. The [provisional novelty audit](CONFLICT_HANDOFF_NOVELTY_AUDIT.md) remains open.

## Frozen scope and receipts

| Item | Captured value |
| --- | --- |
| Inference source | `2d71c695268b2d2d83fe5b1608b889a9d22baeba`; 174/174 hosted contracts passed |
| Scoring source | `a399a7bcd7d5966f209e519fd4b2ad1c47e92259`; 177/177 hosted contracts passed on retry |
| Freeze hash | `3f60af52b74ddf99b1037abbd2780795218931d51e41db80065c21b4c415af24` |
| Dataset | Pinned `OracleY/ConfRAG` research split from [preparation receipt](CONFRAG_BOUNDED_READINESS.md); 4 `contradicts=True` and 4 `contradicts=False` development questions, each with five hash-selected websites |
| Schedule | 8 cases × 2 arms = 16 episodes, one seeded run per case/arm; same selected websites and two original-source 720-character windows per website |
| Model/runtime | Qwen2.5-7B-Instruct revision `a09a35458c702b33eeacc393d103063234e8bc28`, NF4, temperature 0, max 512 new tokens, LM Format Enforcer 0.11.3, one Colab Pro+ Tesla T4, Transformers 4.57.3, PyTorch 2.14.1+cu130 |
| Raw/audit | 16/16 raw, 16/16 scores, 16/16 result files mirrored to Drive with byte-identical SHA-256; no errors omitted |
| Archive | `My Drive/HiveFlow/2026-11-29-confrag-baselines-v0/archive/hiveflow-confrag-baselines-v0-2026-11-29.tar.gz`; 224,270 bytes, 92 members, SHA-256 `19e2fd9fd7bf137505b2f8f5dcfe50f3888507a512144cb77682cdf9f220ccf3` |

The archive was copied to the author's private mounted Drive and read back to verify its hash. It contains the manifest, raw outputs, selected source windows, scoring files, source and model receipts, contracts, logs, first failed scorer-contract attempt, successful retry, and audit. The first scorer-contract attempt imported the older editable checkout (`ModuleNotFoundError`); the retry put the scoring source's `src` first on `PYTHONPATH` and passed 177/177. The notebook is [on the author's Drive](https://colab.research.google.com/drive/1CWxr-e4oXGbLpFnzVVCl3qhE_oGZiTxE?authuser=1).

## Results

Scores use a local, dependency-free implementation of the [pinned ConfRAG grading formula](https://github.com/XaiverYuan/ConfRAG/blob/bc6421f3f1d6dbb9c18182e34990b51276555c7a/analysisResult/grade.py). The reference source files were downloaded and SHA-256 checked, not executed. An independent scikit-learn NMI calculation on valid partitions agreed within `2.22e-16`. Answer/reason formula parity against execution of the original scorer was **not** established. Partition exactness is computed separately; official-formula answer/reason scores may credit the correct words even when source grouping is wrong.

| Arm / stratum | n | Partition exact | NMI | Answer | Reason | Invalid output | Calls | Input + output tokens | Inference seconds |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Central single / all | 8 | 0/8 | .158 | .083 | .000 | 6/8 | 8 | 20,968 | 330.3 |
| Source map-reduce / all | 8 | 1/8 | .238 | .063 | .036 | 4/8 | 48 | 30,021 | 480.0 |
| Central single / conflict | 4 | 0/4 | .000 | .000 | .000 | 4/4 | 4 | 10,593 | 168.3 |
| Source map-reduce / conflict | 4 | 1/4 | .345 | .125 | .072 | 2/4 | 24 | 15,369 | 246.5 |
| Central single / non-contradicts | 4 | 0/4 | .315 | .167 | .000 | 2/4 | 4 | 10,375 | 162.0 |
| Source map-reduce / non-contradicts | 4 | 0/4 | .131 | .000 | .000 | 2/4 | 24 | 14,652 | 233.4 |

Inference time sums the model ledger; total wall time was 332.3 seconds central and 482.8 seconds map-reduce in the sequential T4 process. These are not parallel cluster latencies. The mean NMI difference of +.080 for map-reduce across eight cases is not a reliable advantage: answer score fell, the non-contradicts stratum was worse, six central and four map-reduce episodes were invalid, and 6× calls were charged to map-reduce. There are no repeated runs or uncertainty intervals. No confirmation examples were used.

## Failure diagnosis

- The central arm had three JSON decode errors and three incomplete/duplicate partition errors. The map-reduce arm had four partition errors. The 512-token generation cap and unconstrained list-of-groups schema are plausible causes; this diagnostic does not separate them.
- Of 40 source-reader cards, only two had `supported` status; 38 were `unknown`. A spot check found answer-relevant text in some selected windows, so unknown cards cannot all be attributed to absent retrieved material. No semantic-entailment audit has been completed.
- As a **literal substring proxy only**, a gold answer keyword occurred in 21/40 full selected source texts and 10/40 selected windows. This does not measure semantic evidence recall or prove that the other sources lack support. It does show that a short fixed window selector and a lexical proxy are inadequate grounds for a handoff-loss claim.
- A separate **post-hoc, label-assisted lexical probe** on the same eight already inspected cases compared four deterministic window budgets. Mean overlap with answer terms absent from the question was .314 for 720×2, .345 for 1100×2, .388 for 1100×3, and .420 for 1600×3, versus .570 for the full selected source text. The corresponding 40-source window character totals were 57,481; 87,031; 129,373; and 178,294. These are lexical diagnostics, **not semantic recall or model results**. Longer windows raise cost substantially and do not solve the low full-source lexical overlap. All 40 source rows, including failures/low-overlap rows, are in private Drive at `My Drive/HiveFlow/2026-11-29-confrag-retrieval-diagnostic/lexical-proxy.json`, SHA-256 `591647efb344eeb3d43a23d41f2d7f9bdb59eeec0d1f5b6be68f26c53a1206f2`; the Colab notebook contains the code and output. The source ref is the frozen inference commit and the pilot freeze hash is unchanged.
- A **single-reviewer exploratory spot check** of the first source in four scheduled cases found one selected window supporting the answer direction, two with partial evidence, and one that did not establish the gold reason. In the Great Recession case, a mortgage/subprime explanation begins around original offset 758, just beyond a selected 0–720 window; another selected window covered Lehman's collapse. In the Ford aluminum case, the selected source promoted safety/durability and contained no literal `repair`, `cost`, or `upset`, while its gold answer cited repair costs and upset. This may indicate source–answer annotation mismatch or semantic paraphrase; it is **not** an adjudicated dataset error. The private note is `My Drive/HiveFlow/2026-11-29-confrag-retrieval-diagnostic/manual-spot-check.json`, SHA-256 `c996ef3e6761edb2ba45067b682e6fba7109243862f30deabbe893dc4c2f465b`. A blinded independent semantic-support audit is required before claims about retrieval or handoff loss.
- The `contradicts=False` cases in this pilot still had 2, 2, 3, and 4 annotated answer groups; this stratum is accurately called *non-contradicts*, not single-answer consensus. The [dataset paper's appendix](https://aclanthology.org/2026.acl-long.11.pdf) likewise says these questions can vary in reasoning and emphasis without mutually exclusive claims. The conflict cases had three two-group and one three-group partition.

The structural failures are retained as zero scores; no post-hoc repair was relabeled as an observed model output. Byte-restorable windows establish source origin only. This experiment does not test physical decentralization, network failure, privacy preservation, or peer-to-peer negotiation. The map-reduce arm uses a central LLM synthesizer and is a baseline, not an equal-rank HiveFlow release.

## Reproduce on the author's Colab

Restore the [private preparation archive](CONFRAG_BOUNDED_READINESS.md) into the dataset directory first. Use fresh output and mirror directories; the runner rejects overwrites. The historical numbers above belong to the pinned source/model/runtime and cannot be inferred from a new run.

```bash
git checkout --detach 2d71c695268b2d2d83fe5b1608b889a9d22baeba
python scripts/colab_contracts.py --source-ref 2d71c695268b2d2d83fe5b1608b889a9d22baeba --out /content/new-confrag-contracts
python scripts/confrag_bounded_baselines.py prepare --root /content/HiveFlowConflict --dataset /content/hiveflow-confrag-prep-2026-11-29-attempt2/dataset --out /content/new-confrag-pilot
python scripts/confrag_bounded_baselines.py run --root /content/HiveFlowConflict --out /content/new-confrag-pilot --readiness /content/new-confrag-contracts/manifest.json --mirror /content/drive/MyDrive/HiveFlow/new-confrag-mirror
git checkout --detach a399a7bcd7d5966f209e519fd4b2ad1c47e92259
PYTHONPATH=/content/HiveFlowConflict/src python scripts/confrag_bounded_baselines.py score --out /content/new-confrag-pilot
```

The scoring checkout is a separate version because the inference schedule was already frozen. The actual hosted run used a separate scoring clone and `PYTHONPATH` to leave the live inference source untouched. Raw and score file names, hashes, status, resource ledger, and all source paths are in the private archive. Research-use source texts and answer annotations are not committed to the public repository.

## Next release gate

The first shared repair component, a [fixed five-source output contract](../src/hiveflow/confrag_keyed.py), is now at source `ae73f30a24182a63cef04a2368a852ef100ca2d8`. It passed **179/179 hosted Colab contracts**. The private readiness archive is `My Drive/HiveFlow/2026-11-29-confrag-keyed-readiness/hiveflow-confrag-keyed-readiness-2026-11-29.tar.gz` (15,604 bytes, 11 members, SHA-256 `7e644378e94bc157a5d21caa3bafb7aeb406c18789b54e2182552d8bd8f81b88`). It has **no model inference or quality comparison** yet and is not a new workflow release. Its structural strength is complete coverage of the five source IDs by construction; it cannot establish semantic equivalence or evidence support.

1. Improve retrieval **for all arms**: inspect source-level evidence, compare answer-bearing window recall manually on a development sample, and test longer/diverse windows and markdown-URL suppression without using gold to select windows.
2. Replace the fragile variable-length group JSON with a five-source keyed contract and deterministic partition validation/formatting available to every arm. Raise the output cap only under a new frozen source/config. Re-run strong central single and central adaptive/source-by-source controls; include realized cost.
3. Once source-card quality is adequate, test the [equal-rank handoff candidate](CONFLICT_HANDOFF_NOVELTY_AUDIT.md) with a card-only, ungated, and central exact-emulator control. Track source read → card → peer receipt → pair decision → final output separately.
4. Audit semantic support and prior art with Undermind before a larger development study. Keep the 200-case confirmation split sealed until the method and schedule are frozen. A new result-bearing IJCAI draft is **not ready**.
