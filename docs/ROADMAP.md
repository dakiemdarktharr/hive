# HiveFlow: roadmap nghiên cứu và phát triển đến IJCAI 2027

**Gate mới 29/11:** [audit Undermind về process fragment và hai hướng thay thế](PROSPECTIVE_FRAGMENT_PRIOR_ART_AUDIT_2026-11-29.md) đã bác bỏ cả process salvage chung lẫn bản vá reasoning DAG theo dependency: SemanticGraft và DDRG đã bao phủ nhiều bước cốt lõi. Rà soát rộng chưa tìm được failure–intervention–benchmark có novelty cao; phép thử relay bằng hai thế giới phản thực cũng chưa thể gọi là certificate khi không có mô hình môi trường đầy đủ. [Bộ chấm audit mù](../scripts/wbu_checkability_review.py) vẫn dùng để kiểm tra dữ liệu WBU trên Colab và lưu packet/nhãn/reveal cùng SHA vào Drive; kể cả vượt ngưỡng checkability cũng **không** tự mở pilot cho thuật toán đã bị veto. Các số âm của MuSiQue và v3 bên dưới vẫn là kết quả hiệu lực hiện có; không có positive holdout hoặc bản thảo kết quả mới.

**Gate novelty và retrieval âm tính, 29/11:** [screen MuSiQue](MUSIQUE_BRIDGE_SCREEN_DEV_REPORT.md) đã chạy 720 ca dev và lưu raw Drive; 196 tests Colab qua. Với sáu đoạn/ca, peer-start β=1 phủ đủ hỗ trợ ở 96/360 ca answerable, global BM25 tĩnh 70/360, nhưng **central adaptive cùng bridge rule đạt 108/360**, β=4 đạt 115/360. [Audit toàn văn mới](MUSIQUE_NOVELTY_VETO_2026-11-29.md) cũng cho thấy Certify, ExecutionRAG và CROWN-QA đã bao phủ phần lõi obligation/negative-evidence; ngừng hướng này như method claim. Lượt sau: đọc Undermind full PDF khi quota mở, chọn can thiệp nhân quả khác và định nghĩa đối chứng central adaptive/single-agent/exact emulator cùng ngân sách trước model pilot. Chưa có answer/support F1, confirmation vẫn niêm phong, paper chưa compile thêm.

**Scope sau data gate MuSiQue, 29/11:** [Báo cáo readiness](MUSIQUE_READINESS_DEV_REPORT.md) khóa 360 cặp train phát triển, 720 ca, 192 tests Colab qua và archive riêng đã kiểm SHA. Trong 360 ca answerable, peer top-one đủ tất cả đoạn hỗ trợ ở 33 ca, global BM25 cùng số đoạn ở 47 ca; 294 ca có hỗ trợ nằm nhiều peer nhưng peer ban đầu thiếu ít nhất một đoạn. Đây là khoảng trống dữ liệu, **không phải** lợi thế workflow; baseline tập trung đang tốt hơn. [Giao thức obligation](MUSIQUE_OBLIGATION_PROTOCOL.md) là thiết kế lịch sử sau [veto novelty](MUSIQUE_NOVELTY_VETO_2026-11-29.md). Tập dev/test chính thức MuSiQue vẫn chưa mở; chưa compile LaTeX kết quả.

**Profile ContraQA development 29/11/2026:** [Audit dữ liệu bổ sung](SOURCE_BENCHMARK_ALTERNATIVE_AUDIT.md#hosted-development-only-profile-of-the-pinned-contraqa-v10-release) trên Colab cho thấy 99/315 câu có cặp xung đột, 216 câu không có, trong đó 33 câu nhiều đáp án; 1.319/1.797 paragraph dài ít nhất 1.100 ký tự. 727/1.574 evidence text khớp nguyên văn đoạn gốc, phần lớn còn lại có markup/normalization cần xử lý; quy ước `evidence_ids` chưa được xác minh. Có thể dùng ContraQA cho cả quan hệ cặp và một stress test đọc lại đoạn khuất *sau* khi audit nhãn, không coi thống kê độ dài là kết quả agent.

**Cập nhật reader v2 29/11/2026:** [Pilot bốn ca development mới](CONFRAG_READER_V2_DEV_REPORT.md) đã có 8/8 raw, 185/185 contracts và archive Drive kiểm SHA-256. `silo_keyed` so với `central_keyed` đạt NMI .268 so với .165 và answer .292 so với .125, nhưng exact 0/4 so với 1/4, cần 24 so với 4 lượt model và mất ca ordinary đúng. 7 `direct`, 10 `partial`, 3 `none` chỉ là nhãn model tự gắn, chưa audit semantic; đây cũng chỉ là source readers cộng synthesizer trung tâm. Không nhận là lợi thế HiveFlow. Gate kế tiếp: semantic audit, ContraQA pairwise contract, rồi peer reread đối chiếu central adaptive/MoDS/LongAgent/Tool-MAD/exact emulator trên lịch lớn hơn.

**Audit benchmark bổ sung 29/11/2026:** [Undermind và bốn bài toàn văn](SOURCE_BENCHMARK_ALTERNATIVE_AUDIT.md) cho thấy chưa có bộ dữ liệu sẵn nào đồng thời có nguồn dài gốc, nhãn hỗ trợ ở cấp nguồn, cặp câu trả lời tương thích/mâu thuẫn và ca ordinary. ContraQA v1.0 đã chuẩn bị có nhãn cặp và ordinary, nhưng 855 ca khác 677 ca báo trong paper và paragraph ngắn nên không chứng minh đọc lại đoạn nguồn dài. NLI4CT chỉ có entailment/contradiction, không có neutral hay nhãn cặp QA; MoDS đã có speaker theo nguồn và retrieval lặp theo truy vấn của moderator. Tách benchmark đánh giá quan hệ cặp khỏi thử nghiệm thu nhận đoạn nguồn gốc; cả hai cần baseline trung tâm cùng ngân sách.

**Cập nhật reader pilot 29/11/2026:** [Pilot 4 ca × 2 arm trên Colab T4](CONFRAG_READER_V1_DEV_REPORT.md) đã hoàn tất 8/8, 183/183 contracts qua và lưu raw/archive trên Drive. `central_keyed` so với `silo_keyed`: NMI .384 so với .242, answer .129 so với .072, exact đều 0/4, cần 4 so với 24 lượt model. Chỉ 4/20 card nguồn được gắn `supported` (đều ordinary); 8 card `unknown` trái contract vì còn span ID. Đây là gate âm tính cho tầng đọc, chưa chạy peer reread. Tiếp theo: audit semantic support, tách candidate answer khỏi support judgment, thử trên development mới hoặc chuyển benchmark nếu nguồn không đủ đáp án; không mở confirmation, không compile paper kết quả.

**Cập nhật retrieval 29/11/2026:** [Chẩn đoán 32 ca development trên Colab](CONFRAG_RETRIEVAL_V1_DEV_REPORT.md) đã lưu 160 nguồn và archive private đã kiểm SHA-256. Ở cùng giới hạn 720 × 2, prose ranking tăng proxy phủ từ khóa đáp án từ .270 lên .296, với 227,824 so với 229,218 ký tự; đây không phải semantic support hay chất lượng trả lời. [Audit Undermind và đọc toàn văn](CONFLICT_HANDOFF_NOVELTY_AUDIT.md) đã thu hẹp novelty: reciprocal card review gần SIGMA/IMP; ứng viên còn lại là peer đặt câu hỏi phân biệt và kích hoạt đọc lại đoạn nguồn gốc chưa báo cáo, nhưng chưa chứng minh tính mới hoặc ưu thế. Việc tiếp theo là audit semantic support mù nhãn, triển khai giao thức cùng đối chứng LongAgent/ReadAgent/Tool-MAD và central exact emulator; giữ confirmation niêm phong.

[Đặc tả ứng viên peer reread v0](PEER_REREAD_PROTOCOL_V0.md) ghi rõ agent đồng cấp, thông điệp, giới hạn 22 lượt model/ca, điều kiện nhận bằng chứng và đối chứng có thể bác bỏ. Đây là thiết kế chưa chạy, không phải đóng góp paper đã chứng minh.

**Cập nhật ConfRAG 29/11/2026:** [Pilot bounded v0 trên Colab T4](CONFRAG_BOUNDED_V0_DEV_REPORT.md) đã hoàn thành 16/16 episode và lưu raw trên Drive riêng. Trên tám ca development, `source_mapreduce` so với `central_single` đạt exact 1/8 so với 0/8, NMI .238 so với .158, nhưng answer .063 so với .083, có 4/8 so với 6/8 đầu ra lỗi và cần 48 so với 8 lượt model. Đây là chẩn đoán âm tính, chưa có lợi thế HiveFlow; `source_mapreduce` còn dùng synthesizer trung tâm. [Fixed five-source keyed contract](../src/hiveflow/confrag_keyed.py) đã qua 179/179 hosted contracts nhưng chưa có inference. [200 ca development và 200 ca confirmation niêm phong](CONFRAG_BOUNDED_READINESS.md) vẫn được tách; gold và raw chỉ ở Drive riêng. Tiếp theo: audit novelty bằng Undermind, kiểm tra semantic support và retrieval, cho mọi arm dùng output contract mới, rồi thử một cơ chế peer đồng cấp với central exact emulator. Chưa dùng confirmation hoặc compile paper kết quả.

**Cập nhật v3 29/11/2026:** [Pilot prospective challenge 48/48 episode, auditor độc lập](PROSPECTIVE_CHALLENGE_V3_DEV_REPORT.md) cho thấy `adaptive_gate` vẫn **bằng `flat` về exact (0,125)** và **thấp hơn về F1 (0,6042 so với 0,6098)** trên tám ca development đã xem từ v1/v2, lại tốn 38 so với 32 lượt model. Gate đóng hai lần nhưng không cứu một đáp án ban đầu đúng; bảo vệ đáp án không kích hoạt. Archive Drive và audit đã kiểm SHA-256. [Pilot v2](COUNTERCLAIM_V2_DEV_REPORT.md) cũng âm; proxy conflict cũ không hợp lệ, nên v3 dùng Boolean tách biệt với số đáp án. [Rà soát prior art sau v2](sources/post-v2-admission-and-harm-audit-2026-11-29.md) chưa xác lập novelty. Bước kế tiếp: kiểm toán semantic support của cửa sổ nguồn, thiết kế escalation có trigger theo mâu thuẫn thực và đối chứng central adaptive/IMP/TrueMAD/flat/exact emulator trên lịch development lớn hơn, cân bằng ordinary và adverse. **Confirmation vẫn nguyên vẹn; chưa compile paper kết quả.**

**Cập nhật pilot 29/11/2026:** [32/32 episode counter-warrant trên Colab T4](COUNTERCLAIM_DEV_PILOT_REPORT.md) đã được lưu và chấm độc lập; `contrast = flat = no_message` về exact/F1 trên cả tám ca, dù hai arm nhắn tin tốn 33 lượt gọi thay vì tám. `full_info` có ba lỗi đầu ra nên chưa là đối chứng ổn định. ContraQA có gold boolean nhưng contract hiện yêu cầu chuỗi tự do. **Dừng selector hiện tại**: sửa contract đầu ra cho mọi arm, chuyển quote sang ID đoạn nguồn, rồi đánh giá lại trên development với central active retrieval, IMP-style và central exact emulator. Giữ nguyên tập confirmation; chỉ compile bản thảo có kết quả sau khi vượt gate positive đã khóa. Archive raw và audit summary đã hash-verify trong Drive của tác giả; [readiness](CONFLICT_DATA_READINESS_REPORT.md) đã cập nhật.

**Cập nhật 29/11/2026:** CMT và typed veto appeal không qua các gate hiệu quả/novelty đã nêu. [Replay 192 episode](SCIFACT_CONTESTABLE_VETO_REPLAY_REPORT.md) và [pilot HotpotQA 48 episode](HOTPOT_OBLIGATION_PILOT_REPORT.md) đều là kết quả âm tính; không dùng để claim ưu thế. Hotpot source-aware và source-blind trùng đáp án/chọn nguồn 8/8; full information tốt hơn. [Rà soát Undermind và full text mới](sources/post-hotpot-prior-art-and-conflict-scope-2026-11-29.md) cho thấy IMP đã chuyển chứng cứ còn thiếu theo từng peer, ExComm đã phát hiện mâu thuẫn *trước đáp án cuối*, StateFuse đã giữ mâu thuẫn, còn RAMDocs/Madam-RAG đã thử tranh luận đa agent trên nguồn xung đột. Vì vậy source-bound obligation theo title/root **đã dừng**; pre-answer conflict detection đơn thuần cũng không đủ novelty. Câu hỏi thăm dò kế tiếp là liệu một quy tắc đồng cấp có thể khơi ra **những đoạn nguồn gốc chưa được agent nói ra**, ghép các chứng cứ xung đột và giữ lựa chọn chưa ngã ngũ dưới ngân sách chung. Chưa có thuật toán khóa, chưa có lợi thế thực nghiệm hay novelty cao được chứng minh. Các mục CMT/RICE và mốc ngày bên dưới là lịch sử kế hoạch, không phải scope paper hiện hành. Chỉ chuyển sang confirmation và bản thảo kết quả sau khi cơ chế mới qua audit novelty và thắng baseline mạnh theo lịch đã khóa.

**Readiness trên Colab, cùng ngày:** [147/147 contracts qua; RAMDocs 200/300 và ContraQA 315/540 đã tách](CONFLICT_DATA_READINESS_REPORT.md). Đây là chuẩn bị dữ liệu và code, **chưa phải** kết quả so sánh. Archive readiness sau đó đã lưu và kiểm SHA-256 trên Drive. Bản pilot sau đó có 153/153 contracts qua và kết quả âm tính như báo cáo mới ở trên.

Chốt ngày 28/11/2026. Tác giả duy nhất: **Lưu Anh Khôi, UEH**. Đây là kế hoạch nghiên cứu; mức cạnh tranh và kết luận phụ thuộc dữ liệu. Chạy kiểm thử và suy luận trên **Colab Pro+ của daethphate@gmail.com**. Không thuê GPU, không gọi API model trả phí. Bản này thay thế lịch dùng local/cloud thuê trong roadmap 17/11, giữ nguyên mục tiêu agent đồng cấp.

## Điểm cuối và scope

HiveFlow là workflow trong đó các peer có cùng quyền tạo, claim, thực hiện và bàn giao công việc qua một work graph. Vai trò donor/recipient thay đổi theo lượt; không có manager, planner hoặc judge là một agent cấp trên. Authority, gateway và verifier là dịch vụ chung. Prototype có authority SQLite và một GPU trên một Colab VM; không gọi đó là hệ phân tán HA toàn phần.

**Cập nhật nhánh source-conflict, 29/11:** [audit development ContraQA](CONTRAQA_SOURCE_AUDIT_DEV_REPORT.md) đã chốt tập stress ban đầu: 63/315 case có evidence gắn với đáp án và xuất hiện nguyên văn sau cửa sổ 1.100 ký tự; 38 conflict, 25 ordinary. Có 21/695 liên kết evidence lỗi theo chỉ số 0, tập trung ở 20 conflict case, và 64 ordinary case không có đáp án gán nhãn. Gate tiếp theo là lọc case theo cặp đáp án conflict có nguồn hợp lệ, đánh giá hỗ trợ ngữ nghĩa độc lập, sửa output Boolean/free-text, rồi mới chạy peer reread và các đối chứng adaptive central / exact emulator / MoDS-style trên Colab T4. Tập 63 case là stress test có điều kiện; chưa có lợi thế workflow hay cơ sở mở confirmation. Nhánh AppWorld trong roadmap vẫn là mục tiêu workflow tool-use riêng, chưa được xác nhận bởi audit nguồn này.

**Gate sau kiểm tra cặp nguồn:** [screen tái lập](CONTRAQA_PAIR_SCREEN_DEV_REPORT.md) chỉ còn 21/99 conflict case có hai witness exact ở hai peer khác nhau và một witness sau cửa sổ đầu. Mẫu sáu case chọn trước khi đọc nội dung có nhiều trích dẫn không trực tiếp chứng minh đáp án được gắn nhãn. Vì vậy dừng dùng ContraQA conflict làm benchmark chính cho tới khi có sửa nhãn độc lập; không chạy thêm model để biến lỗi annotation thành lợi thế. Đánh giá MuSiQue và HotpotQA cho một giả thuyết hẹp hơn: peer hỏi để mở thêm tài liệu chứa **hop còn thiếu**, dùng gold supporting facts/decomposition và official evaluator. So sánh với adaptive central và exact emulator bằng cùng số lần đọc, model và budget; giữ cả ca không cần reread để đo tác hại. Truy vấn Undermind bổ sung đang chờ hết hạn mức miễn phí, không được giả làm kết quả đã hoàn tất.

Mục tiêu paper Main Track: xác định **khi nào trao đổi thông tin giữa peer giúp hoặc làm hỏng quyết định tool-use**, rồi kiểm tra một giao thức thử tác động tại agent nhận trước khi phát hành effect. Giá trị cần chứng minh là chất lượng/cost và điều kiện áp dụng. Không cần và không giả định rằng topology peer luôn thắng centralized HA.

Ba mục tiêu đóng góp, theo thứ tự ưu tiên:

1. Một định nghĩa thực nghiệm rõ về harmful/beneficial communication tại cùng checkpoint, tách public validity khỏi hidden task success, trên workflow có trạng thái.
2. Ứng viên hẹp **Contrastive Message Testing (CMT)**: chỉ khi thông điệp đổi hành động dự kiến của recipient, dùng khác biệt giữa hai hành động để chọn phép đọc công khai có khả năng phân biệt chúng, trong ngân sách chung. [Đặc tả và điều kiện bác bỏ](ALGORITHM_SPEC.md). Chưa triển khai hoặc kiểm chứng CMT. RICE nhị phân hiện có là baseline cho nghiên cứu, không phải thuật toán đủ novelty để chốt paper.
3. Tích hợp giao thức vào peer đồng cấp; đánh giá viability và giới hạn so với centralized active/active dùng cùng solver, model, store, verifier và ngân sách.

Tên **HiveFlow** phù hợp như tên workflow đồng cấp. RICE giữ làm tên prototype; CMT là tên ứng viên tạm thời. Không dùng tên hoặc số module để thay thế novelty. Kiến trúc và cấu tạo peer: [graph](ARCHITECTURE.md).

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
| [BLACKSWAN](https://arxiv.org/abs/2611.02950) | Sinh falsifier cho một write, rồi đọc thêm để bác bỏ | Không claim action-specific active verification là mới |
| [TwinCheck](https://arxiv.org/abs/2609.26911) | Negative twin và pairwise switch gate | Hai candidate và conservative switching đã có |
| [DART](https://arxiv.org/abs/2512.07132) | Dùng disagreement để chọn tool, rồi cập nhật agents | Disagreement-triggered tool use đã có |
| [Best-of-Evidence](https://arxiv.org/abs/2607.20950) | Phân bổ evidence theo tác dụng lên lựa chọn/cost | Adaptive evidence allocation và evidence sharing đã có |

**Kết luận G0:** RICE nhị phân **không qua gate novelty cho một claim thuật toán mạnh**; xem [bảng chân trị](NOVELTY_GATE.md). Truy vấn Undermind thứ hai trả 132 paper; đã đọc toàn văn bốn paper gần nhất và kiểm tra metadata tại arXiv. CMT còn một khác biệt hẹp về đối tượng/trigger kiểm chứng: cặp hành động của cùng recipient trước/sau một thông điệp, rồi kiểm tra phân biệt cặp đó. Đây là ứng viên kết hợp, **chưa đủ căn cứ gọi novelty cao**. Whole-state hash và revalidation không thành đóng góp mới. Không chạy confirmation để cứu một claim chưa xác định được.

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

Một thiếu hụt cần sửa trước E05/E06 tự nhiên: runtime hiện luân phiên peer trên **một history chung**, chưa tạo các local observation histories từ subtasks thực. Donor diagnostic được cấp bảng quan sát theo thiết kế; đó không phải bằng chứng knowledge transfer tự nhiên. Trước pilot, phát sinh handoff từ tool reads của từng peer, lưu local histories/capsules và nguồn claim. Peer vẫn có quyền tool ngang nhau; centralized workers được cùng observations, retrieval và context budget. Thêm ca global-history làm negative control cho message dư thừa. Nếu chỉ đo ensemble advice trên một chain, phải mô tả đúng scope đó, không gọi là kết quả multi-workflow intelligence.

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
| E06 | Giao thức giúp trên workflow tự nhiên không? | AppWorld unmodified tasks; no-message, blind-share, public-gate adapted, self-check/self-refine, binary RICE; CMT chỉ thêm khi adapter probe pass | Official task success, completion, errors, total tokens/calls/tool replays, wall time và success/cost frontier |
| E07 | Tác dụng đến từ cơ chế hay thêm compute? | Same maximum budget + compute-matched self-check; always-branch; trigger/quota trên dev | Delta success, realized cost, coverage, inconclusive, fallback, branch overhead; giữ cả hai fairness protocols |
| E08 | Public verifier có đủ thông tin không? | Observable violations, valid-but-wrong, verifier timeout/noise, zero useful checks | False allow/reject theo final evaluator, abstention, harm/help; không gọi public pass là correctness |
| E09 | Tính tổng quát và bảo toàn ca thông dụng? | Ordinary natural tasks vs stale/conflict; model cohort thứ hai; WebShop nếu preflight pass | Per-domain/model/condition effect, worst stratum, confidence intervals; không gộp xoá bất lợi |
| E10 | Cơ chế revalidation có đáng phát triển? | Whole-state abort, FullScan, ATR-style dependency checks; identical dependency capture | Reused/rechecked/invalidated, false allows/blocks, extraction omissions, total lifecycle cost; chưa claim novel |

E00–E04 là lượt readiness/viability không tốn model CU hoặc dùng model rất nhỏ. E05–E10 là kế hoạch nghiên cứu; chỉ chạy sau gate tương ứng. Mỗi experiment có `implemented`, `validation`, `eligible_for_confirmation` trong registry, không đánh đồng config tồn tại với implementation đã hoàn tất.

## Dataset, arms và statistical plan

Dev và confirmation tách theo scenario/template; với coding cần tách repository khi khả thi. Chốt task IDs trước chạy, không chỉ khóa random seed. Initial external pilot: 12 AppWorld dev tasks × 3 generation seeds, kiểm tra chi phí và paired discordance; không đưa vào confirmation. Chưa dùng test_challenge để tune.

Sau pilot, dùng variance/discordance và CU còn lại để chọn N confirmation trước xem holdout. Mục tiêu tối thiểu 50 task held-out với 3 generation seeds nếu chi phí cho phép; con số đó không bảo đảm đủ power. Phân tích bootstrap theo task/scenario cluster khi nhiều seed dùng cùng task. Một episode/run là observational unit; steps/calls không phải mẫu độc lập. Paired contrasts giữ task, seed, model và resource envelope. Model cohorts phân tích riêng; các checkpoint cùng họ không gọi là family độc lập.

Primary endpoint dự kiến: official task success delta `CMT − best preregistered non-oracle control`, gồm failures trong denominator; chưa kích hoạt khi CMT chưa qua gate. Bắt buộc có kiểm chứng một candidate kiểu BLACKSWAN adapted, cặp hai no-message candidates dùng cùng probe policy, random probe và full-scan cùng menu. Chọn control/prompt/quota trên dev, rồi freeze. Secondary: harmful flips và success/cost frontier. Hiệu chỉnh Holm cho nhiều primary contrasts nếu có; các subgroup sau nhìn dữ liệu ghi exploratory. Report hiện tại chỉ có các contrast RICE development, không phải endpoint CMT.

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

Đợt chuẩn bị không bao gồm việc gọi CMT/WebShop đã triển khai khi chưa có code và smoke tương ứng. Registry và release phải nêu thẳng các phần còn thiếu. Nếu G0 không tìm được lợi ích phân biệt với prior art, điểm cuối là **dừng claim novelty mạnh**, giữ runtime/measurement artifact và chọn kỳ nộp khác; không đổi mục tiêu đồng cấp sang một hierarchy để chạy theo kết quả.
