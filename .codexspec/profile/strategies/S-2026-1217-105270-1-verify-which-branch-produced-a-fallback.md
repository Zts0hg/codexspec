### S-2026-1217-105270-1: Verify which branch produced a fallback

- claim: When several failure paths share an outcome, test that the intended input reached its decision point.
- type: strategy
- scope/when: designing negative tests for CLI prompts, release evidence or other workflows with a fallback
- trigger: A negative test checks only an absent effect, a nonzero exit or a generic fallback such as full verification.
- action: Inject an unrelated failure immediately before the intended decision. The test should detect that failure. Assert the relevant request, decision reason or persisted result alongside the final outcome. Keep a positive control with the same prerequisites.
- evidence.facts: In tests/test_ci_policy.py, all 20 cases for untrusted runs, incomplete jobs and API errors still passed after reference() was forced to fail before the first API request. An isolated version checking calls and reasons passed the original cases and failed all 20 with that fault. In tests/test_init_language.py, an early init exception left five of seven original prompt tests passing. Checking completion and saved language exposed all seven failures.
- evidence.state: Local fault injection against the tests at 4a93a66 on macOS with Python 3.11. The CI policy changes were experimental.
- provenance: automatic distill during CI performance analysis, 2026-12-17, derivation: inferred, confidence: high
- status: candidate
