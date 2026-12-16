### P-2026-1214-0053m7-16: Leave room for Git below Windows test directories

- claim: Start deeply nested Git fixtures under a short temporary root on Windows and keep the complete directory layout under test.
- type: pitfall
- scope/when: Native Git init or clone fails during Windows fixture setup in tests that include long names, content hashes or nested worktrees.
- root-cause: The pytest worker and test directory prefix can consume over 110 characters before any project path is added. Git needs additional space for its own files under the destination. A fixture can therefore fail before the intended assertion runs, even after enabling core.longpaths.
- workaround: Give each worker a private temporary root under RUNNER_TEMP or the system temporary directory and each test a unique short child. Keep fixtures outside Git checkouts as described in [[P-2026-1009-2311d1-1]]. Release the parent after test teardown. Preserve real Git operations, full hashes and assertions. Keep intentional long-path tests at their specified lengths.
- lesson: Compare the actual destination and the generated test prefix when a platform fails before exercising the behavior under test. Verify the change with both native Windows jobs.
- evidence.facts: [CI run 49778349109](https://github.com/Zts0hg/codexspec/actions/runs/49778349109) showed the same seven Git setup failures on Windows Python 3.11 and 3.12 at b052f6a. Destination arguments ranged from 220 to 280 characters. Commit fbd7fd6 shortened the fixture root in tests/test_cleanup_runtime.py and removed the temporary Git configuration override. Both Windows jobs passed in [CI run 49790468310](https://github.com/Zts0hg/codexspec/actions/runs/49790468310).
- evidence.state: Verified on feature 2026-1214-0053m7. The observed destination lengths describe the failing fixtures and do not establish a universal maximum.
- provenance: distill during PR verification, 2026-12-16, derivation: inferred, confidence: high
- status: candidate
