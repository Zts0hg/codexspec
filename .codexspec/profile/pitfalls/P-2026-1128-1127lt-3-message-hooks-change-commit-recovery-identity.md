### P-2026-1128-1127lt-3: Message hooks change commit recovery identity

- claim: Keep the submitted commit request separate from the final hook-modified message when recognizing an already-completed Git operation.
- type: pitfall
- scope/when: Git helpers that support native prepare-commit-msg or commit-msg hooks and recover after commit creation, index publication or response delivery is interrupted
- root-cause: Native message hooks can append trailers or otherwise edit the proposed message. Comparing the completed commit's final message with the original submitted text rejects a legitimate completed operation, preventing safe replay and leaving unfinished index publication unrecovered.
- workaround: Persist the original submitted request before executing Git. Match a replay against that stored request and verify the completed commit's expected parent, tree and branch before reusing it. Keep hook output intact, distinguish completed publication from interrupted publication, and preserve later caller staging. Test both message-hook phases and interruption on each side of publication.
- lesson: An operation's input identity and its transformed output are separate facts; recovery must preserve the authorized transformation while still rejecting a different request.
- evidence.facts: tests/test_distill_commits.py::test_message_hook_edits_preserve_capture_recovery and test_delegated_message_hook_recovers_unpublished_index use real Git hooks adding trailers. Both hook phases reproduced failed replay or unfinished publication before correction and passed afterward; test_hook_adjusted_replay_rejects_different_submitted_message verifies a different request is rejected.
- evidence.state: Outcome-verified in feature 2026-1128-1127lt with ordinary and delegated synthetic Git repositories on macOS, including completed replay and interrupted-publication recovery. Native Windows and remote CI are outside this execution evidence.
- provenance: distill @implement-tasks, 2026-11-28, derivation: inferred, confidence: high
- status: candidate
