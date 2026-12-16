### S-2026-1217-02022x-1: Measure parameterized tests as a group

- claim: Rank both individual pytest cases and the cumulative cost of each parameterized function before selecting a performance experiment.
- type: strategy
- scope/when: diagnosing CI time growth across features that use parameterized CLI or Git integration tests
- trigger: A suite grows substantially while the longest individual tests account for little of the total time.
- action: Read all testcase durations from the same job's full JUnit XML. Group by class and function before the parameter suffix, keeping the original case identities and outcomes. Compare case counts and sums across revisions on the same platform. Compare worker time separately from elapsed job time. Trace setup, application calls and nested processes for a representative group. Change one setup step in isolation, retain private writable state and the original assertions, and reverse the trial order before drawing conclusions.
- evidence.facts: In [Windows Python 3.11](https://github.com/Zts0hg/codexspec/actions/runs/49821051943/job/153503332131), the 40 longest JUnit cases accounted for 661 of 9,724 cumulative seconds. The 56 cases of test_s15b_language_respects_a_key_without_a_value_indicator alone used 375 seconds, with each below 9 seconds. In two local macOS trials, restoring initial installed file bytes and modes in fresh test repositories reduced observed Git launches from 1,037 to 377 per group. All 56 cases passed in both orders with both setups.
- evidence.state: Observed at 2449fd1 on 2026-12-17. The fixture experiment covers the language cases only. It establishes neither Windows speedup nor equivalence for tests of installation itself.
- provenance: automatic distill during CI diagnosis, 2026-12-17, derivation: inferred, confidence: high
- status: candidate
