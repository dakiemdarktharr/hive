# Evidence benchmark feasibility

Inspected on 28 November 2026. No external campaign has run for ADR-003.

## CPB

Primary release: https://github.com/lxy1134/iclr_2027, commit `7614c78262c727637f0ca96860baaf0d0a6fe18c`. The README and paper appendix R agree that code/scenarios/recipes are released; transcripts/model outputs are deferred to acceptance. Code is MIT; external source licences are tracked separately. CPB-Static is a recipe of IDs, gold actions and hashes, requiring external-source hydration rather than containing all third-party text. CPB-Live is authored fiction. It is useful for controlled failure mechanisms, not independent natural-domain evidence.

The authored copy relation under `data/cpb_live/lineage/` and gold propositions under `gold/` are for scoring/oracle diagnostics. **Do not expose either to the proposed policy as a metadata query.** Runtime access/relay logs could support a disclosed extension with equal access and costs for all methods. Access logs only identify possible dependence; they do not establish actual causal use, uncopied source origins or independence. If that extension cannot give useful observable acquisition actions, CPB is an admission diagnostic rather than the primary active-acquisition benchmark.

## Epistemic Sybil Benchmark

Primary release: https://github.com/marcbara/epistemic-sybil-resistance, commit `93bc6d8f93b79cc4b134f281c5d30f08610fb724`. The actual repository links a standalone ESB interface despite the provider PDF answer saying no release URL was found. Code is MIT; data/prompts/frozen outputs are CC BY 4.0.

The benchmark README describes 3,300 instances from 300 held-out synthetic worlds, with 19,200 frozen report calls. Grid A varies report count at one root; Grid B varies root count at 16 reports. `root` is allowed only in its provenance track; reading it in the report-only track is leakage. `truth.jsonl` is scorer-only. Use the supplied disjoint calibration fit rather than fitting on evaluation instances. The standard output is a Gaussian mean and standard deviation, so the binary finite-model kernel is not yet a compatible aggregator. A data adapter/continuous extension and a separate acquisition protocol are required; do not call the kernel an ESB reproduction.

## GraphEcho and JABER

The primary GraphEcho HTML has no project/data release link beyond generic arXiv infrastructure links. Its SciFact component is a potential natural-data starting point, but the benchmark implementation itself has not been obtained. Its document IDs do not establish statistical independence.

The inspected JABER paper has no author code/data release link. Its joint shared-bias finite-horizon policy is an essential method-level control; an adaptation must be labelled accordingly. The real-API FEVER study is small and its policy ranking changes with terminal penalties, so do not copy a convenient cost function and assume it establishes an advantage.

Next: inspect the public schemas and recipes without opening held-out gold, identify a development-only observable query interface, and implement one before scheduling inference. Preserve native scoring contracts separately from any modified acquisition task.

Audit exposure note: the GitHub full-commit response for CPB's initial release includes committed gold files as patches. That response was fetched during repository-pin verification. Treat this audited release as development material for the present redesign; do not claim its exposed cases are untouched confirmation data. Use narrow Git-ref/file endpoints for further inspection. No released gold is an input to the evidence planner.
