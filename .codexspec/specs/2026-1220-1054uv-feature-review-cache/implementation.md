# Implementation record — Review caches by feature

## Current status

[Round 17](review-code.md#round-17) returned **PASS** on the complete feature. T11–T15 are complete. No defect, maintenance action, scenario decision or verification obligation remains open. See the [final verification and limits](#round-17-treatment).
See [requirements](requirements.md), [tasks](tasks.md) and [review history](review-code.md).

## Reading this record

The [review index](review-code.md#review-history-at-a-glance) links each
decision to its evidence. The initial T01–T05 work and the T06–T10
revision preserve the earlier rules and the failures that led to the
[merge-policy clarification](#policy-correction). Use the
[current implementation](#implementation-after-the-merge-policy-clarification)
and its subsequent repairs for T11–T15. Earlier tests and identifiers
refer to the source as it stood in each round.

## Initial implementation

### Implementation 1 — Scoped round ownership

T01 · Added declared input fingerprints, separate feature and standalone reservations and a publication check that binds the original repository and reviewed evidence. The prior protocol rejected all three new requests. The three isolated tests then passed, including checkout removal and a redirected container. Earlier callers can still complete reservations.

### Implementation 2 — Historical inventory

T02 · The removed-checkout case and four duplicate comparisons failed before implementation. Cross-checking the recorded checkout and feature with the envelope restored both results and their ledger for display. The ten feature tests passed, including foreign-claim rejection and retention on conflicting or unreadable evidence.

### Implementation 3 — Scoped use and selected removal

T03 · Nine tests reproduced incorrect retention or missing ledger actions. The inventory now considers declared readers, pending work and unverifiable legacy use before filtering. All 19 feature cases passed, including a new consumer after approval, edited ledger contents and both empty and occupied feature directories.

### Implementation 4 — Distribution and regressions

T04 · The command contract initially lacked the scope and publication protocol. Updated shared instructions and synchronized both integrations. Of 475 runtime cases, 472 passed before fixing an extra ledger read after a failed mount check and unnecessary origin probes during a single-item refresh. Removed duplicate guidance that broke the identical handoff contract. All 31 selected checks passed after the fixes. The distribution gate passed.

### Implementation 5 — Integrated verification

T05 · The first full run ended with 4,918 passes, 107 skips and a release fixture mismatch between the source helper and the plugin copy. The fixture reads both files separately and the run overlapped regeneration. Verified byte equality and reran the failing test successfully. With inputs held stable, `python -m tests.run_pytest -n 5 --dist worksteal -q --tb=short` passed with 4,923 passes and 107 skips including a collection skip. Native Windows and PowerShell behavior remains unverified on this Mac. Ruff lint, source and touched test formatting, whitespace and distribution checks passed.

The four added boundary reproductions exposed a second issue. A partial or misplaced duplicate could leave its peer selectable. A missing publication proof hid an otherwise attributable entry. An active legacy ledger with no fingerprint could leave the same feature available. Comparing possible locations before selection, showing unbound data without deletion and protecting the feature during pending legacy use resolved these cases. All 36 targeted checks and all 155 feature and template checks passed.

| Scenarios | Regression evidence |
| --- | --- |
| A1–A3 | `test_scoped_and_standalone_rounds`, `test_bind_result_validates_owner_and_survives_removal`, `test_scoped_redirect_and_ambiguous_owner` |
| B1–B3 | `test_legacy_missing_checkout_and_ledger`, `test_foreign_or_inconsistent_legacy_claim`, `test_matching_fingerprint_across_layouts` and incomplete or misplaced copy cases |
| C1–C4 | `test_consumers_from_other_features`, `test_unresolved_ledger`, `test_selected_results_then_ledger`, `test_ledger_rechecks_approval_and_active_readers` |
| D1–D2 | `test_feature_cache_publication_and_cleanup_contract` and existing command handoff checks |

At that stage the installed helper also located two results and one ledger from PR #98
after its checkout had been removed. The read-only inspection offered no
deletion for these insufficiently verified historical entries.

## Repairs and significant events

<a id="round-1-treatment"></a>

### Repair 1 — Retention, attribution and consistent reinspection

[Round 1](review-code.md#round-1) reported four P1 and four P2 findings. Added 16 cases to `tests/test_feature_review_cache.py`. All 16 reproduced the respective defects before the repair. The other 23 feature cases stayed green.

| Origin | Cause and correction | Verification |
| --- | --- | --- |
| [F-001](review-code.md#r1-f-001) | Directory traversal missed alternate spellings on case-insensitive storage. Check the physical entry before accepting a protocol spelling. | Reader, feature, ledger, result and standalone aliases |
| [F-002](review-code.md#r1-f-002) | A locked refresh skipped unknown nodes with the same key. Include every matching location when comparing payloads. | A newly introduced conflicting node blocks the old grant |
| [F-003](review-code.md#r1-f-003) | An older hold has no reader list. Preserve protection while that hold remains. | Retained legacy reader |
| [F-004](review-code.md#r1-f-004) | An active older ledger can identify a feature through its timestamp without listing all results. Protect the potentially affected scope. | A second result under the same feature remains protected |
| [F-005](review-code.md#r1-f-005) | Full verification and live history gated visibility. Preserve attribution from checked evidence and withhold deletion when either check fails. | Incomplete verification and an unreachable reviewed commit |
| [F-006](review-code.md#r1-f-006) | A stale registration hid a removed checkout. Accept a prunable entry for display and compare paths using native path rules. | Missing registered checkout and the PR #98 inventory |
| [F-007](review-code.md#r1-f-007) | One unreadable ledger suppressed all other ledgers. Validate each visible ledger independently and preserve the shared use guard. | Corrupt peer alongside a valid ledger and existing mount tests |
| [F-008](review-code.md#r1-f-008) | Historical claims were only partially reconciled. Check target structure, source, explicit selection and maintenance evidence. | Null target and conflicting override, companion or source |

Verified [M-001](review-code.md#round-1) against both storage descriptions in `CLAUDE.md`. The maintainer guide now identifies the scoped locations and links to the compatibility rules. This documentation change keeps earlier readers supported.

All 39 feature tests and 17 selected existing checks passed. The installed helper again showed both historical results and the ledger for PR #98, with all three protected. Distribution, formatting, lint and whitespace checks passed.

The first post-repair suite reported 4,937 passes, 107 skips and two failures. Two metadata retry tests expected results to become removable during a legacy hold. Temporarily restoring that behavior returned all ten retry variants to green. Both hold variants then failed the added protection check. With the repair restored, the ten cases verified protection before explicit release and eligibility afterward. The original post-release assertions remain in place.

The next parallel run passed all changed tests. Two unrelated feature creation subprocesses exceeded their 15-second timeouts. All ten tests in that module passed serially. For the full baseline, ran `python -m tests.run_pytest -q tests/test_runtime_reliability_feature_creation.py` and `python -m tests.run_pytest -q -n 5 --dist worksteal --ignore=tests/test_runtime_reliability_feature_creation.py` without changing the timeouts. The combined JUnit inventory exactly matched the original 5,046 entries, with 4,939 passes and 107 skips.

The first emitted envelope used `objective` for the eight follow-up statements. Schema v3 requires `statement`. The archived report remains a historical FAIL. The original machine output was inconclusive for reuse. A separate correction retained the source identities and all eight statements. [Round 2](review-code.md#round-2) re-established coverage independently.

<a id="round-2-treatment"></a>

### Repair 2 — Compatibility and verification boundaries

[Round 2](review-code.md#round-2) confirmed the hold and ledger visibility checks from [repair 1](#round-1-treatment). The remaining six checks required wider coverage. After a reproduction with an older caller, the maintainer required upgrading the cleanup caller first. The later decision in [repair 4](#round-4-treatment) withdrew that upgrade prerequisite.

The isolated review produced twelve independent reproductions. A second test-first pass added 15 feature cases and extended the public command test. All 16 exposed the expected gap and all 55 then passed. A further 102 existing history, ledger, alias and publication tests passed. The installed helper retained both results and the ledger in the read-only PR #98 inventory.

| Origin | Confirmed cause and verification |
| --- | --- |
| [F-001](review-code.md#r2-f-001) | The legacy ledger scan still read raw spellings. Unified physical alias resolution and checked uppercase names with both explicit and inferred feature ownership. |
| [F-002](review-code.md#r2-f-002) | The location alone omitted another plausible user. Protect both declared and inferred scopes on conflicts and check with an unrelated fingerprint. |
| [F-003](review-code.md#r2-f-003) | An inaccessible older container hid potential duplicates. Retain the current copy and invalidate prior approval when comparison is impossible. |
| [F-004](review-code.md#r2-f-004) | The second traversal lacked native volume checks and used literal metadata names. Verify both a nested mount and an ownership-file alias. |
| [F-005](review-code.md#r2-f-005) | Required evidence varied by selector. Check missing locked registrations, explicit detached origins and absolute historical paths with no manifest. Keep attribution display-only. |
| [F-006](review-code.md#r2-f-006) | Reuse envelope and comparison rules after removal. Conflicting coverage, base selection and segment endpoints all prevent attribution. |
| [F-007](review-code.md#r2-f-007) | Compare known round outputs with the declared owner on both passes. A moved ledger cannot claim another feature’s review. Already removed outputs need no recovery. |
| [F-008](review-code.md#r2-f-008) | Apply pending use to older mirrors as well as results. A real Git clone stayed protected between rounds. |
| [F-009](review-code.md#r2-f-009) | An earlier cleanup helper offered a result while a scoped reader was active. [DEC-002](requirements.md#dec-002--read-older-caches-in-place) at that stage required upgrading the cleanup caller first. Verified all three command descriptions and kept the earlier layout free of compatibility markers. |

Verified both [maintenance suggestions](review-code.md#round-2). M-001 aligned the repository layout guide with the command instructions. M-002 deferred size and digest collection until after selection, retaining global dependency checks. A regression test prevents traversing an unrelated review workspace for its size.

The same split full-suite run passed with 4,954 passes and 107 skips. The JUnit inventory includes every earlier entry plus 15 new variants. Ruff lint, formatting, whitespace and distribution checks passed.

<a id="round-3-treatment"></a>

### Repair 3 — One review per round, including repeated content

[Round 3](review-code.md#round-3) verified seven incoming checks and left eight open. The automatic loop stopped when inconsistent historical attribution survived two repairs. The maintainer [confirmed a separate directory per review round](requirements.md#dec-001--group-new-cache-entries-by-the-full-feature-directory-name) and authorized continued repair and verification. Eight new and eight carried checks went to [Round 4](review-code.md#round-4).

| Origin | Decision and regression evidence |
| --- | --- |
| [F-001](review-code.md#r3-f-001) | Verify an active reservation’s reader list with its identity marker before using it. Replacing the list with an empty list or a different valid fingerprint invalidates earlier grants. A reused work directory without the marker still reports an identity error. |
| [F-002](review-code.md#r3-f-002) and [F-003](review-code.md#r3-f-003) | Reconcile a ledger’s location, declaration and known output owners. Protect plausible owners on conflict while keeping a borrowed input specific to its fingerprint. Check detached verification copies against the source checkout and pending use. Tests cover both ledger formats and a separate idle result. |
| [F-004](review-code.md#r3-f-004) and [F-005](review-code.md#r3-f-005) | Check the review checkout and explicit feature checkout independently. With no manifest and unavailable history, require matching managed feature and output evidence for display only. Tests remove each original checkout in turn and exercise an unreachable commit. |
| [F-006](review-code.md#r3-f-006) | [Round 1 F-008](review-code.md#r1-f-008) and [round 2 F-006](review-code.md#r2-f-006) had addressed only parts of a duplicated attribution check. Live and historical results now share the selector, feature and comparison checks. Contradictory parent selection remains inadmissible after checkout removal. |
| [F-007](review-code.md#r3-f-007) | Isolate inaccessible namespaces. Tests for redirected feature, scope, round and result containers retain visible peers and refuse stale grants. |
| [F-008](review-code.md#r3-f-008) | Retain both verdicts and locate output by round and fingerprint. Publication, explicit hold release and interrupted work removal tests verify that only the disposable copy is released. A result requires separate authorization. Unknown files added after publication prevent removal. |
| [M-001](review-code.md#round-3) | Verified that a ledger-only refresh had compared duplicate payloads it never returned. A test now prevents that traversal while retaining ownership and use checks. |

The first real-data check found both historical PR #98 reports but missed the ledger. Before the layout change a round ID identified a temporary copy while the persistent result used the fingerprint. A regression reproduced the omission with that record shape. Read-only inspection then found both reports and the ledger, totaling 237,493 bytes, with no deletion offered. The new layout uses exact round IDs to disambiguate repeated reviews.

The first runtime run passed 455 tests and failed one diagnostic assertion. The helper had refused a replacement directory with a generic missing-path message. Restoring the identity-specific check preserved refusal. A focused run passed 86 cases. The first type check exposed two narrow inferred types for evidence. Explicit local annotations passed mypy across 39 source files without changing Python instructions.

The full baseline ran with `python -m tests.run_pytest` on Python 3.11 and macOS. The feature-creation module passed 10 cases serially. The rest ran with five workers and work stealing, with 4,965 passes and 107 skips. The directory alias case now exercises the round directory. After the annotation-only change and installation sync, 1,330 tests passed across the feature cache, cleanup runtime and workflow, installation release, SDD and code-review template suites. The installed helper reproduced the read-only PR #98 inventory. Distribution parity, maintainer entry checks, Ruff lint and formatting, mypy, Bandit on the helper, Markdown lint, strict MkDocs build and whitespace checks passed. Native Windows and PowerShell verification remain outside this local run.

The branch still uses the earlier merge base. A read-only integration preview against `88eaf27` found a conflict in the generated installation manifest. Regenerate it when integrating upstream.

<a id="round-4-treatment"></a>

### Repair 4 — Separate the review and cleanup decisions

[Round 4](review-code.md#round-4) verified nine of sixteen incoming checks, left seven open and added seven. The isolated suite passed 122 tests. Ten additional cases reproduced failures. The remaining recovery problem followed from the earlier ledger format. No maintenance suggestion was added. A recurring parent comparison defect paused the loop. The maintainer restored the original intent, withdrew the cleanup upgrade prerequisite, separated cleanup from evaluation of reports and approved the [revised requirements](requirements.md#confirmation-log) and automatic continuation.

| Origin | Treatment under the confirmed requirements |
| --- | --- |
| [F-001](review-code.md#r4-f-001) and [F-002](review-code.md#r4-f-002) | The earlier cross-report comparison is superseded. T06 keeps the identity of the published result in each of the three work states. T08 checks its own readers without penalizing idle features. |
| [F-003](review-code.md#r4-f-003) | A recorded PASS alone cannot authorize cleanup. T08 checks ownership, use, integration and completion. [DEC-003](requirements.md#dec-003--base-cleanup-on-branch-ownership-and-merge-status) removes the proposed comparison with the result’s verdict. T09 retains exact outcome and scope validation for compatible workflow recovery. |
| [F-004](review-code.md#r4-f-004) | The audit stores a scorecard without a defect envelope. T07 preserves the scorecard and leaves a separate verified result eligible. |
| [F-005](review-code.md#r4-f-005) | A temporary reservation ID in an older layout does not identify a reusable result. [DEC-002](requirements.md#dec-002--read-older-caches-in-place) limits that layout to inspection and cleanup. T09 rebuilds checks after an upgrade. |
| [F-006](review-code.md#r4-f-006) | T07 checks the parent position and empty tree in both directions before consulting live history. This narrows the missing check in [repair 3](#round-3-treatment) without assuming the object is still available. |
| [F-007](review-code.md#r4-f-007) | T08 protects detached copies and results when an unscoped pending ledger identifies an input only by path. |

## Revised implementation

These entries describe the earlier policy. The [latest decision](#policy-correction) superseded the use checks in T08 and T09. The maintainer confirmed the interim requirements and resumed automatic development. A fresh specification review corrected two omissions. Design review caught an unmerged initial branch mistaken for integration and a missing version check. The revised plan and tasks trace S1–S8 to T06–T10. Earlier document scores do not apply to this revision.

### T06 — Publication during work release

Three tests lost the published round identity during active use, a hold and a failed release. Collect the bound fingerprint independently of the action allowed on the temporary work. A five-case focused run passed, including all three states. See [round 4 F-002](review-code.md#r4-f-002).

### T07 — Attribution after integration

The original helper could establish neither merge state nor an actionable historical inventory. Added a real Git lifecycle in `test_historical_integration_single_proposal_after_retirement`. The default branch must contain independent feature and delivery evidence, and a surviving feature tip must be integrated. A reviewed commit already on the default branch does not establish this. Tests distinguish a fresh branch, an unmerged tip and an unproven retirement. The eight historical examples failed before the changes. The three negative cases passed once integration checks were in place. The other five exposed the separate ledger issue in T08.

B1–B5 (S2, S3, S8) also cover missing and conflicting origins, both directions of the root-parent contradiction before Git lookup, and independent results across layouts. The earlier comparison policy is superseded by [DEC-003](requirements.md#dec-003--base-cleanup-on-branch-ownership-and-merge-status). A misplaced completed publication and a scorecard-only audit stay protected individually. Neither suppresses unrelated verified inventory. Existing positive fixtures now establish actual integrated documents.

### T08 — Use, approval and legacy completion

The old reader pass treated every ledger without a completion field as pending. Resolve timestamp-only ownership against the integrated feature, check available output identities and the old completion baseline and queues, then recheck consumers and holds. Keep uncertain copies when an unscoped pending record refers to a path. Separate actual dependencies from another feature's own outputs. A named old reservation retains its scope. A newer reservation with damaged reader evidence still fails closed.

C1–C5 (S4–S8) cover independent active features with identical content, changed readers, a detached copy, pending obligations, withheld approval, partial selections, unknown entries and lock-time changes. The first integrated run passed 89 of 90 cases. It exposed a ledger still needed by an output missing its manifest. Preserve that ledger. Two further failures reproduced numbered old reservations blocking other features and a partial selection leaving a verified report dependent on a removed ledger. Recognize numbered runs and check the same-checkout resolver independently after ledger removal.

All 28 focused historical, activity and handoff cases passed after correction. In the isolated integration test the original three grants removed the two selected outputs and then their ledger, verified the byte changes and preserved the authored documents. The real PR #98 inspection was read-only. Both installed helpers returned the same two results and ledger, totaling 237,493 bytes with verified merge evidence and three separate actions. No real cleanup was performed.

### T09 — Command integration

D1–D3 (S1, S5, S6) cover the two producers and the cleanup proposal. Five command assertions initially failed. Eight workflow checks and fourteen checks against in-memory renderings then passed. The shared lifetime instructions now keep producer metadata beside the report. An incompatible version or uncertain round requires complete review and reconstruction of unfinished work from formal records. Exact same-feature reuse requires matching version and result evidence. Cleanup checks merge and use independently, accepts all listed locations or a subset and explains the cost of losing evidence.

Rendered the three distribution commands, refreshed this checkout's Codex and Claude integrations and verified both helper copies byte for byte. The distribution and maintainer skill checks, Ruff lint and formatting, type checking across 39 source files, changed Markdown checks and whitespace checks passed.

An additional handoff check initially failed because the instructions did not distinguish reconstructed scenarios from machine-validated incoming records. Both commands now require fresh coverage of the former without manufacturing the latter. The seven focused command checks passed.

### T10 — Acceptance evidence

The first run overlapped command regeneration. Five installer assertions observed different versions during one check. All 63 selected checks passed once the templates were stable. Both early runs also exposed an actual regression. The independent resolver path introduced for partial cleanup offered removal for a locked checkout moved offsite. A surviving Git registration now prevents treating the absent checkout as retired for removal. Seven focused cases passed. The second run also observed the source helper changing before its installed twin. Both partial runs were stopped and excluded from the acceptance counts.

Verification used Python 3.11 on macOS. The fixed baseline initially failed four variants of one handoff text contract. Restored the required wording about a fresh complete review and disclosure of the gap. All 59 targeted checks passed. The final full run of `python -m tests.run_pytest` passed 10 feature-creation tests serially and 4,986 other tests with six workers, with 107 skips. Both runs reported identical test identities. The final XML confirms every prior failure and each of the 17 scenarios has passing evidence. Both helpers matched the source. The distribution checks, maintainer skills, Ruff lint and formatting, static type checks, strict documentation build, Markdown, link and whitespace checks passed. Native Windows and PowerShell execution remain unverified.

| Scenarios | Tests and assertions |
| --- | --- |
| A1–A3 | `test_scoped_and_standalone_rounds`, `test_bound_identity_before_work_release`, `test_bound_round_requires_explicit_result_approval_on_retry` and `test_round_publication_preserves_unknown_evidence` cover allocation, publication, retry and extra files. |
| B1–B3 | `test_historical_integration_needs_evidence_beyond_reviewed_head`, `test_intrinsically_invalid_without_history`, `test_foreign_or_inconsistent_legacy_claim` and `test_locked_checkout` distinguish display, retirement, merge and refusal. |
| B4–B5 | `test_matching_fingerprint_across_layouts`, `test_round_results_preserve_distinct_reviews_of_same_content` and `test_historical_integration_rechecks_legacy_grants` cover equal and different Git revisions, reports, evidence, changed approvals and timestamp ambiguity. |
| C1–C2 | `test_other_active_ledger_protects_its_own_identical_output`, `test_consumers_from_other_features`, `test_unresolved_ledger` and `test_detached_copy_legacy_pending` separate ownership from live and uncertain dependencies. |
| C3–C5 | `test_selected_results_then_ledger`, `test_legacy_selection_leaves_other_results_eligible`, `test_ledger_rechecks_approval_and_active_readers` and the historical lifecycle tests cover subset grants, changes after approval, residue, empty directories and measured removal. |
| D1–D3 | The `test_feature_cache_*` workflow cases check both command producers, round and version selection, reconstructed checks, merge evidence, an explicit batch choice and the reported outcomes. |
| E1 | `test_historical_integration_single_proposal_after_retirement` verifies a single proposal through three removals. `test_s15a_repository_helpers_match_the_maintained_runtime` checks both shipped helpers. |

The previous workflow predates producer metadata. The [fourth review’s open checks](review-code.md#round-4) were reconstructed from the formal record as 14 current scenarios. The [next review](review-code.md#round-5) addressed them independently. No old verdict, cached review coverage or previous result was used as a baseline.

<a id="round-5-treatment"></a>

### Round 5 — Unresolved dependency and ownership checks

The [independent review](review-code.md#round-5) covered all 14 reconstructed scenarios. It found one P1 and seven P2 defects. The primary and both specialists completed their work. The original tests and 146 isolated baseline checks passed. Six additional isolated runs had 24 reproductions and 13 passing controls. The reviewer requested the following checks under the earlier policy.

| Origin | Evidence and remaining check |
| --- | --- |
| [F-001](review-code.md#r5-f-001) | A pending record named a mirror directly. Adding a result path containing a digest removed the protection. Both the attached and detached test copies were deleted under old grants. Check explicit paths to copies, round folders, individual files and ledgers at inventory and locked execution. |
| [F-002](review-code.md#r5-f-002) | A held legacy reservation and a current inconclusive attempt with no fingerprint each suppressed independent cleanup. Distinguish temporary work and unavailable results from published output identities. |
| [F-003](review-code.md#r5-f-003) | A baseline, a defect obligation or maintenance history retained a different feature’s identical content. Verify that local history and explicit reader declarations have different effects. |
| [F-004](review-code.md#r5-f-004) | Among six combinations of owner and round fields, numeric and omitted round identifiers failed with an identical foreign output. Check ownership before and after selected removal. |
| [F-005](review-code.md#r5-f-005) | An older direct result became selectable only after deleting a workflow ledger that never owned it. Check independent resolver evidence with and without that ledger. |
| [F-006](review-code.md#r5-f-006) and [F-007](review-code.md#r5-f-007) | A null base in both records was accepted for two selectors. Both contradictory coverage directions were accepted with a manifest-only scope flag. Check combined intrinsic claims before live history or removal. |
| [F-008](review-code.md#r5-f-008) | A real merge of code and requirements without workflow records failed merge attribution for a completed direct review, before and after retirement. Separate integration evidence from the delivery checks needed for a historical loop. |

The [round 2 mirror repair](#round-2-treatment) applied pending status to named copies. [Round 3](#round-3-treatment) derived an owner for detached copies. [Round 4](#round-4-treatment) protected unknown owners when a pending ledger supplied only a result path. All three approaches reduce use to scope and fingerprint. None preserves an explicit path from a mixed record. This initially appeared to repeat the loss described above. The [correction](#policy-correction) explains why the example did not establish a product defect. The historical comparison repairs also checked individual fields without reconciling all facts across records. The repeat-defect and architecture guards paused automatic edits at this point.

[M-001](review-code.md#round-5) is independently supported by the work and publication rows sharing the same round field in the inventory and ownership lookup. The proposed private classification helper would make those meanings explicit while keeping the existing public interface. Automatic maintenance is enabled. T11 implements the suggestion. All eight review checks were retained for independent reassessment.

<a id="policy-correction"></a>

## Correction to the Round 5 interpretation

The P1 business conclusion of [F-001](review-code.md#r5-f-001) is withdrawn.
The test wrote a `pending.json` ledger with `record` and `mirror` fields.
Neither generation of the workflow was shown to produce this combination.
Inspection of the real historical example did not find it. The test observed
a deletion but established no actual reader or loss of required work.

The [maintainer’s decision](requirements.md#2026-12-20--merge-is-the-feature-cleanup-boundary)
replaced the dependency premise for all feature caches. Once attribution and
integration are established, a grant can cover every requested feature item.
Standalone reviews retain use checks. The independent retention symptoms of
F-002 through F-004 still needed correction. This decision allowed automatic
implementation and re-review to resume.

## Implementation after the merge-policy clarification

### T11 — Distinguishing work release from publication

`inspect_round` separates a private reservation from a bound result, applying
[M-001](review-code.md#round-5) without changing the JSON interface or adding
dependencies. An early whole-round removal failed when the directory still
contained private work. Releasing that work first preserves proof for retry.
An unbound active attempt also lost its identity after work release. The
release now retains the authenticated record when other files remain.
Work-only approval cannot remove a report. The feature module passed 113 tests.

### T12 — Ownership and integration

Direct reviews can establish their own origin alongside an older workflow
ledger. Explicit null comparison bases and contradictory scope declarations
across two records now fail attribution checks. A matching integrated feature
record and, for a surviving branch, ancestry and a feature record at its tip
establish integration. Neither a starting revision alone nor an absent branch
proves delivery. No implementation or review document is required. The
initial isolated policy suite reproduced nine failures in fourteen cases.

### T13 — Applying the selected items

The cleanup inventory resolves a ledger within its own layout and keeps a
timestamp-only legacy association stable as selected reports disappear.
`protect_standalone` handles activity only for reviews without a feature.
A separate regression test initially caught an unnecessary activity check
even when no standalone item was being considered. It now checks both
inspection and locked application. The approval still binds the selected
object, current contents and merge evidence. Unknown siblings survive.

### T14 — Command agreement

Four command assertions failed before the guidance changed. The shared
lifetime fragment and cleanup procedure now distinguish ordinary handoff,
explicit merged-feature cleanup and standalone activity. Both integrations
were regenerated from the maintained sources. Inspection through both
installed helpers agreed on the historical example with two results and
one ledger totaling 237,493 bytes. The real example was read only. All
removal checks ran in disposable fixtures.

### T15 — Integrated verification

The first full run passed 5,008 tests, skipped 107 and failed 26.
While moving activity fixtures to standalone reviews, a test edit also
changed feature attribution in the mount and resolver cases. Restored
their original scope. All 90 affected tests passed on a separate copy.
The corrected test module matched that copy byte for byte.

On macOS and Python 3.11 the pre-review run of `python -m tests.run_pytest`
passed 10 feature-creation cases serially and 5,024 other cases under
`-n 6 --dist worksteal`. There were 107 skips. JUnit comparison confirmed
identical test identities, all 26 corrections and positive evidence for
all 17 scenarios. Native Windows and PowerShell behavior remains unverified.
Distribution and maintainer entry checks, helper byte comparison, Ruff,
type checking of 39 source files, strict site build, Markdown, links and
whitespace checks passed.

| Scenarios | Executable evidence |
| --- | --- |
| A1–A3 | `test_scoped_and_standalone_rounds`, `test_merged_publication_retry_after_private_work_is_removed`, `test_active_unbound_round_only_releases_work_and_keeps_evidence_visible` and the extra-file and redirect cases check separation and retry. |
| B1–B3 | `test_direct_review_after_merge_without_workflow_records`, `test_attribution_metadata` and `test_historical_integration_needs_evidence_beyond_reviewed_head` check direct, missing, contradictory and unmerged origins. |
| B4–B5 | `test_matching_fingerprint_across_layouts` and `test_historical_integration_rechecks_legacy_grants` exercise independent outputs and ambiguous ownership. |
| C1–C2 | `test_feature_grant_does_not_ask_for_occupancy`, `test_merged_grants_survive_new_consumers` and `test_standalone_status_is_independent_of_merged_features` exercise both policies. |
| C3–C5 | `test_ledger_presence_and_layout`, `test_older_direct_result_with_ledger`, `test_selected_results_then_ledger` and `test_ledger_rechecks_content_but_ignores_new_readers` cover stale approval and batch order. |
| D1–D3 | The `test_feature_cache_*` command contracts cover storage, version changes, resumption, merge, selection and standalone use. |
| E1 | `test_historical_integration_single_proposal_after_retirement` and `test_s15a_repository_helpers_match_the_maintained_runtime` verify the historical lifecycle and the two installed helpers. |

<a id="round-6-treatment"></a>

### Round 6 — Recoverable cleanup and independent handoff

The [independent review](review-code.md#round-6) rechecked all five partitions, including the eight checks from [Round 5](review-code.md#round-5). The final merge decision superseded O-5-001 and O-5-003. Five checks were verified. O-5-005 required further evidence. The reviewers confirmed M-001 in T11. The 198 isolated tests passed. Three further runs reproduced eight failures with eleven controls.

| Origin | Independent verification and treatment needed |
| --- | --- |
| [F-001](review-code.md#r6-f-001) | The older default review format permits an absent manifest. A reachable absolute origin could be identified without the ledger, yet blocked an unrelated ledger in the same feature. Test actual reliance on the ledger. |
| [F-002](review-code.md#r6-f-002) | A completed standalone audit has a scorecard but no defect envelope. Preserve that separation and bind the specific audit evidence before offering a grant. |
| [F-003](review-code.md#r6-f-003) | Interrupting removal immediately after the work directory disappeared lost the active reservation in both publication states. The four terminal-state controls stayed visible. Persist the recoverable state first. |
| [F-004](review-code.md#r6-f-004) | The PowerShell resolver reads the Git root directly. The Windows path model proved equivalent paths can have different strings. Native execution remains unverified. |
| [F-005](review-code.md#r6-f-005) | A file at an unavailable sibling directory name survived as required. The selected item was gone but the response reported failure. Retain the completed result when optional pruning cannot proceed. |
| [F-006](review-code.md#r6-f-006) | A redirect in another feature prevented binding and handoff after successful allocation. Both controls without the redirect succeeded. Isolate that namespace while preserving checks on the selected scope and duplicate IDs. |

The [earlier direct-result check](review-code.md#r5-f-005) concerned selection of an independently proven report. Here the manifest-free report blocks a separate ledger and native separators affect direct proof. Neither issue requires an occupancy test.

<a id="round-6-repair"></a>

### Repair 6 — Preserve authorization and recovery across handoff

The previous [six findings](review-code.md#round-6) were reproduced before
the changes. In the new regression cases, ten merge-policy and three audit
checks failed against the earlier runtime. Two command contracts failed
before the source instructions changed. The Windows case exercises the
native-path comparison in a model on macOS.

- [F-001](review-code.md#r6-f-001) and [F-004](review-code.md#r6-f-004).
  A manifest-free result no longer affects an unrelated ledger. Only the
  ledger that identifies that output can be implicated by its missing proof.
  Direct checkout comparison uses native path components for both resolver
  paths. Branch and feature-name checks remain exact.
- [F-002](review-code.md#r6-f-002). A completed standalone audit declares
  `audit_files` at accepted handoff, including its self-contained scorecard
  and any adjacent text logs. The helper records the verified files under
  the existing owner receipt. The result requires explicit selection and an
  idle standalone scope. A changed file, added neighbor, missing declaration,
  hold or incomplete defect report cannot silently become an approved audit.
  The existing defect protocol and result envelope are unchanged.
- [F-003](review-code.md#r6-f-003). Manual release now records the terminal
  owner before removing private work. Six interruption variants require a
  fresh grant and verify that the report survives until authorized.
- [F-005](review-code.md#r6-f-005) and [F-006](review-code.md#r6-f-006).
  Empty-directory pruning follows only ancestors of the selected item.
  Round lookup skips unsafe sibling scopes and still rejects redirected
  targets and duplicate round IDs. Tests check the preserved neighbor,
  measured removal, binding and handoff separately.

The combined runtime and command checks passed 78 cases. After regenerating
the commands and synchronizing both integrations, 16 additional command
and record checks passed. Type checking, strict documentation build, Ruff,
Markdown, whitespace, distribution and installed helper comparisons passed.
Both installed helpers still returned the same three entries in the read-only
historical inspection.

The full regression run passed 5,068 tests with 107 skips on macOS and
Python 3.11. Ten feature-creation tests ran serially, and 5,058 other
tests passed with six workers and work stealing. JUnit verification
accounted for every previous test, all 34 new passing cases and all 17
scenarios. Native Windows and PowerShell execution remains unverified.

<a id="round-7-treatment"></a>

### Round 7 — Secondary errors and incorrect dependencies

The [seventh review](review-code.md#round-7) confirmed the original
[direct-result grant](review-code.md#r5-f-005), interrupted handoff recovery
and native separator handling. The 232 isolated tests passed. Four checks
from [Round 6](review-code.md#round-6) remained open. Their first repairs
addressed the original examples but left distinct paths unchecked.

- [F-001](review-code.md#r7-f-001) extends [F-005](review-code.md#r6-f-005).
  Limiting pruning to ancestors did not isolate its errors. In two temporary
  repositories the selection disappeared yet the helper returned a failure.
- [F-002](review-code.md#r7-f-002) extends [F-002](review-code.md#r6-f-002).
  Normalizing protocol names also changed log names. Two mixed-case files
  prevented the new audit receipt on the local filesystem.
- [F-003](review-code.md#r7-f-003) extends [F-006](review-code.md#r6-f-006).
  A file at the legacy round location still blocked four modern operations
  before the new scoped lookup could run.
- [F-004](review-code.md#r7-f-004) extends [F-001](review-code.md#r6-f-001).
  The first fix narrowed the check to matching fingerprints. A reachable
  old output or a new unbound result still suppressed an independently
  attributable ledger. The original [Round 5 case](review-code.md#r5-f-005)
  concerned the opposite direction, a ledger preventing a direct grant.

One probe put an arbitrary file inside a legacy result. An earlier approved
result can contain nested verification data, as exercised in
`test_s13a_history_retry_preserves_identity_until_payload_is_gone`. The old
protocol has no per-file inventory. The operator must understand the full
scope of the selection and retain a location with unidentified contents.
There was no evidence for a new restriction based on file names.

<a id="round-7-repair"></a>

### Repair 7 — Scope checks and accurate results

The [seventh review](review-code.md#round-7) exposed related paths left out
of the first changes. Before repair the affected merge, audit and historical
checks reproduced twenty failures, plus two command expectations.

- [F-001](review-code.md#r7-f-001). Treat all optional ancestor checks as
  separate from the measured removal. Failure to remove an empty directory
  preserves the success and byte counts of the selected operation and
  reports the directory and reason in `prune_warning`. Errors removing
  the selected item still fail that operation.
- [F-002](review-code.md#r7-f-002). Use actual directory-entry names when
  validating an audit declaration and reading its receipt. A mixed-case
  log now survives handoff with its spelling intact. A different declaration,
  duplicate file or subsequent rename does not gain approval.
- [F-003](review-code.md#r7-f-003). Apply legacy storage checks to legacy
  operations. Independent current reservations, binding, finish and removal
  no longer depend on a usable legacy container. Actual targets, the
  repository boundary, mount checks and duplicate IDs remain protected.
- [F-004](review-code.md#r7-f-004). Mark an old ledger as necessary evidence
  only where the legacy result actually needs it to recover missing history.
  Two earlier tests required retention even with reachable history. Those
  assertions conflated a matching fingerprint with dependence. The tests
  now verify the independently established ledger can be removed and the
  protected report remains visible. A separate missing-history case still
  checks protection of the sole supporting evidence.

The 141 focused cases passed. Both clients were regenerated. The cleanup
command now discloses the whole older result and its nested verification
material before authorization and keeps the location if any content is
unknown or unrelated. It reports retained empty directories separately.
Both helpers still match the maintained runtime and the unchanged read-only
historical inventory. Distribution, maintained skills, type checking,
formatting, lint, link, Markdown, site build and whitespace checks passed.

The full macOS Python 3.11 suite passed 5,093 tests with 107 skips.
Ten creation cases ran serially and 5,083 other tests passed with six
workers and work stealing. JUnit verification matched all 17 scenarios.
Four previous identities expanded into parameterized tests. All 29 new
or renamed checks passed, a net gain of 25. Native Windows and PowerShell
runs remain unavailable.

<a id="round-8-treatment"></a>

### Round 8 — Independent legacy discovery and origin checks

The [incremental review](review-code.md#round-8) reproduced three issues in disposable repositories. The previous fixes for scoped publication and handoff, exact audit spelling and measured removal passed. No change to the confirmed cleanup rule is required.

- [F-001](review-code.md#r8-f-001) affects metadata inspection before listing an old directory. Modern allocation and handoff still work. Prior repairs concerned sibling lookup and validation of the legacy root during reservation. This failure occurs in the separate inventory walker.
- [F-002](review-code.md#r8-f-002) attributes a detached clone using the directory name even when the source switched to an unmerged branch. A matching checkout and an attached branch gave the expected controls.
- [F-003](review-code.md#r8-f-003) concerns an exact base object reclaimed by Git. This loses a real association, whereas the earlier false ledger dependencies are fixed. The dangling and reachable controls passed.

These distinct causes have not survived two verified repairs. All three are actionable under the existing ownership and integration requirements. Keep the unresolved historical checks linked to their original observations. No automatic maintenance suggestion or scenario decision was received.

<a id="round-8-repair"></a>

### Repair 8 — Discovery, detached copies and reclaimed history

Six of seven new scenarios failed before the repair. The independent
review control stayed protected. All seven passed after the corrections.

- [F-001](review-code.md#r8-f-001). Isolate errors at the old location
  while checking entry metadata, probing for Git storage or enumerating
  children. The inaccessible item remains unavailable. A verified feature
  can still be inspected and removed. The test denies each lookup separately
  in the same inventory and checks the old independent grant is rejected.
- [F-002](review-code.md#r8-f-002). Check a managed source's registered
  branch and its history before attributing a detached copy to its directory
  name. The test covers a switched source, a source switched back while the
  mirror retained a different commit, and a branch change after approval.
- [F-003](review-code.md#r8-f-003). When Git cannot resolve a full base ID
  and the review recorded no separate base SHA, check the object directly.
  This distinguishes unavailable history from conflicting evidence. After
  reclaiming a temporary comparison commit, the bound feature result remains
  selectable. An older report that actually needs the ledger stays visible
  with that ledger protected. An independent review keeps its own checks.

Both installed helpers match the maintained source. Distribution and
maintainer checks, type checking, lint, formatting, the strict site build,
Markdown, relative links and whitespace checks passed. Both hosts returned
the same read-only historical inventory for PR #98. No real cleanup ran.

The full macOS Python 3.11 suite passed 5,100 tests with 107 skips.
Ten creation cases ran serially and 5,090 other tests passed with six
workers. JUnit comparison confirmed that all earlier passing tests and
all seven additions passed. All 17 task scenarios had successful checks.
Native Windows and PowerShell execution remains unverified.

<a id="round-9-treatment"></a>

### Round 9 — Shared revisions and explicit checkout arguments

The [ninth review](review-code.md#round-9) confirmed that metadata, listing and lookup failures in old cache containers no longer obstruct independent modern operations. The earlier distinct-commit and bare-ID reproductions passed. Each of the two remaining Round 8 defects has had one verified repair. The older false ledger association no longer occurs. The missing association below has a separate trigger.

- [F-001](review-code.md#r9-f-001) concerns a disposable clone, not the original checkout. A shared commit masks the different branch that the clone still identifies. The behavior was reproduced with the documented local clone sequence.
- [F-002](review-code.md#r9-f-002) failed in both directions between registered worktrees. The Bash resolver returned the exact raw argument and absolute destination. The matching absolute and local calls succeeded.
- [F-003](review-code.md#r9-f-003) reproduced a missing ledger dependency as well as lost cleanup eligibility. Even though the original independent-ledger controls passed, the affected historical checks remain open until the revision expression cases pass.

The findings require no change to merge policy or new maintenance decision. The permission fix, new resolver case and reproduced controls establish progress.

<a id="round-9-repair"></a>

### Repair 9 — Corroborating origin and handling valid selectors

Eight failures were reproduced in the focused cases. The clone fixture
initially included the detached HEAD display in its local branch list.
Listing actual branch references then confirmed both incorrect grants.

- [F-001](review-code.md#r9-f-001). Read the clone's retained branch
  with the same checked loose or packed reference reader used for attached
  mirrors. Verify that the selected commit is in that branch's history and
  that the branch agrees with the live managed source. This protects the
  first uncommitted review and a review of an earlier shared commit.
- [F-002](review-code.md#r9-f-002). Compare a relative explicit argument
  with the canonical relative path between the registered origin and the
  resolved destination. Binding now survives removal of either checkout.
  An intervening detour and a different checkout with the same feature
  name fail before publication.
- [F-003](review-code.md#r9-f-003). Query the original object when Git
  cannot peel a recorded base expression. Missing history is distinct from
  a lookup failure on an existing object. The new checks cover parent and
  peel forms, independent results and a retired ledger dependency.

All 19 targeted cases passed. Distribution, both installed helpers,
maintainer entry checks, type checking of 39 source files, lint, formatting,
strict site build, Markdown, relative links and whitespace checks passed.
Both installations still returned the same read-only PR #98 inventory.

The macOS Python 3.11 suite passed 5,111 tests with 107 skips, including
10 serial passes and 5,101 passes with six workers. JUnit comparison
confirmed all 17 task scenarios. Three checks expanded into parameterized
cases. The 14 added or renamed checks all passed, a net gain of 11.
Native Windows and PowerShell were unavailable. A read-only comparison
with origin/main at 2cfe4047 still shows overlapping changes that need
reconciliation in the installation manifest and test_cleanup_runtime.py
when integrating. The reviewed checkout was not rebased.

<a id="round-10-treatment"></a>

### Round 10 — Repeated attribution failures and controlled stop

The [tenth review](review-code.md#round-10) verified five of seven incoming checks, including the original managed checkout and exact commit cases, the relative argument and both earlier ledger checks. All 25 prior reproductions and controls passed in a fresh isolated copy. Two additional runs exposed five failures among 18 cases.

- [F-001](review-code.md#r10-f-001) · P2. [Repair 8](#round-8-repair) checked the registered source and branch ancestry. [Repair 9](#round-9-repair) checked the detached clone’s retained branch. Both still relied on the managed worktree layout to select that logic. The [configuration opt-out](../2026-1003-204985-feature-worktrees/requirements.md#need-002-enable-worktree-isolation-by-default-with-a-configurable-opt-out) permits feature work in the primary checkout. Two unmerged cases permitted removal of disposable test copies. An integrated case lost its association. Seven controls passed.
- [F-002](review-code.md#r10-f-002) · P3. The same repairs addressed reclaimed comparison commits and revision suffixes. They did not handle a full annotated tag ID with a separately recorded commit. Two genuine resolver manifests lost their removal actions after reclamation. The underlying commit survived. All six controls passed.

The repeated-defect guard stopped automatic editing after two verified attempts for each class. The 5,111 passing tests, 107 skips and 275 targeted review passes do not close either finding. No cleanup of a real cache, commit or push was performed.

The [common repair](#round-10-repair) addressed the two causes.
[Round 11](review-code.md#round-11) verified O-9-001, O-9-003,
O-10-001 and O-10-002 after the targeted checks and full suite.

<a id="round-10-repair"></a>

### Repair 10 — Resuming with a common attribution rule

After the controlled stop, the maintainer approved a common treatment for
both classes, full verification and independent review. The confirmed
feature and standalone policies did not change. The two new checkout tests
and both bound feature cases failed before the repair. Both independent
review controls passed.

- [F-001](review-code.md#r10-f-001). Discover the retained local branch of
  a detached clone using loose and packed references for every source.
  Verify the selected commit against the clone's branch. A managed source
  also provides a registration and directory name to check for conflicts.
  A primary checkout and a custom worktree now both preserve the feature
  association through a switch to main. Unmerged copies are protected.
  Integration allows an explicit grant for the selected copy only.
- [F-002](review-code.md#r10-f-002). Check original Git inputs at binding.
  When inspecting a bound feature, check the repository, directory, feature,
  recorded evidence digests and actual payload. Reuse that verified identity
  without resolving historical selectors again. For unbound and standalone
  reviews, distinguish an unavailable root object from a failed expression
  on an existing object regardless of selector spelling. An incorrect tag
  still fails initial binding. A reclaimed tag cannot release an independent
  review whose history cannot be established.

All six additional checks and the broader group of 127 tests passed.
Both installed helpers were synchronized from the maintained source.

Full macOS Python 3.11 verification passed 5,117 cases with 107 skips.
Ten ran serially and 5,107 passed with six workers. A JUnit comparison
confirmed all earlier passes and all six additions. Each of the 17 task
scenarios has passing checks. Distribution and maintainer checks, helper
parity, type checking of 39 files, lint, formatting, the strict site build,
Markdown, relative links and whitespace passed. Both hosts returned the
same three items and 237,493 bytes in the read-only PR #98 inventory.
Windows and PowerShell could not be run natively on this host.

<a id="round-11-treatment"></a>

### Round 11 — Contradictory ledger ownership

The [eleventh review](review-code.md#round-11) confirmed the common treatment of primary and linked clones and the separation of publication from subsequent inspection. All four earlier checks closed. The remaining findings concern explicit ownership conflicts in a ledger.

- [F-001](review-code.md#r11-f-001). The test used the old interface to retain a real round, paired it with a test ledger in the historical format, and removed the feature branch, checkout and registration. A different integrated feature shared the timestamp. The exact round ID contradicted the inferred owner, yet the temporary ledger was offered and removed. Other reservation IDs and unrelated modern rounds did not establish a conflict. The round state itself does not determine eligibility.
- [F-002](review-code.md#r11-f-002). A fresh clone at the same path inherited the old ledger's feature label in both layouts. Removal was blocked. The incorrect display was confined to inventory and filtering. The original checkout controls passed.

These new cases concern affirmative contradictory identities. Neither changes the confirmed merge rule. No scenario decision or maintenance action is pending.

<a id="round-11-repair"></a>

### Repair 11 — Resolving conflicting ledger identities

Three of six additional cases reproduced the findings before the repair.
The same-owner, different-ID and separate modern layout controls passed.

- [F-001](review-code.md#r11-f-001). Read verified old reservation owners
  before historical results can consult a ledger. Reconcile only matching
  old reservation IDs with the claimed owner both when checking the ledger
  itself and when using it as corroboration for an older result. No hold or
  activity check is involved. A missing reservation does not invalidate an
  otherwise independently verified ledger.
- [F-002](review-code.md#r11-f-002). Separate an explicitly different
  repository identity from a historical ledger with no such field. A fresh
  clone at a reused path now lists the foreign ledger only in the repository
  inventory with its retention reason. A previous approval cannot remove it.

All six new cases and the broader 183-case selection passed. Both hosts
were synchronized from the maintained code.

The Python 3.11 suite on macOS passed 5,123 tests with 107 skips.
Ten ran serially and 5,113 passed on six workers. The JUnit comparison
verified all 17 scenarios, all previous passes and six additions. Both
installed helpers returned the same three historical PR #98 locations
and 237,493 bytes on read-only inspection. Distribution, maintainer
checks, script parity, type checking, lint, formatting, Markdown, strict
site build, whitespace and link checks passed. Windows and PowerShell
remain unverified on a native host.

<a id="round-12-treatment"></a>

### Round 12 — A surviving foreign reservation

The [twelfth review](review-code.md#round-12) confirmed that both layouts reject an explicitly foreign ledger. Its [F-001](review-code.md#r12-f-001) combined repository path reuse with a surviving legacy reservation. The first repair indexed only successful owner validations. A rejected reservation disappeared from the ownership check even though its exact ID remained on disk.

The previous approval correctly failed after the replacement. A newly issued grant then removed the temporary ledger. A second check found that a retired result could borrow the same conflicting ledger as corroboration. Released reservations and unrelated IDs passed. This is one remaining defect after one verified ownership repair. There is no new use or completion condition.

<a id="round-12-repair"></a>

### Repair 12 — Distinguishing absent and rejected reservations

The [remaining issue](review-code.md#r12-f-001) reproduced before the
repair. A rejected owner record had the same effect as an absent one.
Record the observed old round ID before validating the owner. An exact
reference can be used only if that ID has been released or its owner
is consistent. A container that cannot be examined provides no proof of
absence. Apply this distinction both to the ledger itself and to any
historical result that needs that ledger as evidence.

A new clone at the same path could no longer obtain a fresh removal
grant for the old ledger or use it as proof for the retired result.
The same-repository, released and other-ID controls remained independent.
All ten specific cases and the wider 187-test selection passed. The two
installed helpers were regenerated from source.

A remote default-branch lookup stalled during the previous archive check.
The resolver's local fallback selected the same origin/main tracking
reference at 2cfe4047. The entire manifest and the non-record projection
matched the original. Archive verification resumed against that baseline
without changing Git configuration or replaying the document update.

The full macOS Python 3.11 run passed 5,127 tests with 107 skips.
Ten cases ran serially and 5,117 passed on six workers. All previous
passes and four additions were confirmed in JUnit. Each of the 17
scenarios passed its mapped checks. Both installed helpers matched
the maintained source and returned two results and one ledger totaling
237,493 bytes for PR #98 on read-only inspection. Distribution, maintainer
entry checks, type checking of 39 files, lint, formatting, Markdown,
portability, links, whitespace and the strict site build passed. Native
Windows and PowerShell runs remained unavailable.

<a id="round-13-treatment"></a>

### Round 13 — Legacy ownership after a repository move

The [incremental review](review-code.md#round-13) verified the old same-layout reservation check. Its original detached checkout case now passes. Independent testing reproduced two further errors using real Git operations and old-format fixture records. The historical PR #98 ledger format includes a round ID and an output fingerprint. The replacement scenarios were confined to temporary repositories.

- [F-001](review-code.md#r13-f-001). A normal branch has the same checkout, branch name and feature directory for a workflow as for a direct review. The direct path bypassed the contradictory reservation identified by the output row. The stale grant failed. New grants removed the old result in both the regular manifest and relative-feature cases. The detached control retained it. This keeps the result side of [Round 12 F-001](review-code.md#r12-f-001) open.
- [F-002](review-code.md#r13-f-002). After normal release, moving the repository, repairing the Git worktree association and cloning into the original location left the previous linked worktree intact. Inspection rejected its output. The missing identity then looked like a removed result to the ledger check. A new grant removed the old ledger despite the surviving output. Same-repository and genuinely removed controls passed.

The [first repair](#round-11-repair) added reservation evidence. The [second](#round-12-repair) preserved rejected reservation IDs. Both verified repairs still left a path that drops contradictory ownership evidence for the same recorded legacy output. Under the repeated-defect guard, automatic editing paused. The [next repair](#round-13-repair) reconciled the recorded output,
ledger and reservation before both inventory and execution. [Round 14](review-code.md#round-14)
verified the original defects and controls.

<a id="round-13-repair"></a>

### Repair 13 — Checking both sides of a recorded legacy output

The maintainer approved resumption after clarifying that a cleanup approval
applies to the items in the inspected repository. A new clone can find
the old external directory by path. Invalidating the old approval alone
cannot prevent a fresh proposal from claiming the previous owner's files.

- [F-001](review-code.md#r13-f-001). Validate even branch and relative
  results against a conflicting identity on their own recorded output.
  Only the matching historical location and row can introduce a conflict.
  A review with no relevant output row remains independent.
- [F-002](review-code.md#r13-f-002). Look up the recorded location among
  observed entries, including entries that failed verification. A rejected
  result cannot justify a grant for its ledger. A removed result no longer
  makes a claim, so a verified ledger can still be removed last.

Both operations use the same reconciliation before filtering, including
the locked refresh. A conflicting entry stays in the unfiltered list.
Five of 17 targeted tests failed before the change, including a detached
result that was correctly retained but still appeared in the feature list.
All 17 passed after the repair. Seven new cases cover these changes and
their controls. The two installed helpers were regenerated from source.

The full Python 3.11 run on macOS passed 5,132 cases, skipped 107 and
timed out on two installation invocations of the unchanged review-context
script. A first serial retry still exceeded the 30-second limit. The script
completed on the retained fixture with identical output in two locales.
Running both installation cases serially with the system-selected Xcode Git
executable directly on PATH passed with the original timeout. Both Git
entry points reported Apple Git 2.39.5. No product, timeout or machine
configuration was changed to obtain that result.

JUnit reconciliation verified 5,134 distinct passes across these runs,
107 skips, no lost tests and passing checks for all 17 task scenarios.
Both installed helpers returned the same three PR #98 locations and
237,493 bytes on read-only inspection. Distribution, maintainer entry
checks, script parity, type checking of 39 files, lint, formatting,
Markdown, strict site build, whitespace and link checks passed.
Native Windows and PowerShell remain unverified.

<a id="round-14-treatment"></a>

### Round 14 — Legacy output checks verified

The [incremental review](review-code.md#round-14) closed [Round 12 F-001](review-code.md#r12-f-001) and [Round 13 F-001](review-code.md#r13-f-001) and [F-002](review-code.md#r13-f-002). The three reviewers independently traced the retained reservation, rejected output and original repository evidence. Ordinary branch, relative and detached results respected the same conflicting ownership record. A removed result allowed ledger-last cleanup, and unrelated reviews remained independently selectable.

All 298 isolated tests and 31 additional reproductions and controls passed. There were no open findings, scenario decisions or maintenance items. The [next complete review](review-code.md#round-15) assessed that implementation from scratch.

<a id="round-15-treatment"></a>

### Round 15 — Two historical reservation formats

The [complete review](review-code.md#round-15) evaluated the current implementation without earlier findings. The default environment also passed both installation cases again in under ten seconds each after load dropped. A clean rerun of the entire suite passed 5,134 tests with 107 skips, including 12 serial cases and 5,122 passes with five workers. The separate isolated review selection passed 298 cases.

- [F-001](review-code.md#r15-f-001). The earlier repairs dealt with owner validation and propagation after reading an ID. This case fails earlier, while extracting the ID. A historical workflow wrote the sequence number in `round` and the identity in `reservation`. Read-only inspection found five such rows, including two matching retained ownership files. The PR #98 example instead uses `round` for its ID. The numbered case allowed deletion of a ledger after retirement of a different branch with the same timestamp. It also reproduced three erroneous legacy output and ledger removals after repository replacement. Eleven controls passed. No real cache was removed.
- [M-001](review-code.md#round-15). The explanation for a historical mirror still asks for an idle check on a merged feature. Static inspection confirmed that the operation itself respects the policy. The enabled maintenance rule calls for wording specific to the review type while preserving approval and removal behavior.

<a id="round-15-repair"></a>

### Repair 15 — Reading established legacy identities

[Round 15 F-001](review-code.md#r15-f-001) was verified before editing.
Three new test cases reproduced the wrong proposal with a numbered
legacy reservation. The released control passed. The old-layout reader
now collects valid 32-character IDs from both recorded fields. Numeric
ordinals have no identity of their own. Each existing consumer uses that
same reader, so ledger selection, historical corroboration and checks
on specific output rows all see the same reservation. New publications
retain their original ID contract.

[Round 15 M-001](review-code.md#round-15) was applied after confirming
that the legacy clone explanation contradicted the feature rule. Both
kinds of mirror require disposable contents. Only an independent mirror
asks the operator to confirm inactivity. The inventory fields, eligibility
and ownership checks are unchanged. Attached and detached feature mirrors
and independent copies exercise the wording.

All 30 targeted checks passed. A clean full run with the default Git
executable passed 5,138 tests and skipped 107. Twelve tests ran serially
and 5,126 passed with five workers. The JUnit comparison matched all
previous tests, all four additions and all 17 scenarios. The isolated
project checks included distribution, installed helper parity, maintainer
entries, Ruff, type checking of 39 source files, Markdown, links, whitespace
and a strict site build. Both installed helpers returned the two original
PR #98 results and ledger totaling 237,493 bytes on read-only inspection.
Native Windows and PowerShell checks were unavailable.

<a id="round-16-treatment"></a>

### Round 16 — Both historical encodings verified

The [incremental review](review-code.md#round-16) closed [Round 15 F-001](review-code.md#r15-f-001) and verified the application of [M-001](review-code.md#round-15). All three reviewers confirmed that both legacy reservation formats are checked in the old layout. A sequence number alone identifies no reservation. Feature mirrors ask for a disposable-content check and independent ones also ask for an inactivity check.

The isolated verification passed 302 tests. All 15 additional cases passed, including the four earlier failures. No finding, scenario decision or maintenance item remained open. The [next review](review-code.md#round-17) assessed the complete target without prior conclusions.

<a id="round-17-treatment"></a>

### Round 17 — Complete feature acceptance

The [complete review](review-code.md#round-17) started from the current
code, command definitions, tests and requirements. The primary and two
specialists assessed 35 visible paths without the two process records.
The implementation fingerprint matches [Round 16](review-code.md#round-16).
The two rounds retain separate reports. The isolated copy passed all 302
selected checks. The [full suite](#round-15-repair) passed 5,138 cases
with 107 skips. All 17 task scenarios have passing regression evidence.

A merged feature's verified items can be selected together. Unrelated
reviews remain separate. The actual PR #98 cache was inspected read-only.
Destructive tests used temporary repositories. Automatic release affected
only temporary verification work. The formal reports remain independent
of cache availability.

Native Windows and PowerShell verification was unavailable on this macOS
host. The reviewed worktree is based on `4b5c33fa`. A read-only preview
against `origin/main` at `2cfe4047` identified overlapping edits in
`.codexspec/installation.json` and `tests/test_cleanup_runtime.py`.
Integration, commits and publication are outside this delivery.
