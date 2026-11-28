# Compact constrained-output capture: semantic regression retained

The compact-format change removes protocol errors but **does not pass the shared-infrastructure quality gate**. All 128 episodes are retained. Workers improve the complete-output count while both direct and worker rationalized abstract F1 regress against the stronger original-format attempt. Do not present workers beating a newly weakened direct arm as a novel HiveFlow advantage.

Frozen inference source `e5a8f6ed5bf06a9dee7166401daf7acf6908f025`, freeze `eeb4fedc260b5ee3d167b4ffc53e99ccf97cd328d8b6cb7794f7f5f62affdb61`; 32 reused training claims, four baseline arms, seed 197. Same Qwen2.5-7B-Instruct HF pin, NF4 T4, BM25 top three, four-call/24k-token/eight-tool limits. Shared compact v3 plus LMFE 0.11.3 is the changed input/output procedure. 103 hosted tests pass in 4.028 s; three tokenizer prefix/EOS fixtures pass. Gold scoring follows the entire prediction schedule.

| Arm | Rationalized abstract F1 | Sentence label F1 | Complete | Correct empty answers | Errors | Calls | Total tokens | Sum episode seconds |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Direct | .1887 | .1573 | 5/32 | 5 | 0 | 32 | 53,806 | 133.461 |
| Direct refinement | .1786 | .1489 | 5/32 | 5 | 0 | 64 | 109,981 | 252.064 |
| Three-sample full-context vote | .1887 | .1573 | 5/32 | 5 | 0 | 96 | 161,408 | 395.174 |
| Independent-worker union | .2400 | .2353 | 12/32 | 9 | 0 | 96 | 69,176 | 149.155 |

All arms have 128 retrieval/read attempts, retrieve 16/21 annotated abstracts, and make zero repairs. The free valid empty-evidence answer still succeeds on 14/32 at F1 zero. Direct's five complete successes are all empty answers; workers have three nonempty plus nine empty complete successes. Native outcomes do not independently adjudicate factual truth or unannotated alternative evidence.

Compared with the [original-format capture](RESPONSE_PANEL_REPORT_2026-11-28.md), direct/worker abstract F1 falls from .3793/.3692 to .1887/.2400; complete counts move from 9/9 to 5/12. Old and new are repeated development procedures on the same tasks, not independent confirmation. The intervention changes both prompt/representation and decoding, so these data alone cannot attribute the regression specifically to shorthand labels, decoder masking or another component. Native rationale lengths also shift: direct's three-sentence packets go from 25 to one, workers from 41 to two. The old and new valid predicted packet counts differ, so these are distribution diagnostics, not an isolated causal test. Vote and direct produce identical native outputs on 30/32 tasks; three samples do not supply three independent correctness observations.

Strengths: complete frozen schedule, no protocol errors, retained raw/costs and a clear counterexample to treating schema success as semantic improvement. Weaknesses: lower rationalized F1, empty-answer dominance, strong cross-arm agreement without correctness, one reused training cohort/model/seed, no proposed adaptive policy or useful peer synergy. Paper readiness remains insufficient.

Next: retain this failed quality gate and the stronger old baseline. Do not launch the prepared 192-episode pruning pilot on compact v3. First restore the original full-label prediction prompt and constrain only its public structural schema, then run direct/peer pruning with matched capable controls. This distinguishes decoder effects from the compact representation change. Every valid old-format answer must remain expressible; structural post-validation and charged repairs stay enabled. Native scorer parity on this new capture is pending; no leaderboard claim or new positive-results LaTeX is made.

[Numerical package](../evidence/compact-protocol-2026-11-28/capture-attempt1-numerical.zip), [receipt](../evidence/compact-protocol-2026-11-28/capture-attempt1-receipt.json), [reproducible notebook](../notebooks/Colab_SciFact_Compact_Panel.ipynb). Raw archive 177,156 bytes, SHA256 `f7d7520e931d187c29a749c81626ebc26b493b8e2cda535c4ad95423e10c86ea`, verified and kept privately. Public numerical archive 201,799 bytes, SHA256 `e10b04175e42abd9507ab0e12c431dbed4b809b36e388805288ba05e4bc88d0a`. Episode sums exclude common model loading/setup; tokenizer-prefix setup is recorded separately. Serial GPU observations are not networked-peer latency results.
