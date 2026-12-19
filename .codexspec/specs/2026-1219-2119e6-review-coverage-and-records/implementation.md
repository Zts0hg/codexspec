# Implementation record — Review coverage and records

## Current status

- **Delivery** complete. Both formal reports match their sources. The feature documents contain no review-cache references and all links resolve.
- **Final complete code review** [Round 2](review-code.md#round-2) passed on `sha256:42aa5939f4c6`. M-001 was verified and closed.
- **Verification** 290 targeted tests passed. The local and isolated full suites each passed 4,899 tests with 107 skips.
- [Requirements](requirements.md) · [Tasks](tasks.md) · [Review history](review-code.md)

## Initial implementation

<a id="implementation-1"></a>

### Implementation 1 — Review and repair instructions

The feature starts from 008f06d. The confirmed requirements retained the same
Git blob across the fast-forward. All four upstream document reviews passed
in one round each. Cross-artifact analysis found no missing or conflicting links.

T1. The reviewer now derives cases from the rule and from reachable paths,
including cases that omit the reported input. Related findings share one
evidenced search. The implementer reconstructs the cause independently and
compares it across rounds before repair. The search array types match the
schema 3 evaluator. Eight new contract checks initially failed across T1–T3.
The two T1 tests (S01–S02) and the existing continued-search test now pass.

T2. Semantic partitions now describe independently changing behaviors. The coordinator follows
dependencies across old and new evidence, retains unfinished work and records
why anything can be reused or needs broader inspection. All 34 review-code
template tests passed, including S03–S04.

T3. The report producer omits cache locators throughout, including diagnostics.
The advisory scorecard also identifies the version. The caller preserves
portable reports, reconciles earlier active rounds and checks for both missing
results and residual links. Source checks for S05–S06 passed.

T4. The renderer updated implement-tasks. Local init for both hosts synchronized
the approved templates and manifest. A directory check initially counted
subdirectories as hard links. The repeated check allowed ordinary directories
and verified containment, no redirected paths and single-link files. No config
or authored requirement changed. Removing the old location sentence also
removed the explicit restriction on conversation output. Its regression test
failed in isolation. Restoring the restriction with both required machine
blocks retained the new path-free format. Distribution and 289 targeted tests
then passed.

<a id="live-checks"></a>

### Implementation 2 — Blind discovery and reinspection (T5)

The development evaluation runner initialized two disposable Git projects with
the changed distribution. Each had seven selected entries, confirmed rules,
a public check and an independent behavior. The coordinator used the installed
resolver and a fresh Codex primary for each review. The first review received
one focus input per project. The answer key and independent checks remained
outside its inputs. These observations apply to the two projects. They do not estimate
general recall or predict a future round count.

**S07, Python.** The display accepts at most one theme in four named slots.
The implementation checked conflicts only when north was present. The only
focus was east plus south. The first review (bd54817107b0) returned FAIL with
one P2 finding. It also found east plus west, south plus west and all three
together. The reviewer checked all 16 subsets with three argument forms. An
independent comparison against the count of populated slots reproduced the
same four failures and twelve correct outcomes. The initial check.py passed
despite these failures. An added subset regression failed before the repair.
Counting populated slots instead of conditioning on north made check.py and
all 16 comparisons pass.

**S08, JavaScript.** A shared preference selector used truthiness where
only null and undefined mean absent. The only focus was the zero guest count.
The first review (9fd6639c6eb1) returned FAIL with three P2 findings linked
to one cause. It followed the other two unchanged renderers to the empty
badge and disabled reminder. The outputs were Guest in brackets and Ring
instead of empty brackets and Silent. The reviewer found all three failures
and no false positives in 18 calls. Independently, one falsy value, one
ordinary supplied value, null and undefined per caller reproduced three failures
in 12 calls. The original check.js passed. New output assertions failed before
replacing the shared fallback with nullish coalescing. The expanded check.js
and all 12 comparisons passed after the repair.

**Actual incremental scope.** Both projects changed an implementation file
and a test file. Each incremental reviewer checked the four feature documents
and two affected files. The Python run (c0dcfb62d35c) verified one incoming
obligation with 97 additional calls. It reused the independent room formatter
partition. The JavaScript run (940dbb14d607) verified all three obligations
with 17 additional assertions. It inspected card.js, print.js and agenda.js
despite unchanged bytes and reused the independent weekday partition.
Both reused modules were checked for safe loading and exercised by the original
suite. Their behavior was not independently re-reviewed in these incremental
passes. Each had identical evidence and no dependency on the repaired behavior.
Both results were incremental PASS. Neither closed acceptance.

**Independent completion.** Two new reviewers then examined all seven
entries per project on the same respective fingerprints. Both complete reviews
passed. Python rechecked both behaviors, including 64 theme calls and room
formatting. JavaScript exercised all three renderers, the shared selector and
weekday behavior. Across six live reviews the schema 3 parser and bound
maintenance validation passed. No reported occurrence was refuted. There were
five undisclosed failing cases across the two initial runs, all found in the
same round as the disclosed case in each project. No later failure was needed
to reveal a missed case. These exercises do not measure recurrence frequency.

**S09, records.** For each project I assembled a separate handover from the
three real human reports and the corresponding repair and verification facts.
The offline reader used just the document pair, with the source wording and
known sequence supplied as comparison values. It verified FAIL, incremental
PASS, complete PASS, matching reviewed versions, reciprocal navigation and
retained evidence. In both sets it rejected three independently altered copies,
one with a local review link, one missing the final report and one with a
broken round link. Both original pairs passed. These checks were part of this evaluation.

<a id="baseline"></a>

### Verification before feature review (T6)

- On the implementation based on 008f06d, the seven targeted modules passed
  289 cases. These cover the review template, implementation records, standards,
  workflow, debugging, maintenance and evaluator. S01–S04 map to
  test_search_reconstructs_cases_independently_of_the_reported_trigger,
  test_repair_compares_proven_causes_before_editing and
  test_incremental_scope_follows_behavior_across_file_boundaries.
  S05–S06 map to test_formal_report_is_portable_at_the_source and
  test_active_history_survives_handover_without_external_storage.
  These tests check the instructions. [S07–S09](#live-checks) exercised actual
  decisions and evidence.
- `uv run --locked --extra dev python -m tests.run_pytest -q` with a private
  test directory and JUnit output passed 4,898 cases in 3,013.89 seconds.
  There were 107 skips including 92 PowerShell or Windows PowerShell conditions,
  filesystem and platform-specific cases and optional build artifacts.
  This was a local macOS run, without the remote platform matrix.
- `uv run ruff check .`, `uv run ruff format --check .` (193 files),
  Markdownlint on changed Markdown, `git diff --check`,
  `uv run python internal/command_template_fragments.py --check-distribution`
  and `uv run python -m internal.maintainer_doc_skills --check` passed.
  All six changed installation hashes matched. The four installed resources
  matched source bytes. No workflow config, cleanup logic or completed feature
  history changed.

## Repairs and significant events

<a id="repair-1"></a>

### Repair 1 — Distinguish broad impact from an unusable mapping

[Round 1, M-001](review-code.md#round-1-m-001) concerns T2. The first complete
review on `sha256:d44c4bb9bad8` passed. Both reviewers identified the same
handoff ambiguity. I compared the two producer branches against implement-tasks
§7.2 and §7.5. Unbounded impact had a complete-review instruction without an
explicit return format. The caller recognizes the baseline gap as a complete
fallback. An ordinary incremental pass still needs independent final review.
Automatic maintenance is enabled by default. A new producer contract test
failed on the ambiguous wording before the edit. The producer now uses the existing complete fallback when mapping
is unusable or cannot bound impact. A valid mapping that reaches every entry
keeps its incremental label and still leads to independent complete review.
No consumer or schema change was required.

After synchronization, the updated instruction, installed copy, manifest and
test were the only four changes relative to Round 1 outside these records.
All 290 targeted tests passed, including the new distinction. Distribution,
maintainer generation, Ruff, Markdown and whitespace checks passed. The full
local run with `python -m tests.run_pytest -q -n 6` passed 4,899 cases with
107 skipped in 1,116.43 seconds. [Round 2](review-code.md#round-2)
independently confirmed M-001. Both the primary and the persistence specialist
verified the two branches and the existing consumer contract.

<a id="final-checks"></a>

## Final verification

The incremental request used the [Round 1](review-code.md#round-1) fingerprint.
The applied standard itself changed, so the coordinator used the existing
complete fallback with no carried work. The [final review](review-code.md#round-2)
passed on `sha256:42aa5939f4c6`. It verified all 24 retained entries,
14 contracts and 14 partitions. The primary ran 177 targeted tests. A separate
isolated copy passed 4,899 tests with 107 skips in 1,228.60 seconds. The two
earlier live sequences and all comparisons were rechecked against their
original evidence. The only follow-up change concerned fallback reporting.
The live examples both had usable mappings and selective impact.

The two records preserve both review outcomes, M-001, its treatment and
confirmation. With external review evidence unavailable, both histories are
readable and linked. Publishing the two records left the non-record fingerprint
unchanged. No defects, maintenance actions or review decisions remain open. Platform
limitations are recorded in the [local suite results](#baseline).
