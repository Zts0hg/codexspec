### P-2026-1214-0053m7-7: Git reference users can hide in other worktrees

- claim: A repository-wide check for users of a Git ref must include the primary and linked worktrees' root references, private namespaces and effective branch configuration.
- type: pitfall
- scope/when: validating a ref deletion or rename in a repository that may have a bare primary, linked worktrees or a local receiver
- root-cause: The bare entry in `git worktree list --porcelain` omits its HEAD target. A single `git for-each-ref` invocation can see shared refs and the invoking worktree's private refs while missing another worktree's `refs/worktree/` symbolic users. Ordinary enumeration also omits root references such as `ORIG_HEAD`, and a direct branch can depend on an upstream through configuration alone.
- workaround: Check the primary and each verified linked Git directory with its own root symbolic targets and effective `%(upstream)` and `%(symref)` values. Compare actual loose ref identities where different spellings can resolve to one file. Repeat after approval for every affected repository, including the local tracking update and a locally accessible receiver.
- lesson: A branch's own object ID can remain unchanged while another checkout acquires a dependency on its name. See [[P-2026-1214-0053m7-5]] and [[P-2026-1214-0053m7-6]] for the two sides of a named push.
- evidence.facts: In disposable Git repositories a new private symbolic user stayed invisible to the invoking checkout. Deleting the approved local branch, its tracking ref or the receiving branch left that user dangling. Changing a bare primary HEAD after inspection also left the earlier approval usable. Separate fixtures reproduced dangling `ORIG_HEAD` and upstream dependencies at all three sites, including worktree-specific configuration on the client.
- evidence.state: Reproduced locally on macOS. The new tests for bare HEAD and late ref dependencies in tests/test_cleanup_git.py failed before the fix and passed in a 25-case run that included ordinary local and remote deletion.
- provenance: automatic distill during verification of 2026-1214-0053m7-feature-cleanup, 2026-12-14, derivation: inferred, confidence: high
- status: candidate
- consolidation: candidate; cluster: git-symbolic-ref-dependencies
