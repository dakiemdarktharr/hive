# HiveFlow: roadmap nghiên cứu và phát triển đến IJCAI 2027

Chốt ngày 28/11/2026. Tác giả duy nhất: **Lưu Anh Khôi, UEH**. Đây là kế hoạch nghiên cứu; mức cạnh tranh và kết luận phụ thuộc dữ liệu. Chạy kiểm thử và suy luận trên **Colab Pro+ của daethphate@gmail.com**. Không thuê GPU, không gọi API model trả phí. Bản này thay thế lịch dùng local/cloud thuê trong roadmap 17/11, giữ nguyên mục tiêu agent đồng cấp.

## Điểm cuối và scope

HiveFlow là workflow trong đó các peer có cùng quyền tạo, claim, thực hiện và bàn giao công việc qua một work graph. Vai trò donor/recipient thay đổi theo lượt; không có manager, planner hoặc judge là một agent cấp trên. Authority, gateway và verifier là dịch vụ chung. Prototype có authority SQLite và một GPU trên một Colab VM; không gọi đó là hệ phân tán HA toàn phần.

Mục tiêu paper Main Track: xác định **khi nào trao đổi thông tin giữa peer giúp hoặc làm hỏng quyết định tool-use**, rồi kiểm tra một giao thức thử tác động tại agent nhận trước khi phát hành effect. Giá trị cần chứng minh là chất lượng/cost và điều kiện áp dụng. Không cần và không giả định rằng topology peer luôn thắng centralized HA.

Ba đóng góp ứng viên, theo thứ tự ưu tiên:

1. Một định nghĩa thực nghiệm rõ về harmful/beneficial communication tại cùng checkpoint, tách public validity khỏi hidden task success, trên workflow có trạng thái.
2. Thuật toán RICE dùng nhánh recipient `without_message`/`with_message`, kiểm tra công khai, có `inconclusive`, ngân sách đầy đủ và effect fencing. Nhánh cùng seed là một cặp được kiểm soát, không phải bằng chứng nhân quả tổng quát hoặc cam kết deterministic.
3. Tích hợp giao thức vào peer đồng cấp; đánh giá viability và giới hạn so với centralized active/active dùng cùng solver, model, store, verifier và ngân sách.

Tên **HiveFlow** phù hợp như tên hệ thống. RICE là tên thuật toán nội bộ. Không dùng việc đổi tên hoặc thêm các khối kiến trúc để thay thế novelty.

## G0 — novelty và phạm vi: 28–30/11

Undermind đã trả 67 tài liệu liên quan trong [truy vấn mới](https://app.undermind.ai/projects/ac6a3582-5439-405e-aa89-26eba586dfdd?path=/Novelty%20audit%20%E2%80%94%20recipient-conditioned%20evidence%20transfer). Đã đọc có câu hỏi cụ thể toàn văn AOD, receiver-specific valuation, ATR và Matoi. Lưu truy vấn, kết quả, metadata và phân tích tại `docs/sources/`.

| Prior art | Phần đã có | Hệ quả với scope |
|---|---|---|
| [Ask on Demand](https://arxiv.org/abs/2610.41378) | Paired full-team continuations để train gate; gate online dùng local context | Không claim counterfactual communication gating nói chung là mới |
| [Receiver-Specific Interventional Valuation](https://arxiv.org/abs/2610.21504) | Recipient-specific value, prospective randomized delivery, learned surrogate | Không claim định giá thông điệp theo người nhận là mới |
| [ATR](https://arxiv.org/abs/2609.08015) | Dependency graph, selective revalidation, pre-effect CAS | Version-bound evidence và revalidation không phải novelty độc lập |
| [Matoi](https://arxiv.org/abs/2610.21394) | Evidence reuse gắn observations; live authority riêng | Lease/revocation chỉ là cơ chế hỗ trợ trong HiveFlow |
| [ExComm](https://arxiv.org/abs/2605.22102) | Conflict verification và feedback khi exploration | Thêm verifier hoặc phản biện không đủ |
| [SafeRoute-MAS](https://arxiv.org/abs/2611.13454) | Counterfactual message routing; hạn chế của cached labels | Phải đo live held-out, không dùng retrospective oracle làm online gate |

**Kết luận G0 hiện tại:** novelty của ý tưởng rộng thấp; phần tích hợp online recipient forks + public checks còn là ứng viên, chưa đủ gọi novelty cao. Whole-state hash trong code v0.1 là integrity check, chưa có dependency-selective reuse và không được viết thành đóng góp mới.

Việc cần làm trước khi chốt claim: đối chiếu full text với code thực, kiểm tra code/trained gate công khai của prior art, lập ma trận input/online signals/training labels/branch horizon/cost/sandbox/fallback. Không biến một baseline tự viết thành “official AOD/ExComm”. Với code không có sẵn, ghi adapted và công khai thiếu hụt.

**Gate:** chỉ tiếp tục claim thuật toán nếu có khác biệt method-level có ích và test phân biệt được nó với (a) no-message extra compute, (b) message + public check, (c) paired offline valuation. Nếu các cách này giải thích hết lợi ích, đổi bài thành phân tích thực nghiệm hoặc chọn chu kỳ khác; không tiếp tục thêm module để né kết quả âm.

## G1 — runtime, hợp đồng và chi phí: 28/11–03/12

Code trước smoke phải có: immutable source/schedule hashes; work graph có revision/lease/epoch; effect fencing; model budget pre-reservation; nhánh public read-only; failure records; schema cho raw traces; resume giữ interrupted run là failure; report không bỏ cells bất lợi. Mọi agent cùng quyền và cùng class; temporary function không trở thành permanent hierarchy.

Hai topology phải dùng cùng backend và khả năng. Centralized HA có hai dispatcher với durable queue và recovery; mô phỏng dispatcher failover chỉ chứng minh logic đó. Không lấy hai nhãn chạy cùng một loop serial làm bằng chứng ưu thế topology. Latency hệ thống phải có experiment runtime riêng.

**Gate:** Colab unit/contract tests pass; smoke chạy hết lịch, audit đủ scheduled IDs, cost không âm/thiếu mà bị coi như zero; lưu notebook output, GPU/model/package metadata và raw results. Static parsing và compile LaTeX có thể chạy ở máy phát triển; benchmark và tests chạy Colab.

## G2 — preflight benchmark và solver: 01–07/12

1. Diagnostic tự tạo: inventory/booking/expenses, ordinary/stale/conflicting. Chỉ dùng để bắt bug, kiểm tra fencing, public-check blindness và telemetry; ba nhãn này không phải ba domain độc lập.
2. AppWorld là benchmark chính. Tách môi trường dependencies khi cần. Khóa package version, data/source hashes, split và task IDs. Preflight discovery API, replay từ checkpoint, không nạp ground truth vào policy, official evaluator và error contract. Adapter API-call khác agent Python đầy đủ: công khai đây là hạn chế solver và so sánh tất cả arms dưới cùng contract.
3. Solver sanity trên dev trước: no-message/blind-share phải làm được ít nhất một chuỗi API hữu ích, và tỷ lệ hoàn thành không ở floor. Nếu mọi method gần 0, sửa solver/tools/context trên dev; chưa chạy confirmation.
4. Benchmark thứ hai: ưu tiên WebShop nếu official evaluator và replay chạy được Colab. SWE-bench Verified chỉ thêm khi kiểm tra được Docker/isolation trên hosted Colab; không hứa nó khả dụng hoặc gọi task code đơn giản là SWE-bench. Nếu chỉ chạy được AppWorld, giảm phạm vi claim và báo thiếu evidence cross-domain.

**Gate:** cùng task public view, không hidden labels trong prompt/gate, replay kiểm tra được bằng observation equality. Không coi cài package/download data là một benchmark run.

## Thiết kế tất cả thí nghiệm trước confirmation

Các regime “favourable” được chọn theo cơ chế dự kiến của peer workflow: nhiều việc độc lập, runtime thay đổi, handoff có thông tin bổ sung. Chúng là stress tests có lý do, không phải phân phối đại diện cho mọi ứng dụng. Luôn chạy neutral và adverse với cùng lịch; giữ đầy đủ báo cáo.

| ID | Câu hỏi và workload | Arms/đối chứng | Metrics chính và giới hạn |
|---|---|---|---|
| E00 | Runtime contract có đúng không? | Fencing, concurrent claims, stale state, budget, tamper, centralized failover | Pass/fail, exception và raw log; không phải chất lượng LLM |
| E01 | Pipeline model có chạy hết không? | 0.5B smoke; no-message, blind-share, self-check, RICE × hai topology | Coverage lịch, call/token accounting, success/error; chỉ dev |
| E02 | Hive có viable trong điều kiện phù hợp không? | Process runtime: peer-pull vs centralized HA; parallel independent DAG, skewed durations, dynamic worker availability | Run makespan, throughput, valid/duplicate/lost completions, queue/lease overhead, CPU/memory; không phải suy luận LLM |
| E03 | Lợi thế có bị giới hạn ở workload chọn thuận lợi? | Serial chain, tiny tasks, high contention và authority unavailability; cùng E02 arms | Cùng E02; công khai slowdown và failure floor |
| E04 | Recovery ở phạm vi nào? | Worker crash + retry và dispatcher failover; cả hai topology; store outage negative control | Recovery time, retried work, duplicate effects, final completeness; process/VM scope rõ |
| E05 | Thông điệp gây chuyển đúng→sai hay sai→đúng? | Paired no/original/altered message tại frozen handoff; scoring sau policy | Harm/help/net change, bootstrap task clusters, public-check disagreement; altered = diagnostic riêng |
| E06 | RICE giúp trên workflow tự nhiên không? | AppWorld unmodified tasks; no-message, blind-share, public-gate adapted, self-check compute control, RICE | Official task success, completion, errors, total tokens/calls/tool replays, wall time và success/cost frontier |
| E07 | Tác dụng đến từ cơ chế hay thêm compute? | Same maximum budget + compute-matched self-check; always-branch; trigger/quota trên dev | Delta success, realized cost, coverage, inconclusive, fallback, branch overhead; giữ cả hai fairness protocols |
| E08 | Public verifier có đủ thông tin không? | Observable violations, valid-but-wrong, verifier timeout/noise, zero useful checks | False allow/reject theo final evaluator, abstention, harm/help; không gọi public pass là correctness |
| E09 | Tính tổng quát và bảo toàn ca thông dụng? | Ordinary natural tasks vs stale/conflict; model cohort thứ hai; WebShop nếu preflight pass | Per-domain/model/condition effect, worst stratum, confidence intervals; không gộp xoá bất lợi |
| E10 | Cơ chế revalidation có đáng phát triển? | Whole-state abort, FullScan, ATR-style dependency checks; identical dependency capture | Reused/rechecked/invalidated, false allows/blocks, extraction omissions, total lifecycle cost; chưa claim novel |

E00–E04 là lượt readiness/viability không tốn model CU hoặc dùng model rất nhỏ. E05–E10 là kế hoạch nghiên cứu; chỉ chạy sau gate tương ứng. Mỗi experiment có `implemented`, `validation`, `eligible_for_confirmation` trong registry, không đánh đồng config tồn tại với implementation đã hoàn tất.

## Dataset, arms và statistical plan

Dev và confirmation tách theo scenario/template; với coding cần tách repository khi khả thi. Chốt task IDs trước chạy, không chỉ khóa random seed. Initial external pilot: 12 AppWorld dev tasks × 3 generation seeds, kiểm tra chi phí và paired discordance; không đưa vào confirmation. Chưa dùng test_challenge để tune.

Sau pilot, dùng variance/discordance và CU còn lại để chọn N confirmation trước xem holdout. Mục tiêu tối thiểu 50 task held-out với 3 generation seeds nếu chi phí cho phép; con số đó không bảo đảm đủ power. Phân tích bootstrap theo task/scenario cluster khi nhiều seed dùng cùng task. Một episode/run là observational unit; steps/calls không phải mẫu độc lập. Paired contrasts giữ task, seed, model và resource envelope. Model cohorts phân tích riêng; các checkpoint cùng họ không gọi là family độc lập.

Primary endpoint: official task success delta `RICE − best preregistered non-oracle control`, gồm failures trong denominator. Chọn control/prompt/quota trên dev, rồi freeze. Secondary: harmful flips và success/cost frontier. Hiệu chỉnh Holm cho nhiều primary contrasts nếu có; các subgroup phân tích sau nhìn dữ liệu ghi exploratory.

Mục tiêu quyết định, cần khóa sau power/budget pilot: improvement có lower CI > 0 và point estimate hữu ích (mốc làm việc +5 percentage points); ordinary-task non-inferiority margin làm việc 5 points; chi phí nằm trong envelope đã chốt. Không hạ margin, đổi endpoint hoặc bỏ cells sau xem holdout. Nếu CI rộng, kết luận inconclusive. Không dùng pilot CI để hứa xác suất được nhận.

Topology viability là câu hỏi riêng: correctness/completeness ngang centralized HA và overhead nằm trong giới hạn chốt trên dev. Nếu peer không nhanh hơn nhưng đáp ứng envelope, chỉ claim viability. Nếu chỉ thắng khi centralized bị fault riêng, không claim robustness tổng quát.

## Telemetry bắt buộc

Mỗi campaign: registry version, preregistration hash, source hashes/git commit, randomized schedule, task IDs/splits/scenario mapping, configs, timestamps UTC, Colab session ID, GPU/VRAM, torch/CUDA/driver, quantization, model/tokenizer revisions, dependencies, free disk và memory.

Mỗi run: planned ID, start/end/status/error/interruption, topology/method/condition, every peer/action/task revision/lease/epoch, queue wait and recovery, all prompts and raw model outputs, input/output tokens, branch labels/seeds/configs, public checks and observations, final evaluator separately, tool calls including replay/retry, budget refusals, causal pairing IDs, cost completeness, hashes of artifacts. Tokens của donor, both branches và failed calls đều tính. Nếu một call chết trước khi trả token usage, ghi missing/unknown, không ghi 0.

Mỗi analysis: scheduled/finished/pending/failed counts, paired coverage, raw numerator/denominator, effect và uncertainty, latency tách correctness, aggregate cùng per-stratum tables, strengths/weaknesses, readiness và next goals. Không thể bảo đảm “không thiếu bất kỳ dữ liệu nào”; schema và audit sẽ bắt những trường đã cam kết, giữ raw artifacts để phân tích lại.

Lưu sau mỗi call/episode; campaign dài cần persistent storage do tác giả chọn hoặc archive từng block. Colab disk không bền sau reset. Không bật keepalive hoặc khẳng định Pro+ đảm bảo một GPU cụ thể. Checkpoint đủ để resume schedule; interrupted run được giữ, rerun là attempt mới có lý do. Không tiếp tục ghi SQLite trực tiếp lên Drive FUSE để giả định transaction semantics; dùng local SQLite và export snapshot nhất quán.

## G3–G6: lịch và điều kiện đi tiếp

| Mốc | Ngày mục tiêu (Việt Nam) | Artifact và gate |
|---|---|---|
| G3 Dev pilot | 05–12/12 | Audited dev runs, solver not at floor, cost model, final scope/primary control |
| G4 Freeze | 13–15/12 | preregistration, task IDs, N, model revisions, prompts, schemas và hashes; no holdout tuning |
| G5 Confirmation | 16–25/12 | Colab block runs, raw logs, nulls/failures retained, task-cluster analysis; report shortages |
| G6 Draft 1 | 26–30/12 | Tác giả tự viết initial prose; verified equations/figures/tables; compiled named + anonymous PDFs |
| Review | 31/12–03/01 | Claim-to-evidence audit, reproducibility, limitations, code anonymization và overlap KBS |
| Abstract | trước 05/01/2027 18:59 VN | Hạn chính thức 04/01 AoE; nên nộp sớm ≥24 giờ |
| Full paper | trước 12/01/2027 18:59 VN | Hạn chính thức 11/01 AoE; 7 trang nội dung + tối đa 2 refs |

Thời gian còn ngắn. Nếu G2/G3 trễ hoặc confirmation thiếu độ chính xác cần thiết, giữ artifact và đổi kỳ nộp; không đưa pilot thành kết luận mạnh để kịp lịch.

## Paper, GitHub và authorship

Repo public đích: `https://github.com/dakiemdarktharr/hive`. Chỉ đưa research package, docs, tests và evidence đã kiểm tra; không đưa `.secrets`, token, model weights, dataset tải về hoặc legacy workspace không liên quan. Commit identity và paper authorship là hai việc riêng; manuscript chỉ có Lưu Anh Khôi. Bản nộp ẩn danh cả metadata, code paths và supplement.

Dùng [official IJCAI 2027 kit](https://ijcai.org/authors_kit/) đã tải; SHA256 zip `1f829e86070353eb72220864632c4e6c5a6dd160c35380e68de14a242078b663`. Preserve style và notice. Compile scaffold để kiểm tra pipeline, không gọi scaffold là draft nội dung hoàn chỉnh.

[CFP](https://2027.ijcai.org/ijcai-2027-call-for-papers-main-track/) cho phép AI hỗ trợ nghiên cứu và polish văn tác giả đã viết; cấm dùng AI tạo initial manuscript text. Vì vậy code này cung cấp skeleton, TODOs, citations và tables từ dữ liệu; tác giả viết prose đầu tiên. Ghi rõ AI-assisted experiments/analysis theo CFP. Skill Turnitout dùng để biên tập ngắn gọn, giữ nguyên kết quả và mức chắc chắn; không phải proprietary engine hoặc cam kết né detector.

Bài KBS hybrid phải có đóng góp riêng; không dual-submit cùng paper trong thời gian IJCAI review. Main Track là hướng dự kiến; chưa có cơ sở gán xác suất nhận hoặc gọi bài đủ cạnh tranh cao.

## Definition of done của đợt chuẩn bị

- Roadmap và registry thể hiện đủ hypotheses, controls, planned metrics và gates.
- Code readiness experiments và smoke được chạy Colab; lỗi phát hiện được sửa và kiểm tra lại đúng scope.
- Có raw logs, schedule/source hashes, numerical comparisons, failure records và trạng thái benchmark thật.
- Repo public tạo/push và kiểm tra remote commit; không gắn nhãn completed cho planned experiments.
- Compile named/anonymous PDF theo kit; tên duy nhất đúng; PDF và script tái lập được.
- Báo cáo release nêu giới hạn còn lại và next-version plan. Confirmation chỉ bắt đầu khi gates đủ, không tự chạy cả campaign tốn CU để “cho có dữ liệu”.
