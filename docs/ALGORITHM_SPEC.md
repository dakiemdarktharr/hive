# CMT: đặc tả ứng viên và gate triển khai

Trạng thái 28/11/2026: **prototype đang được kiểm thử Colab; chưa chứng minh mới, chưa có kết quả LLM CMT**. `contrast.py` triển khai DSL, đăng ký test plan và probe controller; `protocol.py` có CMT và controls. [Quyết định triển khai và lịch validation](ADR-002-contrast-and-memory.md). Dữ liệu v0.1 vẫn chỉ đo binary RICE, không được đổi nhãn thành kết quả CMT.

## Câu hỏi hẹp

Khi thông điệp làm một recipient đổi hành động, phép đọc nào phân biệt được lựa chọn cũ và mới, với chi phí thấp hơn kiểm chứng mọi hành động? Giá trị nằm ở selection trigger và targeted evidence, nếu chúng vượt được controls; peer parity tự nó không phải novelty.

## Hợp đồng thuật toán

Input: checkpoint S, public goal g, recipient history h, message m, ngân sách còn lại B. Không truyền reference answer, official evaluator hoặc outcome tương lai cho policy. Donor/recipient là chức năng luân phiên trong cùng class peer.

1. Tạo a0 từ (g,h) và a1 từ (g,h,m) tại cùng S, cấu hình và seed. Tính cả donor và hai call. Cùng seed kiểm soát một nguồn ngẫu nhiên, không chứng minh causal generality.
2. Nếu a0=a1, không mua probe để giải thích một thay đổi không xảy ra. Ghi `no_action_change`; không suy ra message vô ích cho toàn bộ continuation.
3. Kiểm tra schema/precondition trong sandbox chung. Phân biệt lỗi API với sai mục tiêu. Nếu public checks không phân biệt được, chuyển sang bước 4 thay vì coi cả hai đúng.
4. Trước khi gọi tool mới, đăng ký một contrast: hai action, khác biệt liên quan goal, những observable predicates sẽ ủng hộ/bác bỏ từng lựa chọn, API đọc và arguments, nguồn public cho predicate. Predicate dùng DSL hữu hạn (field existence, equality, membership, ordered numeric comparison); không `eval` code model. Không sửa tiêu chí sau thấy kết quả probe.
5. Menu probe chỉ gồm API đã xác nhận read-only và replay được. Loại probe không có liên hệ kiểm tra được với contrast. Chọn theo decision relevance/cost đã chốt trên dev; charge token, tool read, retry và replay. Policy random/full-scan dùng cùng menu để kiểm tra selection có tác dụng không.
6. Query tại S; lưu nguyên observation, lỗi, latency, predicate verdict và budget. Không dùng một LLM confidence score như bằng chứng đúng. Mất trường, timeout, contradiction hoặc mapping không grounded đều là unknown.
7. Chỉ chuyển sang a1 nếu evidence phân biệt theo tiêu chí đã đăng ký. Nếu chưa phân biệt, giữ a0 và ghi abstention **về utility của message**; điều này không có nghĩa a0 đúng hoặc task đã được pause. Không gọi fallback là safety guarantee.
8. Kiểm tra lại state/contract/message binding trước effect. Nếu thay đổi, invalidation và chi phí làm lại được ghi. Authority/gateway không là manager agent. Final evaluator chỉ chạy sau policy.

Không có theorem mới được khẳng định. Ngay cả rule đúng về DSL cũng có thể sai về mục tiêu nếu predicate extraction sai. Phải đo grounding errors, false allows/blocks, coverage, harmful/beneficial switches và chi phí trên dữ liệu giữ lại.

## Những gì prior art đã có

BLACKSWAN đã sinh falsifier và probe đọc cho một action; TwinCheck đã có negative twin và conservative replacement; DART đã tuyển tool theo disagreement; BoE đã tối ưu evidence cho lựa chọn dưới cost. AOD và receiver-specific valuation đã nghiên cứu giá trị thông điệp bằng intervention. CMT không được claim phát minh các primitives này. Audit toàn văn và source links nằm trong [novelty gate](NOVELTY_GATE.md).

## Controls có thể bác bỏ giả thuyết

| Control | Phần bị loại/giữ | Kết luận nếu ngang CMT |
|---|---|---|
| Message + public schema gate | Không có a0 hoặc active probes | Không cần contrastive testing |
| Single-action refutation adapted | Cùng đọc/cost nhưng chỉ xét a1 | Pair của recipient không thêm giá trị |
| Two no-message candidates + same probes | Giữ candidate count, bỏ message intervention | Gain đến từ resampling/compute |
| Random probes, same menu/budget | Bỏ decision-directed selection | Selection rule không có ích |
| Full-scan, same menu/budget sweep | Kiểm chứng rộng thay vì chỉ action flip | Trigger không tiết kiệm hữu ích |
| Original binary RICE | Không mua semantic evidence | Check schema đã giải thích gain |
| No useful probe / correlated peers | Không có tín hiệu mới | Phải abstain và báo cost/quality loss |

Cần cả common maximum envelope và realized cost frontier; không gọi cùng max tokens là hoàn toàn matched compute. Baseline tự tái hiện phải ghi adapted, không gắn tên official implementation.

## Các bước phát triển sau release nền

1. Preflight AppWorld SDK, official evaluator và deterministic replay trên CPU Colab; solver hữu ích trên dev. Lưu task IDs và data/package/source hashes.
2. Xây API read-only allowlist từ official docs, kiểm tra mutating negative control. Không suy read-only từ tên hàm. Định nghĩa schema contrast/predicate và capability test cho từng tool.
3. Implement DSL interpreter, preregistered contrast ledger, budgeted probe controller và state invalidation. Test output grounding, forbidden writes, timeout, stale snapshot, identical actions và malformed predicates trên Colab.
4. Tích hợp cùng module vào ba peer đồng cấp và centralized workers. Các mô-đun common có cùng khả năng, budget và solver.
5. Smoke một dev task, rồi lịch nhỏ đã freeze; không tune theo holdout. Chỉ khi vượt solver floor mới chạy 12-task pilot và các controls ở bảng trên.
6. Nếu pair-conditioned targeting không có gain hữu ích dưới matched controls, dừng CMT claim. Nếu có, freeze implementation/primary control/N trước confirmation; giữ ordinary, favourable và adverse strata.

Gate cho IJCAI là khác biệt method-level **và** evidence, không chỉ một architecture graph. Với trạng thái hiện tại, chưa thể gọi paper có độ cạnh tranh cao.
