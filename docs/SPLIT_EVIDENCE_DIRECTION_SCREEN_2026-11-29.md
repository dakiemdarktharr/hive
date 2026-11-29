# Split evidence and peer handoff — preliminary direction screen

29 November 2026, development planning only. This is a primary-source screen while Undermind's free search quota is paused until about 06:00 UTC. It is not a completed novelty audit, a new HiveFlow version, or a model result.

## Observed problem and available benchmark

[Multi-Agent Memory Inconsistency](https://arxiv.org/html/2611.22245) plants 73 numerical conflicts in 11 Harvey LAB document-review tasks. Under mandatory lead–worker delegation, pooled source-stage recall of both endpoints is 68.7%, versus 50.2% for a single agent, but final conflict detection is 13.2%, versus 16.2%. Of 301 pairs collectively read by workers, only 106 (35.2%) appear together in worker reports. When the two claims are read by different workers, detection is worse than on the matched single-agent cases (10.0% versus 18.9%); when one worker reads both, it is better (34.2% versus 22.5%). These are **the paper's results**, not HiveFlow results. The paper uses a lead with restricted source access and paid frontier models, so its treatment is not a fair equal-rank HiveFlow comparison and its conflict injection is not yet established as a reusable public release.

[Silo-Bench](https://arxiv.org/html/2603.01045) is public, [with generator and 180 pre-generated instances](https://github.com/jwyjohn/acl26-silo-bench), and starts agents with private shards and no prescribed ranks. Its 30 algorithmic task families cover aggregation, neighbor exchange, and global shuffle. It reports premature submission, consensus failure, and computation error even when agents exchange information. This makes it a useful **coordination sanity check**, but its inputs and exact algorithmic answers can be solved by ordinary deterministic tools. A gain from giving only HiveFlow a fixed reducer would not establish an LLM reasoning contribution. Its published single-agent control receives the whole dataset; a new comparison must also include a source-access- and tool-matched centralized HA/exact emulator.

## Novelty vetoes already visible

* Generic conflict-preserving shared memory overlaps [StateFuse](https://arxiv.org/html/2607.05844), which uses immutable operations, explicit conflict sets, provenance, correction handles, and bounded projection. In its own matched comparison, strong flat multi-value baselines tie StateFuse on answer accuracy and safe operating point. A HiveFlow claim based only on retaining both claims would be incremental.
* Generic proof-carrying peer messages overlap [PCM](https://arxiv.org/abs/2610.39109), which specifies externally attested claims and receiver-side verification. Source pointers or signatures alone are not a distinct algorithm.
* Generic proactive scheduling for parallel coding overlaps [NP-Bench/Nerveplane](https://arxiv.org/html/2610.07261); [ParallACT](https://arxiv.org/html/2611.00314) supplies the harder contradictory-task benchmark and strong sequential and joint-requirement controls. Coding coordination is therefore a separate, crowded pivot, not a shortcut to novelty.

## Conditional research question

The remaining question is narrower: can **symmetric, equal-rank peers** retain *task-relevant split claim pairs* through a bounded exchange, and improve source-grounded conflict decisions over a strong central adaptive reader that has the same documents, model, tools, total generated tokens, and answer contract? A candidate must add a precise selection or interaction rule beyond structured memory, source pointers, debate, and central rereading. It must also handle ordinary no-conflict tasks without excessive false alarms or extra calls.

Before implementation: complete an Undermind prior-art search of that exact mechanism, check public availability and annotation quality of realistic document tasks, freeze an eligibility and split schedule on development data, and specify central adaptive, single-agent, flat multi-value, source-pointer, and exact-emulator controls. If no distinct rule survives or the external benchmark cannot be reproduced on a 16 GB Colab GPU, veto this direction. Do not use the sealed confirmation split to choose the rule.
