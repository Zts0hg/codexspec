# Implementation Verification

## Scope and execution

All verification is local and offline with respect to publishing. No version bump,
production/TestPyPI upload, tag, GitHub Release, merge, commit or push was performed.

## Evidence

- Initial release tests failed because the internal module did not exist.
- Boundary tests failed before maintainer registration and marketplace validation.
- Release unit/script scenarios passed: 48 tests before the three additional recovery
  checks; the three additional recovery checks passed separately.
- Maintainer/distribution/plugin/package targeted suite: 296 passed, 8 environment-gated
  skips before the final three recovery cases and direct-script regression.
- Full pytest passed inside the pre-commit hook using the destination environment with
  six workers and independent numbered pytest temporary directories.
- Applicable pre-commit hooks passed: Ruff, formatting, file checks, YAML, Markdown,
  ShellCheck, dependency audit and full pytest. Markdown's first run applied formatting;
  the follow-up Markdown run passed. Source-only mypy/bandit and irrelevant hooks had
  no matching files. The first tool-install attempt failed against a configured mirror;
  a process-local official PyPI index allowed normal installation without bypassing hooks.
- `python -m internal.maintainer_doc_skills --check`: passed.
- `python internal/command_template_fragments.py --check-distribution`: passed.
- `uv build --out-dir dist/verification`: built wheel and sdist.
- `CODEXSPEC_DIST_DIR=dist/verification python -m pytest tests/test_package_contents.py
  tests/test_distill_review_packaging.py -q`: 18 passed, including installed-wheel checks.
- `python -m internal.release artifacts dist/verification`: both versioned archives
  validated, with no maintainer resources.
- `mkdocs build --strict -q`: passed.
- `bash -n publish.sh` and `git diff --check`: passed.
- `next-version`: 0.7.31 from current 0.7.30; explicit 2.0.0 returns 2.0.0.

## Scenario coverage

| Scenario | Exercising evidence |
|---|---|
| S01 | test_s01_next_version, test_s01_invalid_version |
| S02 | test_s02_metadata_agreement |
| S03 | test_s03_clean_preflight_is_read_only, test_s03_preflight_refuses_unsafe_state, test_s03_foreign_git_environment_rejected |
| S04 | test_s04_artifact_manifest, test_s04_rejects_invalid_archive_pair, actual built-archive inspection |
| S05 | test_s05_upload_inventory, test_s05_reject_conflicting_remote, test_s05_index_failure_is_not_absence |
| S06 | test_s06_publish_order_and_no_commits |
| S07 | test_s07_non_tag_mode, test_s07_removed_flags_fail_early |
| S08 | test_s08_failed_phase_prevents_tag, test_s08_existing_upload_requires_recovery, test_s08_post_upload_visibility_delay_retains_artifacts, test_s08_source_change_during_build_blocks_upload, test_s08_tag_push_failure_retains_uploaded_artifacts |
| S09 | test_ts001_native_entries_use_existing_renderer_and_source_changes, test_ts002_missing_check_does_not_create_output, test_ts004_public_install_stays_public_only, test_ts004_self_bootstrap_verifies_maintainer_entries |
| S10 | test_s10_marketplace_exposes_exact_public_files, test_marketplace_layout_matches_selected_release |
| S11 | test_built_archives_contain_resolvers_and_all_current_command_templates and test_s034_installed_worktree_runtime_and_templates in test_package_contents.py with CODEXSPEC_DIST_DIR; archive internal-resource exclusion |

## Procedure walk-through

Fresh release: select identity -> notes/version/inventory -> local gates -> guarded
commit/push -> exact version CI -> package/tag -> Release -> marketplace -> installed
package smoke checks. Hook failure retains intended changes and requires fresh staged
analysis. Failed CI blocks upload. Partial upload requires retained matching bytes and
only missing-file upload. Tag-push recovery compares the existing tag and source SHA.
Existing Release and marketplace states are compared before reuse; mismatches stop.
No workflow is distinguished from passing CI, and publication authorization is scoped
to an actual release request.

## Review

The independent full-feature review gate is recorded in the external CodexSpec review
state store, bound to the selected target fingerprint. Final acceptance requires the
validated complete review result and completed applicable maintenance obligations.
The primary and publication-boundaries specialist completed their independent checks;
the initial review identified a documentation maintenance improvement in CLAUDE.md.
