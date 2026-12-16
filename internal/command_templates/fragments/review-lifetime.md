Keep disposable verification data separate from evidence. This protocol governs
external resources only. The project tree, review inputs and result schemas keep
their existing boundaries.

1. For each valid round, **before baseline access**, the outermost coordinator
   reserves a private area. This is `implement-tasks` for each complete,
   incremental or retried workflow review, and `review-code` for a standalone
   defect review or audit. Use the selected checkout as the working directory.
   Invoke `python3 -I -S "<absolute helper>" begin` with UTF-8 JSON on stdin,
   `{"feature":"<full feature directory name>"}` when verified, otherwise `{}`.
   Use Python 3.11+ (Windows can use `py -3.11`). Verify the real, unshared file
   at `.codexspec/scripts/cleanup-helper.py` or, for plugin invocations, the
   host-resolved `${CLAUDE_PLUGIN_ROOT}/.claude/commands/codexspec/cleanup-helper.py`.
   Reject links and redirects. No package installation is needed.
2. Keep the private `token` out of messages, logs, mirrors and reviewer inputs.
   Save it with the matching `round` for the coordinator's own `finish` call.
   Preserve the helper's ownership marker inside `work`. Create mirrors in
   subdirectories. Pass only the absolute `work` directory to the nested
   coordinator as invocation context, separate from command arguments. A nested
   coordinator uses that reservation and returns control to its caller. Never
   finish another caller's round. Place only exclusive, regenerable copies
   (mirrors, dependencies and temporary build outputs) under `work`. Preserve
   results, logs, receipts, obligations and ledgers independently outside it.
3. Wait for **every consumer** including tools, background jobs and reviewers
   to exit. Verify evidence independently and complete the handoff. In a
   workflow, the caller must finish validating, reading and archiving the
   result and preserving follow-ups and reproduction evidence. Standalone,
   verify the complete deliverable can be returned without the copy. Only then
   invoke `finish` on the same helper with private stdin
   `{"round":"<round>","token":"<secret>","consumers_done":true,"evidence_saved":true,"accepted":true}`.
   Do this after **each** accepted handoff, including a defect finding, before
   starting another round. Acceptance describes handoff, independent of verdict.
4. Keep live rounds active. For a stopped round that must be retained, use
   `finish` with only `round`, `token` and `hold` set to `reproduction`,
   `interrupted`, `requested` or `uncertain`. A lost token or incomplete handoff
   never authorizes release. Report retention, errors, residual location and
   measured directory bytes separately from review outputs. Never change a
   verdict, skip verification or erase other rounds to recover space.
5. If the helper or prerequisites are unavailable, disclose the missing lifetime
   protection. Keep all existing review prerequisites, isolation and evidence
   rules. Use an independent safe external area if needed and retain it for
   inspection. Never improvise deletion. If a required check cannot run, apply
   the existing incomplete-coverage rules.
