### P-2026-1129-1634js-1: Give nested pytest processes independent temporary directories

- claim: Never put a fixed `--basetemp` in inherited `PYTEST_ADDOPTS` when tests start another pytest process.
- type: pitfall
- scope/when: running suites with nested pytest probes, including the pre-commit environment-isolation tests in `tests/test_precommit_pytest_isolation.py`
- root-cause: The nested runner inherits `PYTEST_ADDOPTS`. Pytest deletes an existing explicit base temporary directory before using it, so a shared fixed path lets a child erase the outer suite's active repositories, indexes and working directories. Concurrent Git tests then fail with missing-directory or stale-analysis errors unrelated to the product code.
- workaround: Pass an explicit `--basetemp` only on the outer pytest command line. For hooks configured through the environment, use a unique external `PYTEST_DEBUG_TEMPROOT` parent and let pytest allocate separate numbered run directories; keep fixed `--basetemp` out of `PYTEST_ADDOPTS`. A retention policy such as `-o tmp_path_retention_policy=failed` can still limit disk usage. Recheck nested-runner tests and then rerun the full gate without changing production code to mask the induced failures.
- lesson: Temporary-path settings inherited by child test runners must isolate each invocation; a path unique to the overall agent session is not necessarily unique to a test process.
- evidence.facts: The first commit-hook run used a fixed base directory in `PYTEST_ADDOPTS` and ended with "6 failed, 2689 passed, 57 skipped" and "getcwd: cannot access parent directories: No such file or directory". The nested-runner regression invokes another pytest through `tests.run_pytest`; the installed pytest implementation removes an existing explicit base directory before creating it again. Moving the explicit base path to the outer command line produced "5 passed in 1.62s" for that module.
- evidence.state: At feature `2026-1129-1634js-remove-quick` on 2026-11-29, the subsequent full commit gate passed using an external `PYTEST_DEBUG_TEMPROOT` with numbered run directories. The guarded helper created commit `7dceb57f6d22cc24a6c70e445569fd2f74818487`; the staged tree was unchanged across the failed and successful attempts.
- provenance: distill @commit-staged, 2026-11-29, source feature 2026-1129-1634js, derivation: inferred, confidence: high
- status: candidate
- consolidation: candidate; cluster: nested-pytest-output-ownership
