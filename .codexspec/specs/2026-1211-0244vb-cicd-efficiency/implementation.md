# Implementation Record: CI/CD Efficiency

## Current Status

- **Delivery status**: complete. Tasks T01–T09 are complete for `e06f556`. [PR #91](https://github.com/Zts0hg/codexspec/pull/91) merged as `2e09262` with the same source tree. The merge passed CI and documentation deployment. This feature did not publish a release.
- **Final review**: The [complete review in round 6](review-code.md#review-round-6) returned PASS. No P0–P3 defects, maintenance items or scenario decisions remain open. The report documents five nonblocking limitations.
- **Verification**: [CI for the reviewed commit](https://github.com/Zts0hg/codexspec/actions/runs/48756745502) passed on all six platform and Python combinations. [Event 50](#event-50) records the independent checks and [Event 51](#event-51) records verification after merge.
- **Requirements and progress**: [requirements.md](requirements.md), [tasks.md](tasks.md). The [review history](review-code.md) preserves the scope, outcome and limitations of each round.

## Initial Implementation

<a id="implementation-1"></a>

### Implementation 1 — Baseline and approved execution scope

- **Tasks / requirements**: T01; REQ-001, REQ-002, REQ-006, REQ-009.
- **Actual work**: Six historical CI profiles and trusted PR checkout tree proof retained; 14-case serial Git/hook cProfile recorded. Requirements, specification, design, plan and tasks reviewed before implementation.
- **Technical basis**: [Design C1–C5](design.md); uncertain equivalence retains full verification.
- **Verification**: Baseline commands/results in [discovery evidence](discovery-evidence.md). No implementation or independent code-review result is claimed.
- **Unfinished work**: T02–T09, including local/remote acceptance and independent review.

## Repairs and Significant Events

Initial implementation events and the self-check repair are recorded below.

## Final Verification

The [final CI run](#event-45) preserved all original case outcomes and coverage of unchanged product lines. The [independent reviewers](#event-50) verified the [round 4 profiling correction](#repair-16) and confirmed coverage of all 28 scenarios. The earlier native serial run belongs to `31c6c24`. See [verification evidence](verification-evidence.md) for the timing comparisons and their limits.

## Unresolved Matters and Historical Gaps

All requirement decisions are resolved. Marketplace checks used real Git operations and historical API data. A new live publication was outside the scope of this work.

<a id="implementation-2"></a>

### Implementation 2 — Conservative routing and measured fixture optimization

- **Tasks / requirements**: T02–T07; REQ-002..010, NFR-001, NFR-002.
- **Actual work**: Added stdlib CI assessment/reference/aggregate gates, complete two-worker matrix reporting, PR-only cancellation and development xdist dependency. Added a bounded native-Git catalogue cache with fresh environment construction. Release preparation now uses static manual hooks followed by the native serial hook once.
- **Verification**: Initial 35 policy controls passed after missing-module red. Expanded 57 policy/fixture/launcher controls passed. Tag/current resource-scope regression observed red, repaired to tag-owned graph and passed two focused cases. JSON boolean/number equivalence and API incomplete-read controls expose additional boundaries; final focused controls are in progress. Archive checks: 18 passed; strict docs, maintainer distribution and Twine passed.
- **Performance evidence**: All 14 original Git/hook cases passed; parent subprocess calls 1,368 → 1,081. The first optimized sample ran under contention and is retained without a wall-time speed claim; isolated measurement remains pending.
- **Actual failed attempts**: Static hooks repaired Markdown/whitespace; concurrent edits tripped whole-tree mutation detection in read-only hooks. Initial build command lacked the optional build module; the isolated build-tools invocation succeeded. These attempts do not count as green gates.
- **Unfinished work**: [Acceptance evidence](verification-evidence.md); exact-target native CI, complete serial/parallel comparison, isolated profile and independent review remain pending.

<a id="event-1"></a>

### Event 1 — Existing audit scope and supplemental failure

The configured dependency hook passed while warning that the active project
environment is not audited. A supplemental locked dev+docs export audit reports
existing advisories; [the comparison](evidence/dependency-audit.json) proves every
affected package version is unchanged by this feature. This is retained as a
pre-existing gap, not hidden as green or attributed to new xdist dependencies.
No dependency-upgrade scope is silently added. Near-moment distillation of the
reusable tool-environment pitfall and stable-check sequencing is anchored to the
first completed native business commit, avoiding private-index hook stashing
while tests read the current checkout.

<a id="repair-1"></a>

### Repair 1 — Decimal metadata must not obtain an equality proof by rounding

- **Origin**: Implementation self-check of REQ-004/REQ-005, before independent review.
- **Independent verification**: Distinct raw values 1.0000000000000001 and 1.0 collapse under binary float parsing. A real-Git regression showed the former implementation incorrectly selecting marketplace mode for an additional changed field.
- **Action and basis**: Preserve decimal tokens exactly and conservatively select full verification when floating-point metadata is outside the closed proof. Preserve independent reference checks and all assertions.
- **Attempts**: The first guarded commit was intentionally interrupted during its native serial hook; 660 cases passed and 58 skipped before interruption. HEAD and the original staged tree remained unchanged. The partial run is not accepted as a full pass; its log and JUnit are retained separately. No completed coverage report was emitted for this interrupted attempt.
- **Verification**: precision-red.log reproduces marketplace instead of full. Focused precision/canonical-pointer/strict-JSON controls passed (7 cases); a fresh guarded analysis/native hook is required for the changed tree.
- **Disposition**: Repair implemented; final native and independent acceptance remain pending.
- **Later review**: Not performed.

<a id="repair-2"></a>

### Repair 2 — Select an executed native step in the external API fixture

- **Origin**: Native hook attempt 2, test_incomplete_full_evidence_falls_back[missing-native].
- **Independent verification**: The frozen actual Actions payload contains a skipped Windows-only step on macOS before its successful Windows instances. The negative-control mutation selected the first name match, leaving an already skipped irrelevant step unchanged. Direct proof checks accepted that unchanged evidence and rejected each actual Windows step changed from success to skipped.
- **Action and basis**: Bind the mutation to the Windows/Python job and assert its original completed/success state. Add the Python 3.12 variant and preserve both native proof obligations.
- **Verification**: Reproduction failed as expected. All 71 current policy, fixture and launcher controls passed after the correction. Native hook attempt 2 stopped with 1 failed, 703 passed and 58 skipped; it is not green. A fresh guarded native gate remains required.
- **Disposition**: Test-fixture repair applied; no production validation was weakened. Independent review remains pending.

<a id="event-2"></a>

### Event 2 — Full original-case accounting and isolated timing

The initial complete parallel state passed 2,974, skipped 106 platform/opt-in
cases and passed 60 subtests in 2,264.31 s; JUnit accounts for every original
3,028 collected node ID. Later policy boundaries are covered by 71 focused
controls and await the final current-tree serial run. The isolated 14-case
profile passed in 125.10 s versus 136.83 s; discovery subprocesses are 288 → 1
and overall parent subprocess calls 1,368 → 1,081. See [the profiles](evidence/git-profile.json).
Independent built-wheel installation passed and default installation excludes
xdist. Native Windows/remote observation and independent code review remain pending.

<a id="event-3"></a>

### Event 3 — Current native gate and separate automatic knowledge commit

- **Code state**: Guarded helper committed f010c8ffb859f33371668f8685a4edcb61e2163f from analyzed tree a1dcdeb25b169abcd0a5b69c9483411fe6a295fb, after the actual native hook passed.
- **Verification**: Current native JUnit records 3,094 unique cases: 2,988 passed, 106 platform/opt-in skips; 60 successful subtests; 980.540 seconds. Both complete runs contain all original 3,028 cases with identical outcomes. Executed product-line sets match across 38 files (5,828 / 6,795 statements). [Comparison](evidence/serial-parallel-comparison.json).
- **Knowledge**: Automatic distill created three candidate cross-feature records in a separate helper-owned commit 4587b278892c14d8d6b74488e684a3f84b00de27, preserving caller staging. Its native hooks passed; no Python files were selected, so the pytest hook was inapplicable. The capture transaction was closed.
- **Report boundary**: The audit presents current behavior and measurements. Repair narratives remain in these process records, withheld from fresh code review.
- **Remaining work**: Exact-head feature CI and native Windows execution, final scenario accounting, independent review and record delivery.

<a id="event-4"></a>

### Event 4 — Draft pull request and current-target verification

- **Remote target**: Branch head 1a8b2177743fcfc7c374443e247c5aaca6fdcdad was pushed after applicable local gates. Draft [PR #91](https://github.com/Zts0hg/codexspec/pull/91) targets main; no merge or new release is authorized by these tasks.
- **Identity recovery**: The connected GitHub identity could not create the PR (422 collaborator restriction). The already authorized repository gh identity created the same draft PR; no duplicate PR was created.
- **Current CI**: [Run 48646461313](https://github.com/Zts0hg/codexspec/actions/runs/48646461313), attempt 1, pull_request, exact current branch head. Assessment, lint and both Linux suites have passed. Both native Windows serial reports each contain three successful cases with zero skips/errors/failures. The full Windows suites and macOS matrix have not all completed; their pending state is not accepted as success.
- **Evidence**: Raw API identities, job steps and ID-selected artifacts are retained under ignored dist/cicd-efficiency-evidence/remote-48646461313/. Matrix artifacts are attributed by API artifact ID and upload time, rather than relying on ambiguous rerun artifact names.
- **Remaining work**: Finish all required current-target CI, distinguish queue and execution times, compare native Windows coverage, then conduct fresh isolated review and validate continuous records.

<a id="event-5"></a>

### Event 5 — Native Windows parallel coverage matches the serial baseline

The actual Windows Python 3.11 full parallel suite passed in run 48646461313.
Artifact 16457241527 records coverage.py 7.18.0 and 5,685 / 6,795 covered
statements. Every reconstructed baseline missing-line set matches exactly for
all 32 nonempty product files; there are zero newly missing lines and zero
differing sets. Baseline reconstruction remains a diagnostic derived from the
original terminal report, not an original JSON artifact. The separate native
sentinel already reports three successful cases with zero skips. Remaining
macOS/Windows work, build and aggregate checks still block final acceptance.

<a id="event-6"></a>

### Event 6 — Exact-target CI and scenario self-check complete

- **Target / result**: Run 48646461313 passed on attempt 1 for head 1a8b2177743fcfc7c374443e247c5aaca6fdcdad. The actual synthetic merge has the same tree and the correct main/head parents. All six suites, lint, build and aggregate passed; marketplace-only jobs were expected full-mode skips.
- **Quality**: Two native Windows reports each have three successes, zero skips/errors/failures. Windows 3.11 product missing-line sets match the baseline across all 32 nonempty files. Every full matrix JUnit has zero failures/errors; platform/optional skips are retained and the existing docs-module/environment difference is disclosed.
- **Timing**: 1,229 s total including hosted waiting; test steps Linux 154/245 s, macOS 474/498 s, Windows 717/1,117 s. macOS waited 603/303 s after assessment; no failed attempt or retry occurred. Hosted comparisons are observational.
- **Evidence / scenarios**: [Native Actions evidence](evidence/native-actions.json) binds run, jobs, artifact IDs and file hashes. [Scenario self-check](verification-evidence.md#scenario-self-check) covers T02–T08 and spec S01–S11. T08 is complete; T09 still requires independent review and record delivery.
- **Next boundary**: Freeze all selected non-record evidence before invoking the fresh complete feature review. Existing process records are separately validated and withheld from reviewers.

<a id="event-7"></a>

### Event 7 — Fresh complete-feature review started

- **Invocation**: codexspec:review-code --feature .codexspec/specs/2026-1211-0244vb-cicd-efficiency, default complete target; no narrowed selector or bypass.
- **Identity**: sha256:97eb1ae3a982a90e5ccd612e91ac31ae4131c0a4ffb9c93902c7398028502558; full inventory 39, retained non-record entries 37; HEAD 1a8b2177743fcfc7c374443e247c5aaca6fdcdad, merge-base e74b0ae4871ff4403f02fc38805321933b960fd1. The two exact process records are withheld with explicit descriptors.
- **Preparation**: The coordinator initially rejected the valid null Git mode of a new untracked evidence file; this local snapshot-preparation assertion was corrected to preserve the resolver's untracked descriptor and bind its actual filesystem mode. No reviewer started on the rejected preparation and no review verdict was produced by it.
- **Execution**: A fresh primary context was spawned with fork_turns none, full protocol, raw selected evidence and copied-environment mirror. The coordinator will obtain an independently fresh trust/process/filesystem specialist serially, without forwarding primary findings.
- **Result**: In progress; no finding, completion or PASS is guessed. [Round 1](review-code.md#review-round-1).

<a id="event-8"></a>

### Event 8 — Complete isolated round 1 blocked by a specialist finding

Both direct-child fresh components completed on the frozen 39-entry target.
Primary reported zero defects; the independent trust specialist admitted SF-001
(P2). The coordinated schema-3 result is FAIL and retains that finding: 17
contracts, 13 partitions, one non-blocking optional merge-object limitation,
no maintenance suggestions. Strict envelope/companion validation passed. The
actual human report, exact JSON and source component reports are archived in
[round 1](review-code.md#review-round-1); the source report SHA-256 is
e4777a9409ac65ee398a97faa15ed9340e354c04cf55e605c966123e5c347f6f.
No review source conclusion was rewritten, and green CI does not override FAIL.

<a id="repair-3"></a>

### Repair 3 — Referenced-tag startup hook must be independently usable

- **Origin**: [Round 1 / SF-001](review-code.md#review-round-1-sf-001), root cause SRC-001; neutral obligation SFO-001.
- **Independent verification**: An external real-Git fixture committed SessionStart=[{}] into canonical ancestral tag v0.7.32, restored the correct hook in current source, then changed only the marketplace pointer. validate_reference accepted the broken tag and assess returned full. Raw witness is retained in ignored independent-hook-reference-red.json; no bad tag or hook was published/executed.
- **Root cause**: reference checked only the nonempty outer SessionStart list. Current-target full verification cannot prove the different referenced tag's nested handler/executable contract.
- **Action / verification**: Nine invalid nested-handler/invocation variants failed for DID NOT RAISE before the fix; the independent-tag positive control passed. A shared tag-owned validator now checks nested shape, unfiltered native Git exec form, fixed printf arguments, canonical quoting and managed guidance, without executing tag commands or comparing current text. All 11 focused positive/negative cases passed; all 81 policy/cache/launcher controls passed in two workers. The actual v0.7.32 Git/API replay still selects the proved marketplace profile. Full current native/remote gates and fresh independent review remain required.
- **Disposition**: Code repair and focused verification complete; SFO-001 remains open for a fresh independent reviewer. Latest formal code result remains FAIL.
- **Later verification**: Both fresh round-2 components verify [SFO-001](review-code.md#review-round-2-sfo-001). The original disposition above records its earlier state; the old formal FAIL is preserved.

<a id="event-9"></a>

### Event 9 — Automatic operational knowledge capture at the stable review boundary

Automatic distill captured one new candidate about reading a completed job's logs
through the job API when gh 2.86 refuses them until the entire workflow completes.
Private-index commit c72c5452c029b28097b3ba154a1e22e661161e6e contains only that
record, analyzed through commit-staged -p with tree
59a0a10c00ab8590a9ba392960c480f02c5fe256. Native hooks passed; no Python files
were selected, so pytest was inapplicable. Caller changes were preserved and the
capture transaction was closed. The earlier three knowledge records are not
repeated. This commit was not pushed by distill. T08 is reopened for the changed
repair tree; T09 and current delivery remain incomplete.

<a id="event-10"></a>

### Event 10 — Guarded native repair commit and retained case proof

Commit d4693901f82c106ae989113c7f74f12a0fcb2844 matches analyzed tree
94cb3dfa6be55f23f0bb1ed0abbd98c506e5d117. Native hooks passed: 3,104 unique
cases, 2,998 passed, 106 existing skips, 60 successful subtests, 791.684 seconds.
The full XML was immediately copied to native-d469390.xml. Every original 3,028
case appears with identical outcome; the earlier complete parallel XML is the
retained raw bridge. One newly added API control was later expanded into typed
variants, rather than removing an original case. Main remains e74b0ae and green.
No repair commit has been pushed yet; new evidence concerns below are resolved
before batching a single new remote verification target.

<a id="repair-4"></a>

### Repair 4 — Nested launcher probe must preserve the caller's full report

- **Origin / independent reproduction**: Verification self-check found that the file presumed to hold f010c8f's full native XML instead described one nested Git probe. A new byte-preservation assertion reproduced the overwrite as an expected failure before any fix.
- **Root cause**: The subprocess test reused the actual pre-commit entry's fixed JUnit destination while adding a one-test selector. Running that test after a full hook replaced the caller's report with the probe's one-case XML.
- **Action**: Keep the exact hook entry and all original Git/index assertions; append a private tmp_path JUnit destination, assert caller report bytes are unchanged, and parse the private XML to require its one actual successful probe. No production or launcher behavior is changed.
- **Verification**: Report-ownership and native-socket controls both passed (2 cases, 0.94 seconds). All 137 broader policy/cache/launcher/HTTP controls passed in 43.24 seconds. A fresh guarded native suite remains required before push.
- **Historical gap**: The raw f010c8f full XML cannot be recovered from that mutable path. Its extracted counts/comparison and coverage data remain; the complete original parallel XML/log plus the immediately preserved d469390 native XML re-establish every original case. The misattributed one-case copy was renamed nested-probe-report-before-native-d469.xml, not presented as a full run.

<a id="event-11"></a>

### Event 11 — Deterministic native deadline/disconnect coverage

The d469390 native product coverage has the same totals but server.py executes
113/114 instead of 141/142 as its real deadline/read/write threads interleave.
The original real HTTP integration tests remain unchanged. A new real socketpair
control expires the request immediately after real headers are flushed; it
asserts EOF, preserved headers and no body transmission or uncaught write error.
It deterministically executes all four lines without sleeps, replacing no
integration behavior with mocks. Current full-run coverage plus this control has
no missing baseline executed line. A fresh single full run must still confirm
that invariant before acceptance; no unexplained rerun-to-green is used.

<a id="repair-5"></a>

### Repair 5 — Version preparation must not make policy fixtures invalid

- **Origin**: Self-check of the required version-preparation flow and source-bound data fixtures before the single next push.
- **Independent reproduction**: A real temporary source prepared the next package/CLI version while retaining its published marketplace pointer. The new regression failed: the positive pointer proof became full because fixture tag/version were taken from old marketplace metadata.
- **Root cause**: Release ordering intentionally lets package version and published marketplace version differ. Test fixture construction incorrectly assumed equality and produced a tag whose package/CLI version did not match its name.
- **Action**: Build synthetic tags from the copied package version, preserving actual CLI-version validation and the old published pointer. An explicit factory supports the two real-Git source stages without nesting pytest or executing tag commands.
- **Verification**: The regression and ordinary closed-pointer positive control both passed (2 cases, 7.98 seconds). All 138 policy/cache/launcher/HTTP controls then passed in 44.71 seconds; Ruff and the earlier applicable static gates passed. A fresh stable all-file gate and native commit suite follow for this changed test tree.
- **Scope**: Test data and verification only; no real version, published pointer or production runtime changed. The latest independent code result remains round 1 FAIL pending re-review.

<a id="event-12"></a>

### Event 12 — Full native report preservation and coverage reconciliation

Guarded commit 2b444c1be9e60f1c668ef9efa5eda31681d94659 matches analyzed tree
42ea3f2dcad796dc74934d971402b6a258d03db4. Its complete native hook passed:
3,106 unique cases, 3,000 passed, 106 existing skips, 60 successful subtests,
724.971 seconds. The immediately copied native-2b444c1be9e60f1c668ef9efa5eda31681d94659.xml
has SHA-256 3439d26bea0fcd69cb3062950d16ff70912a512897e20ad2e9c0840d62f27d1c.
All 3,028 original cases retain their outcomes. All baseline executed product
lines remain covered: 5,830 of 6,795 statements across 38 files. Automatic distill
then recorded report ownership and marked the related temporary-directory record
for human consolidation in separate private-index commit d3703ae; its transaction
is closed. No new remote push has occurred.

<a id="repair-6"></a>

### Repair 6 — Referenced CLI version requires a source declaration

- **Origin / independent reproduction**: A real temporary Git tag retained the expected first version line but appended a different assignment. The correct current source was restored; validate_reference still accepted the inconsistent tag. This is a separate scalar-version proof gap in the same immutable-source boundary as C2, discovered during verification self-check.
- **Root cause**: An anchored text match established that a line existed, rather than that the tag contained one actual Python version declaration. It also accepted a matching line inside a docstring and syntactically invalid source.
- **Action**: Parse tag source without import or execution. Require one module-level literal assignment and exactly one assignment/deletion binding of that name, equal to the package/marketplace version. Syntax or declaration uncertainty blocks reference validation even when the current target takes the full profile.
- **Verification**: Three independent-tag regressions failed with DID NOT RAISE before the repair; the correct-tag/different-current-source positive control passed. All 73 CI policy checks passed (76.97 seconds), including the three negative cases and the independent-current-source positive control. Complete native and new remote gates remain required. No invalid tag was published.
- **Disposition**: T08 and T09 remain incomplete; no new formal verdict is inferred from self-checks.

<a id="event-13"></a>

### Event 13 — Current native source verified and pushed for exact-head Actions

Guarded commit 9ada4d52705d0f4480303850df1e7f8ebd095dc0 has analyzed tree
246eb4378e4c62bfdebc131faa6541097b00f24e. Its full native hook passed 3,004
cases, with 106 existing skips and 60 successful subtests, in 752.336 seconds.
The immediate immutable XML copy has SHA-256
f7c13beaa4fedea4ed10693e2cb10a6c8fa64ed31d24d2366068d1eea81c9a8a.
All 3,028 original outcomes and baseline executed product lines are retained;
current coverage is 5,830/6,795 across 38 files. Stable all-file manual checks
also passed after accepting their Markdown formatting corrections. Automatic
distill found no new reusable delta after the report-ownership capture.

Unauthenticated historical replay returned full after an HTTP evidence error;
the separately retained authenticated Git/API replay selected the proved
marketplace profile for actual v0.7.32. These are distinct recorded results,
not a substituted success. Main was still e74b0ae with successful CI 48605603962
before the clean-index push. Draft PR #91 now targets this exact feature head;
remote completion and fresh review remain outstanding. No merge or release occurred.

<a id="repair-7"></a>

### Repair 7 — Complete the version declaration binding check

- **Origin / relationship**: Follow-up to [Repair 6](#repair-6), identified by independently exercising the same tag/current-source boundary. The first AST change counted Name(Store/Del) only; this was an incomplete repair rather than a newly introduced previously passing behavior.
- **Independent verification**: Three new real-Git tag cases append a function definition, import alias or exception-handler target named `__version__`, then restore current source. All three incorrectly passed reference validation at 9ada4d5; regression tests failed with DID NOT RAISE.
- **Action**: Isolate the tag-owned declaration validator. Include names carried directly by definition, import, exception and pattern nodes, as well as Name assignment/deletion nodes. Wildcard imports leave the name set unknown and block the proof. No tag code is executed, and valid-tag validation remains independent of current-source text.
- **Verification / state**: All 145 policy/environment/report/network controls passed in 47.88 seconds. The full native gate for this amended repair is pending. Automatic distill captured the verified AST binding pitfall in separate private-index commit e4c317a; the transaction is closed. The already pushed 9ada4d5 run remains historical verification of its own source; it cannot establish acceptance of this changed source. Formal round 1 remains FAIL until fresh independent review.

<a id="event-14"></a>

### Event 14 — Complete amended native verification and historical Actions checkpoint

Guarded commit 2f0235bb49e6ffc55f3da345425f3cc4bc1758e6 matches analyzed tree
95a77fef8f3ec26c28020a2a6638685b14cbb118. Its full native gate passed 3,007
cases, 106 existing skips and 60 successful subtests in 732.398 seconds. The
immediate immutable XML has SHA-256
314efd5844e52bd256c39fbb6542258331281fca62acb870c688768fdf0f1db6.
All 3,028 original case outcomes and baseline product lines are retained across
38 files; coverage is 5,830/6,795. Automatic distill has no new conceptual delta.
Main remained e74b0ae with successful CI before pushing this amended source.

Separately, run 48669943256 completed successfully for 9ada4d5. Every one of its
six full reports has 3,109 cases, no failure/error, all 3,027 original floated-
dependency identities/outcomes and every per-platform baseline executed line.
Both Windows native reports have three passes and zero skips. Ten successful
job logs are retained, including the actual 18 archive cases. Checkout log/API
bind merge 32054b5c0034b3f7a421d5e7cb81de3640cc3552 to parents e74b0ae and
9ada4d5 and the identical 246eb4378e4c62bfdebc131faa6541097b00f24e tree.
These are historical results, not a substitute for 2f0235b's new remote gate.
T08 and T09 remain incomplete; latest formal review remains round 1 FAIL.

<a id="event-15"></a>

### Event 15 — Required Linux failure remains blocking

Run 48674014542 attempt 1 for 2f0235b failed the original Linux/Python 3.11
case test_replaced_index_lock_preserves_foreign_bytes_and_recovers: DID NOT
RAISE AutomationError at the required lost_distill_index_lock assertion.
Linux 3.12, both macOS and both Windows suites passed, and both native Windows
sentinels passed. The workflow correctly blocked final acceptance. Raw run/jobs,
artifact-ID directories and the completed failed job log are retained. No blind
rerun was used and this failure is not classified as runner capacity.

<a id="repair-8"></a>

### Repair 8 — Recycled native file identity must not publish a foreign lock

- **Origin / authority**: Event 15; REQ-006/NFR-001 and distill-version-management CON-002 require retaining caller-owned staging and bytes. No new product decision is needed to restore that existing contract.
- **Independent root cause**: Device/inode pairs can repeat after close and unlink. A native Linux probe repeated the identity 1,000/1,000 times, including repeated example time fields. Three real-Git trials allocated the retired inode explicitly: old code reported committed while publishing foreign bytes as the caller index and removing the foreign reservation. Ordinary distinct-inode controls rejected correctly, confirming that the identity comparison explains the difference.
- **Regression evidence**: The original test and every assertion remain unchanged. A new controlled observation of recycled identity reuses that complete real-Git partial-staging/recovery case. Its first model incorrectly captured unrelated descriptors and failed during recovery; narrowing observation to the actual lock descriptor produced the intended DID NOT RAISE failure. A separate real removed-reservation case checks failure and recovery without duplicate commits.
- **Action**: Keep a random 32-byte ownership marker separate from the private candidate index, with the candidate on the original index filesystem. Both publication and cleanup validate identity plus bounded marker bytes. Flush candidate bytes, preserve mode 0600 and atomically publish only the candidate; retain the writer-close boundary. Unknown/foreign reservations remain untouched.
- **Actual verification**: Original/recycled focused cases passed (2, 6.88 seconds), then all 71 distill tests passed (142.35 seconds). Native Linux forced reuse with text, empty and valid-original-index payloads preserved the caller index and foreign lock, recovered the same completed commit, retained staged/working README bytes and left no reservation. The diagnostic used Python 3.15.2/Git 2.54.1; supported Python 3.11/3.12 Actions remain required.
- **Propagation**: Normal codexspec init . --ai both --force --no-git derived both helper copies and their installation hashes. Source/copies share SHA-256 b2f030e839e4252a3557f38df5b154425f3a37cd40af64281634694ccf2ccf02; distribution and maintainer checks passed. Generated files were not hand-edited.
- **Knowledge / state**: Separate private-index commit af8d1ac captured the verified file-identity pitfall and marked the related timestamp record for human consolidation. Native hooks passed, Python was inapplicable to its two Markdown paths, caller code/docs/staging were preserved and the transaction was closed. Full current-source verification, packaging/consumer checks and independent review remain blocking. Formal round 1 remains FAIL; SFO-001 has not been silently cleared.

<a id="event-16"></a>

### Event 16 — Stable-source profile and packaged runtime propagation

All-file manual gates passed after their Markdown formatting corrections; source
and both normal-init helper copies retain b2f030e839e4252a3557f38df5b154425f3a37cd40af64281634694ccf2ccf02.
The same 14 original real Git/hook profile IDs passed in an isolated 56.47-second
sample: 1,081 parent subprocess calls and one catalogue discovery. Earlier
samples retain their contexts; host/filesystem warmth and noncontemporaneous
measurements prevent attributing the entire elapsed difference to the cache.

Fresh wheel/sdist build and 18 archive checks passed (3.34 seconds); Twine passed
both archives. Wheel members are unchanged, with only commit_runtime.py and its
RECORD entry differing from the prior wheel; METADATA is identical. A default
consumer environment upgraded the actual old wheel to the new wheel, normally
updated both helper copies, preserved user files and context bodies, and then
initialized a fresh project with 27 Claude commands and 27 Codex skills. No
maintainer command or default xdist dependency appeared. Both installed helpers
ran with -I -S. The installed runtime retained real partial staging, idempotent
completed-request replay, two total fixture commits and no leftover index.lock.
Module paths resolve inside the consumer environment and helper hashes bind the checks to installed wheel code.

Source-aware coverage method controls reject dropped unchanged pre/post-function
lines and unrelated product-source edits. They are synthetic method checks, not
product coverage evidence. The complete native gate for this changed runtime
remains mandatory before its next push, followed by all exact-head remote checks
and fresh independent review. Current delivery remains incomplete.

<a id="event-17"></a>

### Event 17 — Corrected full native result and complete historical failure accounting

Normal guarded commit 8a622109e5fb35e17b6fbfe4134d9a144247724d publishes exactly
analyzed tree a6a234441047da750faba41034fa29f648fe054b. All native hooks pass;
the full serial suite passes 3,009 cases, 106 existing skips and 60 subtests in
1,288.755 seconds. The immediate immutable report and source-aware coverage
comparison are retained in evidence/native-current.json. Every original case
and formerly covered unchanged product line remains present; changed ownership
code is reported separately. Main remains e74b0ae with successful CI. The source
is pushed to draft PR 91; exact-head run 48686576879 is in progress.

Correction to Event 15's incomplete job summary: the actual macOS 3.11 job also
failed. Its full snapshot lost .git/objects/maintenance.lock while background
Git maintenance finished; Linux 3.12, macOS 3.12 and both Windows jobs passed.
The complete macOS failed log and its hash are retained. Native Git reproduction
also observes detached maintenance continuing after commit return and interfering
with temporary-directory cleanup. This is being investigated as an independent
fixture-lifecycle issue; no snapshot filtering, assertion weakening or blind
rerun is used. Formal review round 1 remains FAIL and delivery remains incomplete.

<a id="repair-9"></a>

### Repair 9 — Finish fixture maintenance before complete repository snapshots

- **Origin / authority**: Event 17's corrected macOS failure accounting; CON-001 and REQ-006 require preserving genuine integration assertions while diagnosing intermittent failures.
- **Independent verification**: Native Git 2.39.5 leaves GC running after a successful commit: the probe observes gc.pid and ten descendant trace events after commit exit. With both detachment options false, neither remains. The first regression attempt omitted explicit fixture identity and failed too early; the corrected real-Git regression fails at the intended live-gc.pid assertion. Both attempts remain retained.
- **Action**: Set maintenance.autoDetach=false and gc.autoDetach=false only in the installation-upgrade repository fixture before its first commit. Automatic maintenance still runs. The original snapshot helper and every original test assertion remain unchanged; no Git metadata is filtered.
- **Verification**: The added test creates 1,200 loose objects, forces actual automatic GC, verifies maintenance/gc trace completion and absent live reservations, then retains the complete snapshot through a rejected upgrade. All 49 module cases pass in 13.36 seconds. Full native and exact-head Actions remain mandatory. Product bytes are unchanged, so the actual package/consumer proof continues to apply to its identical runtime, metadata, templates and dependencies.
- **Knowledge**: Automatic distill committed only its two profile paths as c24cb05878d4048b840e32c99896ccacd4843d05, preserving caller source and staging; its transaction is closed. The new candidate and earlier transient-cleanup pitfall are marked for human consolidation. Evidence is in evidence/maintenance-repair.json. Formal review remains round 1 FAIL; delivery is incomplete.

<a id="event-18"></a>

### Event 18 — Complete maintenance native gate and supported-platform ownership proof

Normal guarded commit 72ec94e20fccf7b9573ecec1381b22351d29feaa matches analyzed
tree 8c2fd996f0b265ae5333f6e9628eb77249cb3ad0. Native hooks pass and the full
serial suite passes 3,010 cases, 106 existing skips and 60 subtests in 847.843
seconds. Its immediate immutable report preserves every original case outcome
and covered unchanged product line; product coverage remains 5,841/6,804. No
new reusable knowledge beyond the already captured maintenance lesson was found.
Main remains e74b0ae with successful CI before pushing; run 48689700817 now
verifies this exact head and remains pending.

The preceding corrected-runtime run 48686576879 succeeds on all six supported
combinations (3,114 cases each), retaining all 3,027 original CI outcomes and
all covered unchanged product lines. Both Windows native reports contain three
passes with zero skips. Lint, build, 18 actual archive cases and aggregate pass.
All ten successful job logs are hashed and retained. Actual checkout/API proof
binds merge 365da7e3a204efb28300d9b66a5b9a9ca3544cc6 to e74b0ae and 8a62210,
with identical a6a234441047da750faba41034fa29f648fe054b source tree.

The first external comparator stopped on Windows backslash path keys, before
producing a comparison. Its log remains retained. A separate comparator only
canonicalizes separators and rejects alias collisions, absolute paths and parent
traversal; one positive and three denial controls pass. The initial positive
control used a doubled separator and was correctly rejected, then corrected to
the actual Windows input. Raw coverage artifacts remain unchanged. This method
correction is not a product defect or a CI rerun. Formal round 1 remains FAIL;
T08 awaits the newly pushed fixture state and T09 awaits independent re-review.

<a id="event-19"></a>

### Event 19 — Remote regression premise remains blocking

Run 48689700817 lint job 149661680544 fails the added maintenance regression:
Git 2.56.1 trace names contain commit and maintenance, with no gc command.
The same failure appears in completed matrix jobs; remaining jobs continue to
be observed. This is a failed test precondition, not runner capacity, and no
blind rerun is used. Native 72ec94e verification remains evidence for its actual
Git 2.39.5 environment; it does not establish this newer Git behavior.

<a id="repair-10"></a>

### Repair 10 — Select the regression's GC task independently of Git defaults

- **Origin / root cause**: Event 19. Official Git 2.56.1 builtin/gc.c initialize_task_config selects geometric_strategy for unscheduled maintenance, which excludes GC. Lowering gc.auto alone does not enable that task. Per-task enabled configuration overrides the strategy.
- **Independent verification**: A real local repository with maintenance.gc.enabled=false reproduces the same missing-GC assertion. The initial standalone probe used the macOS /var alias and was refused by existing path protection; resolving its real temporary path established the intended control. No product path protection was changed.
- **Action**: Add only command-local maintenance.gc.enabled=true to the new regression commit. Original tests, full snapshots, existing regression assertions and both synchronous fixture settings remain intact; maintenance is not disabled.
- **Verification**: With repository GC disabled, the corrected test observes actual GC in both controls. Detached maintenance is still rejected; synchronous maintenance completes and the entire repository snapshot survives rejected preflight unchanged. All 49 module cases pass in 11.22 seconds. Current full native and supported-platform checks remain mandatory before re-review.
- **Knowledge / state**: Separate automatic profile commit 30196db715eba88306f64a7506f3b0756d028546 records only this verified task-selection delta and primary source; the private-index transaction is closed. Evidence is in evidence/maintenance-repair.json. Formal round 1 remains FAIL; T08/T09 and delivery remain incomplete.

<a id="event-20"></a>

### Event 20 — Complete explicit-GC native gate and preserve failed predecessor

Guarded commit bcaa616cfe4e0da7f7564d9f549a1400aabf8a29 publishes exactly analyzed
tree a46f3507dd7264f52e4689968e540229fe9ed062. All native hooks pass; the full
serial suite passes 3,010 cases, 106 existing skips and 60 subtests in 745.741
seconds. The immediate immutable XML and source-aware comparison retain every
original outcome and covered unchanged product line. The explicit-GC case passes
without a skip. No additional reusable delta beyond the captured task-selection
lesson is found. Main remains e74b0ae with successful CI before pushing. Current
run 48692809735 verifies this exact head and remains pending.

Predecessor run 48689700817 completes as failure. All six 3,115-case reports
retain the 3,027 original outcomes; each fails only the new GC precondition.
Nine completed non-skipped job logs are retained. Source checkout/API binds
merge 8534a55bc269fe1397b8cc1f373d82ef79cb4850 to e74b0ae and 72ec94e with
identical 8c2fd996f0b265ae5333f6e9628eb77249cb3ad0 tree. Build is skipped and
aggregate fails, as required. No rerun of that source or fabricated successful
result replaces the failure. T08 awaits current Actions and T09 awaits fresh
review; formal round 1 remains FAIL and delivery remains incomplete.

<a id="event-21"></a>

### Event 21 — Preserve Windows failure and reproduce initialization recovery loss

Run 48692809735 completes as failure. All six 3,115-case reports retain every
original outcome and covered unchanged product line; four Unix jobs pass, while
both Windows jobs fail only the new GC test's slash-key dictionary pop. Native
Windows sentinel reports each pass three cases with zero skips. Lint passes;
build is skipped and aggregate fails. Nine completed job logs and checkout/API
proof remain retained. No blind rerun replaces this failure.

Separate real-Git fault injection shows zero/partial ownership-marker writes
leave a native lock and block recovery; stream construction failure also leaks
its raw descriptor. Baseline e74b0ae releases its own reservation. These are
existing caller-state/recovery contract regressions, not an optimization waiver.

<a id="repair-11"></a>

### Repair 11 — Prepare ownership before exclusive reservation acquisition

- **Action**: Prepare, flush and fsync the complete random marker privately. POSIX atomic no-clobber linking retains a private inode pin; Windows exclusive rename refuses existing destinations. Validate identity, canonical path, expected link count and marker before publication and cleanup. Retain descriptor ownership until stream construction succeeds; close once on failure. Keep the real close boundary, separate flushed candidate, original index and foreign reservation protections.
- **Verification**: The initial six-case red run contains three actual initialization regressions and three acquisition controls absent from the prior implementation. The first focused green attempt passes eight cases but its recovery observation fails; identifying the descriptor before complete ownership proof resolves that failure without changing any assertion. All 77 commit-module cases then pass in 139.95 seconds; the expanded six acquisition cases and GC control pass seven cases in 19.30 seconds. Six native Linux/Git 2.54.1 write, constructor, replacement and recovery trials pass with partial staging retained and no duplicate commits. Diagnostic Python 3.15.2 does not replace supported Python checks.
- **Distribution / state**: Source and both normally initialized helper copies share SHA-256 fa0040cbd29913c1676a9c3d58240cbede50921938683fbcfc784f2e28157297. Fresh build, 18 actual archive cases, both Twine archives, old-wheel upgrade, fresh installation and installed standalone replay pass. Only runtime and RECORD wheel bytes differ; member list and dependency metadata remain unchanged. Full native, supported matrix and fresh review remain pending. Evidence: evidence/atomic-reservation-repair.json and evidence/current-consumer.json.

<a id="repair-12"></a>

### Repair 12 — Snapshot the complete intended state using native path keys

- **Action**: Take the complete snapshot after the deliberate managed-file deletion; remove the new test's slash-key pop. Preserve every original upgrade assertion, snapshot helper, actual GC trace assertion and synchronous fixture setting.
- **Verification**: A real-Git Windows-key-format control reproduces the old KeyError and passes the corrected complete snapshot. All 49 upgrade cases pass in 15.59 seconds. Native Windows remains required; the model is supplemental.
- **Knowledge / process**: Automatic distill commits only the two profile deltas as e5c15e2a3a59fee23bfccf21845ccfd7381a41c8 and closes its private-index transaction. An initial finalizer invocation used system Python 3.9 and stopped before commit at unsupported write_text(newline=); retry with verified workspace Python 3.11 succeeds through native hooks. Caller staging is preserved. Formal review remains round 1 FAIL with SFO-001 open; T08/T09 and delivery remain incomplete.

<a id="event-22"></a>

### Event 22 — Complete atomic-reservation native gate and push exact source

Normal guarded commit a8e1c1c62a61b6c866eee956f8d19f2afb8e10b0 matches analyzed
tree 9985166787f6c9777192ba4ab057e2da4edfbd32. All native hooks pass; the full
serial suite passes 3,019 cases, 106 existing skips and 60 subtests in 927.323
seconds. Every original case outcome and covered unchanged product line is
retained; changed-contract coverage is separate. Product coverage is 5,855/6,820
across 38 files. The immutable XML and hashes are retained immediately. The same
14 original Git/hook cases pass in an isolated 73.89-second sample, with 1,081
parent subprocess calls and one catalogue discovery. Noncontemporaneous samples
do not support a fixed causal speed ratio.

Automatic distill finds no reusable delta beyond the already captured lessons
and exits without another profile write. Main remains e74b0ae with successful
run 48605603962 before push. Draft PR 91 now contains this exact source; run
48703437857 is in progress. No previous source's successful run substitutes for
its required full matrix/native/build/gate proof. T08/T09, SFO-001 and terminal
delivery remain incomplete pending actual remote and independent review results.

<a id="event-23"></a>

### Event 23 — Complete supported-platform verification without lost obligations

Run 48703437857 attempt 1 succeeds for exact head a8e1c1c. Each of six full suites
contains 3,124 cases and retains every original CI case outcome and covered
unchanged product line. All nine added reservation initialization/competition
controls and the complete GC snapshot pass without skips on all combinations.
Both native Windows reports pass three cases with zero skips. Locked lint,
build, 18 actual archive checks, both Twine archives and aggregate succeed.
Ten successful job logs, raw reports and source-bound checkout/API evidence
remain retained. Merge af87ebc957fb3596bfa0097314e253166db8ba50 has the expected
e74b0ae/a8e1c1c parents and identical 9985166787f6c9777192ba4ab057e2da4edfbd32 tree.

A Windows3.12 artifact download and two direct Build Package log downloads end
in transport EOF; download retry, workflow-log fallback and connected GitHub
job-log retrieval complete the evidence. No CI task is rerun. Failed transport
attempts remain distinct from the successful workflow result. T08 completes;
T09 and terminal delivery remain incomplete. Formal review remains round 1 FAIL
and SFO-001 stays open for fresh independent verification.

<a id="event-24"></a>

### Event 24 — Start fresh incremental independent review

All applicable source and updated-document gates are green. Round 2 invokes
review-code on the complete selected feature, incremental from valid round 1.
Fingerprint sha256:320d5e8cec3dc1cb0b62e76e45840534f451db2401b9c21b9f8343bf9346aa24 retains 60 paths and two explicit process-record exclusions.
The calculated incremental scope reaches all 60 retained paths, with 30 changed
paths and all 13 prior partitions affected. Twenty-four baseline resource hashes
match. Only one validated neutral obligation, SFO-001, carries across rounds.

The fresh isolated primary ci_primary_review_r2 is launched against the independent
Git/environment mirror. A separate fresh trust specialist will run afterward;
neither receives prior findings, completed coverage or the other's output. No
round-2 result exists yet; round 1 remains the latest formal FAIL and delivery
remains incomplete. [Round 2 attempt](review-code.md#review-round-2).

<a id="event-25"></a>

### Event 25 — Retain the primary's provisional cross-job source observation

While round 2 is still running, its isolated primary reports a real-Git control:
assessment selects marketplace mode using a successful proof for tag commit C;
a tag movement to a different valid ancestor B permits later independent
reference validation and aggregation while lint/test/build stay skipped. The
primary is strengthening the differing-source control and finishing its selected
274-case run before returning its packet. This is attributed provisional evidence,
not a coordinator-verified finding or a formal round verdict. The specialist
has not started; source remains frozen. No repair is applied during the review.

<a id="event-26"></a>

### Event 26 — Receive the primary component and start the independent specialist

Round 2 primary completes its component as FAIL with P-F001 (P2), locating the
assessed-tag proof handoff at .github/workflows/ci.yml:111. All 274 selected cases
pass in 2,030.13 seconds, but its newly expected source-binding regression exits 1
in real temporary Git objects. Twelve contracts, eight partitions and all 28
enumerated task scenarios are accounted for; SFO-001 is independently verified.
The component separately reports documentation suggestion M-P001 and three
non-blocking historical/experiment limits. These are not yet a reconciled formal
round result; no source repair is applied.

Fresh isolated ci_trust_specialist_r2 is launched on the same frozen fingerprint
after the primary returns. It receives only the original neutral incoming
obligation and current evidence, with no primary findings, conclusions, coverage
or suggestions. Its report remains pending. Coordinator read-only verification
and final envelope reconciliation precede any repair. [Round 2](review-code.md#review-round-2).

<a id="event-27"></a>

### Event 27 — Independently reproduce the reported source handoff

The coordinator independently constructs real temporary Git ancestors and invokes
the selected workspace's actual reference and aggregate CLIs. Saved assessment
proof authorizes commit 7c4f55ab090bf77b512b5a437fd21ae9e3a8ee98; after the private
tag moves, reference accepts a03b0e9d86cb95bc57a97b8dcdf9e8372b9f9898 and aggregate
returns success while full jobs are skipped. The alternative source has a
synchronized runtime/helper with a deliberately omitted directory-redirect guard.
A fresh reassessment correctly chooses full, isolating the gap to the saved
cross-job authorization. These are fixture commits, not repository branch/tag
changes. No tag-owned code executes. Selected source/status/hashes remain unchanged.

The result, script and actual CLI log are retained at the external review store's
coordinator-round2-verification directory, with relocation.json preserving their
original execution paths. They are outside specialist inputs; the specialist
explicitly confirms it never read coordinator-prefixed or primary outputs.
M-P001's older bcaa616 pending statement is independently confirmed against the
completed a8e1c1c status. Source and documentation repairs await formal component
reconciliation; the frozen non-record evidence is not modified during review.

<a id="event-28"></a>

### Event 28 — Validate and archive round 2 FAIL

Round 2 completes as incremental FAIL on fingerprint sha256:320d5e8cec3dc1cb0b62e76e45840534f451db2401b9c21b9f8343bf9346aa24. Fresh primary and independent trust specialist
admit P-F001 and S-F001, both P2; no severity filter or successful CI waives them.
All 18 contracts, 13 review partitions and two bounded root-cause searches are
complete. The 62-entry inventory retains 60 freshly covered paths and two exact
process-record exclusions. Each reviewer independently verifies source/digests,
current supported-platform reports and original-case/line retention. Their 274-case
runs pass in 2,030.13 and 1,535.37 seconds; new rejection controls fail as evidence
for the admitted defects. All sixteen command pre/post source snapshots match.

Both reviewers verify incoming SFO-001 after repair 3; its originating report stays
FAIL. Active new obligations P-OUT001 and S-FO002 are preserved separately. M-P001's
older pending-matrix statement is independently confirmed; automatic maintenance
is enabled, with application pending the frozen archive boundary. Coordinator
P-F001 reproduction is in Event 27; S-F001 caller reproduction is next. The two
new resource/source boundaries are not a recurrence of the verified startup-hook
obligation. No new product decision is needed to enforce the existing contracts.

Initial result assembly stops on the specialist's relative resource-path/digest
format, then on a scalar variant scope and partition work-state classifications.
Original attempts remain in external format-attempt1/format-attempt2. Both source
reviewers re-emit only completed-work metadata, retaining findings, checks,
follow-up and target; no tests or review rounds repeat. Resources are normalized
against their declared root and exact hashes, and the completed root envelope
passes strict schema 3 plus maintenance schema 1. Source report SHA-256 is
b33fa784372c54521b3cba5ba2d767f4504669c42fc0ef77300d4ac9b3063779.

The exact coordinated human report/validated JSON, both complete component human
reports, source-packet hashes, all command attestations and full scope inventory
are archived in [round 2](review-code.md#review-round-2). Raw repeated source hash
maps stay unchanged in the external packets. Delivery remains incomplete; archive
fidelity and non-record projection checks precede source repairs.

<a id="repair-13"></a>

### Repair 13 — Bind reused proof to the independently checked source

- **Origin / independent verification**: [Round 2 P-F001](review-code.md#review-round-2-p-f001), P-OUT001; Event 27 records the actual coordinator CLI/Git reproduction. The archived non-record projection remains exactly 320d5e8c after report publication; archive fidelity/links pass before implementation changes.
- **Action**: Assessment and reference export their resolved tag commits through declared job/step outputs. Narrow aggregation requires a canonical 40/64-hex source identity and equality. Missing, malformed or changed values block omission; full mode retains its complete checks. The existing positive narrow gate fixture supplies the new mandatory outputs without weakening any original assertion.
- **Verification**: Seventeen new source/format cases first produce 14 expected failures and three positive passes in 71.48 seconds. All 17 then pass in 109.70 seconds. They cover actual valid-ancestor tag movement with differing runtime/helper, absent/invalid output data, both object-ID widths, actual reference CLI output, assessment serialization and workflow propagation. Full policy module passes all 93 cases in 139.74 seconds. No live tags are modified or tag programs executed. Full native and exact-head verification remain pending.

- **Later independent verification**: [Round 3 P-OUT001](review-code.md#review-round-3-p-out001) is verified by both fresh reviewers. The original round-2 FAIL remains historical; final complete acceptance is still required.

<a id="repair-14"></a>

### Repair 14 — Validate tagged Python compilation independently of current code

- **Origin / independent verification**: [Round 2 S-F001](review-code.md#review-round-2-s-f001), S-FO002. A separate coordinator real-Git fixture produces equal invalid helper/runtime bytes, restores valid current files and selects full. Actual reference and aggregate CLIs return success although Python compilation rejects the tagged program; selected source and Git status remain unchanged. The fixture/data stay outside reviewer inputs.
- **Action**: Compile the tagged CLI AST and matched helper/runtime bytes with dont_inherit=True. Keep declaration, equality, hook and graph checks. No imports or statements from tagged code execute. Class sweep also exercises an AST-accepted module-level return in the CLI; compilation rejects it. This is format validation, not a claim of arbitrary runtime safety.
- **Verification**: Three real-Git malformed/uncompilable tag controls fail before the repair and pass afterward. A syntactically valid tagged sentinel stays unexecuted. The complete 17-case delta and 93-case policy module pass. Actual historical v0.7.32 reference passes the amended validator and exports 4f8f330603f7891ab24aabca2a097074985a9122. Existing Objects/assess/full_proof/pages/API function sources are byte-identical to their previously validated source; historical replay remains explicitly historical. Package/install inputs and fa0040 runtime bytes are unchanged.

- **Later independent verification**: [Round 3 S-FO002](review-code.md#review-round-3-s-fo002) is verified by both fresh reviewers. The original round-2 FAIL remains historical; final complete acceptance is still required.

<a id="repair-15"></a>

### Repair 15 — Date the older matrix observation

- **Origin / assessment**: [Round 2 M-P001](review-code.md#review-round-2-m-p001), independently confirmed in Event 27. Automatic maintenance is enabled. The older bcaa616 pending statement appeared under a current heading despite a later completed source summary.
- **Action**: Preserve it as the explicit 2026-12-11 historical capture, include its later actual Windows failure and link to one current scope. Preserve all raw observations, source identities, limitations and verification obligations. Public behavior and compatibility are unchanged.

<a id="event-29"></a>

### Event 29 — Complete focused reference repairs and stable knowledge capture

The two functional repairs and documentation maintenance are implemented. RED,
GREEN, full module, independent witnesses, source hashes and unchanged-input
proof are retained in evidence/reference-repair.json. Ruff passes after one test
line is formatted; this does not replace the full current-source gates.

The deferred automatic distill executes at its named stable boundary, before
business staging. Separate knowledge commit 8dbb5bf1bd07895a9af06ad6465ecce0aeedbc86
contains only its three profile paths: extend relational source binding, add the
Python compilation pitfall and mark the two AST records as consolidation
candidates without merging. Native hooks pass, the caller index remains empty
and business edits remain unstaged; its transaction is closed. No human vetting
or remote publication is inferred from candidate capture. T08 is reopened for
full native/exact-head revalidation, T09 remains pending fresh review and the
formal round-2 FAIL/outgoing obligations are not silently cleared.

<a id="event-30"></a>

### Event 30 — Complete native reference-repair validation and push exact source

Normal guarded commit 31c6c24e86e7b7d07e0d8338cf8c4308cd9cb3be matches the
analyzed tree 2c00b1118dcbe5ab1cbb004fb468dc7bc9b39fa0. The full serial hook
passes 3,036 cases, 106 existing skips and 60 subtests in 2,452.212 seconds. All
3,028 original outcomes and covered unchanged product lines remain; product
coverage is 5,855/6,820 statements across 38 files. The XML is copied immediately
to its immutable commit-named file, with hashes and comparisons retained.

A service restart interrupts the conversation but leaves the original hook/test
processes running. Read-only recovery confirms their identities and unchanged
index; no test or commit is repeated. The long native duration is retained as
observed, not presented as a speed improvement. Host load and low free disk space
are observed but their causal contribution is not established.

Post-commit automatic distill has no new reusable delta after 8dbb5bf and exits
without profile/index writes. Main remains e74b0ae with successful CI 48605603962
before push. Draft PR 91 receives this exact source, triggering run 48729254499.
No merge or release occurs. Full remote verification and fresh incremental then
complete independent acceptance remain required; the round-2 FAIL and two
outgoing obligations stay open.

<a id="event-31"></a>

### Event 31 — Complete source-bound reference-repair platform verification

Run 48729254499 attempt 1 succeeds for exact head 31c6c24. Every six-combination
suite contains 3,141 cases, retaining every original 3,027 CI outcome and covered
unchanged product line. A second comparison against accepted a8e1c1c retains all
3,124 prior feature cases per platform and 3,125 native cases, including the
reservation/GC controls and their covered unchanged lines. All 17 new policy
cases pass without skips per complete suite. Both native Windows reports pass
three cases without skips. Locked lint, actual build, 18 archive cases in 2.30
seconds, both Twine archives and aggregate succeed.

Ten completed successful job logs and all nine source-bound artifacts are
retained. Checkout 741d02e91e20948ba661598f336329b12d3a520b has e74b0ae/31c6c24
parents and the same 2c00b1118dcbe5ab1cbb004fb468dc7bc9b39fa0 tree. The first
lint-log connector response has no structured log; the repeated read succeeds,
without a CI task rerun. Its initial payload is unavailable, rather than assigned
an invented transport cause. Actual run/step/start-delay timings remain in
evidence/current-actions.json; hosted durations are not a causal speed ratio.

T08 completes. Updated evidence/documents still receive applicable static checks
before review. T09, the formal round-2 FAIL and its two incoming obligations
remain incomplete until fresh reviewers independently establish acceptance.

<a id="event-32"></a>

### Event 32 — Start fresh incremental review after complete repair validation

All applicable full native, exact-head supported-platform and updated-document
manual gates pass; source hashes remain unchanged. Round 3 invokes review-code
on the complete selected feature, incremental from validated round 2. Fingerprint
sha256:07e49827708a50e744ef5bcbd2189999fc0348e3338534acbda2f1cc8d6542c3 retains 63 non-record paths and the two explicit process-record exclusions.
The scope calculation finds 14 changed entries, 11 affected prior partitions and
all 18 prior contracts; all 63 retained entries receive fresh review, with no
carried entries. All 24 baseline resource digests match. The two validated neutral
incoming obligations are P-OUT001 and S-FO002; neither is caller-cleared.

Fresh isolated primary ci_primary_review_r3 begins in the independent Git and
environment mirror. A new independent authorization/trust specialist runs after
the primary, without its outputs. Only allowed raw evidence, current source and
neutral obligations are supplied. No round-3 verdict exists; round 2 remains the
latest formal FAIL and delivery remains incomplete.
[Round 3 attempt](review-code.md#review-round-3).

<a id="event-33"></a>

### Event 33 — Independently reconcile task scenarios and retained assertions

The implementation caller checks all 28 enumerated task scenarios against actual
asserting test bodies, source hashes and source-bound operational evidence. The
record distinguishes hosted recovery procedure evidence from automated capacity
emulation; no test is claimed to simulate the hosted scheduler. Native platform,
archive/installation, complete-suite retention, replay/measurement limits and
failed-state preservation remain tied to their actual receipts.

Every assertion AST in every pre-existing policy test remains identical to
a8e1c1c. Its positive narrow fixture additionally supplies the mandatory source
outputs; no existing assertion or mutation loop is removed. The caller's separate
external scenario-selfcheck-round3.json preserves mappings and source locations.
It is not supplied to the fresh reviewers and does not replace their independent
assessment or establish a review verdict. Round 3 remains in progress.

<a id="event-34"></a>

### Event 34 — Preserve a reviewer-owned safety interruption

The round-3 primary intentionally sends SIGINT to its uniquely identified pytest
process after 106 passes in 452.16 seconds. Before nested pytest modules, it
notices its external harness clears inherited PYTEST_ADDOPTS, which could permit
a child to create a mirror-local cache. The exact exit-2 log/XML and matching
pre/post source snapshots are retained. The caller independently confirms those
snapshots match and mirror .pytest_cache is absent; no project mutation or test
failure is established.

The primary resumes the remaining four modules as a separately recorded
190-collected-case run, inheriting -p no:cacheprovider with external temp/report
locations. It will account for overlap rather than sum attempts as unique
coverage. Actual-CLI source-handoff and invalid-tag-format probes are reported
passed by the primary, still provisional until its completed packet and final
coordination. This is one unfinished review round, not a fabricated formal
INCONCLUSIVE/FAIL or a source repair. Latest formal result remains round-2 FAIL.

<a id="event-35"></a>

### Event 35 — Receive the primary component and start the independent specialist

The round-3 primary completes its component with no admitted findings, maintenance
suggestions or gaps. It independently verifies both incoming obligations using
real Git and the current reference/aggregate CLIs, with twelve contracts, ten
partitions, all 65 descriptors and 28 task scenarios covered. This is a component
result, not the overall round verdict.

The caller independently reconciles six actual command records and matching
pre/post snapshots. The interrupted XML contains 106 named completed passes and
one nameless time-only record for unfinished work; the resumed run contains 190
passes. Five named cases overlap, yielding exactly 291 distinct completed passes.
The unfinished record is not counted as a case or inferred as a product failure.
All raw attempts and snapshots remain retained.

Fresh isolated ci_trust_specialist_r3 starts on the same frozen target. It receives
only allowed source/raw evidence and neutral obligations, without the primary's
findings, conclusions, command results or coverage. Generic nested-cache safety
instructions apply before execution. The source remains frozen and round 2 stays
the latest formal FAIL until both components and the coordinated result validate.

<a id="event-36"></a>

### Event 36 — Update the draft PR with source-bound progress

Draft PR 91's early verification counts are replaced with actual business-source
31c6c24 native/CI results, retained obligations, measured discovery counts and
explicitly pending independent acceptance. The connected GitHub integration
returns API 403 Resource not accessible by integration on the metadata update.
The authenticated repository gh client updates the same draft using a UTF-8
body file; a separate connected read confirms the body and unchanged head/draft
state. No code, tag, publication or merge changes. The description retains the
40.9-minute native duration and does not claim a fixed speed ratio.

<a id="event-37"></a>

### Event 37 — Validate and archive incremental round 3 PASS

Both independent components complete on fingerprint
sha256:07e49827708a50e744ef5bcbd2189999fc0348e3338534acbda2f1cc8d6542c3.
The source-bound union passes strict schema 3 and maintenance schema 1: zero
P0–P3, suggestions, gaps or decisions; all 18 contracts and 16 partitions complete.
Both incoming obligations are independently verified; none remain open. All
65 descriptors, 63 retained digests, 24 resource hashes and 11 project command
pre/post source snapshots reconcile. The primary and specialist each establish
291 distinct completed local checks. Interrupted/auxiliary inspection attempts
remain attributed, without guessing success or repeating source checks for format.

Initial coordinator assembly stops on the primary's relative resource-root
notation. Resolving it against the declared mirror verifies identical resource
bytes and leaves both source packets unchanged. The complete coordinated human
report, exact validated JSON/companion, both source human reports, packet hashes,
compact command attestations and full inventory are archived in
[round 3](review-code.md#review-round-3).

Record source-fidelity and non-record projection checks precede any further
non-record change. This incremental PASS does not complete delivery: a new fresh
complete review remains mandatory. No merge or release is authorized by this
intermediate result.

<a id="event-38"></a>

### Event 38 — Prepare the reviewed evidence checkpoint for final acceptance

Round-3 source-report fidelity, exact result/companion, component human reports
and navigation checks pass. The same non-record projection remains
07e49827708a50e744ef5bcbd2189999fc0348e3338534acbda2f1cc8d6542c3 after
record publication. No later source change is smuggled into that review result.

The task checkbox records finished review/repair and source-record reconciliation
work; the mandatory new complete acceptance remains explicitly pending and
delivery stays incomplete. Verification receipts are labeled as the 31c6c24
code-repair snapshot. Later record-only head checks remain separate, preventing
a receipt's source identity from silently becoming a claim about a new Git head.
This documentation checkpoint receives applicable checks and a guarded commit
before push, then its own exact-head CI before final fresh complete review.

<a id="event-39"></a>

### Event 39 — Publish the evidence checkpoint

Commit `629f9c9` updated seven evidence and documentation files. Local documentation checks passed. Runtime, test, workflow, dependency and packaging inputs matched `31c6c24`, where the native serial suite had run.

<a id="event-40"></a>

### Event 40 — Verify the source tested by CI

The pull request checkout `d2980f3` combined `e74b0ae` and `629f9c9`. Its tree matched the submitted commit, establishing which source the checkpoint results cover.

<a id="event-41"></a>

### Event 41 — Verify the checkpoint across all six environments

[CI run 48739732355](https://github.com/Zts0hg/codexspec/actions/runs/48739732355) passed in 1,187 seconds. Each environment ran 3,141 cases and preserved the outcomes and covered unchanged lines from the original baseline and `31c6c24`. Both native Windows jobs passed all three junction checks without skips. Lint, build, 18 archive checks, Twine validation of both distributions and the aggregate check passed. [Round 4](review-code.md#review-round-4) reviewed this checkpoint in full.

<a id="event-42"></a>

### Event 42 — Identify ambiguous profiling evidence

The primary reviewer found that an earlier profiling record listed Python 3.9.6 without saying which tool used it. The pytest log identified Python 3.11.13. The description also called that earlier runtime final, although a later sample existed. The two samples needed distinct labels to support a meaningful comparison.

<a id="event-43"></a>

### Event 43 — Record the full review and its maintenance suggestion

[Round 4](review-code.md#review-round-4) passed with no P0–P3 defects. The primary reviewer and specialist independently covered 28 scenarios, with 291 and 242 focused tests passing respectively. The suites overlap. The report records the scope of the dependency audit and the absence of a new live marketplace experiment.

The review raised one maintenance suggestion, M-P001, about the profiling labels. The logs and runtime hashes confirmed the issue and informed [Repair 16](#repair-16).

<a id="repair-16"></a>

### Repair 16 — Label historical profile interpreter and runtime sources

- **Origin**: Validated round-4 maintenance M-P001 at fingerprint sha256:341c0b841438fb6d70e6e6f00ab853c5d244b2aad6d4d11fa6afda9fb7eaf14d. This differs from the earlier round-2 suggestion with the same local ID.
- **Independent verification**: Both raw producing logs and original JSON/runtime hashes establish separate b2f030 (14 passes, 56.47 seconds) and fa0040 (14 passes, 73.89 seconds) observations. The earlier unqualified python=3.9.6 role is unestablished; its producing pytest log states Python 3.11.13. No collector/profiler identity or complete environment equivalence is inferred.
- **Action / compatibility**: Retain every existing JSON value recursively and all original log, source, profile and JUnit identities. Add explicit observed pytest roles and earlier/later sample context; replace the misleading earlier-final narrative with source-specific history and unchanged sampling limits. Only evidence/git-profile.json and verification-evidence.md change outside the two process records. Runtime, workflow, assertions, dependencies, package inputs and verification obligations do not change.
- **Archive boundary**: Round-4 exact report/envelopes, both component humans, links and full inventory reconcile; the post-archive non-record fingerprint is unchanged. The original round-4 PASS/companion remains immutable.
- **Verification / disposition**: The input hashes, raw log hashes and recursive preservation checks passed. The [subsequent CI run](#event-45) passed. After the incremental review was interrupted, both reviewers [verified this change in round 6](review-code.md#review-round-6-m-p001).

<a id="event-44"></a>

### Event 44 — Publish the profiling clarification

Commit `e06f556ddc527f354f71b3d1931b90543b278d8e` changed only [the profiling data](evidence/git-profile.json) and [the accompanying explanation](verification-evidence.md). The applicable local checks passed. The change preserved the original measurements and all product and test inputs.

<a id="event-45"></a>

### Event 45 — Verify the reviewed commit

[CI run 48756745502](https://github.com/Zts0hg/codexspec/actions/runs/48756745502) passed on its first attempt in 1,051 seconds from dispatch to the last job finishing. The checkout `9853ad6` had the same tree as `e06f556`. Each of the six environments preserved all 3,027 original outcomes, all 3,141 outcomes from `629f9c9` and the previously covered lines of unchanged product code.

Both native Windows jobs passed three cases each with zero skips. Lint, the build, 18 archive checks, Twine checks for both distributions and the aggregate check passed. [Round 5](review-code.md#review-round-5) began with this verified source.

<a id="event-46"></a>

### Event 46 — Stop the interrupted incremental review

The primary reviewer reported 236 passes before cache cleanup removed the underlying receipts. An inventory tool exposed a previous reviewer's conclusions to the first specialist, who stopped before running project checks. The replacement specialist lost the verification workspace and inputs during the cleanup. [Round 5](review-code.md#review-round-5) produced no coordinated verdict.

The source and CI results survived, but the incremental review baseline was unavailable. [Round 6](review-code.md#review-round-6) therefore assessed the full scope afresh and carried forward no coverage.

<a id="event-47"></a>

### Event 47 — Reestablish independent review inputs

After tool access was restored, both reviewers independently reread the required sources and standards. They confirmed the original fingerprint and the contents and modes of all 63 review inputs before running checks. Partial reads during recovery contributed no coverage.

<a id="event-48"></a>

### Event 48 — Correct the fixture location

The first primary reviewer passed 101 policy and cache checks. A separate run had 179 passes and 11 CLI failures because the temporary fixtures inherited the enclosing repository's configuration. The attempt ended incomplete. Moving the test fixtures outside any Git checkout restored the intended conditions for independent verification.

<a id="event-49"></a>

### Event 49 — Distinguish passing tests from an incomplete review

The second primary reviewer's first command stopped before collection because a fixture directory was missing. The next run passed 3,036 tests with 106 existing skips, but 36 bytecode files and one log appeared outside the permitted output directory. The suite exited with code 0 and the safety check with code 90. The review remained incomplete.

Python subprocesses using `-I -S` ignored the inherited bytecode settings. The final review used a disposable clone inside the permitted output directory and kept temporary fixtures outside the clone. Both [incomplete attempts](review-code.md#round-6-incomplete-attempts) remain separate from the accepted results.

<a id="event-50"></a>

### Event 50 — Complete independent verification and accept delivery

The final primary reviewer ran the full suite on `e06f556` with 3,036 passes and 106 existing skips. The specialist independently passed 250 focused tests with no skips. These suites overlap. Tracked source, Git status, index and refs remained unchanged throughout the checks.

Pytest finished in 3,399.83 seconds. The evidence collector then blocked while opening three named pipes created by tests. A zero-byte recovery preserved the original exit code and file metadata. Total elapsed time including collection and recovery was 4,161.25 seconds. Subsequent collection classified special files before reading contents.

[Round 6](review-code.md#review-round-6) passed across 16 contracts and 13 review partitions. Both reviewers verified [Repair 16](review-code.md#review-round-6-m-p001). All 28 scenarios and 29 critical test functions were matched to the six CI reports. All original assertions in the 117 affected test functions remained intact. The report records five nonblocking limitations, including the scope of the dependency audit. The required packaging and installation evidence came from CI and the separate consumer checks.

The final record checks confirmed the original reports and results, links, scenario coverage and unchanged reviewed inputs. This completed the acceptance deferred at the T09 checkpoint in [tasks.md](tasks.md).

<a id="event-51"></a>

### Event 51 — Verify the merged source

[PR #91](https://github.com/Zts0hg/codexspec/pull/91) merged into main on 2026-12-11 at 16:18 UTC as `2e09262f0c83b70e5105e33ae83b8698000a737d`. Its tree `208c2c47592e2bdec009713af523f1de66dab5c9` matched the reviewed commit `e06f556`.

[Post-merge CI](https://github.com/Zts0hg/codexspec/actions/runs/48823432161) passed on Linux, macOS and Windows with Python 3.11 and 3.12. Both native Windows junction checks, lint, packaging and aggregate verification passed. The macOS jobs ran after waiting for hosted runners. The timing analysis treats queue time separately. [Documentation deployment](https://github.com/Zts0hg/codexspec/actions/runs/48823432165) also succeeded.
