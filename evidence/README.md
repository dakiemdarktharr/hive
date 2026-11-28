# Evidence index

Raw authored diagnostic/process archives are public. Every listed file is checksum-addressable. Complete executed notebooks are retained in the author workspace. AppWorld task/evaluator raw content remains in the private author archive; its public receipt includes the raw checksum, source pins and tested capability scope.

| File | Bytes | SHA256 |
|---|---:|---|
| [appworld-preflight-2026-11-28/attempt-1-raw.zip](appworld-preflight-2026-11-28/attempt-1-raw.zip) | 1141 | `14d738084b6d388eb8cb583c1b27661ca264162228803f186d7164efae74aa46` |
| [appworld-preflight-2026-11-28/attempt-2-raw.zip](appworld-preflight-2026-11-28/attempt-2-raw.zip) | 6112 | `c95faf52a64e7953f5e908aae93eec9b7819b6991faeb48350904240e5c5941a` |
| [appworld-preflight-2026-11-28/attempt-3-bootstrap.zip](appworld-preflight-2026-11-28/attempt-3-bootstrap.zip) | 1156 | `02e3b1d35f340eaa59331b0b28658bfa6d93358d51b627e9790a3363a592c8ff` |
| [appworld-preflight-2026-11-28/attempt-4-raw.zip](appworld-preflight-2026-11-28/attempt-4-raw.zip) | 2872 | `77794293e2d526e5dd87f701059edf6c7081184e5dea9f208f83fc98afca6690` |
| [appworld-preflight-2026-11-28/attempt-5-raw.zip](appworld-preflight-2026-11-28/attempt-5-raw.zip) | 5607 | `3d41e4d7ba0af206ece4f54f8ba025991daba1a3c9a0ca6af0c28f7054d692c0` |
| [appworld-preflight-2026-11-28/attempt-6-raw.zip](appworld-preflight-2026-11-28/attempt-6-raw.zip) | 11493 | `1c2d80026520361f8d5cac4b46247107baa7bdb9166421cff3c1f7e829539151` |
| [appworld-preflight-2026-11-28/attempt-8-receipt.json](appworld-preflight-2026-11-28/attempt-8-receipt.json) | 1307 | `cf0b35b1be5385395689dfa8c5cda6d15844f46fe5c8aa5b83f8498eff20da74` |
| [appworld-preflight-2026-11-28/final-cpu-contracts.zip](appworld-preflight-2026-11-28/final-cpu-contracts.zip) | 83101 | `8c1907caea5911c96bab90539d9052cc959a4ee26ae3897cffad9bc3b11fabee` |
| [colab-smoke-2026-11-28/attempt-2-raw.zip](colab-smoke-2026-11-28/attempt-2-raw.zip) | 257326 | `74e3135367a904f5bfd91111634853a2b0ca1f582fc39cf1fd4495919f4ab6cc` |
| [colab-smoke-2026-11-28/attempt-3-raw.zip](colab-smoke-2026-11-28/attempt-3-raw.zip) | 349627 | `b8050f0272dd014b8a2595f8eea7ad9f9e27056a000d34a44d1a6ab8e625bcae` |
| [colab-smoke-2026-11-28/attempt-4-raw.zip](colab-smoke-2026-11-28/attempt-4-raw.zip) | 418711 | `d6b541bab9ce852ffc95ca199e14f436b12fbda0eafd350a30b9f39645752ca9` |
| [colab-smoke-2026-11-28/attempt-5-raw.zip](colab-smoke-2026-11-28/attempt-5-raw.zip) | 441722 | `4b273402cc15bb199d8350becdfd392981cc1009266738eec77b86e73681bf4f` |
| [colab-smoke-2026-11-28/attempt-6-raw.zip](colab-smoke-2026-11-28/attempt-6-raw.zip) | 464203 | `c08732f68e45a70b6eff126845f1be6ba91da3548b0379d0579b697a71efbc5c` |
| [colab-smoke-2026-11-28/attempt-7-bootstrap.zip](colab-smoke-2026-11-28/attempt-7-bootstrap.zip) | 911 | `f331b44475283095f02f6249ddf9ca0fcbe639c092ac460e46d15bd44b2e8973` |
| [colab-smoke-2026-11-28/attempt-8-raw.zip](colab-smoke-2026-11-28/attempt-8-raw.zip) | 612295 | `0c68ad3d4eb2a87dc9070fa22e8811c2865061a062674816ea0465dd0e98c580` |

See [attempts](../docs/ATTEMPTS.md), [release](../docs/RELEASE.md) and [Colab commands](../README.md#reproduce-in-colab). Failed and unfavourable runs are retained. These are development/readiness records, not confirmation.

CMT prototype contracts: [attempt 1 receipt](cmt-2026-11-28/cpu-attempt1-receipt.json) and [public contracts/process archive](cmt-2026-11-28/cpu-attempt1-contracts.zip); [attempt 2 receipt](cmt-2026-11-28/cpu-attempt2-receipt.json) and [public contracts archive](cmt-2026-11-28/cpu-attempt2-contracts.zip). Attempt 2 passed 56/56 on CPU Colab; its public ZIP is 3,334 bytes, SHA256 `0526fb1bfd32612db0cfa6e2d7eba7dbc9716e9bf8ff0cc69ddebf833afc360b`. Neither attempt is evidence of an LLM workflow advantage.

Evidence ambiguity kernel: [CPU attempt 1 receipt](evidence-ambiguity-2026-11-28/cpu-attempt1-receipt.json), [complete raw archive](evidence-ambiguity-2026-11-28/cpu-attempt1-raw.zip). Source `6baa8a6`, 70/70 contracts in 1.866 s; archive 11,869 bytes, SHA256 `28edb7ab50227a31fb4b90312040dadc33750779c2937e3621c9279bfc1747db`. This archive contains no external benchmark task/evaluator content. No LLM effectiveness or confirmation inference is supported.

SciFact preflight: [CPU readiness receipt](scifact-2026-11-28/cpu-attempt1-receipt.json), [CPU raw archive](scifact-2026-11-28/cpu-attempt1-raw.zip), [GPU attempt 1 numerical receipt](scifact-2026-11-28/gpu-attempt1-receipt.json), [sanitized numerical archive](scifact-2026-11-28/gpu-attempt1-numerical.zip). Source `e16a7e7`, 78/78 contracts and 12 retained T4 episodes. Direct has four protocol errors; independent workers have none. This weak-direct preflight is not a proposed-policy or novelty result. Full GPU prompt traces are retained privately with raw SHA256 `389a56d63410b2c1bbed8f1a9da7e3729aaeac943f9f1d692065387148046881`; public numerical ZIP SHA256 `695b8d77abd455c9d095bb04ad92d33e18c3f9ace52eeb503fcf6cfa721ecfba`.

SciFact R2: [receipt](scifact-2026-11-28/gpu-attempt2-receipt.json), [public numerical archive](scifact-2026-11-28/gpu-attempt2-numerical.zip). Source `ce6ec8e`, 81/81 contracts and 18/18 retained T4 episodes. Shared structural repair and self-refinement narrow the worker/direct gap; six reused development cases do not establish novelty. Public numerical SHA256 `1693fb43b279d160df9fd15123924f5b0dc18b8e1559242554dcfb046bdd192b`; private raw SHA256 `859645800e93fe651db5c2248df6ae70cb6e8bf165fd31634384df940acad408`.

SciFact attribution erratum: older frozen receipts/manifests used an inaccurate CC BY-NC 2.0 description. The pinned native repository declares claims/evidence CC BY 4.0, abstracts ODC-By 1.0 and code Apache 2.0. [Exact source and correction](../docs/SCIFACT_SCORER_AUDIT.md). Historical bytes remain unchanged; private raw retention is a distribution choice.

Exact mechanism diagnostic: [full raw xz archive](evidence-diagnostics-2026-11-28/attempt1-raw.tar.xz), [receipt/member hashes](evidence-diagnostics-2026-11-28/attempt1-receipt.json), [all 500 cells](evidence-diagnostics-2026-11-28/attempt1-cells.csv), [interpretation](../docs/MECHANISM_REPORT_2026-11-28.md). Source `d1fcc1a`, 84/84 contracts, all 2,376 weighted cases, 248 peer/emulator matches. Public archive SHA256 `129d7bfbd496cffc447e815db75c7420e82d16e0922e856e0efaed036032c815`. No external or LLM effectiveness inference; abstention and silent-misspecification weaknesses are retained.

Persistent-model diagnostic: [raw archive](evidence-diagnostics-2026-11-28/attempt2-raw.tar.xz), [receipt/member hashes](evidence-diagnostics-2026-11-28/attempt2-receipt.json), [604 cells](evidence-diagnostics-2026-11-28/attempt2-cells.csv), [report and next gates](../docs/FIXED_MODEL_CONTROL.md). Source `9cca9bf`, 88/88 contracts, 2,872/2,872 weighted cases and 496 peer/emulator matches. SHA256 `b9725df86b607645c0833c2f9d153692096ba15946ee3e569061a44183686ee9`. A classical control fixes rectangular conservatism while tying Bayesian; no new LLM policy/novelty result.

Response-panel analyzer: [contract receipt](response-panel-2026-11-28/analysis-contracts-attempt1-receipt.json), [complete hosted contract archive](response-panel-2026-11-28/analysis-contracts-attempt1-raw.tar.xz). Source `3e4c81f`, 94/94 tests in 2.182 s; archive SHA256 `5006f2ba5b9fb62fd88f72aee580f1a1d52679f80dc24b4f4e16ac3b78efb083`. The separate 32-task GPU capture is still in progress at source `221bb6c`; there is no final score package yet.

The capture has since completed: [numerical receipt](response-panel-2026-11-28/capture-attempt1-receipt.json), [complete sanitized package](response-panel-2026-11-28/capture-attempt1-numerical.zip), [primary analysis](response-panel-2026-11-28/capture-attempt1-analysis.json), [report/next goals](../docs/RESPONSE_PANEL_REPORT_2026-11-28.md). All 128 episodes remain; worker/direct completion ties at 9/32 and rationalized F1 is 0.3692/0.3793. Raw SHA256 `e8992b4f0bbc050c5278faa21a1e0c3d3bfb925315b5ebf80de2ce430d77bde7` is private; public numerical ZIP SHA256 `b998d460d98e1945cc580196dca692cf01d657ad00e844a92944f6f1f48ec0bf`.

Original scorer audit: [126 comparison values](scifact-reference-2026-11-28/attempt1-comparison.json), [source hashes](scifact-reference-2026-11-28/attempt1-official-source.json), [receipt](scifact-reference-2026-11-28/attempt1-receipt.json). Source `eeecb0a`, 95/95 tests and zero mismatches on the old 18 prediction rows; no inference rerun. Full-panel parity remains a separate pending gate.
