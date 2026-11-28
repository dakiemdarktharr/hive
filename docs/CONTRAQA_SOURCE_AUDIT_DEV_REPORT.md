# ContraQA source and answer-link audit — development only, 29 November 2026

**Decision:** ContraQA v1.0 can support a bounded hidden-span feasibility test, but the raw release needs exclusions and a separate answer-quality gate before any workflow comparison. This audit ran no LLM inference. It establishes neither a HiveFlow advantage nor IJCAI paper readiness.

**Later gate:** the [cross-peer pair screen and fixed six-case quote inspection](CONTRAQA_PAIR_SCREEN_DEV_REPORT.md) found that exact answer-linked witnesses can be semantically mismatched. ContraQA conflict labels are paused as the primary benchmark pending independent annotation repair; the 63-case count below remains only a locator observation.

## Provenance and scope

| Item | Recorded value |
| --- | --- |
| Code source | `cba08b8c6bcd8b71117754d0f205681de8900603` |
| Dataset | [EN555/ContraQA v1.0](https://github.com/EN555/ContraQA) pinned at `71864ed8d3913b879e9032755458cd411084c6b5`; downloaded bytes SHA-256 `49829eae8af04be047bbad8fbfa3ad2dbb3bde026ef3d26c6c0768bf82b7ae60` |
| Split | The existing topic-disjoint 315 development / 540 sealed confirmation preparation. The audit read and SHA-checked only development public and gold files. |
| Hosted checks | 185 passed, 2 skipped on Colab Pro+ CPU; no local test or model inference |
| Audit output | `audit.json` in private archive, 3,488 bytes in the hosted run; SHA-256 `78666493d275c4161dc87fb1299116211cac6c61ed5e5216b68233f09de8add2` |
| Private archive | `My Drive/HiveFlow/2026-11-29-contraqa-source-audit/hiveflow-contraqa-source-audit-development.tar.gz`, 1,530,144 bytes, read-back SHA-256 `93d83a44dff059fe093b7c15b43f762de87f9da88e95b5b91f9aa5c68e97430c` |

The [executed Colab notebook](https://colab.research.google.com/drive/1jvcZ5JFYWa2O4m_wTgYLUS2y2rpmDHlg?authuser=1) contains data preparation, the ID-convention checks, hosted test output, the reproducible script run and the Drive read-back receipt. The archive has the preparation manifest, all 315 development public and gold records, and audit JSON. It has **no confirmation records**; the tar member list was checked for that boundary. Drive was mounted after the author's authorization.

## Annotation and locator results

| Measure | All development | Conflict | Ordinary |
| --- | ---: | ---: | ---: |
| Cases | 315 | 99 | 216 |
| Annotated answers | 459 | 218 | 241 |
| Cases with no annotated answer | 64 | 0 | 64 |
| Evidence entries | 1,574 | 597 | 977 |
| Answer-to-evidence references | 695 | 385 | 310 |
| Invalid references under zero-based list indexing | 21, across 20 cases | 21 | 0 |
| Evidence text exact in its raw source paragraph | 727 | 347 | 380 |
| Distinct valid answer-linked evidence with exact raw text | 261 | 186 | 75 |
| Answer-linked exact evidence starting after first 1,100 raw characters | 109 | 83 | 26 |
| Cases with at least one such later linked span | 63 | 38 | 25 |

The release has no explicit evidence ID field: answer `evidence_ids` are integers and `evidences` is a list. Zero-based indexing is strongly indicated by **120** references to ID 0 and by the referenced labels: zero-based resolution yields 577 `Supports`, 56 `Refutes`, 41 `Neutral`; one-based resolution yields 278 `Supports`, 129 `Refutes`, 168 `Neutral` among its valid indices. All 21 zero-based invalid references equal the evidence-list length, in 20 conflict cases. This supports treating them as broken links for a strict locator test; it does not prove what the authors intended for each item. The diagnostic never silently repairs an index.

An exact locator means that the annotation's `evidence.text` is a literal substring of the associated raw paragraph, and its **first** occurrence starts at character 1,100 or later. Earlier duplicates are visible, not hidden. This deliberately conservative rule yields 63 candidate cases. It does **not** establish that the answer is semantically supported, that the conflicting pair has two valid source-linked answers, or that an agent can recover the span. The remaining 847 evidence texts are not exact substrings; raw sources visibly contain MediaWiki links, entities and templates while the annotations contain rendered prose. A match failure here is not a ground-truth error. These records need a separately validated normalization and offset map before source-span scoring.

## Comparison, limits and paper gate

This release compares **data readiness**, so there are no new central-versus-peer model scores to report. The last matched-case reader pilot remains adverse: on four fresh ConfRAG development cases, `central_keyed` had 1/4 exact partitions, .165 local NMI, .125 answer score and four calls; `silo_keyed` had 0/4 exact, .268 NMI, .292 answer score and 24 calls. The silo arm used central synthesis and was not the proposed equal-rank peer method. Its higher formula scores did not establish source-supported answers. See the [full v2 report](CONFRAG_READER_V2_DEV_REPORT.md) for tokens, ordinary cases, failures and caveats.

**Strength:** 38 conflict and 25 ordinary development cases have a valid answer-linked exact span outside a fixed initial window, so a challenge-triggered original-source reread can be tested under an explicit selection rule. **Weakness:** 20 conflict cases have broken answer links, 64 ordinary cases have no annotated answer, and most evidence texts require markup alignment. The conditional 63-case set is not an estimate for all ContraQA questions. No model has been tested on this set, no exact-emulator or central adaptive baseline has run, and the novelty claim is still conditional. Confirmation remains sealed; a result-bearing IJCAI draft is premature.

## Reproduce on hosted Colab

Run these commands in a Colab notebook. Use a new output path; preparation refuses overwrites. The pinned revision and source commit reproduce the analysis code and data, while timestamps and archive gzip headers may change.

```bash
git clone https://github.com/dakiemdarktharr/hive.git /content/hive-repro
cd /content/hive-repro
git checkout --detach cba08b8c6bcd8b71117754d0f205681de8900603
PYTHONPATH=src python scripts/contraqa_prepare.py --root . --out /content/contraqa-prepared
PYTHONPATH=src:. python -m pytest -q tests
PYTHONPATH=src:. python scripts/contraqa_development_audit.py --root . --prepared /content/contraqa-prepared --out /content/contraqa-development-audit.json
```

The private archive is the byte-exact receipt for this attempt. The source audit script validates each development file against its manifest and never traverses the confirmation directory.

## Next release gate

1. Freeze a case-level eligibility table: exclude broken answer links, require a verified conflicting answer pair for conflict cases, retain ordinary no-conflict controls, and state every exclusion. Independently check whether linked text actually supports the labeled answer; do not infer entailment from a substring.
2. Fix the Boolean versus free-text answer contract and add explicit abstention handling. Run source-reading sanity on a fixed development sample so neither arm is at a floor.
3. Implement the equal-rank peer-challenge reread protocol with central adaptive, MoDS-style, card-only, compute-matched and exact-emulator controls using the same source access, decoder, formatter and maximum budget. Record all raw outputs, failures, calls, tokens, false conflicts, ordinary performance and latency separately.
4. Advance only if a larger paired development comparison has a credible, source-validated benefit over the strongest distinct controls without unacceptable ordinary degradation. Freeze all analysis and source hashes before touching confirmation; compile result-bearing LaTeX only after sealed replication and author-written initial prose.
