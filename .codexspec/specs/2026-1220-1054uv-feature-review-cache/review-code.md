# Code review record — Review caches by feature

## Current review status

[Round 17](#round-17) · complete · **PASS** on sha256:b9059888aa9ce3448bf7c2943f2da07389960ad822e9fe3f0c5497d432ef3d82. See the [implementation record](implementation.md#round-17-treatment).

The [maintainer’s clarification](requirements.md#2026-12-20--merge-is-the-feature-cleanup-boundary)
supersedes the feature-use premise of [Round 5 F-001](#r5-f-001). Its
synthetic input was never established as a real producer record.
See the [correction and verification](implementation.md#policy-correction).
The original reports below preserve their historical conclusions.

## Review history at a glance

The first four rounds predate the producer-version field. Their formal reports remain historical evidence. Round 5 reconstructed the earlier checks. The [policy clarification](implementation.md#policy-correction) governs all later decisions on use. Each fingerprint below identifies the reviewed content. Separate links distinguish repeated reviews of the same content.

| Round | Producer | Scope | Content | Verdict | Changes and evidence |
| --- | --- | --- | --- | --- | --- |
| [R1](#round-1) | Unrecorded | Complete | `c80e5b28a7c6` | FAIL | [Treatment](implementation.md#round-1-treatment) |
| [R2](#round-2) | Unrecorded | Complete | `279e5064fc8c` | FAIL | [Treatment](implementation.md#round-2-treatment) |
| [R3](#round-3) | Unrecorded | Incremental from [R2](#round-2) | `ebdeb6dd0943` | FAIL | [Treatment](implementation.md#round-3-treatment) |
| [R4](#round-4) | Unrecorded | Complete | `7ef59fcead81` | FAIL | [Treatment](implementation.md#round-4-treatment) |
| [R5](#round-5) | 0.7.34 | Complete | `9943c576b862` | FAIL | [Treatment](implementation.md#round-5-treatment) |
| [R6](#round-6) | 0.7.34 | Incremental from [R5](#round-5) | `9ea376c2f86e` | FAIL | [Treatment](implementation.md#round-6-treatment) |
| [R7](#round-7) | 0.7.34 | Incremental from [R6](#round-6) | `9d8fdcc78041` | FAIL | [Treatment](implementation.md#round-7-treatment) |
| [R8](#round-8) | 0.7.34 | Incremental from [R7](#round-7) | `ab1e7b08c153` | FAIL | [Treatment](implementation.md#round-8-treatment) |
| [R9](#round-9) | 0.7.34 | Incremental from [R8](#round-8) | `2abfa0df16b8` | FAIL | [Treatment](implementation.md#round-9-treatment) |
| [R10](#round-10) | 0.7.34 | Incremental from [R9](#round-9) | `adf45c5b434b` | FAIL | [Treatment](implementation.md#round-10-treatment) |
| [R11](#round-11) | 0.7.34 | Incremental from [R10](#round-10) | `6b2fdf408151` | FAIL | [Treatment](implementation.md#round-11-treatment) |
| [R12](#round-12) | 0.7.34 | Incremental from [R11](#round-11) | `18e9b97ced74` | FAIL | [Treatment](implementation.md#round-12-treatment) |
| [R13](#round-13) | 0.7.34 | Incremental from [R12](#round-12) | `9a8ebbf0f3d7` | FAIL | [Treatment](implementation.md#round-13-treatment) |
| [R14](#round-14) | 0.7.34 | Incremental from [R13](#round-13) | `9d1251ac9d9a` | PASS | [Treatment](implementation.md#round-14-treatment) |
| [R15](#round-15) | 0.7.34 | Complete | `9d1251ac9d9a` | FAIL | [Treatment](implementation.md#round-15-treatment) |
| [R16](#round-16) | 0.7.34 | Incremental from [R15](#round-15) | `b9059888aa9c` | PASS | [Treatment](implementation.md#round-16-treatment) |
| [R17](#round-17) | 0.7.34 | Complete | `b9059888aa9c` | PASS | [Treatment](implementation.md#round-17-treatment) |

## Review rounds

<a id="round-1"></a>

### Round 1 — complete

<a id="r1-f-001"></a>
<a id="r1-f-002"></a>
<a id="r1-f-003"></a>
<a id="r1-f-004"></a>
<a id="r1-f-005"></a>
<a id="r1-f-006"></a>
<a id="r1-f-007"></a>
<a id="r1-f-008"></a>

#### Verdict

**FAIL** — The selected change can remove data still in use and omit historical evidence.

#### Scope

Default complete review of 2026-1220-1054uv-feature-review-cache at HEAD and origin/main 4b5c33fa252214bd018703ab004b8d02068b4480 (also the merge base). 20 modified and 12 untracked files, no committed or staged delta. Accounted for 30 selected entries by inspection or distribution checks, plus two excluded process records. Reviewed fingerprint sha256:c80e5b28a7c63c12ac8af5a4d11e4d03bf78dd6d00eaa559d2cb037b8a308f5a. Reviewer decision mode. The isolated primary and two independent specialists examined authorization, filesystem identity, parsing, persistent state, reader lifetimes and command compatibility.

#### Findings

**F-001 · P1 · src/codexspec/cleanup_runtime.py:1515** — Discovery compared literal spellings of scoped resources. A case-insensitive volume can admit a reader under an existing Rounds spelling. Discovery then treats the directory as unknown. The active reader can lose its input. Equivalent feature, results and ledger spellings need the same identity check. Honor physical aliases for all supported namespaces while leaving distinct siblings separate.

**F-002 · P1 · src/codexspec/cleanup_runtime.py:1793** — Locked selection excluded unclassified peers. After approval, a file, link or mounted node can appear at the other layout’s matching result location. A fresh inventory retains both, but the single-item retry omits the peer and can remove the original. Evaluate every potential duplicate in both inspection and execution.

**F-003 · P1 · src/codexspec/cleanup_runtime.py:1775** — Older holds lost their consumer protection. A legacy caller retains a round for reproduction, interruption or uncertain use without declaring readers. The helper can delete evidence before the hold has been released. Protect unbounded legacy use for the lifetime of the hold.

**F-004 · P1 · src/codexspec/cleanup_runtime.py:1643** — Legacy activity protected only listed fingerprints. An active older ledger identifies a feature by timestamp and a recorded result without naming it explicitly. Other results for the same active feature can still be offered for removal. Apply the inferred scope consistently to every potentially affected item.

**F-005 · P2 · src/codexspec/cleanup_runtime.py:1264** — Display depends on successful deletion checks. A review can be incomplete or a bound result can outlive the only reference to its reviewed commit. The feature filter loses attributable results when verification or live history fails. Keep independently attributable results visible without granting removal.

**F-006 · P2 · src/codexspec/cleanup_runtime.py:1668** — Retired worktree detection depended on deregistration and path spelling. The checkout has disappeared but its Git registration remains prunable, or the native resolver uses Git-style path separators. Both the result and ledger derived from it disappear from the exact feature inventory. Recognize consistent recorded origins after removal with or without stale registration.

**F-007 · P2 · src/codexspec/cleanup_runtime.py:1801** — A failed use scan prevented other ledger attribution. One interrupted ledger cannot be parsed. Even a valid unrelated ledger is hidden by the global use guard. Keep valid ledgers visible while retaining uncertain data and never reading mounted evidence.

**F-008 · P2 · src/codexspec/cleanup_runtime.py:1681** — The historical fallback did not validate all claims. An explicit override or maintenance fingerprint conflicts, or the recorded target is null. The filter can claim a contradictory result or terminate inventory with an unhandled type error. Validate claim agreement and types before reconciliation. Keep ambiguous data out of feature selection.

##### Maintenance Suggestions

M-001 · CLAUDE.md:332 — The convergence section presents the previous result and ledger locations as current. Point maintainers to the scoped storage section and identify the old layout as read compatibility. Developers extending review callers will see one consistent location rule. Documentation only. Preserve access to older reviews.

#### Requirements Coverage

Complete for the selected feature. Checked new and legacy storage, post-removal discovery, consumer protection, duplicate locations, individual grants, closure and independent formal records against S1–S7. Each finding has a corresponding open verification obligation.

#### Verification Summary

In an independent selected-state copy, verified Python, pytest and package resolution inside the copy. After supplying the matching Python runtime library, distribution checks, Ruff lint and format checks and 60 targeted tests passed. Two additional filesystem probes reproduced F-001 and F-002. Three lifecycle probes reproduced F-003, F-005 and F-006. The other findings follow from checking the recorded input fields, use collector and filtering branches. The coordinator verified unchanged source status and content around these checks.

#### Coverage Gaps

No missing mandatory evidence. The checks ran on macOS. Windows-specific behavior was examined statically. Recheck O-001, O-002, O-003, O-004, O-005, O-006, O-007, O-008 against their respective findings before acceptance.

#### Archival navigation

[Implementation and verification](implementation.md#round-1-treatment)

<a id="round-2"></a>

### Round 2 — complete

<a id="r2-f-001"></a>
<a id="r2-f-002"></a>
<a id="r2-f-003"></a>
<a id="r2-f-004"></a>
<a id="r2-f-005"></a>
<a id="r2-f-006"></a>
<a id="r2-f-007"></a>
<a id="r2-f-008"></a>
<a id="r2-f-009"></a>

#### Verdict

**FAIL** — The selected change leaves some active inputs and conflicting evidence eligible for deletion. Historical filtering also omits valid records.

#### Scope

Default complete review of 2026-1220-1054uv-feature-review-cache at HEAD and merge base 4b5c33fa252214bd018703ab004b8d02068b4480 against origin/main 7bba6d2728162b1f7469d8b115352e9848a11ce3. 21 modified and 12 untracked files, no committed or staged delta. Accounted for 31 selected entries by inspection or distribution checks, plus two excluded process records. Reviewed fingerprint sha256:279e5064fc8cef47485ce269db94f1e605a4f053a56a26f39ec923a9fa3f11ed. Reviewer decision mode. The isolated primary and two independent specialists examined authorization, filesystem identity, parsing, persistent state, reader lifetimes and command compatibility. The prior baseline could not supply reusable evidence. Rechecked O-001 through O-008 and the storage guidance from current sources. O-003 and O-007 passed. The other six checks remain open. The current maintainer guide describes both scopes.

#### Findings

**F-001 · P1 · src/codexspec/cleanup_runtime.py:1667** — The legacy consumer scan uses a different filename spelling from inventory. A case-insensitive volume can expose one active ledger under both upper and lower case spellings. The consumer scan drops the inferred timestamp scope. An unlisted result in the same feature can retain its deletion grant. Reconcile ledger names by physical identity on every use path.

**F-002 · P1 · src/codexspec/cleanup_runtime.py:1652** — Conflicting ledger scopes protect only the storage location. An unfinished ledger stored under A names B and lists only some readers. The same ambiguity can affect older timestamp ledgers. Unlisted work in B remains eligible while the ledger could still depend on it. Protect all plausible active scopes and referenced results, keeping unrelated verified scopes eligible.

**F-003 · P1 · src/codexspec/cleanup_runtime.py:1585** — An inaccessible legacy results directory hides possible peers. A link or mount replaces the entire older container after approval. The locked check sees the container and misses its potential contents. A conflicting peer cannot be ruled out and the approved copy remains removable. Retain matching candidates whenever a possible peer container cannot be inspected safely.

**F-004 · P2 · src/codexspec/cleanup_runtime.py:1751** — Comparison bypasses volume checks during a second traversal. A nested mount is visible to the native mount check but absent from the mount table. One tree walk rejects it while the payload comparison reads through it. An incomplete comparison can authorize removal of the other copy. The spelling of the ownership file can also distort comparisons. Respect filesystem boundaries and physical metadata identity through payload comparison.

**F-005 · P2 · src/codexspec/cleanup_runtime.py:1698** — Some valid retired origins have no accepted display path. A default review has an absolute managed feature path and a matching ledger but no manifest. A missing locked worktree and an explicitly selected detached checkout also fail the fallback. Attributable results or their ledgers can disappear from exact selection after removal. Preserve verified display evidence for all supported origins while withholding deletion without independent proof.

**F-006 · P2 · src/codexspec/cleanup_runtime.py:1706** — Historical reconciliation omits consistency checks. Named coverage can contradict its status or recorded arguments and segments can contradict the comparison. The fallback accepts these combinations after removal. A previously rejected result can appear under the named feature. Apply the same intrinsic coverage, argument and target checks before and after checkout retirement.

**F-007 · P2 · src/codexspec/cleanup_runtime.py:1788** — Ledger attribution omits the known origin of its own rounds. A completed ledger in the declared feature lists a final review known only as a different feature’s output. The locked check skips the output entirely. A contradictory ledger can appear eligible for deletion. Reconcile available round outputs separately from cross-feature input references at inspection and apply.

**F-008 · P2 · src/codexspec/cleanup_runtime.py:1908** — Legacy verification copies bypass pending ledger protection. An active ledger remains between rounds when the temporary reader is gone. A same-feature historical mirror retains its earlier operation. An interrupted workflow can lose the selected verification copy. Respect unsettled or uncertain use for attributable legacy mirrors.

**F-009 · P1 · internal/command_templates/fragments/review-lifetime.md:5** — Older cleanup callers cannot see scoped readers. A checkout with the previous cleanup helper inspects an old result that a newer scoped review has reserved as input. The earlier helper still offers deletion. No upgrade prerequisite is stated for the cleanup caller. State the supported cleanup version boundary in the affected workflows.

##### Maintenance Suggestions

M-001 · docs/internal/repository-layout.md:116 — The repository guide locates new rounds directly at the root. Name both scoped locations and the older compatibility boundary. The installation and workflow guides would agree on where new data belongs. Retain the read path for existing records.

M-002 · src/codexspec/cleanup_runtime.py:1924 — Single-feature inventory walks and hashes unrelated candidate trees before filtering. Keep global use, claim and duplicate discovery while measuring only returned trees and comparing relevant payloads. Avoids reading large, unrelated review copies during a filtered inventory. Preserve global checks, duplicate comparison and all returned observations.

#### Requirements Coverage

Complete for the selected feature. Checked new and legacy storage, post-removal discovery, consumer protection, duplicate locations, individual grants, closure and independent formal records against S1–S7. Each finding has a corresponding open verification obligation.

#### Verification Summary

The verification coordinator used a private copy with an independent Git directory. Python, pytest and CodexSpec resolved inside it. The distribution gate, Ruff lint and formatting on the changed Python files and selected source tree, and 86 targeted pytest cases passed (exit 0). The selection included all feature cases, both metadata retry families and the affected reader, publication and handoff contracts. Preflight and postflight checks found no change in tracked input content, selected projection or Git status. A separate three-way text merge check of the two test files also touched by PR #99 produced compilable output without a conflict. It did not modify the branch or execute a combined build. Twelve additional isolated probes reproduced unsafe or missing behavior, including a previous-version helper that still offered deletion of an active input. They used temporary repositories and did not remove any real cache. Static checks traced explicit origins, marker spelling and the command version boundary.

#### Coverage Gaps

incremental baseline — The stored baseline used an unsupported follow-up field. All behavior and outstanding checks were reviewed afresh with no inherited coverage. No missing mandatory evidence. The checks ran on macOS. Windows-specific behavior was examined statically. Recheck O-2-001, O-2-002, O-2-003, O-2-004, O-2-005, O-2-006, O-2-007, O-2-008, O-2-009 against their respective findings before acceptance.

#### Archival navigation

[Implementation and verification](implementation.md#round-2-treatment)

<a id="round-3"></a>

### Round 3 — incremental

<a id="r3-f-001"></a>
<a id="r3-f-002"></a>
<a id="r3-f-003"></a>
<a id="r3-f-004"></a>
<a id="r3-f-005"></a>
<a id="r3-f-006"></a>
<a id="r3-f-007"></a>
<a id="r3-f-008"></a>

#### Verdict

**FAIL** — An altered active declaration can leave an in-use result eligible for deletion, and historical attribution and resumption are incomplete.

#### Scope

Default incremental review of 2026-1220-1054uv-feature-review-cache at HEAD and merge base 4b5c33fa252214bd018703ab004b8d02068b4480 against origin/main 88eaf27e988fd648c33eccf91090c26a419f7bb1. 22 modified and 12 untracked files, no committed or staged delta. Accounted for 32 selected entries by inspection or distribution checks, plus two excluded process records. Reviewed fingerprint sha256:ebdeb6dd09432ee63d960c38ee40966f8c1cf7cd00b8c3f14e50cdc568f97f09. Reviewer decision mode. The isolated primary and two independent specialists examined authorization, filesystem identity, parsing, persistent state, reader lifetimes and command compatibility. The delta changed 22 entries. Shared helper, command, requirement and test dependencies reached all five partitions. Re-examined all affected entries and checked 15 incoming obligations against current evidence. No inherited coverage or checks. Reviewed scope guidance and measured-tree selection separately. Seven incoming obligations were verified. Eight remain unresolved.

#### Findings

**F-001 · P1 · src/codexspec/cleanup_runtime.py:854** — Active use claims are accepted by shape alone. With another feature or standalone round active, replacing a declared reader with an empty list still passes inspection. The terminal proof is checked only at handoff. An earlier deletion grant can survive the loss of a reader entry. Verify the active declaration before narrowing protection, including altered well-formed uses.

**F-002 · P2 · src/codexspec/cleanup_runtime.py:1697** — Activity inference overlooks a loop’s own output origins. An unfinished ledger under B records a round attributable to A, or an unnamed old ledger records only that round. The scan protects its fingerprint without including A. Other results of A can still be deleted, including during a locked refresh. Use the union of all plausible output owners for active scopes, keeping ordinary inputs fingerprint-specific.

**F-003 · P2 · src/codexspec/cleanup_runtime.py:1942** — Detached legacy copies have no activity scope. A verification clone has detached HEAD, a managed source and an active loop for that source, with no active round. The clone can still be offered for removal. Protect uncertain detached verification work during active use.

**F-004 · P2 · src/codexspec/cleanup_runtime.py:1742** — Explicit review and feature roots are forced to coincide. A legacy result has a review checkout and an explicitly selected feature checkout in different worktrees of the same repository. Removing either linked checkout breaks attribution. The exact filter loses the result and can also lose its inferred ledger. Verify the two origins independently, retaining foreign and conflicting evidence outside exact selection.

**F-005 · P2 · src/codexspec/cleanup_runtime.py:1726** — Manifest-free display still depends on live history. An older commit result has a managed absolute feature path and a matching historical round. Worktree and branch removal leave the reviewed commit unreachable. Both the result and its supporting ledger disappear from feature selection. Use consistent recorded origins and output evidence for display without relaxing removal checks.

**F-006 · P3 · src/codexspec/cleanup_runtime.py:1764** — Static comparison checks are skipped with the live graph. A commit selector specifies parent two while the recorded target selects parent one. The live branch rejects it and the historical branch accepts it. Conflicting claims re-enter exact selection and can determine inferred ledger ownership. Enforce intrinsic revision and parent consistency independently of history availability.

**F-007 · P2 · src/codexspec/cleanup_runtime.py:1571** — An inaccessible scoped result container aborts the inventory. A scoped result container is a redirect or cannot be enumerated. Discovery raises before safe peers are listed. Valid resources in the other layout become invisible and the comparison problem is unexplained. Isolate unavailable containers and show safe peers as protected without descending through redirects.

**F-008 · P2 · templates/review-code/change-review.md:81** — Same-content review rounds cannot be located independently. An incremental review and the required complete review share a fingerprint. The first owns the only publication location. A later failure has no unambiguous location for resuming verification of its follow-ups. Preserve each review of unchanged content and make its evidence unambiguous during resumption.

##### Maintenance Suggestions

M-001 · src/codexspec/cleanup_runtime.py:1974 — Removing a ledger compares payloads for unrelated duplicate groups while holding the lifecycle lock. Keep the required global metadata checks and skip byte comparisons that cannot affect a ledger-only decision. Shorten locked selection without dropping relevant evidence. Keep both inventory modes and all result rechecks intact.

#### Requirements Coverage

Complete for the selected feature. Checked new and legacy storage, post-removal discovery, consumer protection, duplicate locations, individual grants, closure and independent formal records against S1–S7. Each finding has a corresponding open verification obligation.

#### Verification Summary

In an isolated verification copy, Python, pytest and the package resolved inside the copy. Distribution checks, Ruff lint, formatting checks and 101 targeted tests returned exit 0. Tests covered the new feature, publication, metadata retries, handoff, mounted evidence, history and per-item authorization. Input identity and Git status were stable across verification. A separate read-only merge preview against origin/main after PR #101 found two conflicts in the generated installation manifest. Integrating that later upstream change would require regeneration. The reviewed checkout remains based on 4b5c33fa. Nine isolated boundary probes reproduced the first seven findings. Existing linked-feature and live parent controls established the expected behavior. The last finding follows from the single publication location, the binding guard and the mandatory transition between incremental and complete review.

#### Coverage Gaps

No missing mandatory evidence. The checks ran on macOS. Windows-specific behavior was examined statically. Recheck O-3-001, O-3-002, O-3-003, O-3-004, O-3-005, O-3-006, O-3-007, O-3-008 against their respective findings before acceptance.

#### Archival navigation

[Implementation and verification](implementation.md#round-3-treatment)

<a id="round-4"></a>

### Round 4 — complete

<a id="r4-f-001"></a>
<a id="r4-f-002"></a>
<a id="r4-f-003"></a>
<a id="r4-f-004"></a>
<a id="r4-f-005"></a>
<a id="r4-f-006"></a>
<a id="r4-f-007"></a>

<!-- The original finding and priority labels use adjacent brackets. -->
<!-- markdownlint-disable MD052 -->

#### Verdict

**FAIL** — The current inventory can lose a published result during handoff and accept a completion claim that contradicts the selected round.

#### Scope

Complete default review of 2026-1220-1054uv-feature-review-cache at HEAD and merge base 4b5c33fa252214bd018703ab004b8d02068b4480 against origin/main 88eaf27e988fd648c33eccf91090c26a419f7bb1. Reviewed fingerprint sha256:7ef59fcead81cb726fa0f00ec6e549fe4d5492b8320c39b5598352822e313108. Decision mode reviewer. The isolated primary and independent state and filesystem specialists assessed five contracts and partitions. All 22 unstaged and 12 untracked entries were accounted for. The codexspec-process-records-v1 projection covers 32 entries. The two separately validated records were withheld from reviewer input and the fingerprint.

- .codexspec/specs/2026-1220-1054uv-feature-review-cache/implementation.md
- .codexspec/specs/2026-1220-1054uv-feature-review-cache/review-code.md

Checked Python values and exceptions, logic and business semantics in ownership and closure, local authorization and filesystem boundaries before removal, concurrent readers and lifecycle handoff, robustness of retry, performance of ledger-only refreshes and maintainability of shared rules. Traced command compatibility through distribution and installation. All seven dimensions were assessed against the current helper, callers and tests. No prior coverage was reused.

#### Findings

**[F-001][P2] src/codexspec/cleanup_runtime.py:2053 — A retry can omit a published result from cross-layout comparison**

A direct review is bound, but releasing its temporary work fails. An older report for the same fingerprint differs. The older copy is offered for deletion despite the conflicting report. RC-001 · A busy deletion preserved both reports but the older one remained selectable. In three lifecycle states an otherwise eligible independent result lost its action when the current round was named.

**[F-002][P2] src/codexspec/cleanup_runtime.py:1915 — A known active round can block independent completed features**

The ledger of an active, retained or partially released review names its published output and an unrelated feature is idle. The named round lacks a fingerprint in the inventory. The caller assumes unknown ledger use for every feature. RC-001 · A busy deletion preserved both reports but the older one remained selectable. In three lifecycle states an otherwise eligible independent result lost its action when the current round was named.

**[F-003][P1] src/codexspec/cleanup_runtime.py:1949 — A claimed final PASS can disagree with the selected result**

A ledger claims a complete PASS but points to a FAIL or incremental PASS of unchanged content, or omits a choice between the two. Both the ledger and results can become eligible before final acceptance is established. RC-002 · Exact FAIL, incremental PASS and ambiguous same-content output fixtures still admitted actions. A conflicting feature name is already rejected.

**[F-004][P2] src/codexspec/cleanup_runtime.py:2092 — An ordinary audit report can block cleanup across the repository**

An audit preserves its scorecard alongside work. The completed audit has no defect envelope by design. Independent results acquire an uncertain comparison and lose deletion eligibility. RC-003 · A scorecard-only handoff suppressed a previously eligible independent result. The ordinary empty-work handoff releases its directory.

**[F-005][P2] internal/command_templates/sources/implement-tasks.md:579 — Resumption treats an old reservation ID as a result directory**

An older loop recorded a temporary round ID and its verified output exists only under a fingerprint. The rule for a missing ID does not apply. The caller cannot locate the only supporting report for an outstanding obligation. RC-004 · The command only permits unique legacy lookup without an ID. The historical inventory test uses a prior temporary ID and no such directory.

**[F-006][P2] src/codexspec/cleanup_runtime.py:1040 — A contradictory root comparison can reappear after retirement**

A zero parent position is paired with an ordinary parent commit. Worktree and branch removal then make the commit unreachable. The exact feature filter starts showing a previously rejected result. RC-005 · The same wrong root position was excluded with live history and admitted after retirement. Explicit selected-parent disagreement was rejected in both states.

**[F-007][P2] src/codexspec/cleanup_runtime.py:2120 — An unscoped pending ledger leaves a detached verification copy eligible**

A legacy pending ledger names a result by directory but gives neither an output owner nor a feature. A detached clone from the primary checkout is present. The result is protected but the verification copy can be removed while its use remains unknown. RC-006 · A pending path-only record protected its input while a detached copy remained eligible. Named old scopes protect attributable copies.

##### Maintenance Suggestions

None.

#### Requirements Coverage

Complete assessment of S1–S7. Separate rounds preserve both verdicts, the two explicit origin combinations are supported and unavailable namespaces retain peers. Ledger-only reinspection avoids payload comparison while retaining global dependency checks. The findings above prevent acceptance of the lifecycle and recovery requirements.

#### Verification Summary

In an isolated verification copy with independent Git metadata and copied dependencies, interpreter, pytest and package provenance checks, distribution verification, Ruff lint and formatting checks and 122 selected pytest cases exited successfully. The preflight and postflight Git status, tracked contents and projected evidence matched. Ten additional pytest cases in the isolated copy failed as expected for the reproduced defects. Three lifecycle states lost the output identity, a work retry hid a conflicting copy, three closure cases accepted contradictory or ambiguous outcomes, an audit blocked independent cleanup, a retired root gained attribution and a pending legacy input left a detached copy eligible. The recovery instruction mismatch follows from the persisted record shape and the command’s explicit selection rule.

#### Coverage Gaps

Incremental baseline · The review procedure changed, so this is a fresh complete review. The change prevented reuse and did not limit the current assessment. Native Windows behavior was checked statically on macOS. No mandatory check was omitted.

Of 16 incoming obligations, 9 were verified. O-3-003, O-3-006, O-2-002, O-2-006, O-2-008, O-005, O-008 remain unresolved. Recheck these and O-4-001, O-4-002, O-4-003, O-4-004, O-4-005, O-4-006, O-4-007 against the associated findings before acceptance.

<!-- markdownlint-enable MD052 -->

#### Archival navigation

[Implementation and verification](implementation.md#round-4-treatment)

<a id="round-5"></a>

### Round 5 — complete

<a id="r5-f-001"></a>
<a id="r5-f-002"></a>
<a id="r5-f-003"></a>
<a id="r5-f-004"></a>
<a id="r5-f-005"></a>
<a id="r5-f-006"></a>
<a id="r5-f-007"></a>
<a id="r5-f-008"></a>

<!-- markdownlint-disable MD052 -->

#### Verdict

**FAIL** — An approved removal still deletes a referenced verification copy. Attribution and use checks can also retain unrelated items or approve a contradictory result.

#### Scope

Complete default review of 2026-1220-1054uv-feature-review-cache. HEAD and merge base 4b5c33fa252214bd018703ab004b8d02068b4480 against origin/main 88eaf27e988fd648c33eccf91090c26a419f7bb1. Fingerprint sha256:9943c576b862bfb00db4fcedc914a703c18dc061d9fbbda263c96517a13b6903. Decision mode reviewer. The 36 entries comprise 24 unstaged and 12 untracked paths. The codexspec-process-records-v1 projection covers 34 entries. The following two process records were excluded from the fingerprint and from independent reviewers for separate record validation.

- .codexspec/specs/2026-1220-1054uv-feature-review-cache/implementation.md
- .codexspec/specs/2026-1220-1054uv-feature-review-cache/review-code.md

The independent primary inspected the complete target. Persistence and concurrent reader lifetimes activated the state specialist. Removal authority, location identity and retired origins activated the filesystem specialist. Scope included Python values and errors, logic, business semantics, authorization, robustness of retries, lifecycle concurrency, inventory traversal costs and consistency between commands and helpers. The seven dimensions applied across the lifecycle. No prior correctness evidence was reused.

#### Findings

**[F-001][P1] src/codexspec/cleanup_runtime.py:2067 — An explicit path dependency can be lost during locked reinspection**

An unscoped pending record names a verification copy from a managed checkout and a result path containing a digest. The earlier grant still deletes the explicitly needed copy. The same omission can expose round folders or ledgers to removal. RC-001 · Two isolated removals deleted a referenced branch or detached copy. The same record without a digest protected it. Four path checks also missed round, file, work and ledger references. A named matching owner and explicit reader protected their inputs.

**[F-002][P2] src/codexspec/cleanup_runtime.py:1994 — A held reservation or inconclusive attempt can block unrelated features**

An old round ID still identifies its held work, or a recorded inconclusive attempt has no target fingerprint. The caller loses the ledger association and treats all other features as uncertain. RC-002 · Held older work lacked a publication fingerprint. A null target from an inconclusive attempt had the same global effect. Numbered older reservations and ordinary completed publications did not.

**[F-003][P2] src/codexspec/cleanup_runtime.py:2067 — Provenance in one scope is treated as live use in another**

Two features own separate reviews of identical content. One has outstanding work against its own exact round. Its baseline or outstanding check prevents cleanup of the idle feature and its ledger. RC-003 · Adding only last_complete_fingerprint, an obligation or maintenance provenance blocked the independent output in three cases. The explicit uses control correctly retained it.

**[F-004][P2] src/codexspec/cleanup_runtime.py:2002 — Removing an approved result can change the inferred owner of its ledger**

An older ledger uses a sequential round number. A newer feature also has a report for the same content. After the approved older report is removed, a new inference uses the foreign report. Locked execution refuses the original ledger grant. RC-004 · The original ledger approval failed after the selected historical result was removed. A separate feature still owned the same content. Unique legacy outputs and exact modern IDs were controls. Among six combinations of name and round representation, both older hexadecimal-ID controls worked. Numeric and omitted IDs failed before removal for anonymous records and after it for named records.

**[F-005][P2] src/codexspec/cleanup_runtime.py:1955 — A workflow ledger hides an independent direct result from the proposal**

A retired feature has an independently corroborated direct result alongside its completed workflow outputs. The direct result stays protected until the unrelated ledger is deleted. One proposal cannot cover all eligible reports. RC-005 · An additional verified report remained in place but changed from protected to eligible when only the ledger was removed. The workflow outputs themselves remained selectable.

**[F-006][P2] src/codexspec/cleanup_runtime.py:1109 — An explicitly null comparison base can pass historical attribution**

A default or committed review has a fingerprint but both the envelope and resolver explicitly give a null base reference. The helper accepts an inconsistent comparison as grounds for historical removal. RC-006 · An explicit null in both records passed for default and committed selectors. A mismatched or empty base was rejected and the valid pair passed.

**[F-007][P2] src/codexspec/cleanup_runtime.py:1403 — Coverage can disagree with a scope recorded in the manifest**

A feature coverage status is present and only the manifest carries the contradicting complete-feature flag. Historical selection offers deletion with inconsistent ownership evidence. RC-007 · Both contradictory directions were accepted when only the manifest supplied the target flag. The existing single-envelope consistency check catches conflicting values in the same record.

**[F-008][P2] src/codexspec/cleanup_runtime.py:1914 — A direct review can be retained after a verified merge**

A feature has committed requirements and code merged into the local default branch. Its direct review has no workflow delivery pair. The helper reports an unknown merge and withholds the bound result both before and after branch removal. RC-008 · A real merge with code and requirements but no workflow records yielded unknown both with the feature tip present and after retirement. The fully documented merge passed. An initial branch remained protected.

##### Maintenance Suggestions

[M-001] src/codexspec/cleanup_runtime.py:2145 — The inventory changes the same row from a work operation to a result. The output lookup reads a round ID from both representations. Classify a round in a private helper and return work status, publication identity and reader claims separately. The caller could distinguish the two meanings of an ID at the point of use. In src/codexspec/cleanup_runtime.py the output lookup at line 1994 consumes both work and result rows built at lines 2145–2184. Preserve the standalone helper, standard-library dependencies, JSON interface, grant checks and work-only release.

#### Requirements Coverage

The three reviewers assessed S1–S8, including both storage layouts, command and helper parity, temporary handoff, grant validity and complete review after version changes. The merged two-result historical scenario worked. Direct reviews, partial selections and mixed active dependencies still fail under the conditions above.

The caller reconstructed the following scenarios from formal documents. They have current evidence in this review. They are separate from incoming machine records.

- **O-005** — Bound identity survives incomplete verification or missing history. The inventory retains the affected report.
- **O-008** — Explicit context and companion conflicts are rejected. F-006 and F-007 leave invalid comparison or coverage claims open.
- **O-2-002** — Conflicting ledger locations and named owners retain plausible scopes. F-002 to F-004 affect independent scopes and later grants.
- **O-2-006** — The selected root, arguments and segment ends are checked. Null references and split scope claims still require F-006 and F-007.
- **O-2-008** — A pending named feature protects its attributable mirror. F-001 leaves an explicit path unprotected when the owner is implicit.
- **O-3-003** — A detached source can establish the feature. That attribution does not prevent the deletion reproduced in F-001.
- **O-3-006** — Static parent disagreement is rejected without requiring a live object. Parent order is checked when history is available.
- **O-4-001** — A work-only retry retains the publication. The confirmed independent selection rule supersedes report comparison. F-005 affects separate direct results.
- **O-4-002** — Bound identity persists in active, held and interrupted releases. F-002 concerns a temporary ID without a publication.
- **O-4-003** — Workflow acceptance checks exact compatible rounds. Cleanup follows ownership and settled use. F-003 and F-004 still couple separate owners.
- **O-4-004** — A scorecard remains separate from defect publication and does not suppress an unrelated eligible result.
- **O-4-005** — The commands require fresh review on version or identity uncertainty. Cleanup still mishandles a held old reservation in F-002.
- **O-4-006** — The zero position and empty tree now imply each other before history access. Both directions have isolated regression checks.
- **O-4-007** — An anonymous detached copy stays protected. Both attributed mirror variants lost explicit pending references in F-001.

#### Verification Summary

The isolated selected copy had independent Git metadata and copied dependencies. Python, pytest and package provenance, distribution verification, Ruff lint and formatting and 146 targeted tests passed. Preflight and postflight source and selected-copy checks agreed. In six further isolated pytest runs, 24 of 37 cases reproduced a defect and 13 controls passed. The work-only and pending reference cases used independent local repositories. The two removals involved disposable test clones only. The source projection remained unchanged.

#### Coverage Gaps

Incremental baseline · Missing compatible producer metadata required a complete review from code and formal documents. Native Windows and PowerShell behavior was examined statically on macOS. The complete target was inspected. Each of the eight findings needs a fresh check against a corrected target. The maintenance suggestion is separate.

<!-- markdownlint-enable MD052 -->

#### Archival navigation

[Implementation and verification](implementation.md#round-5-treatment)

<a id="round-6"></a>

### Round 6 — incremental

<a id="r6-f-001"></a>
<a id="r6-f-002"></a>
<a id="r6-f-003"></a>
<a id="r6-f-004"></a>
<a id="r6-f-005"></a>
<a id="r6-f-006"></a>

<!-- markdownlint-disable MD052 -->

#### Verdict

**FAIL** — Six issues remain in interrupted cleanup, audit selection, historical attribution and independent handoff.

#### Scope

Incremental default review of 2026-1220-1054uv-feature-review-cache in the selected CodexSpec worktree. No commit, parent, staged or committed changes were selected separately. HEAD and merge base 4b5c33fa252214bd018703ab004b8d02068b4480 against origin/main d39e32132905a3abdc4b11191b007191f6c8487c. Fingerprint sha256:9ea376c2f86e6408bfea22b32c37d0f9b6e0a923b153012f3d13ac7bcd4a8535. Decision mode reviewer. The 37 entries comprise 24 unstaged and 13 untracked paths. The codexspec-process-records-v1 projection covers 35 entries. The following two process records were excluded from the fingerprint and from independent reviewers for separate record validation.

- .codexspec/specs/2026-1220-1054uv-feature-review-cache/implementation.md
- .codexspec/specs/2026-1220-1054uv-feature-review-cache/review-code.md

The delta against sha256:9943c576b862bfb00db4fcedc914a703c18dc061d9fbbda263c96517a13b6903 covers 30 entries. The changed feature requirements, helper, command rules and tests reach all five partitions, including unchanged callers. All selected entries received fresh review. No evidence was carried. Persistence and concurrent reader lifetimes activated the state specialist. Removal authority, location identity and retired origins activated the filesystem specialist. Scope included Python values and errors, logic, business semantics, authorization, robustness of retries, lifecycle concurrency, inventory traversal costs and consistency between commands and helpers. The seven dimensions applied across the lifecycle. No prior correctness evidence was reused.

#### Findings

**[F-001][P2] src/codexspec/cleanup_runtime.py:1957 — A separate historical direct review disables a verified ledger**

A retired absolute feature path and live comparison evidence identify an older direct review without a manifest. A separate workflow ledger names other outputs. The ledger becomes ineligible even though the direct review never used it. RC-001 · A retired absolute path without a manifest suppressed the independent ledger. Relative and manifest-bearing controls retained it. The old protocol required a manifest for the uncommitted selector only.

**[F-002][P2] src/codexspec/cleanup_runtime.py:2025 — Completed audit evidence never becomes selectable**

An unassociated audit saves its scorecard and completes the private handoff without a defect envelope, as the review command requires. The result path expects a defect record and gives the idle report no removal action. RC-002 · A real standalone finish retained the scorecard with no action. A bound idle defect report has a distinct explicit grant. Unknown evidence must remain protected.

**[F-003][P2] src/codexspec/cleanup_runtime.py:896 — Interrupted work removal loses the active round identity**

An operator approves an active round of an integrated feature and removal stops just after the private work is removed. The remaining owner still expects work. The feature filter loses the report or reservation and approval cannot be retried. RC-003 · Both active variants became unrecognizable after an interrupted work removal. All four retained and released controls remained selectable.

**[F-004][P2] src/codexspec/cleanup_runtime.py:1947 — Equivalent native checkout paths fail the retired direct review check**

The PowerShell resolver records a Git root with forward slashes. Windows renders the corresponding native path with backslashes. An independently verified legacy result loses its direct proof and requires an unrelated workflow record. RC-004 · A Windows path comparison model confirmed that the two strings differ for equal paths. The native path check accepts both. The current binding and corroborating legacy output use separate evidence.

**[F-005][P3] src/codexspec/cleanup_runtime.py:2214 — Pruning an unavailable sibling obscures a successful removal**

A valid publication shares its feature scope with an unrelated file at the historical results directory name. The selected publication is gone, but directory pruning returns blocked and loses the measured success. RC-005 · The target was removed and the unselected file retained despite a blocked response. Absent and ordinary unrelated neighbors preserved the success response.

**[F-006][P2] src/codexspec/cleanup_runtime.py:760 — An unrelated redirected scope prevents a valid handoff**

A second feature directory is redirected. A new reservation in a safe scope succeeds. Both binding the result and finishing the reservation stop while examining the other scope. RC-006 · The redirect prevented both operations in the separate feature. Each completed with the original directory. Inventory already isolates unsafe siblings and duplicate located rounds must still be rejected.

##### Maintenance Suggestions

None.

#### Requirements Coverage

S1–S8 were reviewed across runtime, commands, tests and both installed copies. The merged-feature rule is independent of activity and completion. M-001 was verified. The private classifier distinguishes work and publication and preserves ordinary work-only release. The following cases still prevent acceptance.

Each incoming obligation below refers to the originating fingerprint sha256:9943c576b862bfb00db4fcedc914a703c18dc061d9fbbda263c96517a13b6903. The associated source IDs are retained in the validated result.

- **O-5-001** · superseded — The latest NEED-002 removes the feature-use condition. Old standalone path references remain covered by the legacy digest path. No command generates the proposed cross-version reader.
- **O-5-002** · verified — Older holds and numbered runs no longer suppress unrelated merged items. Missing publication identity does not change other grants. F-003 concerns a separate interrupted release.
- **O-5-003** · superseded — Feature use no longer vetoes a grant under NEED-002. Standalone reservations and unsettled ledgers still protect independent evidence at inspection and execution.
- **O-5-004** · verified — Ledger claims stay in their own layout after the selected legacy result disappears. Identical scoped outputs do not replace it.
- **O-5-005** · unresolved — Manifest-backed direct reviews have independent grants on this host. F-001 and F-004 still affect separate ledger selection and native path handling.
- **O-5-006** · verified — The shared comparison check rejects explicit null bases, forbidden endpoints and contradictory parent claims before using historical evidence.
- **O-5-007** · verified — Combined resolver and envelope scope checks reject both contradictory coverage directions, including one-sided declarations.
- **O-5-008** · verified — Authored feature evidence and live ancestry establish integration without requiring an implementation workflow or delivery documents.

#### Verification Summary

The isolated selected copy had independent Git metadata and copied dependencies. Python, pytest and package provenance, distribution verification, Ruff lint and formatting and 198 targeted tests passed. Preflight and postflight source and selected-copy checks agreed. Three additional isolated runs reproduced eight expectations across six defects with eleven passing controls. Seven failures used temporary repositories and one used a Windows path comparison model. The latter was corroborated by tracing the PowerShell resolver. No user evidence was removed.

#### Coverage Gaps

Native Windows and PowerShell runs were unavailable on this macOS host. The Windows comparison was modeled, without an on-device run. No blocking review gap remains. Retain the unresolved incoming item and the six new checks.

<!-- markdownlint-enable MD052 -->

#### Archival navigation

[Implementation and verification](implementation.md#round-6-treatment)

<a id="round-7"></a>

### Round 7 — incremental

<a id="r7-f-001"></a>
<a id="r7-f-002"></a>
<a id="r7-f-003"></a>
<a id="r7-f-004"></a>

<!-- markdownlint-disable MD052 -->

#### Verdict

**FAIL** — Four remaining cases affect confirmed removal, handoff and independent historical ledger selection.

#### Scope

Incremental default review of 2026-1220-1054uv-feature-review-cache in the selected CodexSpec worktree. No commit, parent, staged or committed changes were selected separately. HEAD and merge base 4b5c33fa252214bd018703ab004b8d02068b4480 against origin/main d39e32132905a3abdc4b11191b007191f6c8487c. Fingerprint sha256:9d8fdcc780413502d509263729c7ef8dcaef6fb225227e4a5bf6ec8ae3c90829. Decision mode reviewer. The 37 entries comprise 24 unstaged and 13 untracked paths. The codexspec-process-records-v1 projection covers 35 entries. The following two process records were excluded from the fingerprint and from independent reviewers for separate record validation.

- .codexspec/specs/2026-1220-1054uv-feature-review-cache/implementation.md
- .codexspec/specs/2026-1220-1054uv-feature-review-cache/review-code.md

The delta against sha256:9ea376c2f86e6408bfea22b32c37d0f9b6e0a923b153012f3d13ac7bcd4a8535 covers 18 entries. The changed feature requirements, helper, command rules and tests reach all five partitions, including unchanged callers. All selected entries received fresh review. No evidence was carried. Persistence and concurrent reader lifetimes activated the state specialist. Removal authority, location identity and retired origins activated the filesystem specialist. Scope included Python values and errors, logic, business semantics, authorization, robustness of retries, lifecycle concurrency, inventory traversal costs and consistency between commands and helpers. The seven dimensions applied across the lifecycle. No prior correctness evidence was reused.

#### Findings

**[F-001][P2] src/codexspec/cleanup_runtime.py:2289 — Optional parent cleanup masks a successful removal**

The selected object is writable but its now-empty parent cannot be removed because the next directory is read-only. The operator sees only a permission error and loses the measured success for an item that no longer exists. RC-001 · Real read-only parent permissions led to two blocked responses after verified deletion. Both writable controls reported success. Work and audit use the same final call.

**[F-002][P2] src/codexspec/cleanup_runtime.py:963 — Audit declarations can reject the names actually written**

A standalone audit on a case-insensitive volume lists its mixed-case log or text file by name. The successful audit cannot finish or obtain a cleanup receipt. RC-002 · PowerShell.log and CI.txt failed on the case-insensitive host. The lower-case control passed. The stated file names were the names originally written.

**[F-003][P2] src/codexspec/cleanup_runtime.py:711 — The legacy round container gates unrelated modern actions**

The old root rounds location is a regular file or redirect. A valid reservation or publication is under a different namespace. Modern allocation, publication, release and approved removal all fail before the selected location is considered. RC-003 · A regular file at the old location blocked all four operations including a verified grant. Separate redirected feature scopes already have passing tests.

**[F-004][P2] src/codexspec/cleanup_runtime.py:2043 — Independent ownership is lost when an output happens to match**

A historical result names a retired absolute path and has reachable history but no manifest. Its fingerprint is listed by the verified legacy ledger or repeated in an unbound modern round. The ledger has no action even though the report can be displayed independently. RC-004 · With an explicitly named historical ledger, both the listed old result and a distinct modern location blocked selection. The manifest and unlisted controls passed. An unavailable graph can require additional evidence.

##### Maintenance Suggestions

None.

#### Requirements Coverage

S1–S8 were reassessed in the current tree, including direct and standalone publication, workflow resumption, approval and measured removal. Explicitly selected older results include their nested verification data. A path name alone cannot distinguish arbitrary verification data from a separate file. This is a disclosure requirement for the legacy selection, not grounds for a new file-name policy.

Each item below retains its originating round, fingerprint and finding ID. The checks were reassessed against the current target.

- **O-6-001** (F-001) · unresolved — Distinct direct reviews no longer retain an unrelated output. F-004 shows that matching fingerprints can still create a false association.
- **O-6-002** (F-002) · unresolved — Completed lower-case evidence works. F-002 reproduces a valid audit failing before handoff on a case-insensitive volume.
- **O-6-003** (F-003) · verified — The terminal receipt precedes work removal. All six interruption cases preserve identity and require a fresh grant.
- **O-6-004** (F-004) · verified — Native path components reconcile slash spellings while enforcing the same checkout, branch and feature name.
- **O-6-005** (F-005) · unresolved — Unselected neighbors no longer obscure results. F-001 shows that optional parent removal still can.
- **O-6-006** (F-006) · unresolved — Scoped redirects are isolated. F-003 reproduces a separate legacy namespace preventing modern actions.
- **O-5-005** (F-005) · verified — A manifest-backed direct result can establish its own origin before and after separately selected ledger and result removal.

#### Verification Summary

The isolated selected copy had independent Git metadata and copied dependencies. Python, pytest and package provenance, distribution verification, Ruff lint and formatting and 232 targeted tests passed. Preflight and postflight source and selected-copy checks agreed. Three additional runs gave ten supporting reproductions and six controls. One further probe assumed a named file inside an expressly selected legacy result was unrelated. The result was removed as selected. The historical verification-tree contract does not support inferring a different owner from that filename. No user cache was removed.

#### Coverage Gaps

Native Windows and PowerShell runs were unavailable on this macOS host. Native path modeling and macOS checks supplemented static review. No required review step was omitted.

<!-- markdownlint-enable MD052 -->

#### Archival navigation

[Implementation and verification](implementation.md#round-7-treatment)

<a id="round-8"></a>

### Round 8 — incremental

<a id="r8-f-001"></a>
<a id="r8-f-002"></a>
<a id="r8-f-003"></a>

<!-- markdownlint-disable MD052 -->

#### Verdict

**FAIL** — Three reproducible cases affect discovery, mirror ownership and missing comparison history.

#### Scope

Incremental default review of 2026-1220-1054uv-feature-review-cache in the selected CodexSpec worktree. No commit, parent, staged or committed changes were selected separately. HEAD and merge base 4b5c33fa252214bd018703ab004b8d02068b4480 against origin/main 2cfe40472388633b24c0656b3a66036dc0ba1f8b. Fingerprint sha256:ab1e7b08c1539d6b03d372c1d5906b3d22c913ed217ffe601b06ed601cf765f7. Decision mode reviewer. The 37 entries comprise 24 unstaged and 13 untracked paths. The codexspec-process-records-v1 projection covers 35 entries. The following two process records were excluded from the fingerprint and from independent reviewers for separate record validation.

- .codexspec/specs/2026-1220-1054uv-feature-review-cache/implementation.md
- .codexspec/specs/2026-1220-1054uv-feature-review-cache/review-code.md

The delta against sha256:9d8fdcc780413502d509263729c7ef8dcaef6fb225227e4a5bf6ec8ae3c90829 covers 11 entries. The helper, tests and distribution dependencies reach all five partitions, including unchanged callers. All selected entries received fresh review. No evidence was carried. Persistence and concurrent reader lifetimes activated the state specialist. Removal authority, location identity and retired origins activated the filesystem specialist. Scope included Python values and errors, logic, business semantics, authorization, robustness of retries, lifecycle concurrency, inventory traversal costs and consistency between commands and helpers. The seven dimensions applied across the lifecycle. No prior correctness evidence was reused.

#### Findings

**[F-001][P2] src/codexspec/cleanup_runtime.py:1805 — An inaccessible legacy directory stops unrelated cleanup**

The cache root can be listed but its old rounds directory cannot be searched. Checking for Git storage raises PermissionError before the protected enumeration. Both feature inventory and the locked recheck of an approved modern removal stop before reaching the selection. RC-001 · Sixteen failures across eight old namespaces affected inspect and apply. All nine finish controls and both empty results controls passed. Child metadata queries can fail separately when a directory can be listed but cannot be searched.

**[F-002][P2] src/codexspec/cleanup_runtime.py:1716 — A detached mirror can be attributed to the wrong feature**

A managed checkout for a merged feature switches to a second feature and records unmerged work. A local mirror of that checkout detaches at the second tip. The first feature can offer removal of the second feature’s copy using only the source directory name and general commit reachability. RC-002 · The detached clone of an unmerged second branch was offered as remove-copy. The same clone on its branch remained protected and a detached clone from a matching feature was selectable. Primary checkout controls retain independent checks.

**[F-003][P2] src/codexspec/cleanup_runtime.py:1120 — Pruning an exact comparison base changes attribution**

A default review without a manifest stores a full base object ID. Git later drops the last reference and reclaims that commit. The verified feature publication loses its action. A retired older result relying on its ledger disappears from the feature inventory while the ledger remains selectable. RC-003 · A reclaimed base suppressed a bound result and hid the retired output. A separate assertion confirmed remove-ledger for its only supporting ledger. A dangling commit, a reachable base and standalone protections behaved as expected.

##### Maintenance Suggestions

None.

#### Requirements Coverage

S1–S8 were assessed across both installed hosts, scoped and historical review locations, lifecycle, compatible reuse and approval. The confirmed merge rule depends on correct ownership. Only an unassociated review requires use checks. The two legacy attribution defects affect which evidence can substantiate a grant.

Each item below retains its originating round, fingerprint and finding ID. The checks were reassessed against the current target.

- **O-7-001** (F-001) · verified — Optional cleanup after measured removal issues a warning. Failure to remove the selected object still blocks success.
- **O-7-002** (F-002) · verified — The audit receipt now checks actual spelling and digest. Mixed-case declarations work. A renamed or extra entry cannot expand the grant.
- **O-7-003** (F-003) · unresolved — A file or redirected old rounds location no longer blocks scoped operations. F-001 shows a separate error before enumeration of an unsearchable directory.
- **O-7-004** (F-004) · unresolved — The same fingerprint in a different location does not block a verified ledger. F-003 finds a missing real dependency after Git removes an object.
- **O-6-001** (F-001) · unresolved — The independent output and reachable ledger cases pass. F-003 prevents the retired absolute path from using the available ledger when a fixed base has been pruned.
- **O-6-002** (F-002) · verified — The standalone audit has a separate receipt, explicit grant and idle checks. Unfinished defect reviews, failed handoffs and held work remain protected.
- **O-6-005** (F-005) · verified — Only the relevant ancestors are visited. Optional pruning errors no longer mask verified result or ledger removal.
- **O-6-006** (F-006) · verified — Publication and handoff use the verified target despite damaged sibling scopes. Ambiguous round IDs and redirected targets remain blocked. The inventory failure in F-001 does not affect handoff.

#### Verification Summary

The isolated selected copy had independent Git metadata and copied dependencies. Python, pytest and package provenance, distribution verification, Ruff lint and formatting and 257 targeted tests passed. Preflight and postflight source and selected-copy checks agreed. Fifteen direct rechecks passed. Additional disposable repositories produced 20 failing assertions across the three findings and 22 passing controls. The separate ledger assertion isolates the second effect of F-003. No real historical cache was modified.

#### Coverage Gaps

Native Windows and PowerShell runs were unavailable on this macOS host. Filesystem permission and Git object reclamation cases ran on this host. Native path models and static checks supplemented the available tests.

<!-- markdownlint-enable MD052 -->

#### Archival navigation

[Implementation and verification](implementation.md#round-8-treatment)

<a id="round-9"></a>

### Round 9 — incremental

<a id="r9-f-001"></a>
<a id="r9-f-002"></a>
<a id="r9-f-003"></a>

<!-- markdownlint-disable MD052 -->

#### Verdict

**FAIL** — Three cases affect clone ownership, explicit worktree selection and loss of a historical base.

#### Scope

Incremental default review of 2026-1220-1054uv-feature-review-cache in the selected CodexSpec worktree. No commit, parent, staged or committed changes were selected separately. HEAD and merge base 4b5c33fa252214bd018703ab004b8d02068b4480 against origin/main 2cfe40472388633b24c0656b3a66036dc0ba1f8b. Fingerprint sha256:2abfa0df16b8d7be1f4dd402387432baf677a721d7b05aa12627bf10faed67e8. Decision mode reviewer. The 37 entries comprise 24 unstaged and 13 untracked paths. The codexspec-process-records-v1 projection covers 35 entries. The following two process records were excluded from the fingerprint and from independent reviewers for separate record validation.

- .codexspec/specs/2026-1220-1054uv-feature-review-cache/implementation.md
- .codexspec/specs/2026-1220-1054uv-feature-review-cache/review-code.md

The delta against sha256:ab1e7b08c1539d6b03d372c1d5906b3d22c913ed217ffe601b06ed601cf765f7 covers 6 entries. The helper, tests and distribution dependencies reach all five partitions, including unchanged callers. All selected entries received fresh review. No evidence was carried. Persistence and concurrent reader lifetimes activated the state specialist. Removal authority, location identity and retired origins activated the filesystem specialist. Scope included Python values and errors, logic, business semantics, authorization, robustness of retries, lifecycle concurrency, inventory traversal costs and consistency between commands and helpers. The seven dimensions applied across the lifecycle. No prior correctness evidence was reused.

#### Findings

**[F-001][P2] src/codexspec/cleanup_runtime.py:1730 — A detached copy with a shared base can retain a conflicting branch**

The working directory of an integrated feature temporarily hosts another branch. A local clone checks out the shared initial commit detached. The other branch advances before the source returns to the integrated feature. The clone still records the second branch. Cleanup offers its private copy under the first feature. This affects the disposable verification copy and does not remove the checkout or source commits. RC-001 · The documented local clone and detached checkout retained the other tracking branch. Removing its distinct tip from the mirror history reproduced the bad grant both before the first feature commit and when reviewing a common ancestor. A distinct tip and matching clones gave the expected controls.

**[F-002][P2] src/codexspec/cleanup_runtime.py:1263 — An explicit relative path between checkouts fails publication**

An uncommitted review resolves a relative feature path from one registered checkout to another. The resolver records the absolute destination and the original relative argument. Rejoining the argument without reconciling the leading parent components causes bind-result to reject a valid round. It cannot retain verified identity after the checkout is removed. RC-002 · Bash returned the original relative argument and an absolute resolved feature. Both directions between registered checkouts failed binding. All four absolute and same-checkout controls passed. The PowerShell producer also retains the argument.

**[F-003][P2] src/codexspec/cleanup_runtime.py:1121 — A fixed revision expression still loses its history classification**

A valid explicit base uses a full commit ID followed by ^0, ^{commit} or ~1. The root object later becomes unreachable and is reclaimed. A bound feature publication loses its removal action. In a retired result without a manifest the feature association and corresponding ledger dependency disappear. RC-003 · The real resolver accepted all three expressions and publication succeeded. All six feature combinations failed after reclamation. A retired result using ^0 lost its association and the ledger action became available. Bare-ID, dangling and reachable controls passed.

##### Maintenance Suggestions

None.

#### Requirements Coverage

All eight scenarios were rechecked across the five contracts. Scoped publication, feature integration, standalone checks, compatible reuse, approval and measured removal were traced through the installed helpers. The additional evidence concerns the identity of a verification clone, the exact output of a command and the loss of an actual ledger association.

Each item below retains its originating round, fingerprint and finding ID. The checks were reassessed against the current target.

- **O-8-001** (F-001) · verified — Injected metadata and listing failures preserved the selected feature grant and blocked the independent grant. All 27 physical permission variants passed in a separate run.
- **O-8-002** (F-002) · unresolved — Distinct unmerged mirror commits and switched sources are rejected. An unchanged source after switching back with a shared base can still admit a different branch’s mirror. See F-001.
- **O-8-003** (F-003) · unresolved — All nine bare-ID checks passed. Equivalent Git selectors with a suffix still lose their association when the root commit is reclaimed. See F-003.
- **O-7-003** (F-003) · verified — The legacy file and redirect tests and inaccessible rounds directory checks passed for scoped handoff and cleanup. Actual duplicate IDs and unsafe selected locations remain blocked.
- **O-7-004** (F-004) · unresolved — Matching content no longer creates false dependencies. The missing historical comparison in F-003 still leaves a supporting ledger available for deletion.
- **O-6-001** (F-001) · unresolved — Independent historical results remain identifiable without a ledger. F-003 causes the dependency check to be skipped for a reclaimed base that has a revision suffix.

#### Verification Summary

The isolated selected copy had independent Git metadata and copied dependencies. Python, pytest and package provenance, distribution verification, Ruff lint and formatting and 264 targeted tests passed. Preflight and postflight source and selected-copy checks agreed. All 39 rechecks of the prior observations and controls passed. The five further runs produced 12 failures and 13 passing controls. They used disposable repositories, local clones and the Bash resolver. No real historical cache was removed.

#### Coverage Gaps

Native Windows and PowerShell runs were unavailable on this macOS host. Native path models and static PowerShell checks supplemented the local cases. All applicable review activities were completed.

<!-- markdownlint-enable MD052 -->

#### Archival navigation

[Implementation and verification](implementation.md#round-9-treatment)

<a id="round-10"></a>

### Round 10 — incremental

<a id="r10-f-001"></a>
<a id="r10-f-002"></a>

<!-- markdownlint-disable MD052 -->

#### Verdict

**FAIL** — Two recurring defects still affect detached clone ownership and the treatment of reclaimed Git objects.

#### Scope

Incremental default review of 2026-1220-1054uv-feature-review-cache in the selected CodexSpec worktree. No commit, parent, staged or committed changes were selected separately. HEAD and merge base 4b5c33fa252214bd018703ab004b8d02068b4480 against origin/main 2cfe40472388633b24c0656b3a66036dc0ba1f8b. Fingerprint sha256:adf45c5b434b7549767c41c85415f9319286be02f1afa32ffbc759aa31bf8e6d. Decision mode reviewer. The 37 entries comprise 24 unstaged and 13 untracked paths. The codexspec-process-records-v1 projection covers 35 entries. The following two process records were excluded from the fingerprint and from independent reviewers for separate record validation.

- .codexspec/specs/2026-1220-1054uv-feature-review-cache/implementation.md
- .codexspec/specs/2026-1220-1054uv-feature-review-cache/review-code.md

The delta against sha256:2abfa0df16b8d7be1f4dd402387432baf677a721d7b05aa12627bf10faed67e8 covers 6 entries. The helper, tests and distribution dependencies reach all five partitions, including unchanged callers. All selected entries received fresh review. No evidence was carried. Persistence and concurrent reader lifetimes activated the state specialist. Removal authority, location identity and retired origins activated the filesystem specialist. Scope included Python values and errors, logic, business semantics, authorization, robustness of retries, lifecycle concurrency, inventory traversal costs and consistency between commands and helpers. The index, common evidence rules and change-review procedure guided the five passes. Python value and error checks covered persisted input and filesystem failures. Shell checks covered resolver arguments and the installed entry points. All seven dimensions were applicable and completed, as summarized below. No prior correctness evidence was reused.

- C-001 / P-001 · persistence/state · Every feature or standalone run owns its published evidence and releases only its own disposable work. test_scoped_round_skips_unavailable_legacy_container, test_handoff_rejects_ambiguous_or_redirected_target and test_interrupted_after_work_removal_requires_fresh_approval check namespace isolation and recovery.
- C-002 / P-002 · filesystem/path handling · Attribution, historical recovery and local branch integration are established separately. test_detached_mirror_at_shared_commit_preserves_branch_identity, test_uncommitted_relative_feature_override and test_bound_result_after_fixed_base_is_pruned check retained clone references, checkout arguments and reclaimed object roots.
- C-003 / P-003 · filesystem/path handling · Every authorized location must still match its observation at removal. test_unreadable_legacy_entries_keep_independent_feature_grant, test_detached_mirror_grant_expires_when_source_switches_branch and test_empty_parent_prune_failure_preserves_measured_success cover errors during discovery, fresh reinspection and optional removal.
- C-004 / P-004 · persistence/state · Cleanup eligibility follows verified feature ownership and merge. Only unassociated reviews use activity checks. test_retired_result_needs_ledger_after_fixed_base_is_pruned, test_reachable_history_keeps_verified_legacy_ledger_selectable and test_feature_grant_does_not_ask_for_occupancy separate actual legacy dependence, matching digests and independent use.
- C-005 / P-005 · primary · The distributed commands agree on evidence storage, compatible reuse, fresh review and approval. test_standalone_audit_requires_explicit_approval_and_idle_use, test_feature_cache_rebuilds_checks_without_incompatible_machine_records and the installed command tests cover resumption, audit declarations, approval and outcome reporting.

#### Findings

**[F-001][P2] src/codexspec/cleanup_runtime.py:1730 — A detached mirror from the primary checkout can bypass the feature merge check**

With workspace isolation disabled, a review starts on an unmerged feature in the primary checkout. The old local clone retains that feature branch and checks out the review commit detached. The exact feature query omits the copy. Repository inventory treats it as standalone and accepts an explicit removal despite the unmerged branch. The original checkout remains intact. RC-001 · The supported isolation opt-out uses the primary checkout. Two unmerged cases allowed actual deletion of a disposable test clone and omitted its feature. An integrated clone lost its association. Attached, linked and independent controls behaved correctly.

**[F-002][P3] src/codexspec/cleanup_runtime.py:1121 — A reclaimed annotated tag blocks a verified result**

An explicit base or commit uses the full object ID of an annotated tag. The saved manifest records both that input and the underlying commit. The tag then disappears while the reviewed commit remains available. The already bound result has no cleanup action on a merged feature. Equivalent spelling with ^0 and the same underlying commit still permits removal. RC-002 · Real Bash resolver manifests bound correctly before tag removal. Both --base and --commit using the tag object ID failed after reclamation. All six controls without a manifest or with the ^0 selector passed.

##### Maintenance Suggestions

None.

#### Requirements Coverage

Complete assessment of S1–S8. The configured current-checkout workflow and the annotated tag selector both have supported producers. The failures affect branch attribution and the handling of lost history. Approval remains necessary in every case.

Each item below retains its originating round, fingerprint and finding ID. The checks were reassessed against the current target.

- **O-9-001** (F-001 at 2abfa0df16b8) · unresolved — A managed clone with a shared commit or historical ancestor is now checked against its retained branch. The primary feature checkout still bypasses this check in F-001.
- **O-9-002** (F-002 at 2abfa0df16b8) · verified — Both directions between linked and primary worktrees bound using the original Bash resolver manifest. Same-checkout and absolute controls passed. Detours and conflicting locations were rejected.
- **O-9-003** (F-003 at 2abfa0df16b8) · unresolved — All seven earlier expression and ledger failures are fixed. A real resolver manifest using an annotated tag’s full ID still loses eligibility after Git reclaims the tag in F-002.
- **O-8-002** (F-002 at ab1e7b08c153) · verified — The source still on a second branch, the source switched back with an unmerged commit, and a source switched after approval all prevented incorrect removal. The primary checkout control remains separate.
- **O-8-003** (F-003 at ab1e7b08c153) · verified — Bound, standalone and retired cases preserve the different outcomes for confirmed publication, idle use and attribution with incomplete history. Comparison conflicts still reject the affected records.
- **O-7-004** (F-004 at 9d8fdcc78041) · verified — The ledger is retained when historical attribution actually uses it. Other layouts and an independent report with reachable history no longer impose a dependency through their fingerprints.
- **O-6-001** (F-001 at 9ea376c2f86e) · verified — Independent direct and recorded outputs remain identifiable after an unrelated ledger is removed. When the retired result requires the ledger after reclamation, rechecking the prior ledger grant rejects it.

#### Verification Summary

The isolated selected copy had independent Git metadata and copied dependencies. The coordinator verified the interpreter, pytest and package paths in that copy. `python internal/command_template_fragments.py --check-distribution`, `ruff check`, `ruff format --check` and `python -m pytest -n 4` on the selected tests all succeeded. The focused run passed 275 cases. Preflight and postflight source and selected-copy checks agreed. All 25 rechecks passed. Two new runs produced five failing assertions and thirteen passing controls. Only disposable test clones and temporary tags were removed. No live feature or historical cache was cleaned.

#### Coverage Gaps

Native Windows and PowerShell runs were unavailable on this macOS host. Native path models and static PowerShell review supplemented the executed Bash cases. The findings and associated open checks block acceptance.

<!-- markdownlint-enable MD052 -->

#### Archival navigation

[Implementation and verification](implementation.md#round-10-treatment)

<a id="round-11"></a>

### Round 11 — incremental

<a id="r11-f-001"></a>
<a id="r11-f-002"></a>

<!-- markdownlint-disable MD052 -->

#### Verdict

**FAIL** — Four earlier obligations passed. Two ledger ownership checks remain incorrect.

#### Scope

Incremental default review of 2026-1220-1054uv-feature-review-cache in the selected CodexSpec worktree. No commit, parent, staged or committed changes were selected separately. HEAD and merge base 4b5c33fa252214bd018703ab004b8d02068b4480 against origin/main 2cfe40472388633b24c0656b3a66036dc0ba1f8b. Fingerprint sha256:6b2fdf4081519b42afe15bb7aeaf3b4e85711b9ad076c504da63dd62c74ce693. Decision mode reviewer. The 37 entries comprise 24 unstaged and 13 untracked paths. The codexspec-process-records-v1 projection covers 35 entries. The following two process records were excluded from the fingerprint and from independent reviewers for separate record validation.

- .codexspec/specs/2026-1220-1054uv-feature-review-cache/implementation.md
- .codexspec/specs/2026-1220-1054uv-feature-review-cache/review-code.md

The delta against sha256:adf45c5b434b7549767c41c85415f9319286be02f1afa32ffbc759aa31bf8e6d covers 6 entries. The helper, tests and distribution dependencies reach all five partitions, including unchanged callers. All selected entries received fresh review. No evidence was carried. Persistence and concurrent reader lifetimes activated the state specialist. Removal authority, location identity and retired origins activated the filesystem specialist. Scope included Python values and errors, logic, business semantics, authorization, robustness of retries, lifecycle concurrency, inventory traversal costs and consistency between commands and helpers. The index, common evidence rules and change-review procedure guided the five passes. Python value and error checks covered persisted input and filesystem failures. Shell checks covered resolver arguments and the installed entry points. All seven dimensions were applicable and completed, as summarized below. No prior correctness evidence was reused.

- C-001 / P-001 · persistence/state · Every feature or standalone run owns its published evidence and releases only its own disposable work. test_scoped_round_skips_unavailable_legacy_container, test_handoff_rejects_ambiguous_or_redirected_target and test_interrupted_after_work_removal_requires_fresh_approval check namespace isolation and recovery.
- C-002 / P-002 · filesystem/path handling · Attribution, historical recovery and local branch integration are established separately. test_detached_feature_mirror_outside_managed_workspaces, test_detached_mirror_at_shared_commit_preserves_branch_identity and test_uncommitted_relative_feature_override cover both loose and packed references, shared history and explicit registered checkouts.
- C-003 / P-003 · filesystem/path handling · Every authorized location must still match its observation at removal. test_unreadable_legacy_entries_keep_independent_feature_grant, test_detached_mirror_grant_expires_when_source_switches_branch and test_empty_parent_prune_failure_preserves_measured_success cover errors during discovery, fresh reinspection and optional removal.
- C-004 / P-004 · persistence/state · Cleanup eligibility follows verified feature ownership and merge. Only unassociated reviews use activity checks. test_bound_manifest_after_annotated_tag_is_pruned, test_retired_result_needs_ledger_after_fixed_base_is_pruned and test_feature_grant_does_not_ask_for_occupancy distinguish binding, absence of historical evidence and independent activity.
- C-005 / P-005 · primary · The distributed commands agree on evidence storage, compatible reuse, fresh review and approval. test_standalone_audit_requires_explicit_approval_and_idle_use, test_feature_cache_rebuilds_checks_without_incompatible_machine_records and the installed command tests cover resumption, audit declarations, approval and outcome reporting.

#### Findings

**[F-001][P2] src/codexspec/cleanup_runtime.py:2102 — A retained historical round can contradict the ledger’s inferred owner**

Two names share a timestamp. Only the integrated name remains in Git. A timestamp-only legacy ledger identifies an authenticated old reservation for the other feature whose result is absent. Feature inventory offers the ledger under the integrated name. The locked recheck accepted its removal in a disposable repository despite the exact contradictory round ID. RC-001 · A test ledger using the historical ID format referenced an actual retained reservation created by the older interface. The wrong owner survived reinspection and a temporary ledger was removed. Same-owner, absent-ID, different-ID and modern-layout controls passed. The conflict concerns ownership alone.

**[F-002][P3] src/codexspec/cleanup_runtime.py:2127 — An explicitly foreign ledger still appears in an exact feature query**

A repository is moved and the same path is used for a fresh clone that contains the same feature. The old ledger names the previous repository identity. The ledger is protected from removal but appears as an integrated item of the replacement repository. Both storage layouts are affected. RC-002 · A fresh Git clone at the original path showed both scoped and legacy ledgers under its own merged feature despite their different repository identities. Neither had a removal action. Both original checkout controls were correct.

##### Maintenance Suggestions

None.

#### Requirements Coverage

Complete reassessment of S1–S8, including historical identity, independent cleanup, current publication, exact selection and distribution. A legacy reservation can substantiate a conflicting owner when the ledger names its exact ID. It supplies no occupancy requirement. Explicitly foreign evidence must remain outside local feature filtering.

Each item below retains its originating round, fingerprint and finding ID. The checks were reassessed against the current target.

- **O-10-001** (F-001 at adf45c5b434b) · verified — A detached clone from the primary checkout or a custom registered checkout retains its feature name when the source returns to main. Unmerged copies stay protected. Integrated copies require a fresh explicit grant. Attached and primary standalone controls passed.
- **O-10-002** (F-002 at adf45c5b434b) · verified — Both Bash selectors bound with real annotated tag object IDs. Reclaiming the tag no longer suppresses a verified feature grant. A wrong tag fails at binding and an unverified standalone comparison remains protected.
- **O-9-001** (F-001 at 2abfa0df16b8) · verified — Loose and packed local branch evidence is consulted across source layouts. Both shared-base scenarios, the switched source and distinct unmerged tip controls remain protected. A consistent feature copy remains selectable.
- **O-9-003** (F-003 at 2abfa0df16b8) · verified — Reclaimed bare and suffixed IDs passed with and without a manifest. Prior contradictory inputs still fail. Retired results require the ledger exactly when it supplies missing evidence.

#### Verification Summary

The isolated selected copy had independent Git metadata and copied dependencies. The coordinator verified the interpreter, pytest and package paths in that copy. `python internal/command_template_fragments.py --check-distribution`, `ruff check`, `ruff format --check` and `python -m pytest -n 4` on the selected tests all succeeded. The focused run passed 281 cases. Preflight and postflight source and selected-copy checks agreed. The 43 earlier reproductions and controls passed. Separate temporary repositories produced three additional failing assertions and six passing controls. The historical ledger was a fixture modeled on the recorded format. Its reservation came from the older begin and finish interface. The real historical cache was not changed.

#### Coverage Gaps

Native Windows and PowerShell runs were unavailable on this macOS host. The findings require verification before acceptance. Native paths were checked through the available models and the Bash resolver ran on macOS.

<!-- markdownlint-enable MD052 -->

#### Archival navigation

[Implementation and verification](implementation.md#round-11-treatment)

<a id="round-12"></a>

### Round 12 — incremental

<a id="r12-f-001"></a>

<!-- markdownlint-disable MD052 -->

#### Verdict

**FAIL** — A retained legacy reservation from a replaced repository still fails to protect the affected ledger and dependent result.

#### Scope

Incremental default review of 2026-1220-1054uv-feature-review-cache in the selected CodexSpec worktree. No commit, parent, staged or committed changes were selected separately. HEAD and merge base 4b5c33fa252214bd018703ab004b8d02068b4480 against origin/main 2cfe40472388633b24c0656b3a66036dc0ba1f8b. Fingerprint sha256:18e9b97ced74f20968e92d0e91f268a2eb071ba99d12b40e5afa9e0d17c03021. Decision mode reviewer. The 37 entries comprise 24 unstaged and 13 untracked paths. The codexspec-process-records-v1 projection covers 35 entries. The following two process records were excluded from the fingerprint and from independent reviewers for separate record validation.

- .codexspec/specs/2026-1220-1054uv-feature-review-cache/implementation.md
- .codexspec/specs/2026-1220-1054uv-feature-review-cache/review-code.md

The delta against sha256:6b2fdf4081519b42afe15bb7aeaf3b4e85711b9ad076c504da63dd62c74ce693 covers 5 entries. The helper, tests and distribution dependencies reach all five partitions, including unchanged callers. All selected entries received fresh review. No evidence was carried. Persistence and concurrent reader lifetimes activated the state specialist. Removal authority, location identity and retired origins activated the filesystem specialist. Scope included Python values and errors, logic, business semantics, authorization, robustness of retries, lifecycle concurrency, inventory traversal costs and consistency between commands and helpers. The index, common evidence rules and change-review procedure guided the five passes. Python value and error checks covered persisted input and filesystem failures. Shell checks covered resolver arguments and the installed entry points. All seven dimensions were applicable and completed, as summarized below. No prior correctness evidence was reused.

- C-001 / P-001 · persistence/state · Every feature or standalone run owns its published evidence and releases only its own disposable work. test_scoped_round_skips_unavailable_legacy_container, test_handoff_rejects_ambiguous_or_redirected_target and test_interrupted_after_work_removal_requires_fresh_approval check namespace isolation and recovery.
- C-002 / P-002 · filesystem/path handling · Attribution, historical recovery and local branch integration are established separately. test_replaced_checkout_does_not_inherit_ledger_attribution, test_detached_feature_mirror_outside_managed_workspaces and test_uncommitted_relative_feature_override cover replacement, origin and registration across layouts.
- C-003 / P-003 · filesystem/path handling · Every authorized location must still match its observation at removal. test_unreadable_legacy_entries_keep_independent_feature_grant, test_detached_mirror_grant_expires_when_source_switches_branch and test_empty_parent_prune_failure_preserves_measured_success cover errors during discovery, fresh reinspection and optional removal.
- C-004 / P-004 · persistence/state · Cleanup eligibility follows verified feature ownership and merge. Only unassociated reviews use activity checks. test_legacy_ledger_checks_its_recorded_reservation_owner, test_bound_manifest_after_annotated_tag_is_pruned and test_feature_grant_does_not_ask_for_occupancy distinguish ownership conflicts, publication identity and independent activity.
- C-005 / P-005 · primary · The distributed commands agree on evidence storage, compatible reuse, fresh review and approval. test_standalone_audit_requires_explicit_approval_and_idle_use, test_feature_cache_rebuilds_checks_without_incompatible_machine_records and the installed command tests cover resumption, audit declarations, approval and outcome reporting.

#### Findings

**[F-001][P2] src/codexspec/cleanup_runtime.py:2251 — An existing foreign reservation is mistaken for an absent one**

An older ledger omits repository identity but names an exact reservation. The original checkout is moved, a fresh clone takes its path and the retained reservation still belongs to the previous repository. The old grant fails, yet a fresh proposal can remove the old ledger. A retired result needing that ledger can also receive a removal action. RC-001 · The old interface retained its real owner file. After a fresh clone at the same path the previous approval was rejected but a new one removed the temporary ledger. A separate retired checkout result using its ledger was selectable. Same-repository, released, different-ID and modern-only controls passed.

##### Maintenance Suggestions

None.

#### Requirements Coverage

All eight requirement scenarios were assessed. The explicit repository check passed in both layouts. A combined repository replacement and historical round reference exposed one unresolved ownership check. The independent use and verified feature merge policies are unchanged.

Each item below retains its originating round, fingerprint and finding ID. The checks were reassessed against the current target.

- **O-11-001** (F-001 at 6b2fdf408151) · unresolved — A known other feature blocks attribution and same-layout controls pass. F-001 shows that rejecting a foreign reservation before indexing its ID still loses the conflict.
- **O-11-002** (F-002 at 6b2fdf408151) · verified — Replacing a repository with a new clone at the same path leaves explicitly foreign ledgers in the repository inventory without a local feature, merged label or removal action. Original identities and timestamp-only legacy controls remain selectable.

#### Verification Summary

The isolated selected copy had independent Git metadata and copied dependencies. The coordinator verified the interpreter, pytest and package paths in that copy. `python internal/command_template_fragments.py --check-distribution`, `ruff check`, `ruff format --check` and `python -m pytest -n 4` on the selected tests all succeeded. The focused run passed 287 cases. Preflight and postflight source and selected-copy checks agreed. Nine previous cases passed. Eight additional cases using temporary checkouts produced two failures and six passing controls. No genuine historical evidence was changed.

#### Coverage Gaps

Native Windows and PowerShell runs were unavailable on this macOS host. The unresolved ownership issue prevents acceptance. The macOS host ran the supported local Git operations and path-model tests.

<!-- markdownlint-enable MD052 -->

#### Archival navigation

[Implementation and verification](implementation.md#round-12-treatment)

<a id="round-13"></a>

### Round 13 — incremental

<a id="r13-f-001"></a>
<a id="r13-f-002"></a>

<!-- markdownlint-disable MD052 -->

#### Verdict

**FAIL** — Two replacement scenarios still allow authorization for legacy evidence with conflicting ownership.

#### Scope

Incremental default review of 2026-1220-1054uv-feature-review-cache in the selected CodexSpec worktree. No commit, parent, staged or committed changes were selected separately. HEAD and merge base 4b5c33fa252214bd018703ab004b8d02068b4480 against origin/main 2cfe40472388633b24c0656b3a66036dc0ba1f8b. Fingerprint sha256:9a8ebbf0f3d728afc7c02f011f3635457434eb52902d580b1c52fc5d88c14d69. Decision mode reviewer. The 37 entries comprise 24 unstaged and 13 untracked paths. The codexspec-process-records-v1 projection covers 35 entries. The following two process records were excluded from the fingerprint and from independent reviewers for separate record validation.

- .codexspec/specs/2026-1220-1054uv-feature-review-cache/implementation.md
- .codexspec/specs/2026-1220-1054uv-feature-review-cache/review-code.md

The delta against sha256:18e9b97ced74f20968e92d0e91f268a2eb071ba99d12b40e5afa9e0d17c03021 covers 5 entries. The helper, tests and distribution dependencies reach all five partitions, including unchanged callers. All selected entries received fresh review. No evidence was carried. Persistence and concurrent reader lifetimes activated the state specialist. Removal authority, location identity and retired origins activated the filesystem specialist. Scope included Python values and errors, logic, business semantics, authorization, robustness of retries, lifecycle concurrency, inventory traversal costs and consistency between commands and helpers. The index, common evidence rules and change-review procedure guided the five passes. Python value and error checks covered persisted input and filesystem failures. Shell checks covered resolver arguments and the installed entry points. All seven dimensions were applicable and completed, as summarized below. No prior correctness evidence was reused.

- C-001 / P-001 · persistence/state · Every feature or standalone run owns its published evidence and releases only its own disposable work. test_scoped_round_skips_unavailable_legacy_container, test_handoff_rejects_ambiguous_or_redirected_target and test_interrupted_after_work_removal_requires_fresh_approval check namespace isolation and recovery.
- C-002 / P-002 · filesystem/path handling · Attribution, historical recovery and local branch integration are established separately. test_replaced_checkout_does_not_inherit_ledger_attribution, test_detached_feature_mirror_outside_managed_workspaces and test_uncommitted_relative_feature_override cover replacement, origin and registration across layouts.
- C-003 / P-003 · filesystem/path handling · Every authorized location must still match its observation at removal. test_unreadable_legacy_entries_keep_independent_feature_grant, test_detached_mirror_grant_expires_when_source_switches_branch and test_empty_parent_prune_failure_preserves_measured_success cover errors during discovery, fresh reinspection and optional removal.
- C-004 / P-004 · persistence/state · Cleanup eligibility follows verified feature ownership and merge. Only unassociated reviews use activity checks. test_surviving_legacy_id_after_repository_replacement, test_legacy_ledger_checks_its_recorded_reservation_owner and test_feature_grant_does_not_ask_for_occupancy distinguish contradictory reservation ownership, missing evidence and standalone use.
- C-005 / P-005 · primary · The distributed commands agree on evidence storage, compatible reuse, fresh review and approval. test_standalone_audit_requires_explicit_approval_and_idle_use, test_feature_cache_rebuilds_checks_without_incompatible_machine_records and the installed command tests cover resumption, audit declarations, approval and outcome reporting.

#### Findings

**[F-001][P2] src/codexspec/cleanup_runtime.py:2084 — A normal branch can bypass a contradictory legacy output owner**

A workflow leaves an old result and a ledger row identifying both that output and a retained reservation. After retirement a new clone takes the old repository path. The reservation still identifies the original repository, but the recorded checkout, branch and feature path also satisfy the direct check. The ledger is protected but a fresh grant removes the previous repository’s result. A relative feature with no manifest exhibits the same failure. RC-001 · The old grant failed. Fresh grants removed two disposable results while the ledger was protected. The detached case, same repository, absent and different IDs, unrelated output and modern scope controls remained independent. The old layout records a specific output and exact round together. A matching fingerprint on another review proves no relationship.

**[F-002][P2] src/codexspec/cleanup_runtime.py:2117 — A rejected output is treated as absent when authorizing its legacy ledger**

After a normal release, the original repository moves with its linked worktree still registered. A new clone occupies the old repository path. The original result remains where the timestamp ledger records its output, but the surviving worktree belongs to the original repository. Inventory refuses the result yet authorizes the old ledger. Locked execution accepts a fresh grant and removes that ledger. RC-002 · Git worktree repair and a fresh clone preserved the original worktree under the old repository. Its report lost its verified identity. A fresh grant removed the test ledger. Keeping the original repository or first removing the output retained the expected ledger action. New ledgers have a separate repository binding.

##### Maintenance Suggestions

None.

#### Requirements Coverage

All eight requirement scenarios were assessed. NEED-001 through NEED-003 and CON-001 remain affected by incomplete ownership checks across legacy output, ledger and reservation records. The confirmed feature merge rule and independent review use checks remain separate.

Each item below retains its originating round, fingerprint and finding ID. The checks were reassessed against the current target.

- **O-12-001** (F-001 at 18e9b97ced74) · unresolved — The original approval failed and the retained foreign ID now prevents removal of the ledger and a retired detached result that relies on it. An ordinary branch still permits removal of its historical output with fresh approval, as does a result with a relative feature and no manifest. The reservation conflict is still lost on those paths.
- **O-11-001** (F-001 at 6b2fdf408151) · verified — Both an incompatible feature and a conflicting repository on the same old ID prevent ownership inference. Numeric, absent, different and modern-only IDs impose no dependency on unrelated legacy selections. The historical ledger-last sequence still passes.

#### Verification Summary

The isolated selected copy had independent Git metadata and copied dependencies. The coordinator verified the interpreter, pytest and package paths in that copy. `python internal/command_template_fragments.py --check-distribution`, `ruff check`, `ruff format --check` and `python -m pytest -n 4` on the selected tests all succeeded. The focused run passed 291 cases. Preflight and postflight source and selected-copy checks agreed. All 17 previous cases passed. An initial three-case test exposed the ordinary branch failure. Eleven result-grant checks and three ledger checks reproduced two erroneous result removals and one erroneous ledger removal with 11 passing controls. Only disposable fixtures were changed.

#### Coverage Gaps

Native Windows and PowerShell runs were unavailable on this macOS host. Evidence is sufficient to demonstrate both defects. No new maintenance or scenario decision is pending.

<!-- markdownlint-enable MD052 -->

#### Archival navigation

[Implementation and verification](implementation.md#round-13-treatment)

<a id="round-14"></a>

### Round 14 — incremental

<!-- markdownlint-disable MD052 -->

#### Verdict

**PASS** — All three incoming ownership checks were independently verified. No further actionable issue was identified in the incremental review.

#### Scope

Incremental default review of 2026-1220-1054uv-feature-review-cache in the selected worktree. HEAD and merge base 4b5c33fa252214bd018703ab004b8d02068b4480 against origin/main at 2cfe40472388633b24c0656b3a66036dc0ba1f8b. Fingerprint sha256:9d1251ac9d9af18155eb75fd2c82ece14fe481b7149df8090cb677059750866e. Reviewer decision mode. The 37 paths include 24 unstaged and 13 untracked paths. No staged or committed changes were selected. The codexspec-process-records-v1 projection includes 35 paths. Two records were withheld for separate validation.

- .codexspec/specs/2026-1220-1054uv-feature-review-cache/implementation.md
- .codexspec/specs/2026-1220-1054uv-feature-review-cache/review-code.md

The 5 changed entries since sha256:9a8ebbf0f3d728afc7c02f011f3635457434eb52902d580b1c52fc5d88c14d69 reach all five partitions through the helper, installed copies and consumers. All visible entries and the neutral checks were evaluated afresh. No correctness evidence was carried forward. The primary reviewer covered the full projection. State and path specialists assessed persistent records, concurrent use, deletion authority and checkout identity. The five passes followed the index, common and change-review procedures. All seven dimensions applied, covering logic, business semantics, ownership, failure recovery, concurrency, traversal costs and maintenance. Python value and error handling and shell entry points were included.

- C-001 / P-001 · specialist:persistence/state · Every feature or standalone run owns its published evidence and releases only its own disposable work. The two handoff and scoped round families exercise ownership, private work, interruption and replay. The inspection and finish paths preserve published evidence and unrelated scopes.
- C-002 / P-002 · specialist:filesystem/path handling · Attribution, historical recovery and local branch integration are established separately. The historical delivery and repository replacement cases exercise retained, released and missing legacy identities, ordinary branches and retired origins. Integration checks use independent feature evidence.
- C-003 / P-003 · specialist:filesystem/path handling · Every authorized location must still match its observation at removal. The new tests recheck the previous grant after replacement, reselect known items and verify removal order. Existing partial retry and ledger-last checks preserve unselected files.
- C-004 / P-004 · specialist:persistence/state · Cleanup eligibility follows verified feature ownership and merge. Only unassociated reviews use activity checks. The old ledger tests separate the exact output directory from activity or references elsewhere. The unassociated audit and held reservation tests preserve the separate use rule.
- C-005 / P-005 · primary · The distributed commands agree on evidence storage, compatible reuse, fresh review and approval. The command and installation tests cover selection, upgrade reconstruction, review handoff and the maintained runtime in both installed integrations.

#### Findings

None.

##### Maintenance Suggestions

None.

#### Requirements Coverage

The eight specification scenarios cover scoped results, historical attribution, branch integration, independent reviews, upgrades, exact approvals and recovery, including the PR #98 shape. Reconciliation now precedes both the feature filter and the locked selection. Only the recorded output in its own legacy layout participates. The full review remains required for acceptance.

- **O-13-001** (F-001 at 9a8ebbf0f3d7) · verified — With the original repository moved, a normal branch, detached checkout and relative legacy result all lost removal eligibility when the output row named a surviving foreign reservation. Unrelated outputs, released reservations and separate publication layouts remain independent.
- **O-13-002** (F-002 at 9a8ebbf0f3d7) · verified — A retained old result from a linked checkout owned by the moved repository now prevents attribution of the referencing ledger. A released reservation with genuinely removed output allows the ledger to be selected last. The original repository retained its expected behavior.
- **O-12-001** (F-001 at 18e9b97ced74) · verified — An existing foreign round ID cannot support either a fresh ledger proposal or historical corroboration. Previously issued approvals failed. The historical controls with absent, numeric, different and modern-only IDs still passed.

#### Verification Summary

The coordinator checked source and isolated copy identity, Git status, interpreter, pytest and package paths before accepting the verification. Distribution checks, Ruff lint and formatting passed. The isolated four-worker test selection passed 298 cases. All 31 supplementary cases passed in disposable repositories. These included a moved repository with a surviving checkout, an ordinary or detached retired checkout, fresh and stale selections, an already removed output, and unrelated reservation IDs.

#### Coverage Gaps

Native Windows and PowerShell execution was unavailable on this macOS host. Portable path checks and the local Git scenarios completed. No blocking coverage gap remains.

<!-- markdownlint-enable MD052 -->

#### Archival navigation

[Implementation and verification](implementation.md#round-14-treatment)

<a id="round-15"></a>

### Round 15 — complete

<a id="r15-f-001"></a>

<!-- markdownlint-disable MD052 -->

#### Verdict

**FAIL** — A supported older ledger can store its reservation separately from its sequence number. This form still permits incorrect ownership and removal.

#### Scope

Complete default review of 2026-1220-1054uv-feature-review-cache in the selected worktree. HEAD and merge base 4b5c33fa252214bd018703ab004b8d02068b4480 against origin/main at 2cfe40472388633b24c0656b3a66036dc0ba1f8b. Fingerprint sha256:9d1251ac9d9af18155eb75fd2c82ece14fe481b7149df8090cb677059750866e. Reviewer decision mode. The 37 paths include 24 unstaged and 13 untracked paths. No staged or committed changes were selected. The codexspec-process-records-v1 projection includes 35 paths. Two records were withheld for separate validation.

- .codexspec/specs/2026-1220-1054uv-feature-review-cache/implementation.md
- .codexspec/specs/2026-1220-1054uv-feature-review-cache/review-code.md

This full review started from current sources and confirmed requirements. Reviewers received no earlier findings, obligations or coverage. No correctness evidence was carried forward. The primary reviewer covered the full projection. State and path specialists assessed persistent records, concurrent use, deletion authority and checkout identity. The five passes followed the index, common and change-review procedures. All seven dimensions applied, covering logic, business semantics, ownership, failure recovery, concurrency, traversal costs and maintenance. Python value and error handling and shell entry points were included.

- C-001 / P-001 · specialist:persistence/state · Every feature or standalone run owns its published evidence and releases only its own disposable work. The handoff and interrupted release cases verify that published evidence survives work-only release. Two reviews of identical content have independent records.
- C-002 / P-002 · specialist:filesystem/path handling · Attribution, historical recovery and local branch integration are established separately. Checkout retirement and verified merge were traced through the branch and native path checks. A historical numeric round with a separate reservation ID exposed an ownership conflict.
- C-003 / P-003 · specialist:filesystem/path handling · Every authorized location must still match its observation at removal. The lock refresh rejects stale selections, retried deletions preserve unrelated evidence and results precede ledger removal. The conflicting reservation also affects a fresh grant.
- C-004 / P-004 · specialist:persistence/state · Cleanup eligibility follows verified feature ownership and merge. Only unassociated reviews use activity checks. Feature eligibility and standalone reader checks are separate. Numbered legacy records with a reservation field expose one loss of ownership evidence. The mirror prompt still refers to inactivity for feature items.
- C-005 / P-005 · primary · The distributed commands agree on evidence storage, compatible reuse, fresh review and approval. Both installed assistants, nine recorded digests and the distributed review procedures agree with the maintained sources. Upgrade recovery keeps formal records independent.

#### Findings

**[F-001][P2] src/codexspec/cleanup_runtime.py:1006 — A separate legacy reservation ID is lost when the round is numbered**

A numbered ledger stores the actual reservation ID in the reservation field. If a retired feature shares its timestamp with an integrated one, the remaining old reservation can contradict that apparent owner. The scanner reads only round and drops this identity. Inspection and locked execution allow the wrong feature to remove the ledger. After repository replacement a new selection can also remove an old output and ledger. RC-001 · The numbered fixture reproduced a wrong-branch ledger removal and three replacement cases with ordinary, relative and detached results. An ID in round, a released reservation and unrelated IDs behaved as expected. The new layout uses its own exact publication identity.

##### Maintenance Suggestions

[M-001] src/codexspec/cleanup_runtime.py:1792 — The mirror explanation requests an inactivity check even for a verified merged feature. Limit the reminder about inactivity to independent reviews. Keep the reminder to check disposable contents for both. The inventory will tell the operator which review state actually matters. The ordinary and detached cases in test_merged_mirror_with_active_ledger receive the unconditional reason from mirror_facts. The independent control is test_detached_copy_without_feature_keeps_standalone_activity_checks. Keep operation names, JSON fields, ownership checks, authorization and standalone activity checks unchanged.

#### Requirements Coverage

All functional and nonfunctional requirements and eight scenarios were examined. NEED-001, NEED-002, DEC-002 and CON-001 are affected by a missed legacy reservation. No reader check is needed for merged-feature evidence.

No prior obligation was supplied.

#### Verification Summary

The coordinator checked source and isolated copy identity, Git status, interpreter, pytest and package paths before accepting the verification. Distribution checks, Ruff lint and formatting passed. The isolated four-worker test selection passed 298 cases. Fifteen additional cases in temporary repositories produced four failures and eleven passing controls. The combination of a sequence number and reservation was independently corroborated by read-only inspection of five actual rows. Two surviving ownership files matched their recorded reservation and feature.

#### Coverage Gaps

Native Windows and PowerShell execution was unavailable on this macOS host. No material evidence gap prevents assessment of this defect.

<!-- markdownlint-enable MD052 -->

#### Archival navigation

[Implementation and verification](implementation.md#round-15-treatment)

<a id="round-16"></a>

### Round 16 — incremental

<!-- markdownlint-disable MD052 -->

#### Verdict

**PASS** — The numbered ledger and mirror message checks passed. No new defect or maintenance item was identified.

#### Scope

Incremental default review of 2026-1220-1054uv-feature-review-cache in the selected worktree. HEAD and merge base 4b5c33fa252214bd018703ab004b8d02068b4480 against origin/main at 2cfe40472388633b24c0656b3a66036dc0ba1f8b. Fingerprint sha256:b9059888aa9ce3448bf7c2943f2da07389960ad822e9fe3f0c5497d432ef3d82. Reviewer decision mode. The 37 paths include 24 unstaged and 13 untracked paths. No staged or committed changes were selected. The codexspec-process-records-v1 projection includes 35 paths. Two records were withheld for separate validation.

- .codexspec/specs/2026-1220-1054uv-feature-review-cache/implementation.md
- .codexspec/specs/2026-1220-1054uv-feature-review-cache/review-code.md

The 6 changed entries since sha256:9d1251ac9d9af18155eb75fd2c82ece14fe481b7149df8090cb677059750866e reach all five partitions through the helper, installed copies and consumers. All visible entries and the neutral checks were evaluated afresh. No correctness evidence was carried forward. The primary reviewer covered the full projection. State and path specialists assessed persistent records, concurrent use, deletion authority and checkout identity. The five passes followed the index, common and change-review procedures. All seven dimensions applied, covering logic, business semantics, ownership, failure recovery, concurrency, traversal costs and maintenance. Python value and error handling and shell entry points were included.

- C-001 / P-001 · specialist:persistence/state · Every feature or standalone run owns its published evidence and releases only its own disposable work. Reservation identity and handoff were checked for active, retained, released, work-only and published rounds. The historical reservation reader is separate from the current round protocol.
- C-002 / P-002 · specialist:filesystem/path handling · Attribution, historical recovery and local branch integration are established separately. test_legacy_ledger_checks_its_recorded_reservation_owner and test_surviving_legacy_id_after_repository_replacement exercise both encodings, exact old locations and fresh clones.
- C-003 / P-003 · specialist:filesystem/path handling · Every authorized location must still match its observation at removal. Original and fresh proposals, result-first selection and the locked apply path preserve unselected files and reject a changed owner. The historical delivery fixtures also cover missing worktrees.
- C-004 / P-004 · specialist:persistence/state · Cleanup eligibility follows verified feature ownership and merge. Only unassociated reviews use activity checks. test_merged_mirror_with_active_ledger and test_detached_copy_without_feature_keeps_standalone_activity_checks distinguish the two mirror messages and operations. The old identity fields do not introduce a feature activity check.
- C-005 / P-005 · primary · The distributed commands agree on evidence storage, compatible reuse, fresh review and approval. Both installed helpers and the installation digests agree. Command and workflow checks cover selection, active-version recovery and publication across both host integrations.

#### Findings

None.

##### Maintenance Suggestions

None.

[M-001] applied — The prompt now mentions inactivity only for independent mirrors. Both mirror types retain their disposable-content reminder, existing operation and authorization fields. Feature and standalone tests verify the distinction.

#### Requirements Coverage

The five partitions cover all eight scenarios and the six functional and three nonfunctional requirements. Owner lookup now handles both historical encodings before selection and during locked removal. The standalone activity check and the feature integration rule remain separate. A fresh complete review is required for acceptance.

- **O-15-001** (F-001 at 9d1251ac9d9a) · verified — Both the reservation in a numbered row and an ID recorded directly in round pass through the same old-layout lookup. Surviving conflicting owners block attribution and removal of the affected output and ledger, including after a fresh clone. Released, unrelated, numeric-only and other-layout controls preserve independent actions.

#### Verification Summary

The coordinator checked source and isolated copy identity, Git status, interpreter, pytest and package paths before accepting the verification. Distribution checks, Ruff lint and formatting passed. The isolated four-worker test selection passed 302 cases. All 15 additional checks passed with temporary repositories. The controls covered ordinary and detached manifests, relative results, replacement, unrelated IDs, released reservations and timestamp collisions in retired branches.

#### Coverage Gaps

Native Windows and PowerShell execution was unavailable on this macOS host. Local Git and portable path checks completed. No material gap remains for the assessed target.

<!-- markdownlint-enable MD052 -->

#### Archival navigation

[Implementation and verification](implementation.md#round-16-treatment)

<a id="round-17"></a>

### Round 17 — complete

<!-- markdownlint-disable MD052 -->

#### Verdict

**PASS** — The complete feature passed independent review. No defect, maintenance item or unresolved scenario remains.

#### Scope

Complete default review of 2026-1220-1054uv-feature-review-cache in the selected worktree. HEAD and merge base 4b5c33fa252214bd018703ab004b8d02068b4480 against origin/main at 2cfe40472388633b24c0656b3a66036dc0ba1f8b. Fingerprint sha256:b9059888aa9ce3448bf7c2943f2da07389960ad822e9fe3f0c5497d432ef3d82. Reviewer decision mode. The 37 paths include 24 unstaged and 13 untracked paths. No staged or committed changes were selected. The codexspec-process-records-v1 projection includes 35 paths. Two records were withheld for separate validation.

- .codexspec/specs/2026-1220-1054uv-feature-review-cache/implementation.md
- .codexspec/specs/2026-1220-1054uv-feature-review-cache/review-code.md

This full review started from current sources and confirmed requirements. Reviewers received no earlier findings, obligations or coverage. No correctness evidence was carried forward. The primary reviewer covered the full projection. State and path specialists assessed persistent records, concurrent use, deletion authority and checkout identity. The five passes followed the index, common and change-review procedures. All seven dimensions applied, covering logic, business semantics, ownership, failure recovery, concurrency, traversal costs and maintenance. Python value and error handling and shell entry points were included.

- C-001 / P-001 · specialist:persistence/state · Every feature or standalone run owns its published evidence and releases only its own disposable work. begin, bind-result and finish preserve an independent publication for every invocation. The repeated-content, work-only release, audit handoff, interrupted removal and retry fixtures cover retained evidence and recovery.
- C-002 / P-002 · specialist:filesystem/path handling · Attribution, historical recovery and local branch integration are established separately. Repository identity, live and retired sources, Git object availability and the integrated feature record were traced separately. The historical delivery and reservation tests cover the PR #98 shape, old ledger formats, foreign origins and unmerged branches.
- C-003 / P-003 · specialist:filesystem/path handling · Every authorized location must still match its observation at removal. Selection binds each location and its observation. Locked refresh, partial release and ledger-last application preserve unknown neighbors. The integration, approval and interrupted-removal fixtures exercise each boundary.
- C-004 / P-004 · specialist:persistence/state · Cleanup eligibility follows verified feature ownership and merge. Only unassociated reviews use activity checks. The merged-feature controls allow known evidence with active, held or pending work. The independent clone and audit tests verify separate checks for activity and eligibility, including after the inventory changes.
- C-005 / P-005 · primary · The distributed commands agree on evidence storage, compatible reuse, fresh review and approval. Review, implementation and cleanup instructions agree on round identity, handoff and recovery without an older cache. Both installed copies, shared review procedures and nine installation digests match their source artifacts.

#### Findings

None.

##### Maintenance Suggestions

None.

#### Requirements Coverage

All six functional and three nonfunctional requirements were traced through the commands, helper and tests. S1 through S8 cover independent rounds, compatible recovery and upgrades, old and current results, branch integration, independent activity, partial and full approvals, stale observations and the historical PR #98 inventory. No review content comparison is required to clean a merged feature.

No prior obligation was supplied.

#### Verification Summary

The coordinator checked source and isolated copy identity, Git status, interpreter, pytest and package paths before accepting the verification. Distribution checks, Ruff lint and formatting passed. The isolated four-worker test selection passed 302 cases. The primary and both specialists finished their independent checks on the same projection. Transfer and installation checks confirmed that the maintained helper and both installed copies are identical.

#### Coverage Gaps

Native Windows and PowerShell execution was unavailable on this macOS host. Portable path controls and the local cooperative Git scenarios were assessed. No blocking coverage gap was identified.

<!-- markdownlint-enable MD052 -->

#### Archival navigation

[Implementation and verification](implementation.md#round-17-treatment)
