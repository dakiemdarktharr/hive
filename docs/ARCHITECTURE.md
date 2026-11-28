# HiveFlow: cấu trúc triển khai và cấu trúc dự kiến

Các peer cùng class và quyền. Shared graph, model server, authority và gateway là hạ tầng; không có manager agent.

```mermaid
flowchart TB
  G[Public goal and output contract] --> W[(Versioned work graph)]
  P1[Peer 1] <--> W
  P2[Peer 2] <--> W
  P3[Peer 3] <--> W
  P1 <--> M[Shared model backend and budget ledger]
  P2 <--> M
  P3 <--> M
  P1 --> V[Public checks and isolated replay]
  P2 --> V
  P3 --> V
  V --> F[State and lease fencing]
  F --> T[Tool environment and effect receipts]
  T --> W
  T -. after policy only .-> E[Official final evaluator]
  E --> R[Raw results and analysis]
```

Mỗi peer có cấu tạo giống nhau:

```mermaid
flowchart LR
  I[Inbox and public history] --> C[Claim ready task with lease]
  C --> A0[Propose without message]
  I --> A1[Propose with message]
  A0 --> B{Action differs?}
  A1 --> B
  B --> D[Binary public checks: implemented RICE]
  B -. proposed CMT .-> Q[Register contrast and select read-only probes]
  Q -. proposed .-> O[Evaluate grounded predicates or abstain]
  D --> X[Budget and state fence]
  O -. proposed .-> X
  X --> Y[Commit action and receipt]
  Y --> H[Publish claim or handoff capsule]
```

`Q` và `O` là kế hoạch, chưa phải khả năng của runtime. Hiện tại public validity không phân biệt hai action cùng hợp lệ nhưng khác mức hoàn thành mục tiêu. RICE giữ a0 trên tie, nên không thể gọi đây là semantic evidence testing.

Centralized HA dùng cùng graph, leases, checks, model, worker permissions và gateway; hai dispatcher chỉ làm scheduling. LLM episode chạy tuần tự trên một GPU. Process lab có worker/dispatcher thật nhưng job là timed sleep trên một VM. Không dùng hai nhãn topology trong LLM loop để suy ra ưu thế latency.

Tên HiveFlow mô tả đúng workflow peer với trạng thái/chứng cứ chung và handoff. Chưa có evidence về collective intelligence, learned emergence hoặc physical distributed HA; tên không ngụ ý những claim đó.
