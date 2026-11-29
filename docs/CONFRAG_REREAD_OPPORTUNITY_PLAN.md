# ConfRAG development reread-opportunity screen

Frozen before running the screen, 29 November 2026. This is a **source-access diagnostic**, not a HiveFlow method test. It reads all 200 prepared ConfRAG development cases (100 conflict, 100 ordinary) and their development gold, and never accesses the 200 sealed confirmation cases. The prepared archive, split and source hashes are checked before analysis. Run only on the author's Colab account; preserve the complete numeric per-case record and failure log on the authorized Drive.

The shared reader's initial view is fixed to three 1100-character original-source windows per website, 100-character overlap, `prose` ranking. For each website, take its gold group's `answer_judge_keyword` list and count literal case-folded whitespace-normalized substring matches in (a) the entire original website and (b) the selected windows. A **full-only site** has at least one keyword in the complete website and none in the initial windows. Report conflict, ordinary and combined counts for sites, groups, keywords, short keywords, full hits, visible hits, full-only keywords and cases with a full-only site. The raw record includes one numeric row per site; no source text, gold keyword or answer is published.

This is an *oracle post hoc* diagnostic. It cannot establish that a keyword is semantically relevant, that an agent can formulate a useful request, or that a new span will improve the final answer. A keyword may be generic or occur in boilerplate, and a semantically sufficient span may lack the keyword. The only decision it supports is whether literal unretrieved answer cues are common enough to justify a separately designed human/source-semantic audit. It is not an algorithm selection signal at runtime. No positive result, paper readiness or T4 pilot is implied by any count.

The run command after cloning the frozen source and extracting the authorized preparation archive into `/content/confrag-prepared` is:

```bash
PYTHONPATH=src python scripts/confrag_reread_opportunity.py --root . --prepared /content/confrag-prepared --out /content/confrag-reread-opportunity-v0.json
```

The complete output file, source commit, prepared archive SHA-256, exact command and Colab runtime identity must be recorded in a Drive archive with a read-back SHA-256. The next gate is a blind manual audit of preselected development examples with full original spans, including cases without literal headroom, followed by central adaptive and card-only controls before any peer model pilot. Preserve all earlier negative ConfRAG, SciFact, HotpotQA and MuSiQue results. See [protocol and controls](PEER_REREAD_PROTOCOL_V0.md).
