### P-2026-1211-0244vb-3: Give nested pytest probes private reports

- claim: Nested pytest probes need private report destinations, and full verification reports need immutable copies tied to their producing run.
- type: pitfall
- scope/when: a test starts pytest through an actual hook or launcher entry that contains report output options
- root-cause: Reusing the hook entry also reuses its fixed JUnit destination. A later one-case subprocess can overwrite the outer suite report even when both executions succeed; the file name alone does not identify the producer or verified scope.
- workaround: Append a private `--junitxml` path to the nested invocation. Assert that caller report bytes remain unchanged and that the private XML contains the actual expected successful probe. Immediately copy each full gate report to an immutable commit/run-specific path, record its hash and scope, and distinguish unrecoverable historical raw reports from retained derived evidence.
- lesson: Every test process must own its output paths. Bind verification evidence to the producing run rather than a mutable conventional destination.
- evidence.facts: In `tests/test_precommit_pytest_isolation.py`, the native hook entry wrote `dist/test-results/pytest-hooks.xml` during a one-case nested probe. The new caller-byte preservation assertion failed before the private-path change; it passed afterward with the original Git/index assertions retained. The subsequent full native gate produced 3,106 unique cases, and an immediate immutable copy preserved all 3,028 original cases with unchanged outcomes.
- evidence.state: Observed and repaired in feature `2026-1211-0244vb-cicd-efficiency`; guarded commit `2b444c1be9e60f1c668ef9efa5eda31681d94659`, JUnit SHA-256 `3439d26bea0fcd69cb3062950d16ff70912a512897e20ad2e9c0840d62f27d1c`. The earlier overwritten full raw report is explicitly recorded as unavailable.
- provenance: distill @implement-tasks, 2026-12-11, source feature 2026-1211-0244vb, derivation: inferred, confidence: high
- status: candidate
- consolidation: candidate; cluster: nested-pytest-output-ownership
