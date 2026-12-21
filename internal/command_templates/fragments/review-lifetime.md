Keep disposable verification data separate from evidence. This protocol governs
external resources only. The project tree, review inputs and result schemas keep
their existing boundaries.

1. For each valid round, **before baseline access**, the outermost coordinator
   reserves a private area. This is `implement-tasks` for each complete,
   incremental or retried workflow review, and `review-code` for a direct
   defect review or audit. Use the selected checkout as the working directory.
   Invoke `python3 -I -S "<absolute helper>" begin` with UTF-8 JSON on stdin,
   `{"feature":"<full feature directory name>","uses":[]}` for a verified
   feature, otherwise `{"uses":[]}`. For `--audit` always send `{"uses":[]}`
   without a feature.
   Reservations and holds do not block authorized cleanup after a feature merges.
   Never use another feature's cache. Older layouts are for inspection and
   cleanup only. Start new features from repository code, tests and formal
   documents. Reviews without a feature keep their own work separate.
   Use the returned absolute `scope` under `features/<full-feature-name>/` or
   `standalone/` for a review without a feature. Check the resolved feature
   against that scope before use. A direct command can also review a feature.
   Use Python 3.11+ (Windows can use `py -3.11`). Verify the real, unshared file
   at `.codexspec/scripts/cleanup-helper.py` or, for plugin invocations, the
   host-resolved `${CLAUDE_PLUGIN_ROOT}/.claude/commands/codexspec/cleanup-helper.py`.
   Reject links and redirects. No package installation is needed.
2. Keep the private `token` out of messages, logs, mirrors and reviewer inputs.
   Save it with the matching `round` for the coordinator's own `finish` call.
   Preserve the helper's ownership marker inside `work`. Create mirrors in
   subdirectories. Pass the absolute `work` directory and, for incremental
   reuse when known, the prior baseline round ID to the nested coordinator
   as private invocation context, separate from command arguments and fresh
   reviewer input. A nested coordinator uses that reservation and returns
   control to its caller. Never finish another caller's round.
   The parent of `work` is this round's result directory under
   `rounds/<round>/`. Preserve the helper's `owner.json`. Write the report
   and evidence beside `work` even for a repeat of unchanged content.
   For defect reviews, identify the active CodexSpec version before reuse.
   Use `installed_version` in the selected checkout's
   `.codexspec/installation.json` or, for a plugin invocation, the loaded
   plugin version supplied by the host. Write this string as `producer_version`
   in a separate `producer.json` beside the report. Use JSON `null` for an
   unknown or inconsistent version and require a fresh complete review.
   Keep this metadata out of the envelope, companion and helper arguments.
   Never call `bind-result` for an audit or emit a defect envelope for it.
   Save the self-contained scorecard as `report.md` beside `work`. Use only
   `.log` or `.txt` files in the same directory for additional audit logs.
   Place only exclusive, regenerable copies
   (mirrors, dependencies and temporary build outputs) under `work`. Preserve
   results, logs, receipts, obligations and ledgers independently outside it.
   After saving a new defect result and before finishing its round, the
   outermost coordinator invokes `bind-result` with private stdin
   `{"round":"<round>","token":"<secret>","fingerprint":"sha256:<hex>"}`.
   Check for `bound`. If unavailable, retain the result and disclose the
   missing ownership evidence. Never fabricate proof or treat a publication
   problem as a defect finding.
3. Wait for **every consumer** including tools, background jobs and reviewers
   to exit. Verify evidence independently and complete the handoff. In a
   workflow, the caller must finish validating, reading and archiving the
   result and preserving follow-ups and reproduction evidence. For direct reviews,
   verify the complete deliverable can be returned without the copy. Only then
   invoke `finish` on the same helper with this private stdin object, extended
   for audits as described below.
   `{"round":"<round>","token":"<secret>","consumers_done":true,"evidence_saved":true,"accepted":true}`
   For an accepted audit, add `"audit_files":["report.md"]` to this object.
   List every audit file by name, including any logs. Exclude `work/` and
   `owner.json`. The helper verifies the files and binds them to the handoff
   receipt. Omit `audit_files` for other reviews and holds.
   Send one `finish` request after **each** accepted handoff, including a defect
   finding, before starting another round. Acceptance describes handoff,
   independent of verdict.
   Release only disposable work. Never delete a report, result evidence or
   ledger at handoff.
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
