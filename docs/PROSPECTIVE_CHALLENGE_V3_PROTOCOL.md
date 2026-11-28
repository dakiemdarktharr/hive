# Prospective peer challenge: v3 development protocol

**Status:** the 48-episode, eight-case Colab T4 diagnostic completed and [failed its advantage gate](PROSPECTIVE_CHALLENGE_V3_DEV_REPORT.md). It was scheduled at source commit `96660ab6139b276aca3e3a67cf8dabb4b88a1afe`, frozen manifest SHA-256 `79132b19bd01cea8eab554048bd12677f989dd3c521f230e40f8694a46235c84`. The case set was already inspected in v1/v2, so this run can guide implementation only. It cannot establish generalization, novelty or IJCAI readiness. [V2's negative result](COUNTERCLAIM_V2_DEV_REPORT.md) and the [post-v2 prior-art audit](sources/post-v2-admission-and-harm-audit-2026-11-29.md) set the scope.

```mermaid
flowchart LR
    Q[Question and immutable source registry] --> R[Receiver peer: local answer]
    R --> P[Receiver: prospective falsifier]
    P --> D1[First peer: private-source challenge]
    D1 --> V[Byte and holder verification]
    V --> D2[Second peer: independent private-source check]
    D2 --> V2[Byte and holder verification]
    V2 --> G[Two-root revision gate]
    G -->|open| R2[Receiver: source-aware revision]
    G -->|closed| F[Keep local answer]
    R2 --> PR[Conservative initial-answer protection]
    PR --> F
```

Each of four logical peers runs the same local-answer, pledge, source-probe and revision interfaces and can be selected as receiver by a case hash. The first two donor holders are ordered by a frozen hash; there is no privileged judge or leader. One Colab process hosts the model, so this pilot makes **no physical resilience, network partition or active/active HA claim**. A central exact emulator must eventually tie the same algorithm under the same inputs; the research question is whether its *information acquisition rule* is useful under private source constraints.

## Mechanism and its limits

1. The receiver answers from its own original documents using `answers`, source-ID `citations` and a separate Boolean `source_conflict`. The last field means incompatible source-supported answers, **not** multiple aliases or compatible items. RAMDocs has no validated conflict gold label, so it is not scored on that field; ContraQA uses its explicit `conflicting_answer_pairs` label.
2. Before any peer message, the receiver records a `falsifier`: a source observation that would add, remove or qualify an answer. This is model text; the runtime validates format and order, **not** whether the condition is specific or correct.
3. Donor 1 selects a bounded ID from deterministic 320-character, 40-character-overlap windows of its private documents. The runtime reconstructs the original bytes and verifies holder, source root and offsets. Donor 2 may see that first verified window and searches **its own** documents for support or rebuttal. `safe_parallel` asks donor 2 independently, without the first window. The two replies use the same schema.
4. The selector takes at most two distinct source roots and 800 UTF-8 bytes in chronological order. The gate opens when the receiver had no answer, or when a new proposed answer is accompanied by two distinct external roots. It does not infer entailment, truth or statistical independence of content. If the gate closes, the receiver keeps its initial answer and saves the raw challenge record.
5. On an open gate, the receiver sees its original documents and selected windows. A deterministic protection rule restores an initially cited answer that the model dropped unless two distinct external roots proposed an alternative. Both the raw model revision and postprocessed final answer are retained. This rule may preserve a wrong initial answer; beneficial and harmful changes must be measured together.

## Frozen eight-case comparison

All six arms use pinned `Qwen/Qwen2.5-7B-Instruct` revision `a09a35458c702b33eeacc393d103063234e8bc28`, NF4, temperature zero, the same structured decoder, output schema, shared guidance, source registry and runtime accounting. The fixed case list is four RAMDocs, two ContraQA conflict and two ContraQA ordinary cases under the 20,000-character source cap. Each case appears in every arm. Failures remain in the denominator.

| Arm | Source access and decision | Maximum model calls per case |
| --- | --- | ---: |
| `no_message` | Receiver's private documents only | 1 |
| `full_info` | Central answer from every original document | 1 |
| `flat` | Local answer, two independent donor probes, always revise if a window is selected | 4 |
| `safe_parallel` | Pledge, two independent probes, two-root gate and answer protection | 5 |
| `adaptive_no_gate` | Pledge, donor-2 sees donor-1 window, always revise if selected | 5 |
| `adaptive_gate` | Same adaptive exchange, two-root gate and answer protection | 5 |

This schedule isolates the effect of donor-2 conditioning and the gate/protection bundle. It does **not** isolate the gate from protection; a later ablation must do that. `flat` has fewer planned calls, so compare the **accuracy–cost frontier**, not only accuracy. Metrics: normalized answer-set exact/F1, unsupported additions, omissions, ContraQA source-conflict accuracy, beneficial repairs, harmful correct-to-wrong flips, errors, selected/rejected windows, gate closures, protected answers, model calls, input/output tokens and inference seconds. The answer scorer is custom, not official RAMDocs or ContraQA evaluation, and lacks semantic alias/entailment judgment. Cases, output and failures are all retained as raw JSON.

The eight-case gate to a larger *development* study is deliberately modest: check whether the adaptive exchange elicits any source answer missing from the parallel probe, whether it preserves the previously observed correct ContraQA answer without blocking the RAMDocs repair, and whether gains remain after cost accounting. Any one success is a diagnostic, **not** evidence of a competitive IJCAI method. No confirmation data may be used for tuning.

## Required next study before a paper claim

Freeze a new balanced development schedule of at least 24 cases: RAMDocs ordinary, misinformation, ambiguity and combined strata, plus ContraQA Boolean conflict and ordinary cases. The next study needs three fixed run seeds; runs, not individual episodes, are statistical units. Add a strong central adaptive retriever with the same source registry/model/decoder and total call-token budget; a one-round targeted-source control modeled on IMP; TrueMAD-style targeted advice with matched auxiliary calls; `flat` multi-value sharing; random valid source-window selection; gate-only and protection-only ablations; and a central exact emulator. Measure full cost and source entailment separately from answer scores. Decide alias-aware answer scoring and the ContraQA source-conflict label before freezing the schedule. Test ordinary-task non-inferiority and adverse-case advantage with predeclared margins and confidence intervals. Only a stable result on that development study can justify opening untouched confirmation. A result-bearing IJCAI draft requires confirmation and a method-level novelty audit against the cited close work.

## Reproduce the diagnostic on Colab

Use fresh paths; the scripts refuse overwrite and non-Colab execution. The original freeze and run live in the author's private Drive archive after capture.

```bash
git clone https://github.com/dakiemdarktharr/hive.git /content/HiveFlowProspective
cd /content/HiveFlowProspective
git checkout 96660ab6139b276aca3e3a67cf8dabb4b88a1afe
python -m pip install -e . -r requirements-colab.txt
python scripts/colab_contracts.py --source-ref 96660ab6139b276aca3e3a67cf8dabb4b88a1afe --out /content/v3-contracts-fresh
python scripts/ramdocs_prepare.py --root /content/HiveFlowProspective --out /content/v3-ramdocs-fresh
python scripts/contraqa_prepare.py --root /content/HiveFlowProspective --out /content/v3-contraqa-fresh
python scripts/counterclaim_v3_pilot.py prepare --root /content/HiveFlowProspective --ramdocs /content/v3-ramdocs-fresh --contraqa /content/v3-contraqa-fresh --out /content/v3-pilot-fresh
python scripts/counterclaim_v3_pilot.py run --root /content/HiveFlowProspective --out /content/v3-pilot-fresh --readiness /content/v3-contracts-fresh/manifest.json
python scripts/counterclaim_v3_score_audit.py --root /content/HiveFlowProspective --capture /content/v3-pilot-fresh --out /content/v3-audit-fresh
```

Fresh runs have new timestamps and hashes. They must not be relabeled as the historical Colab capture.
