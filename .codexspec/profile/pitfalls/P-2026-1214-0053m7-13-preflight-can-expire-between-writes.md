### P-2026-1214-0053m7-13: Preflight can expire between writes

- claim: A valid installation inventory and clean file at confirmation can change before a later write in the same operation.
- type: pitfall
- scope/when: carrying inspected inputs through multiple writers, prompts, retirements or final publication
- root-cause: Each atomic replacement protects only its own write. A later step that reads a fresh baseline can treat a concurrent edit as approved. A final check after replacement detects failure too late to protect overwritten data.
- workaround: Retain the approved bytes, mode, presence and authority record. Check all outputs before starting and revalidate the pending destination and its ownership at publication. Advance the expected state only for a verified output. Check the record before reporting success even when no replacement of that record is planned. Report partial application if earlier writes succeeded.
- lesson: Inject a change after an earlier writer returns and again while preparing the replacement. Verify the saved bytes as well as the reported result.
- evidence.facts: In temporary projects, an upgrade replaced or retired a helper after the inventory stopped naming it. A same-version repair could report success. In-place edits also survived a filesystem identity comparison and were lost during initialization.
- evidence.state: The 34-case upgrade selection and 82-case installation selection in `tests/test_cleanup_workflow.py` and `tests/test_installation_upgrade.py` passed with changes injected at these boundaries. These checks exercise observed interleavings and do not establish a multi-file transaction.
- provenance: automatic distill during verification of 2026-1214-0053m7-feature-cleanup, 2026-12-15, derivation: inferred, confidence: high
- status: candidate
