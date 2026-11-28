# Counter-warrant probe: development candidate

**Interface repair on 29 November 2026:** The [first 32-episode result](COUNTERCLAIM_DEV_PILOT_REPORT.md) failed: `contrast`, `flat` and `no_message` tied on the eight development cases, and model-copied quotes were usually invalid. Source commit `73b2d8c7b333049485e45f629df40758758e1359` added a second protocol. The common runtime deterministically partitions each original source into overlapping **320-character windows** with 40-character overlap and stable IDs. Donors choose an allowed window ID rather than copying quote text; the runtime reconstructs the exact bytes and checks holder/root. All arms receive the same yes/no guidance for publicly recognizable binary questions and the same citation-deduplication rule. The same eight development cases, model and four arms were frozen in [v2 config](../configs/counterclaim-span-id-repair.json). The [v2 result](COUNTERCLAIM_V2_DEV_REPORT.md) confirmed the interface repair but **failed to show an advantage for `contrast` over `flat`**. A central active-retrieval arm, an IMP-style control and an exact emulator remain required before promotion.

**Status:** executable diagnostic candidate, not an established IJCAI contribution. [ExComm](https://arxiv.org/abs/2605.22102) already finds pre-answer conflicts; [IMP](https://arxiv.org/abs/2610.24718) routes source sentences by recipient; [ArbGraph](https://arxiv.org/abs/2604.18362) ranks contradiction edges; [Best-of-Evidence](https://arxiv.org/abs/2607.20950) optimizes evidence acquisition. The remaining test is whether receiver-conditioned search for *previously unvoiced* original source spans yields an accuracy–cost gain that these controls do not explain.

```mermaid
flowchart LR
    Q[Question and immutable public source registry] --> A[Peer selected by case hash]
    Q --> B[Other peer B]
    Q --> C[Other peer C]
    Q --> D[Other peer D]
    A -->|provisional answer| B
    A -->|same provisional answer| C
    A -->|same provisional answer| D
    B -->|local answer plus exact quote| S[Shared byte and ownership verifier]
    C -->|local answer plus exact quote| S
    D -->|local answer plus exact quote| S
    S --> R[Fixed budget selector]
    R -->|at most two original spans| A
    A --> F[Final answer, citations, unresolved alternatives]
```

Every logical agent runs the same software and may be the receiver on another case. The runtime hashes source text, checks quote bytes, freezes order and accounts for calls. It has no semantic or truth oracle. A single Colab model process simulates peers; this experiment says nothing about physical network partitions or active/active HA.

## Agent interface

| Phase | Input | Output and invariant |
| --- | --- | --- |
| Local answer | Question and only the agent's own source text | Answer set, local source IDs, `single/multiple/unresolved` |
| Counter-warrant search | Same private sources plus the receiving peer's answer set | Best source-backed alternative or corroboration, exact contiguous quote, source ID and proposed answer set; `none` is allowed |
| Admission | Peer message and immutable source registry | Byte-exact span with holder and source-root match. It does **not** verify entailment or independence. Invalid claims are recorded, not silently repaired. |
| Selection | All admitted peer responses | At most two distinct roots and 800 quoted UTF-8 bytes in the first pilot; no gold fields |
| Revision | Original local sources and admitted selected quotes | Answer set and citations, retaining unresolved alternatives when warranted |

The proposed selector gives each candidate a score

\[
2\left(1-\frac{|A\cap B|}{|A\cup B|}\right)
+0.1\,\mathbf{1}[\text{claimed counter}]
-10^{-4}|q|,
\]

where \(A\) and \(B\) are normalized answer sets and \(|q|\) is quote length in characters. It sorts by score, breaks ties by holder and source ID, then greedily admits distinct source roots under the byte and count caps. This is a **simple heuristic**. It cannot infer that a quote is true or that a proposed answer follows from it. A gain only against fixed holder order would be weak novelty evidence; the next audit must include random and stronger adaptive central controls.

## First diagnostic and decision rule

The [pilot configuration](../configs/counterclaim-development-pilot.json) freezes four RAMDocs development cases with at least four documents, two ContraQA conflict cases and two ordinary cases, all under 20,000 source characters. Each case gets `no_message`, `full_info`, `flat` and `contrast`, for **32 scheduled episodes**. `flat` and `contrast` use the **same local answer and donor search calls**, then differ only in which verified quotes fit the same budget. `full_info` uses the same model and answer schema and sees all documents. Calls and tokens are measured; this diagnostic does not pretend that a one-call arm is exactly cost-matched to a five-call arm. A central exact emulator, IMP-style and active retrieval controls are required before any confirmatory claim.

Primary development signals are normalized answer-set exactness, answer F1, incorrect additions, omitted gold answers, errors, calls, tokens, inference seconds, invalid quotes and selected-span counts. The original conflict-detection proxy is invalid: `resolution=multiple` does not identify source conflict, and many outputs disagree with their answer count. The v1/v2 reports retain the frozen proxy values but exclude them from conclusions. A future experiment needs a separate typed conflict field and an independently checked reference label. The custom ContraQA scorer is not the paper's o4-mini judge. The selector will not proceed to a held-out test if it merely matches flat selection, loses to all-document reading without a material cost advantage, degrades ordinary cases, or only improves a subgroup found after examining outcomes. Failure remains in the scheduled denominator.
