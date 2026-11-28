# Verification: Distill Version Management

**Feature**: 2026-1128-1127lt-distill-version-management
**Environment**: macOS, CPython 3.11.13, pytest 9.0.2
**Scope**: Deterministic implementation baseline; the independent final gate is
reported separately under the repository's review-state protocol.

## Full Repository Suite

The complete pytest collection contains 2776 test items plus one collection-time
skip. The exact collection was divided by item position modulo eight into eight
disjoint node-ID lists; their union equals the full collection. The collection-only
skipped file was selected only in partition 0, avoiding duplicate skip counts.
All 97 discovered test files are accounted for. Each partition ran with the normal
repository configuration and these options:

    .venv/bin/python -m pytest -q --tb=short --basetemp <unique-external-directory> -o tmp_path_retention_policy=failed -o cache_dir=<external-cache> <partition-node-ids>

| Partition | Test items | Passed | Skipped | Exit code |
| --- | --- | --- | --- | --- |
| Node positions 0 modulo 8 | 347 | 339 | 9 | 0 |
| Node positions 1 modulo 8 | 347 | 339 | 8 | 0 |
| Node positions 2 modulo 8 | 347 | 340 | 7 | 0 |
| Node positions 3 modulo 8 | 347 | 340 | 7 | 0 |
| Node positions 4 modulo 8 | 347 | 340 | 7 | 0 |
| Node positions 5 modulo 8 | 347 | 340 | 7 | 0 |
| Node positions 6 modulo 8 | 347 | 340 | 7 | 0 |
| Node positions 7 modulo 8 | 347 | 339 | 8 | 0 |
| Total | 2776 + one collection skip | 2717 | 60 | 0 |

Skips are existing platform/optional-tool conditions, including unavailable
PowerShell and optional packaging dependencies. This does not claim Windows
execution or remote CI completion. The new feature suites contain 73 passing
tests, including index-only staged additions/rename destinations, native index
locking, checkpoint-bound delegated handoff, resolved directory containment and
ordinary/delegated interruption recovery. Further coverage checks same-path staged
deletions before/after preparation and read-only replay after later caller staging,
including completion-report loss before/after index publication. The directory-redirection tests model Windows junction classification with actual
external-fixture IO for profile paths and transaction preparation/save/cleanup;
they are not native Windows execution. The affected failures were observed before their corrections.
Publication also revalidates the native index lock's file identity. A reproduced
replacement after the writer handle closes but before publication retains the
original index and the other writer's lock, then recovers the already-created
commit after that writer releases its lock. This injection reaches the intended
assertions under both POSIX and modeled Windows open-file rules. The Windows
model reproduces the documented deletion restriction; it is not native Windows
execution. The regression asserts unrelated partial staging and no duplicate commit.
Earlier targeted commit/workflow regressions also passed (105 tests).

The collection plan, eight full command outputs and review probes are retained
with the external target-bound review records. The earlier pre-review baseline
also completed successfully (2681 passed, 60 skipped); the table above is the
full rerun after the verified boundary repairs.

An earlier full-suite attempt exhausted available storage and produced explicit
Errno 28 fixture/Git errors. Only proven session-owned synthetic test repositories
were removed after stopping their workers. Two affected cases passed on rerun
without a source change for that storage failure; the full results above are
the subsequent completed run with bounded temporary-directory retention.

Test-created checkpoints, including isolated CLI/standalone calls, use a private
fixture directory under pytest's temporary tree. Parent tempfile configuration and
child TMPDIR/TEMP/TMP agree. Pytest owns their configured cleanup/retention, without
sweeping pre-existing OS-temp directories or changing production cleanup behavior.

## Additional Checks

| Command | Outcome |
| --- | --- |
| uv tool run --from ruff==0.9.10 ruff check --no-cache on source, new tests and delivered runtime copies | Exit 0 |
| uv tool run --from ruff==0.9.10 ruff format --check --no-cache on source, new tests and delivered runtime copies | Exit 0; 41 files formatted |
| uv tool run --from mypy==1.15.0 --with types-PyYAML mypy src/ --ignore-missing-imports --python-version=3.11 --no-strict-optional (external cache) | Exit 0; 37 source files |
| uv tool run --from 'bandit[toml]==1.8.0' bandit -c pyproject.toml -r src/ | Exit 0; no configured-rule issues |
| uv tool run pip-audit --ignore-vuln CVE-2026-4539 | Latest run exit 0; earlier transient TLS failure and unchanged successful retry retained |
| .venv/bin/python internal/command_template_fragments.py --check-distribution | Exit 0 |
| .venv/bin/python -m internal.maintainer_doc_skills --check | Exit 0; no stale entries |
| npx --yes markdownlint-cli@0.42.0 on this feature's Markdown and the four changed command sources | Exit 0 |
| git diff --check | Exit 0 |

The complete distribution templates were rendered from internal sources and
the selected checkout was refreshed through its normal installer. Installed
runtime copies match the authored standalone source. Python formatting follows
the repository's pre-commit-pinned Ruff 0.9.10. The formatting-only operation preserved parsed ASTs for all four authored files;
the native lock publication guard has separate behavioral regression evidence.
Derived runtime files were refreshed through the normal installer rather than
independently edited. Raw before/after
format checks and AST equality evidence are retained with the external review.
The configured online audit's initial TLS EOF and unchanged successful retry are
both retained; no remote CI execution is asserted.

## Scenario-to-Test Self-Check

Paths below are relative to tests/. Each listed test asserts the scenario outcome.

| Scenario | Implemented evidence |
| --- | --- |
| S001 | test_distill_commits.py::test_owned_new_record_commit_and_partial_unrelated_staging |
| S002 | test_distill_commits.py::test_update_and_deletion |
| S003 | test_distill_commits.py::test_no_change_and_cleanup |
| S004 | test_distill_commits.py::test_preexisting_manual_changes_are_not_adopted; test_untouched_manual_record_is_excluded_from_automatic_commit; test_preexisting_mode_change_is_not_adopted; test_staged_record_missing_from_worktree_is_caller_owned |
| S005 | test_distill_commits.py::test_owned_new_record_commit_and_partial_unrelated_staging |
| S006 | test_distill_commits.py::test_stale_capture_rejected_without_losing_content; test_distill_holds_native_index_lock_through_finalization; test_busy_native_index_lock_is_retained_without_mutation; test_replaced_index_lock_preserves_foreign_bytes_and_recovers; test_caller_staged_deletion_is_never_an_absent_preparation_default; test_delegated_capture_rejects_later_staged_deletion |
| S007 | test_distill_commits.py::test_invalid_capture_paths; test_linked_owned_files_are_rejected; test_pending_merge_rejected; test_case_alias_cannot_stage_manual_content; test_transaction_rejects_foreign_workspace_and_linked_metadata; test_resolved_profile_boundary_rejects_directory_redirect; test_redirected_transaction_cannot_modify_another_capture |
| S008 | test_distill_commits.py::test_owned_new_record_commit_and_partial_unrelated_staging; test_message_hook_edits_preserve_capture_recovery |
| S009 | test_distill_commits.py::test_owned_new_record_commit_and_partial_unrelated_staging |
| S010 | test_distill_commits.py::test_formatting_hook_recovery_requires_fresh_analysis |
| S011 | test_distill_commits.py::test_permanent_hook_failure_preserves_records_and_staging; test_retry_limit_preserves_records_and_original_commit |
| S012 | test_distill_commits.py::test_prepared_input_tampering_is_rejected |
| S013 | test_distill_commits.py::test_completed_request_is_idempotent; test_completed_commit_repairs_interrupted_index_publication; test_replaced_index_lock_preserves_foreign_bytes_and_recovers; test_delegated_capture_recovers_commit_before_index_publication; test_completed_replay_preserves_later_caller_staging; test_unreported_publication_preserves_later_staged_revert; test_index_publication_recovery_requires_unchanged_original_file; test_delegated_report_recovery_preserves_later_staged_revert; test_message_hook_edits_preserve_capture_recovery; test_hook_adjusted_replay_rejects_different_submitted_message |
| S014 | test_distill_commits.py::test_no_change_and_cleanup; test_redirected_transaction_cannot_modify_another_capture |
| S015 | test_distill_commits.py::test_distill_actions_share_standalone_and_cli_protocol |
| S016 | test_distill_commit_templates.py::test_manual_control_and_automatic_origin |
| S017 | test_distill_commit_templates.py::test_manual_control_and_automatic_origin |
| S018 | test_distill_commit_templates.py::test_bounded_recovery_is_scoped_and_nonblocking; test_distill_commits.py::test_retry_limit_preserves_records_and_original_commit |
| S019 | test_distill_commit_templates.py::test_knowledge_submission_uses_preview_and_preserves_original_commit; test_distill_commits.py::test_completed_request_is_idempotent |
| S020 | test_distill_commits.py::test_delegated_knowledge_uses_existing_owner_finalization; test_delegated_capture_retains_original_binding; test_delegated_capture_recovers_commit_before_index_publication; test_delegated_capture_rejects_later_staged_deletion; test_delegated_report_recovery_preserves_later_staged_revert; test_delegated_message_hook_recovers_unpublished_index; test_distill_commit_templates.py::test_delegated_ownership_stays_with_auto_dev |
| S021 | test_distill_commit_templates.py::test_no_publication_and_pr_description_unchanged; local repository commit tests without a remote |
| S022 | test_distill_commits.py::test_distill_actions_share_standalone_and_cli_protocol; test_commit_runtime_distribution.py::test_tracked_runtime_copies_match |
| S023 | test_distill_commit_templates.py; commands/test_installer.py::TestDerivedCopySyncInvariant; distribution consistency check |

No enumerated scenario lacks asserting evidence. The Agent-executed invocation
and recovery instructions use contract tests plus the deterministic runtime tests;
this does not claim an external live Codex/Claude benchmark.

## Local Knowledge Submission and Repository State

Ambient distill captured the verified storage-recovery lesson as a candidate
profile record. Its owned-only prepared index was analyzed with commit-staged -p.
The guarded commit then encountered an existing pre-commit environment-installation
error: nodeenv could not parse the selected Node prerelease version. The knowledge
record remains available and staged; the failed submission did not change the
business implementation or block verification. The global hook configuration was
left as configured.

The business implementation has not been committed or pushed by this workflow.
Final feature readiness still requires the independent, complete-feature review
gate; task checkmarks establish implementation/baseline readiness, not that gate's
verdict. Raw verification logs accompany the external review records specified
by .codexspec/review-code/change-review.md.
