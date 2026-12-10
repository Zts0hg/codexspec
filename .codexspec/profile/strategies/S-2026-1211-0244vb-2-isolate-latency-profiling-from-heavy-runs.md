### S-2026-1211-0244vb-2: Isolate latency profiling from competing heavy verification

- claim: Compare latency samples under comparable resource load, separately from deterministic execution-count improvements.
- type: strategy
- scope: self
- scope/when: measuring test, fixture or subprocess latency while full suites, documentation builds or other heavy verification are available to run concurrently
- trigger: Independent commands share CPU/process/filesystem capacity while one command is intended to measure before/after latency.
- action: Schedule the agent-owned heavy work separately from the latency experiment. Keep commands, cases and environment comparable; retain contended samples with their actual limits, and report process counts, executed time and external queueing separately. If load cannot be controlled, do not claim an isolated wall-time speedup from that sample.
- evidence.facts: The same optimized 14-case Git/hook sample passed in 528.13 seconds while a full parallel suite, static checks and docs/build work competed, then in 125.10 seconds without those heavy runs. The baseline sample took 136.83 seconds. Parent subprocess calls decreased from 1368 to 1081; catalogue discovery subprocesses decreased from 288 to 1. Raw profiles are retained by feature 2026-1211-0244vb.
- evidence.state: Outcome-verified at feature 2026-1211-0244vb, business commit f010c8ffb859f33371668f8685a4edcb61e2163f. These are local samples, not a general hosted-runner completion-time guarantee.
- provenance: automatic distill after commit-staged, 2026-12-11; source feature 2026-1211-0244vb; derivation: inferred; confidence: high
- status: candidate
