### P-2026-1220-1054uv-2: Check every outgoing Git ref

- claim: A pre-push check that sees a single revision range can miss other refs in the same push.
- type: pitfall
- scope/when: Adding or changing local verification that must cover all versions sent in a Git push.
- root-cause: The pre-commit 4.5.1 pre-push adapter returns a single range when it finds an eligible update. Git can supply multiple branch and tag updates on the same input stream, and a clean working tree provides no evidence for a different outgoing tip.
- workaround: Use the native pre-push stream for checks with this obligation. Read every update, ignore deletions, resolve annotated tags and verify each distinct outgoing commit from Git objects. Test a valid first target and a stale second one with a staged local repair, then verify that failure left the destination unchanged.
- lesson: Match the validation input to the full set of objects being published. Keep product tests able to run before repository copies are refreshed.
- evidence.facts: The installed pre_commit.commands.hook_impl._pre_push_ns returns from inside its update loop. In tests/test_pre_push.py a local two-tag push checked both tips and rejected the stale one despite a staged fix. The remote retained neither tag.
- evidence.state: Verified with the native hook in internal/pre_push.py on macOS in feature 2026-1220-1054uv. Recheck the adapter when upgrading pre-commit.
- provenance: automatic distill @commit-staged, 2026-12-22, feature 2026-1220-1054uv, derivation: inferred, confidence: high
- status: candidate
