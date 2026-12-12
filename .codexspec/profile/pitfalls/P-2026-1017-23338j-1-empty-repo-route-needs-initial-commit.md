### P-2026-1017-23338j-1: Worktree routing needs an initial Git commit

- claim: Create the authorized initial commit before asking CodexSpec to route work into a worktree in a newly initialized repository.
- type: pitfall
- scope/when: bootstrapping a new CodexSpec Git repository with ordinary worktree isolation enabled
- root-cause: an unborn `main` branch is not a Git ref. CodexSpec's default-branch resolver checks `refs/heads/main`, `refs/heads/master`, or an existing `init.defaultBranch` ref with `git show-ref`; a branch name configured without a commit does not satisfy that check.
- workaround: after `codexspec init`, inspect and stage only the authorized bootstrap files, make the first commit through the project's guarded commit-message workflow in the initialized checkout, then retry `codexspec _worktree-helper route` or create the first feature. Do not disable isolation or write feature artifacts on the protected main checkout as a fallback.
- lesson: a branch's configured name and an existing commit-backed branch ref are different prerequisites; verify the ref before starting a routed workflow in a fresh repository.
- evidence.facts: In both new example repositories, the first `codexspec _worktree-helper route` returned `default_branch_not_found` before any commit; routing succeeded after their initial commits (`5b44c9884cce236b0b0d19db08ba2a07d12c5d04` and `7d2cd7a0db8fbfbd8fbdc726b48069331f06bb5b`). `src/codexspec/automation.py::_local_default_branch` requires `git show-ref --verify --quiet refs/heads/<candidate>` to succeed before returning a local default branch.
- evidence.state: observed while bootstrapping the Todo List and bookkeeping example repositories on 2026-10-18 with CodexSpec 0.7.25; both later routed feature worktrees successfully. This records current helper behavior, not a claim that the user-facing behavior should remain unchanged.
- provenance: distill during feature 2026-1017-23338j on 2026-10-18, derivation: inferred, confidence: high
- status: candidate
