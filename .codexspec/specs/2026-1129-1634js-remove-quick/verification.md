# Verification: Supported Workflow Entries

## Environment and scope

Validation runs in the selected feature worktree on macOS arm64 with Python 3.11.13
and pytest 9.0.2. Production changes are frozen for the full-suite run. No release,
merge, push, or implementation commit is performed.

## Current deterministic checks

Production code is frozen after the general ownership-record preflight change. The
validation below supersedes the earlier command-specific implementation baseline.

| Check | Result / evidence |
|---|---|
| Installation/inventory/CLI regression group | 269 passed; remove-quick-generic-focused-second.log |
| Ownership-record and upgrade regressions | 92 passed; remove-quick-ownership-green.log |
| Current affected modules after fixture corrections | 85 passed; remove-quick-final-affected.log |
| Protocol-1 pre-change caller | Passed; test_s09_previous_caller_retires_recorded_entries and remove-quick-recorded-caller-probe.log |
| Full-suite run | 2748 passed, 59 skipped, 14 fixture failures; remove-quick-generic-full-final.log |
| Current collection | 2824 tests; remove-quick-generic-collection.log |
| Ruff lint and format | Passed for src and tests; 157 files formatted consistently |
| Pre-commit mypy / changed-source bandit | Passed; remove-quick-generic-mypy.log / remove-quick-generic-bandit.log |
| Fragment distribution / maintainer checks | Passed; remove-quick-generic-distribution.log / remove-quick-generic-maintainer.log |
| Wheel and sdist | Built successfully; 27 command templates each; internal tools excluded |
| Git whitespace checks | Passed |

Logs named above are retained under /private/tmp. The full run collected 2821 tests
and completed in 860.92 seconds. Its 14 failures were thirteen scan tests using a
no-inventory fixture and one init safety test without the required inventory. Test
fixtures now supply recorded ownership; missing inventory is tested separately as
a no-write refusal. All 14 failing identities pass in the complete affected-module
rerun (85 tests), which also includes three tests added after full-suite collection.
No production code changed during the full run or those fixture corrections. Thus
current coverage accounts for **2765 passing and 59 skipped cases**; this is combined
full-suite and correction evidence, not a claim that the original full invocation
returned success. The earlier interrupted run (1440 passes, 7 skips) is not used as
completion evidence.

An actual pre-change planner fixture is retained at
`tests/fixtures/installation_upgrade_v1.py`, pinned to source commit
`cd61c9f712e6f01c57ce288bbc048b77d5c58d28`. Its protocol-1 regression uses recorded
arbitrary obsolete entries and current rendered output. An independent probe also
covers the removed command's two concrete entry paths. No worker protocol or CLI
upgrade prerequisite is introduced.

## Task scenario self-check

All listed tests assert the required outcome. Unqualified test names are in
`tests/test_command_retirement.py`.

| Scenario | Current covering evidence |
|---|---|
| S01 | test_s01_s11_recorded_selected_entries; test_s01_init_records_complete_reconciliation |
| S02 | test_s02_absent_entries_need_no_git; test_s02_absent_recorded_entries_need_no_git |
| S03 | test_s03_s04_preserve_local_content: staged, unstaged, assume and skip cases |
| S04 | Same test: untracked/ignored; test_s04_non_git_preserved |
| S05 | test_s05_unsafe_paths_preserved; test_s05_reparse_point_refused |
| S06 | test_s06_extra_skill_files_survive |
| S07 | test_s07_changes_after_preparation |
| S08 | test_s08_combined_init_refuses_before_writes; test_s08_declining_claude_update_preserves_entry |
| S09 | test_s09_scan_retirement; test_s09_previous_caller_retires_recorded_entries |
| S10 | test_s10_scan_refuses_entire_project |
| S11 | S01 selections; test_s11_direct_installers_retire; test_s11_direct_installers_preserve_edits |
| S12 | test_s12_fresh_supported_inventory for Claude, Codex and both |
| S13 | tests/commands/test_installer.py inventory/counts; tests/test_cli.py command lists |
| S14 | tests/test_config_auto_next.py; tests/test_sdd_workflow_templates.py; tests/test_worktrees_template.py; tests/test_specs_context.py |
| S15 | test_s15_existing_metadata_failure_is_no_write; tests/test_scan_cli.py::test_missing_inventory_skips_project_and_continues |
| S16 | test_s16_manifest_changed_after_preparation; test_s16_modified_ownership_record_refuses_before_deletion |
| S17 | test_s17_unrecorded_custom_entry_survives; tests/test_planning_command_rename.py::test_cli_update_retires_only_selected_integrations |
| S18 | test_s18_init_failure_does_not_publish_success; tests/test_installation_metadata.py nonforce and incomplete-install tests |

General reconciliation tests first reproduced 28 failures against the named-path
implementation. The ownership-record regression then reproduced three failures for
staged, unstaged and untracked metadata: deletion preflight had checked candidates
but not the record authorizing their ownership. The shared preflight now inspects
that record even for a deletion-only plan, without rewriting it.

Supported-installation fixtures replace prior no-inventory migration expectations.
Unrecorded custom entries and additional skill files remain untouched. A partial
integration refresh retains the prior inventory and reports incomplete installation
when unselected recorded files prevent publishing a complete target record. Existing
EOL-policy, linked-path, index-state and same-version repair cases remain covered.

Current templates and installed forms retain the earlier successful normal-init
regeneration. No additional template/content generation change is introduced by the
reconciliation revision. Configuration, constitution, historical specifications and
existing release records remain unchanged. The documentation checks below remain
applicable to unchanged documentation bytes.

## Documentation evidence

The changed sections remove one obsolete workflow and update the supported command
count. Assessment covers the affected sections, surrounding flow, fixed anchors,
command tables and language navigation. It does not certify unrelated prose throughout
all README files. Retained translated sentences preserve their existing natural
expression; no replacement explanation or new small-change routing text is added.

| Language | README target | Site target prefix | Changed-section fidelity / expression | Mechanical result |
|---|---|---|---|---|
| zh | README.zh-CN.md | docs/zh/ | Aligned / retained natural wording | Site pass; README baseline issues |
| ja | README.ja.md | docs/ja/ | Aligned / retained natural wording | Site pass; README baseline issues |
| ko | README.ko.md | docs/ko/ | Aligned / retained natural wording | Site pass; README baseline issues |
| es | README.es.md | docs/es/ | Aligned / retained natural wording | Site pass; README baseline issues |
| fr | README.fr.md | docs/fr/ | Aligned / retained natural wording | Site pass; README baseline issues |
| de | README.de.md | docs/de/ | Aligned / retained natural wording | Site pass; README baseline issues |
| pt-BR | README.pt-BR.md | docs/pt-BR/ | Aligned / retained natural wording | Site pass; README baseline issues |

Site selections are getting-started/quick-start.md, user-guide/workflow.md,
user-guide/commands.md, and development/scripts-architecture.md beneath each prefix.
The `workflow-automation` anchors are preserved in all 16 affected workflow/start
pages, and rendered-page checks confirm that the unrelated destination remains.
All four site selections pass the mechanical verifier for seven language pairs.

`internal.doc_translation verify --readme --lang all` reports 42 errors, six per
language, involving existing heading/code/token/table/link differences. Running the
same checker on an independent archive of baseline
cd61c9f712e6f01c57ce288bbc048b77d5c58d28 produces the identical error list. This is
an existing full-README limitation; it is not reported as a strict translation pass.

Pinned English source hashes:

| Source | SHA-256 |
|---|---|
| README.md | 69b3eba4d949f2099aed9669e03e0c001ad0cf46177712b1b6d17537564cb462 |
| docs/en/getting-started/quick-start.md | 66e2455d42acd6a1736fd026ca8239492fc49473df14a4ae627fe7639a880086 |
| docs/en/user-guide/workflow.md | de72da9b32b9c7b3b8949c02e1a0fb999b159a54de9451d9d4e0c6fc6af41479 |
| docs/en/user-guide/commands.md | 7c7ce36b0d0b4457c0fc920111f9e0d455df856fa6f95092cae060dd2fbc24fd |
| docs/en/development/scripts-architecture.md | 3847bf822f57a6fcbdf213479367ca908d265e3f89203547b9cce3db1e958ecc |

## Platform and review boundaries

Native checks run on macOS. Windows reparse handling is exercised through a focused
stat-attribute simulation; native Windows execution and CI platform jobs are not
claimed. Platform-specific skips are reported by pytest.

The isolated primary review and required filesystem specialist use the external
CodexSpec review store keyed by the repository's common Git directory. Their final
result, inventory, coverage and maintenance companion are retained there. Review
completion is recorded by T05 only after validating those target-bound envelopes.

## Current documentation corrections

The complete review at fingerprint
`sha256:46d8c8de335a468214feee2a4847d7a4b1a30b0c30b0da022e05d24515ba02e4`
identified two current-documentation defects: README.md and docs/en/reference/cli.md
still promised no-inventory migration, and CLAUDE.md retained one count of 28 commands.
The coordinator independently confirmed all three passages. They now describe the
valid-inventory requirement, preservation/reporting on missing or invalid metadata,
and the 27-command inventory. No production code changes accompany this repair.

The seven existing README/CLI translations contain no corresponding scan-migration
section or contrary promise. Their command-removal sections remain as previously
assessed; this does not claim that the pre-existing missing scan translations are
complete. The existing full-README mechanical limitations remain disclosed above.

The five focused documentation assertions now pass. Strict MkDocs, distribution
consistency, wheel/sdist rebuild, and whitespace checks pass; evidence is retained
in /private/tmp/remove-quick-docs-final-*. The isolated complete review additionally
ran 410 passing targeted tests and its filesystem specialist ran 133 passing tests.
Their full target is unchanged except for this subsequent documentation repair and
its verification bookkeeping. Subsequent fresh reviews verified these repairs.

## Final gate status

**PASS** — the final fresh complete review uses fingerprint
`sha256:e88296bb7793d6dc828d82456851216b29feb77ae80ad1613c00df89ba4988d6`.
The isolated primary covers all 171 selected entries and passes 238 independent
tests plus distribution, maintainer, lint, format, Markdown and archive checks.
The independent filesystem specialist also completes all applicable contracts and
passes four compatibility scenarios using the complete pre-change calling package.
Both report zero defects and no maintenance suggestions. The combined schema-v3
result and schema-1 maintenance companion validate; no unresolved follow-up,
mandatory coverage gap, scenario decision or enumerated task scenario remains.

The review sequence preserves the original compatibility FAIL, its scope resolution
by DEC-002, the generic-mechanism incremental PASS, the complete review's two
documentation findings, their verified correction and incremental PASS, and this
final complete PASS. Earlier results are retained without retroactive changes.

The final records are in the external repository review store under
`results/sha256-e88296bb7793d6dc828d82456851216b29feb77ae80ad1613c00df89ba4988d6/complete-review/`.
Only tasks.md, issues.md and this verification record receive completion bookkeeping
after review; implementation, tests, requirements and product documentation remain
identical to the accepted target. The external post-review receipt verifies that
boundary. All tasks are complete. No implementation commit, merge, release or push
is performed. Native Windows and the existing full-README checker limitations above
remain explicitly unclaimed.
