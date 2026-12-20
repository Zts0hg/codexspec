# Implementation record for clear first questions

## Current status

**Code review PASS** in [round 5](review-code.md#round-5). **delivery_status: complete** for T1–T5 in the feature worktree.

The implementer verified all eight scenarios and both host formats, then ran the full suite after the final edit. The independent reviewer found no remaining defect, coverage gap or maintenance obligation. The examples show how the wording can change. A reduction in real requests for explanation has not been measured.

See [requirements](requirements.md), [tasks](tasks.md) and [review status](review-code.md).

## Initial implementation

<a id="implementation-1"></a>

### Implementation 1 — Shared instructions and reader checks

T1 pairs [eight inputs](../../../internal/references/expression-cases.md) with [reader checks](../../../internal/references/expression-checks.md). The inputs are de-identified and separated from the evaluation criteria under DEC-002.

T2 adds checks for the shared wording and propagation. Before revision, `pytest tests/test_expression_standard.py` had 28 passing distribution checks and one expected failure. The standard lacked the explicit check of option premises.

T3 revises the [shared Expression Standard](../../../internal/command_templates/fragments/expression-standard.md). It now asks the writer to verify the premise, make the reason for a choice visible and compare the consequences before sending. The general hand-off rules and the authority to require approvals remain in place. The [worked comparison](expression-comparison.md) applies the changes to six decision scenarios and two summaries.

T4 uses the repository renderer and the local installer with both integrations. The stale outputs failed the distribution assertions before regeneration. After regeneration, replacing only the old fragment in the previous 84 files reproduced the new bytes. The 56 updated manifest digests accounted for the entire metadata change.

## Initial verification

A pre-review check found that the first draft only named project-specific terms. The new wording also covers unfamiliar technical terms. The extended assertion first failed on the draft, then passed after the clarification. The preliminary run stopped at 717 passes so the full suite could restart against the revised templates.

| Check | Result on the revised outputs |
| --- | --- |
| TS-01, TS-02, TS-07, TS-08 | `python -m pytest tests/test_expression_standard.py tests/test_sdd_workflow_templates.py tests/test_command_template_fragments.py tests/test_installation_metadata.py` passed 263 checks. One case-sensitive filename test skipped on this filesystem. |
| TS-03 through TS-06 | The instruction checks and [reader comparison](expression-comparison.md) cover example scope, approval, dependencies, upgrade context, concrete differences and two confirmation summaries. Each example identifies the consequence a reader can infer from the visible message. |
| Generated content | `python internal/command_template_fragments.py --check-distribution`, exact substitution in 84 files, and `inspect_installation` all passed. |
| Build and installation | `uv build --offline` produced a wheel and source archive. Both contained all 28 exact templates and no maintainer examples. With CODEXSPEC_DIST_DIR set, all 16 tests in `tests/test_package_contents.py` passed. |
| Source and text | Ruff check on src and the new tests, Ruff format check on the tests, Markdownlint on the fragment and documents, Git whitespace and case ID checks passed. |
| Full suite | `python -m pytest -o addopts='' -o tmp_path_retention_policy=failed -n 2 --dist load -q -rs --tb=short` passed 4,920 tests and 60 subtests. 107 skips include platform, filesystem, optional documentation dependencies, configuration and archive prerequisites. The archive checks above ran separately. |

### Scenario coverage

The implementer checked every scenario in [the task list](tasks.md). In [the regression tests](../../../tests/test_expression_standard.py), `test_expression_standard_reaches_both_hosts` checks one copy per command and both installed digests (TS-01 and TS-07). The byte comparison above also protects unchanged command text. `test_fresh_install_includes_instructions_without_case_material` checks a new installation, and the [distribution tests](../../../tests/test_command_template_fragments.py) reject drift in each host (TS-08).

`test_first_question_and_summary_instructions` checks for the required instructions (TS-02 through TS-06). The paired reader checks exercise the distinctions the text assertions cannot decide on their own.

- TS-03. Q04 separates two decisions. Q05 carries an example forward without turning it into a requirement. Q06 still requires approval for the content to be sent.
- TS-04. Q02 names the installed program and connects its inability to delete files with the proposed change to the upgrade promise.
- TS-05. Q01 fixes the common outcome. Q03 compares both policies after the same warning and request. Q04 asks only where to enter the address.
- TS-06. S01 distinguishes creation from editing. S02 keeps a retry rule, an undecided notification and an unknown setting separate.

## Review and delivery

[Round 1](review-code.md#round-1) and [round 2](review-code.md#round-2) stopped before a result was available. On each restart the coordinator verified that the selected files still matched the original inventory and content digests. [Round 3](review-code.md#round-3) started with a fresh reviewer and no intervening implementation changes.

<a id="repair-1"></a>

### Repair 1 — Native line endings and explicit consent

[Round 3, F-001](review-code.md#round-3-f-001) is confirmed. The source checkout uses LF. The two Markdown installers use native newlines. I simulated Windows text writes for the two host directories and called the fresh-install test. The byte assertion at line 61 rejected a complete installation. All 56 installed texts had exactly one copy, while only two matched the LF bytes in this simulation. TS-08 checks text across platforms. TS-07 still requires exact tracked bytes and manifest hashes.

[Round 3, M-001](review-code.md#round-3-m-001) is also substantiated. The original Q06 check required names, but the scenario and reconstruction omitted both the report title and the recipient. A reader could not verify the scope of authorization from the question alone.

The fresh-install assertion now reads both files as UTF-8 text and counts exact occurrences with universal newlines. A replay of the same CRLF simulation passed. Separate missing and duplicate controls failed as intended on each host. The repository and hash assertions are unchanged. This check simulates writes on macOS. Native Windows execution remains outside the local evidence.

The Q06 input now names the fictional “May Summary” report and Cedar Studio. The reader check and worked question identify both and retain the warning about the internal notes and the need for permission. No case appears in a distributed command.

The four targeted suites again passed 263 checks with the same filesystem skip. The distribution, Ruff and case checks also passed. Markdownlint passed with the priority reference linked to this repair.

The post-repair full run (`python -m pytest -o addopts='' -o tmp_path_retention_policy=failed -n 3 --dist load -q -rs --tb=short`) passed 4,920 tests and 60 subtests with 107 skips in the same categories as before. The eight scenarios above still apply. TS-03 now identifies the report and recipient, and TS-08 separately checks the portable text and the packaging boundary.

I rebuilt both archives offline. Each contained all 28 exact templates and no case materials. I initially placed the offline installed-project fixture inside this Git checkout. The non-Git review test failed there. With the fixture outside any checkout, the same build and both archive suites (`tests/test_package_contents.py` and `tests/test_distill_review_packaging.py` with CODEXSPEC_DIST_DIR) passed all 18 checks.

[Round 4](review-code.md#round-4) verified U-001 and M-001 with ten fresh-install probes and the revised Q06. No defect follow-up remains.

<a id="repair-2"></a>

### Repair 2 — Stay within the sign-in scenario

[Round 4, M-002](review-code.md#round-4-m-002) is substantiated. The Q04 input establishes that users must leave sign-in to enter an unlisted provider's address. It does not identify a settings screen. Both versions in the previous comparison mentioned settings, a detail the scenario did not establish.

Only the Q04 reconstruction and its assessment changed. Both versions now respect the limited facts about address entry. The new question contrasts staying on the sign-in screen with leaving it and keeps model discovery open.

All eight case IDs and criteria still match. The four targeted suites passed 263 checks with one filesystem skip. Distribution, exact byte substitution, manifest, Ruff, Markdown and whitespace checks passed. The same three-worker full-suite command as for repair 1 passed 4,920 tests and 60 subtests with 107 skips. [Round 5](review-code.md#round-5) verified M-002 independently and passed the complete feature.

### Delivery checks

The implementer compared the archived reports with the validated originals, checked the links between findings, changes and later reviews, and verified that publishing the two process records preserved the reviewed content of the other 99 paths. All recorded issues have a verified disposition. At delivery the changes were uncommitted in a separate feature worktree.
