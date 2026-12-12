# Implementation and verification of finished records

## Current status

- **Delivery** is complete. All four [tasks](tasks.md) and the final record check passed.
- **Review** returned PASS in [round 1](review-code.md#round-1), the complete review
  of this feature over `852342c`. No repairs or follow-up were required.
- **Verification** passed on macOS with Python 3.11.13. See [limits](#limits).

## Initial implementation

<a id="implementation-1"></a>

### Capture and publication

The previous rules required full machine results inline and allowed a link-valid
log to pass. Against the original instructions, all 29 existing record tests
passed and all 17 new regression cases failed.

Following the [confirmed decision](requirements.md), the implementer can take quick
notes, then must edit and recheck both documents before delivery. Each formal human
report stays intact. Validated machine results stay in the external review store.
The two templates, English guidance and generated Claude and Codex entries now
agree. The independent review protocol, runtime dependencies and cache policy
are unchanged.

Both records were read in full and checked against the review output and test
results. The published report retains the six original sections with adjusted
heading depth. The source fingerprint, outcomes and cross-references agree.

## Final verification

Checks cover both the authored changes and installed copies.
The tests exercise distributed instructions and actual installation. The walkthrough
checks example outcomes. Neither predicts compliance by every model.

| Check | Outcome |
| --- | --- |
| `python -m tests.run_pytest` on the record, review template, SDD, review docs, Codex integration and maintenance modules | 223 passed after regeneration. |
| Full `python -m tests.run_pytest -n 2 -o tmp_path_retention_policy=failed` | 3,053 passed and 106 skipped in 928.78 s. All 60 subtests passed. |
| `uv build` and package tests with `CODEXSPEC_DIST_DIR` set | 18 passed, including the four archive checks skipped above. All three templates match both archives byte for byte. |
| Distribution and maintainer checks | `--check-distribution` and `internal.maintainer_doc_skills --check` passed. The four updated installation hashes match. |
| Documentation and style | Strict MkDocs build, Markdown lint, Ruff lint and format checks and `git diff --check` passed. |

### Scenario evidence

The following tests are in `tests/test_implementation_records.py`. The walkthrough
used the [CI/CD implementation](../2026-1211-0244vb-cicd-efficiency/implementation.md)
and [review](../2026-1211-0244vb-cicd-efficiency/review-code.md) as read-only examples.

| Scenarios | Test and observed behavior |
| --- | --- |
| S1, S2 | `test_capture_preserves_progress_without_treating_notes_as_finished` and the template link test cover placement, progress and recovery. Round 5 remains interrupted even after round 6 passes. |
| S3, S4 | `test_archive_separates_the_formal_report_from_machine_and_component_output` covers storage and recovery. The strict parsers accepted the sixth response and rejected missing, duplicate or mismatched results. The six human sections retain all five limitations without reading the cache. |
| S5, S6 | `test_delivery_requires_whole_document_editing_then_recheck` covers editing and rechecking. The earlier FAIL and subsequent PASS remain distinct. All 23 cross-links checked under unresolved matters resolved. The 68 misplaced subheadings still failed editorial review. |
| S7 | `test_record_quality_preserves_needed_detail_and_the_original_gate` covers fidelity and independence. The detailed report retained all gap IDs. Removing one or replacing the gaps with “None” failed comparison to the validated result. |

## Limits

Of the remaining 102 skips, 92 depend on PowerShell or Windows execution,
two require native Windows junctions, six depend on filesystem case behavior,
and two reflect module-load configuration and Git's empty-directory limitation.
No remote matrix was run.
