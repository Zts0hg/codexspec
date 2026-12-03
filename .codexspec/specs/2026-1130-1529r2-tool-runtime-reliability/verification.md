# Verification: Tool Runtime Reliability

## Scope and State

Seven repair categories are implemented in the selected feature worktree.
Final user confirmation is recorded in requirements.md on 2026-12-02.
This report records completed deterministic checks and distinguishes macOS-native
PowerShell execution from Windows-only cases. Complete-feature acceptance is
recorded separately by the isolated review gate described below.

## Completed Checks

| Check | Outcome |
|---|---|
| Creation, staged-runtime and installed-entry targeted regressions | 16 passed |
| New and existing Bash review resolver contracts | 35 passed |
| Additional collision/concurrency/name and failed-read cases | 5 passed |
| Prescribed semantic diffs and non-Git onboard route | 9 passed; both hosts × 3 policies × 5 diff commands exercised |
| Expanded selector/policy matrix and semantic-route suite | 24 passed, 15 PowerShell cases skipped |
| Optional checklist context and required-task callers | 2 passed |
| Prepared-tree unowned gitlink rejection | 1 passed |
| Historical deleted object types versus later index | Both Bash and native PowerShell passed in the supplementary run |
| Command retirement integration recheck | 46 passed |
| Ruff, Ruff format, mypy, bandit | Passed via repository pre-commit hooks |
| Whitespace, EOF, YAML, large-file, merge-conflict and debug-statement hooks | Passed; EOF hook first repaired extra final blank lines, then passed |
| Markdownlint and ShellCheck | Passed via repository pre-commit hooks |
| pip-audit | Passed via repository pre-commit hook |
| Command --check-distribution and maintainer skills --check | Passed |
| uv build --out-dir .venv/reliability-dist | Wheel and sdist built successfully |
| Initial full pytest baseline with CODEXSPEC_DIST_DIR, before resolver follow-up repairs | 2883 passed, 95 skipped; exit 0; 1339.94 seconds |
| Native PowerShell supplementary suite, semantic commands and historical deletion checks | 78 passed, 39 skipped; exit 0; 215.52 seconds |
| Post-review resolver regression suite after current-material/ref-read fixes | 111 passed, 2 skipped; exit 0; 230.95 seconds |
| Final PowerShell test harness Ruff and format hooks | Passed |
| Independent full suite after resolver repairs | 2934 passed, 51 skipped; exit 0; 1141.72 seconds; /tmp/runtime-primary-full.log |
| Rebuilt package checks after resolver repairs | 18 passed; exit 0; .venv/reliability-package-after-fix.log |
| Windows CI report acceptance logic on local PowerShell | Six controls passed: one passing test accepted; skipped/failed/error/zero/multiple cases rejected. This validates the report gate, not Windows junction behavior. |

The first full-suite preparation run was interrupted when further source/test
refinement was needed and is not a full-suite result. The initial completed
baseline preceded the resolver follow-up repairs recorded in issues.md. The
independent full suite and rebuilt package checks above cover those repairs.
Different skip counts reflect runtime availability and package-test setup; none
establishes native Windows coverage.
The supplementary run executes all tests/scripts/powershell tests,
test_runtime_reliability_powershell.py, test_runtime_reliability_templates.py and
test_runtime_reliability_historical_deletions.py against the same production
source. The creation test harness was corrected to propagate native Git exit
codes and assert that its injected checkout failure was actually reached.

## Scenario-to-Test Self-Check

Function names below refer to repository test files. The primary new suites are
tests/test_runtime_reliability_feature_creation.py (creation),
test_runtime_reliability_installation.py (installation),
test_runtime_reliability_review_context.py (inventory),
test_runtime_reliability_commit_staged_helper.py (commit runtime), and
test_runtime_reliability_templates.py (semantic inputs/prerequisites).

| Scenario | Test evidence |
|---|---|
| T01-S1 | test_new_identity_creates_requirements_and_branch; PowerShell case new |
| T01-S2 | test_existing_identity_preserves_confirmed_requirements; test_existing_empty_directory_is_still_a_conflict |
| T01-S3 | test_existing_branch_without_directory_is_rejected_before_writes |
| T01-S4 | test_failed_branch_creation_cannot_report_success_or_write_requirements; PowerShell checkout-failure case |
| T01-S5 | test_linked_feature_directory_does_not_write_outside; test_linked_specs_parent_is_rejected; PowerShell linked-parent case |
| T01-S6 | test_concurrent_same_identity_has_one_owner; PowerShell concurrent case; test_s013_interrupted_creation_resumes_owned_state and test_s020_resume_interrupted_creation_by_returned_identity |
| T01-S7 | test_same_short_name_with_distinct_generated_id |
| T02-S1 | test_installed_entry_permissions_and_real_invocations[False] |
| T02-S2 | test_installed_entry_permissions_and_real_invocations[True] |
| T02-S3 | Installed-entry direct subprocess invocations; test_documented_prerequisite_entry_resolves_json; test_s614_documented_entry_is_executable |
| T02-S4 | test_installed_wheel_initializes_and_runs_offline_review, including source bytes, executable permissions and direct execution |
| T03-S1 | Existing Bash/PowerShell default/committed/uncommitted target contracts; test_s601_exact_paths_rename_and_all_uncommitted_segments |
| T03-S2 | test_s602_corrupt_alternate_index_fails_closed; test_s603_every_inventory_producer_failure_is_rejected |
| T03-S3 | test_s604_completeness_probe_failures_are_rejected; test_required_selected_object_reads_fail_closed; test_failed_current_content_read_is_structured |
| T03-S4 | test_submodule_inventory_selector_policies: 3 policy locations × staged/default/committed/root/merge, per runtime |
| T03-S5 | test_s601_exact_paths_rename_and_all_uncommitted_segments; test_s607_all_json_control_characters_round_trip |
| T03-S6 | test_s609_local_slash_baselines_preserve_committed_scope; test_s611_configured_slash_remote_and_tracking_baselines |
| T03-S7 | test_s612_branch_baselines_are_not_shadowed_by_tags |
| T03-S8 | test_s608_commit_objects_ignore_excluded_current_state; test_deleted_historical_types_ignore_later_index; gitlink selector/policy matrix |
| T03-S9 | test_s613_worktree_type_replacements_use_current_material; test_current_gitlink_replacements_use_current_material |
| T03-S10 | test_s610_empty_options_and_oversized_parent_are_structured_errors; existing root/merge-parent contracts |
| T03-S12 | test_required_branch_identity_reads_fail_closed |
| T03-S11 | Existing repository_snapshot preservation assertions; original-index byte check in corrupt-index case; temporary-file cleanup in failed-producer case |
| T04-S1 | test_gitlink_update_ignores_presentation_policies; test_gitlink_addition_and_deletion_are_content |
| T04-S2 | test_contentful_merge_uses_analyzed_message_and_finishes |
| T04-S3 | test_history_only_merge_retains_default_message; test_empty_index_and_ordinary_file_keep_existing_semantics |
| T04-S4 | test_diff_read_failure_does_not_authorize_snapshot |
| T04-S5 | test_alternate_index_preserves_original_staging; existing staged/merge hook, drift and recovery tests |
| T04-S6 | test_prepared_tree_rejects_hidden_unowned_gitlink; test_commit_runtime_distribution.py |
| T05-S1 | test_prescribed_semantic_reads_include_gitlinks and selected alternate-index runtime tests |
| T05-S2 | Prescribed PR/release commands in test_prescribed_semantic_reads_include_gitlinks |
| T05-S3 | Both generated hosts, original index and config byte assertions in the same test |
| T06-S1 | test_checklist_optional_plan_and_required_task_callers; source instructions require selected spec.md |
| T06-S2 | Same optional-context test and source/generated path-only contracts including absent AVAILABLE_DOCS |
| T06-S3 | test_onboard_routing_non_git_policy with absent/true/false setting |
| T06-S4 | Routing no-write assertions and test_onboard_template.py initialization/scaffold/scan/no-staging contracts |

tests/test_runtime_reliability_powershell.py reuses the applicable inventory
behavior cases when PowerShell is present. Bash-specific temporary transport and
grep injection cases are explicitly inapplicable to its .NET transport. Windows
uses its platform suite plus shared selector-policy checks and native creation
cases. Skipped cases are not counted as native successes.

## Native Platform Evidence and Limits

PowerShell 7.4.6 runs locally through the official PowerShell NuGet package and
.NET 8.0.11 runtime under this worktree's ignored .venv directory. The runtime
wrapper changes only worktree-local cache/configuration paths. No system runtime
installation was needed. The supplementary run completed with 78 passed and
39 skipped; both formerly failing creation-fixture scenarios passed.

The 39 skips comprise Windows-only legacy/platform cases and two Bash-specific
transport injections that do not apply to the PowerShell implementation.
Windows junction and Windows-native execution are not claimed. The full suite's
95 skips were collected before the local PowerShell runtime became available;
applicable native cases were then executed in the supplementary run. See issues.md.

## Final Gate

The complete-feature review must use a newly computed fingerprint after the
resolver fixes; the previous review fingerprint is obsolete. Its records belong
outside the repository under the repository common-Git-directory cache. Acceptance
requires a schema-validated complete PASS for the current fingerprint, completed
primary and independent specialist review, complete requirements/scenario
coverage, and no unresolved mandatory obligation. This verification report alone
does not establish that verdict.

## GitHub Actions Verification Plan and Result Locations

The approved verification path uses the existing Linux/macOS/Windows and Python
3.11/3.12 CI matrix. Each Windows job additionally runs actual junction tests for
in-place creation, delegated worktree storage and delegated artifact storage,
and checks its JUnit report for exactly three executed, passing cases.
A skipped test fails this mandatory check. The job logs the OS/runtime and tested
Git revision and uploads the JUnit report even when the job fails.

[Issue #87](https://github.com/Zts0hg/codexspec/issues/87) was created before the
linked draft PR. This document records preparation before the first push;
remote results are recorded in that PR and the external review store. Record
the PR head, actual tested revision, workflow run and native test results before
claiming Windows coverage or a final review PASS. The existing PR workflow tests
GitHub's prospective merge revision by default.

The user authorized feature-branch commits/pushes and the Issue/draft PR needed
for this validation on 2026-12-03. Merge and release are outside that approval.
