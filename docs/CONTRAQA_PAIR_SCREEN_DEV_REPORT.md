# ContraQA cross-peer pair screen — development only, 29 November 2026

**Decision:** stop using the public ContraQA v1.0 conflict labels as the primary benchmark for a peer-reread claim until answer-to-evidence semantics are independently repaired. A strict locator screen leaves 21 candidate conflict cases, but a fixed six-case quote inspection exposes apparent answer/evidence mismatches. This release contains no model inference or positive workflow result.

## Hosted evidence

| Item | Receipt |
| --- | --- |
| Code | `7b87486a2e8c5a8e8dbd07f69c4a480ce2310539` |
| Data | Pinned ContraQA v1.0 bytes SHA-256 `49829eae8af04be047bbad8fbfa3ad2dbb3bde026ef3d26c6c0768bf82b7ae60`; only the topic-disjoint development split was read |
| Colab contracts | 187 passed, 2 skipped |
| Case-level screen | Private `My Drive/HiveFlow/2026-11-29-contraqa-source-audit/contraqa-development-pair-screen.json`, 96,928 bytes, read-back SHA-256 `193face1cce377a5aadcbe35a5ee4a971682cadcb7fc57f6e4e892e311cb8723` |
| Screen hash | `f2e6483b47530ad0ad5f86e5ff527c871153bcd407a07fb48efbe7e4a3314981` |

The [executed Colab notebook](https://colab.research.google.com/drive/1jvcZ5JFYWa2O4m_wTgYLUS2y2rpmDHlg?authuser=1) shows the screen code, all 187 passing tests, case counts, fixed sample, quote excerpts and Drive receipt. The private archive from the [source audit](CONTRAQA_SOURCE_AUDIT_DEV_REPORT.md) contains the exact development inputs and preparation manifest. No confirmation case or model output was opened.

## Selection funnel

The screen used zero-based answer evidence links. A pair qualified only if both answers had literal evidence text inside their raw source paragraphs, the chosen witnesses belonged to different equal-rank peer holders, and at least one witness's first occurrence lay after character 1,100 of its paragraph. A case with any invalid answer link was excluded. This is a **locator** rule, not an entailment rule.

| Gate among 99 conflict development cases | Cases |
| --- | ---: |
| Both answers have some exact raw-source evidence | 45 |
| At least one pair has witnesses owned by different peers | 26 |
| A cross-peer pair has a later exact witness and no invalid answer links | 21 |
| Invalid answer-link cases in the full conflict stratum | 20 |

The other **216** development cases have no annotated conflicting pair. The 21 eligible cases comprise 13 Boolean and eight wh-function questions. They are a conditional stress subset; selection cannot estimate accuracy on all 315 development cases. The case-level JSON retains the 99 conflict cases, their pair flags, exact witness offsets and exclusions. It stores no model scores.

## Fixed quote inspection and interpretation

Before reading case content, the notebook selected the three smallest SHA-256 ranks per available question type using `hiveflow-semantic-audit-v1|<four-digit-index>`. The six indices were `0286`, `0041`, `0593`, `0126`, `0449`, `0558`. The selected exact witnesses exposed several apparent mismatches:

- In `0286` and `0449`, a witness assigned to the **negative** mask answer says mask use was associated with **decreased** SARS-CoV-1 infection risk. It does not directly establish the negative COVID-19 answer.
- In `0041`, a witness assigned to **False** for favipiravir protecting against COVID-19 says it had shown promise in early treatment trials. That is not direct negative support.
- In `0126`, a witness linked to a claimed **solar** employment increase says the **wind** industry grew to 102,000 workers. The other answer's tariff/jobs witness is more relevant.
- In `0558`, the selected witness for the negative dexamethasone answer states a reduced death rate among patients receiving respiratory support. Other references in that answer include a `Refutes` item that was not a literal raw-source match, so this excerpt alone does not adjudicate the whole annotation.

These are **preliminary excerpt checks by the research assistant**, not a blinded human annotation study or a full source review. They suffice to reject the unverified assumption that exact linked text is always direct support. They do not estimate the dataset's overall error rate. The annotation may reflect cleaned-source or original fact-checking labels rather than the final QA answer; the v1.0 release also has 855 rows versus 677 in the paper's reported set. There is no principled automatic repair from an off-by-one rule: zero-based IDs dominate globally, while some selected answer links point to semantically unrelated or opposite text.

## Comparison and paper gate

No central/peer method was executed in this release. The latest matched reader comparison remains the four-case ConfRAG v2 pilot: central exact 1/4 with four calls; source-reader plus central-synthesis exact 0/4 with 24 calls. Its formula answer score was .125 versus .292, but no source-semantic audit supported that apparent improvement. The [full comparison](CONFRAG_READER_V2_DEV_REPORT.md) includes NMI, tokens, ordinary cases and limitations.

**Strength:** the audit now identifies source-linked pair candidates and a reproducible failure mode before costly inference. **Weakness:** the candidate conflict subset is small and its exact witnesses may not support the labeled answers. **Paper readiness:** no credible positive peer effect, no validated high-novelty contribution and no warrant for opening confirmation or compiling result-bearing LaTeX.

## Reproduce and next release

Run on hosted Colab with the exact development archive and source checkout; do not copy confirmation files into the working input. The screen verifies every development file against the preparation manifest.

```bash
git clone https://github.com/dakiemdarktharr/hive.git /content/hive-repro
cd /content/hive-repro
git checkout --detach 7b87486a2e8c5a8e8dbd07f69c4a480ce2310539
PYTHONPATH=src:. python -m pytest -q tests
PYTHONPATH=src:. python scripts/contraqa_pair_screen.py --root . --prepared /content/contraqa-prepared --out /content/contraqa-pair-screen.json
```

Next, check an alternative with stronger official evidence supervision. [MuSiQue's official release](https://github.com/StonyBrookNLP/musique) provides supporting paragraph labels, decomposed subquestions and an evaluator; [HotpotQA](https://github.com/hotpotqa/hotpot) provides sentence-level supporting facts and an official answer/support evaluator. They test a **missing-hop peer-question** hypothesis rather than natural contradiction. The replacement must be profiled on Colab before a method run, with a central adaptive and exact-emulator control and ordinary/no-reread cases. A new [Undermind benchmark search](https://app.undermind.ai/projects/ac6a3582-5439-405e-aa89-26eba586dfdd?path=/Verified%20long%20source%20evidence%20benchmarks%20after%20ContraQA%20audit) is queued; its free-tier limit pauses execution until about 00:00 UTC on 29 November 2026. Do not present a result from that queued search until it finishes.
