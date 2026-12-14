### P-2026-1214-0053m7-11: Nested checkouts have independent indexes

- claim: A project-level Git check can miss local changes to a destination managed by a nested checkout.
- type: pitfall
- scope/when: generating, refreshing or retiring files below a project root, including paths that no longer exist
- root-cause: Git selects a worktree from its starting directory. The enclosing project may have no index entry for a nested file even while another index records the file, a staged deletion or a mode change. Conversely, an intervening empty Git repository can hide a file still tracked by an outer checkout.
- workaround: Start from each verified destination and walk its parents, including missing directories, through all enclosing checkouts. A caller can supply an already nested project or command directory. An additional enclosing checkout that knows only the submodule or has no record of the path does not own the file. Check relevant indexes using paths relative to each worktree. Consult the index and staged diff for absent files, and compare the committed blob, index and effective conversion and mode policies for existing files. Decline uncertain ownership.
- lesson: A digest of current bytes cannot reveal staged changes. Include a control where the working bytes match the installation record but differ from the index.
- evidence.facts: In temporary Git repositories with and without an outer checkout, non-forced installation recreated missing tracked files. An existing helper with its recorded bytes also passed despite a different staged blob. Regressions in `tests/test_cleanup_workflow.py` exercise both states and clean conversions. Adding an empty nested repository after a deletion also reproduced silent restoration of commands or helpers in four installation layouts.
- evidence.state: Reproduced and verified in `test_s15b_nested_repository_owns_deletions`, `test_s15b_nested_existing_helper_checks_its_own_index`, `test_s15b_enclosing_repository_behind_nested_installation` and `test_s15b_recorded_helper_checks_additional_enclosing_owner` on macOS.
- provenance: distill @implement-tasks, 2026-12-15; derivation: inferred; confidence: high
- status: candidate
