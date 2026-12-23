# Implementation record for local cleanup

## Current status

- **Delivery** — Complete. [Round 16](review-code.md#review-round-16)
  passed the complete review following the [incremental pass](#review-treatment-15).
- **Scope** — T01–T13. Local cleanup uses the merge of the current feature
  version. The default branch can change independently. Separate approvals
  protect local work, review data and any follow-up commits.
- **Verification** — 4,547 passed and 102 skipped before the last direct
  review fixes. All 400 selected checks passed on the final version.
  See [final evidence and limits](#review-treatment-16).
- **History** — [Round 7](#review-treatment-7) was interrupted. Later
  complete reviews supersede that attempt. The [decision on default
  branch movement](#correction-after-round-7) supersedes the earlier
  rewind objection. No review or maintenance item remains open.
- **Authority** — [Requirements](requirements.md) and [tasks](tasks.md).

## Initial implementation

<a id="implementation-1"></a>

### Implementation 1 — Verification baseline

T01 separates remote deletion from the local worktree and ref checks in
mixed cases. Installation and upgrade protections have independent callers.
Review publication, handoff and standalone evidence checks remain applicable.
The timing comparison uses Python 3.11, four pytest workers, work stealing
and JUnit timing on macOS.

At base `735dafd`, 2,051 cases passed in 1,201.16 seconds with no skips.
The sum of JUnit case durations was 4,729.3 seconds across four workers.
Git cleanup accounted for 2,945.9, the helper for 631.4, workflow including
installation for 503.4 and the two feature review suites for 412.4 and
236.1 seconds. The 30 cases in the largest fetch-source group consumed
219.7 cumulative seconds. Some also check local dependencies. Keep those
checks when retiring remote deletion. See the final verification section
for the matched invocation and results.

<a id="implementation-2"></a>

### Implementation 2 — Delivery and dispatch

T02 shares delivery facts between branch and review inspections. The same
feature records and current tips govern both. For rewritten history the
assistant explains the actual comparison. The helper binds it to the exact
selection, both tips and the approval snapshot. A new inspection under the
applicable lock repeats those checks. There is no remote operation or
discard parameter.

Six of twelve new checks first failed on missing comparison support and
remote dispatch. All twelve then passed in `tests/test_cleanup_delivery.py`.
A1 covers invalid selectors and authority, A2 and A4 cover integration
and retired refs, and A3 uses a real squash and changes each tip. The
malformed-input matrix uses no Git fixture. T03 and T04 exercise the
downstream effects.

<a id="implementation-3"></a>

### Implementation 3 — Cache and worktree safeguards

T03 replaces manual per-round and ledger actions for features with a single
verified directory action. The helper checks ownership separately from
the current selection snapshot. A directory marker binds new reservations
to the common Git directory and feature directory without a device number.
Existing publication records can establish ownership when the recorded
device number and current Git directory number reproduce the repository
identity. With insufficient evidence the location stays visible and protected.
A read-only query against the previously missing merged feature now returned
one eligible 1,319,031-byte directory. No actual project data was removed.

B1–B5 cover interrupted rounds, device changes, repository replacement,
stale approvals, independent handoff, standalone use and retry. Eleven new
checks first failed. The first three-suite run exposed premature lock
creation at a foreign Git boundary and two fixture selection errors. Restoring
the pre-lock boundary check, narrowing fault injection and addressing the
selected round by ID resolved those failures. Empty round containers can
be reused without adopting unrelated contents. The focused runs passed
34 and 33 checks.

T04 checks all four file classes and requires the exact remaining ignored
paths in the disposal decision. The two initial failing scenarios reproduced
the inability to select a worktree containing only disposable ignored files.
C1–C5 exercise local approvals, remnant removal, safe refusals and repeat
inspection. One CRLF fixture also changed its own feature document. Removing
that incidental line ending kept the intended test isolated. Focused
verification passed 29, 13 and 6 checks, including six Git origin mount
boundaries and local symbolic push and upstream readers.

<a id="implementation-4"></a>

### Implementation 4 — Assistant procedure

T05 ties the user’s scope and approval to every observation. D1–D4 cover
selection, file decisions, blocked dependencies, preservation and a separate
follow-up branch in a disposable project. Six workflow tests failed against
the previous instructions. A capitalization-sensitive check needed a
case-insensitive comparison. All 31 selected workflow and delivery checks
passed. An additional squash journey rejected missing evidence, then removed
the selected directory, worktree, branch and record and verified that the
default tip and requirements remained intact.

The conversion policy matrix checks all eleven rules in three real indexes
against Git’s own output. Six full installer cases cover the clean and dirty
paths for each host selection. The remaining installation, upgrade, publication
and command ownership checks stay in the normal suite.

<a id="implementation-5"></a>

### Implementation 5 — Distribution and documentation

T06 updates the eight command catalogs and both host entries, maintains
the source fragments and regenerates the distribution and installed
files. The catalog check first caught missing local delivery wording.
The catalog check and 77 translation tests then passed. All seven
translations of each of the README, command guide and workflow guide
passed mechanical checks and review of the changed content. The site built
with strict warnings. An unrelated Korean heading uses two spellings of
“workflow” and remains unchanged.

The installer ran in this feature checkout with both integrations and the
existing language configuration. The manifest is consistent, both helper
copies match the source, and the distribution and maintainer checks pass.
The marketplace entry is unchanged. Ruff, formatting, mypy over 39 source
files, Bandit on the edited source modules, Markdown lint and whitespace
checks passed after adding the inventory row annotation and shortening the
English command table entry.

<a id="implementation-6"></a>

### Implementation 6 — Matched timing and coverage

For S12, run from the selected checkout on the same macOS machine with
the locked Python 3.11.13 environment and its scripts first on PATH. Use
the same runner and arguments at `735dafd` and after implementation.
Use a separate JUnit path each time. Append the new delivery module to
the post-change inputs so moving coverage cannot count as a saving.

```bash
.venv/bin/python -m tests.run_pytest \
  tests/test_cleanup_git.py tests/test_cleanup_runtime.py \
  tests/test_cleanup_workflow.py tests/test_feature_review_cache.py \
  tests/test_review_cache_merge_policy.py \
  -q --tb=short -n 4 --dist worksteal -o tmp_path_retention_policy=failed \
  --durations=15 --junitxml=dist/cleanup-timing/before.xml
```

The two later runs add `tests/test_cleanup_delivery.py` before `-q`.
No other heavy suite ran alongside these measurements. All cases passed.
There were no skips. The post-change JUnit case identities agree exactly.
Each table cell below contains the number of cases and the sum of their
JUnit durations in seconds, including setup and teardown. These sums span
four workers. Elapsed time comes from the pytest summary.

| Responsibility | Before | First run | Second run |
| --- | ---: | ---: | ---: |
| Git checks and local actions | 704 / 2945.9 | 342 / 498.9 | 342 / 475.4 |
| Review lifetime and helper boundaries | 460 / 631.4 | 316 / 127.0 | 316 / 155.7 |
| Feature and standalone publications | 139 / 412.4 | 45 / 100.2 | 45 / 79.7 |
| Merge and review ownership policies | 89 / 236.1 | 27 / 46.1 | 27 / 54.3 |
| Workflow excluding installation | 20 / 9.9 | 16 / 11.5 | 16 / 15.2 |
| Installation and upgrade | 639 / 493.5 | 615 / 332.8 | 615 / 399.7 |
| Additional shared delivery checks | included above | 13 / 12.9 | 13 / 12.8 |
| Total cases and cumulative seconds | 2051 / 4729.3 | 1374 / 1129.4 | 1374 / 1192.7 |
| Elapsed seconds | 1201.16 | 286.13 | 302.01 |

Elapsed time fell by 76.2% and 74.9%. One baseline and two later runs
show the scale of the change on this machine. The unchanged 42-case
upgrade index group took 72.8, 58.5 and 75.1 cumulative seconds. Host load
and scheduling vary, so individual timing differences cannot all be
attributed to implementation.

- Remote deletion, receiver negotiation and explicit discard cases went
  away. Mixed cases retain local configured fetch and push sources,
  registration users, symbolic refs, original graph and recovery history.
  Registration lookup now uses a filesystem matrix at three sizes and real
  Git for renewal and lookup costs. Together these took 17.5 and 17.6
  cumulative seconds against 127.7 for the previous native matrix.
- The feature directory replaces per-result, ledger and scattered item
  selection. Positive and negative delivery, changed owners, changed
  contents, retry, published evidence and handoff use real files.
  Comparison rule combinations exercise the publication validator directly.
  Standalone idle, active, retained and uncertain cases remain distinct.
- The follow-up branch replaces integration of the original feature.
  Both receiving-checkout collision directions remain covered. The 33-case
  line-ending group took 52.2 seconds. Its three rule groups plus six host
  cases took 5.8 and 8.0 seconds. Other installer protections remain active.

The Python pre-commit hook runs the normal suite, with installed-copy checks
separated only when the corresponding pre-push hook is active. The latter
checks distribution, so no comparable direct local push saving is claimed.
The Linux, macOS and Windows CI matrix runs the full suite on Python 3.11
and 3.12. Merges and releases that wait for full verification exercise the
same reduced responsibilities. There is no deferred suite, new platform
exclusion or change to hooks or CI. The figures above do not measure a
commit, hosted queue, merge or publication.

<a id="implementation-7"></a>

### Implementation 7 — Integrated verification

The first full run passed all twelve serial cases and 4,515 parallel cases,
with 106 skips and one failure. The SDD template check required the
explicit instruction against importing another feature’s ledger or results.
A standalone run reproduced it. Restoring that sentence in the maintained
source preserved the ownership rule and left the feature-directory
procedure intact. The installer and renderer synchronized both hosts.
All 98 focused checks passed. This wording and its generated copies are
the only product change between those timings and the first review.

The pre-review macOS baseline used the local wheel and source archive from
`uv build` with `CODEXSPEC_DIST_DIR` set to their directory. It ran
`tests/test_runtime_reliability_feature_creation.py` and
`tests/test_runtime_reliability_installation.py` serially, then every
other case with five workers and work stealing. Twelve serial and 4,520
parallel cases passed. The remaining 102 skips reflect existing host
and tool conditions. Windows, Linux and PowerShell were not verified
natively. All 4,634 JUnit identities matched the initial run. The template
check and four package checks passed, and all 1,374 timed cases passed again.
No commit, push, integration or publication was performed.

### Scenario verification

| Scenarios | Tests and observed assertions |
| --- | --- |
| A1–A4 | `test_cleanup_delivery.py` checks selectors, authority, exact refs, empty starts, delivered records, squash evidence and stale tips. Its full journey verifies refusal without evidence and the surviving default tip. |
| B1–B2 | `test_feature_review_cache.py` checks device change, incomplete rounds, same-path repository replacement, ownership, directory contents, sibling and document preservation. |
| B3–B4 | The feature, runtime and merge policy tests preserve independent publication, handoff, active rounds, audit receipts and rejection of stale standalone approval. |
| B5 | `test_partial_feature_removal_is_retryable_from_fresh_observation` checks remaining proof, retry and verified absence. |
| C1–C2 | `test_cleanup_git.py` checks successive native removals, primary and protected state, exact ignored-path consent and visible tracked and untracked changes. |
| C3–C5 | Git tests assert specific denial reasons, surviving work and refs, occupied targets, active readers, registration renewal and rejection of discard and remote operations. |
| D1–D2 | Workflow and installation checks verify both host procedures. Real receiving checkouts exercise ignored collisions and verified copies. |
| D3–D4 | The separate follow-up test compares the staged diff, selected commit, blocked fast-forward, integration, preserved assets and retirement. The command checks cover reinspection, disclosure and recovery. |

The task list records implementation and verification work. The independent
review and the separate archive check control final delivery below.

<a id="review-treatment-1"></a>

## Treatment of [round 1](review-code.md#review-round-1)

### Directory safety and ownership

- **F-001** — A directory proof established ownership of the scope but
  missed a second repository nested in a round or archive. Six failing
  boundary cases covered bare, separate, linked and ordinary Git storage.
  The tree walk now checks each directory outside the designated private
  work area. The private checkout control still allows reclamation.
- **F-002** — Adding a ledger, editing a report or moving a branch while
  hashing could leave approval valid. Fresh metadata, directory membership
  and delivery checks now follow the scan. Removal visits only recorded
  entries, verifies file metadata before unlinking and retains a proof for
  retry. Four scan and three late-write cases reproduced the risk. They now
  preserve new or changed data. Deletion remains a sequence of filesystem
  operations. A concurrent change can interrupt it after approved entries
  have gone. Reinspect the survivors before continuing.
- **F-003** — An incomplete publication lacked a feature field. Treating
  this as a competing owner blocked two otherwise verifiable rounds. Missing
  evidence can now be supplemented by an independent publication. The two
  conflicting claims in the unmarked case still blocked the operation.
- **M-001, applied** — The four callers retain direct files only. Directory
  recreation had no caller and an unexpected nested name could raise
  `KeyError`. One ordered set of direct paths now controls removal and
  rollback. The proof reader keeps actual spelling and checks file identity,
  mounts, aliases and size. The change preserves the public interface.

Fifteen of the eighteen new checks failed before the changes. All eighteen
then passed. Two additional cases identified a side effect of per-file
checks. Unlinking one of two names for the same file changes the other
name's metadata. The helper accounts for the links it just removed and
still verifies identity, permissions, size, time of modification and the
expected link count. The two reproductions now pass, including two local
Git clones sharing object files with the original repository. A 35-case
focused run passed. The regenerated helper still reported the previously
missed 1,319,031-byte feature in a read-only query.

### Delivery, preservation and disclosure

- **F-004** — Replaying two changes on a newer base and fast-forwarding
  left old commits in the logs. Ancestry alone blocked retirement. The
  proposal now lists every remaining recovery commit outside the direct
  tips. The assistant must verify each change against the integrated work.
  The helper binds the exact list to the assessment and current tips for
  each component. Only an `AUTO_MERGE` tree identical to the delivered tip's
  tree is disposable. Extra, missing or changed evidence blocks retirement.
- **F-005** — The default workspace router directs ordinary execution on a
  temporary branch to maintenance. The workflow now uses guarded snapshot
  and commit actions in the selected checkout with `commit-staged -p`
  for analysis. The check exercises the real helper protocol for the
  selected commit and the merge after divergence, verifying the workspace,
  original index, snapshot, parents, staged contents and resulting commits.
  The default checkout's unrelated staged change survives the transfer.
- **F-006** — The proposal lacked remote context for locally merged work.
  Stale or unknown remote state is now disclosed using observed tracking
  refs. The worktree, registration and branch checks bind this information
  to the approval without contacting a remote.

The completed rebase and missing tracking evidence reproduced the Git
problems. The 46 focused Git checks then passed. Both command assertions
first failed and all five focused workflow cases then passed. The test
supplies the preview message to the commit runtime. Host command routing
and message instructions are verified in the rendered text.

<a id="verification-after-repair"></a>

### Verification after the first review

The repaired build passed Ruff checks and formatting across 200 files,
mypy across 39 source files, Bandit on the affected sources, Markdown
lint, strict site generation, template and maintainer generation checks.
The installed manifest was consistent. Both installed helpers matched
the maintained runtime byte for byte.

The same four-worker [timing method](#implementation-6) ran twice more.
These results include 33 additional regression cases. All 1,407 tests
passed on each run, with identical case identities and no skips.

| Responsibility | After repairs, first run | After repairs, second run |
| --- | ---: | ---: |
| Git checks and local actions | 346 / 578.8 | 346 / 601.0 |
| Review lifetime and helper boundaries | 336 / 185.8 | 336 / 206.4 |
| Feature and standalone publications | 45 / 108.5 | 45 / 96.8 |
| Merge and review ownership policies | 27 / 48.1 | 27 / 79.3 |
| Workflow excluding installation | 18 / 15.9 | 18 / 15.8 |
| Installation and upgrade | 615 / 458.6 | 615 / 505.3 |
| Additional shared delivery checks | 20 / 19.1 | 20 / 37.8 |
| Total cases and cumulative seconds | 1407 / 1414.7 | 1407 / 1542.4 |
| Elapsed seconds | 359.30 | 391.40 |

Against the same 1,201.16-second baseline, elapsed time fell by 70.1%
and 67.4%. The unchanged 42-case group took 81.3 and 110.7 cumulative
seconds. The installation and upgrade total varies around the original
493.5 seconds. Most of the measured reduction comes from Git checks.
The elapsed savings apply only to the affected responsibilities.

The rebuilt wheel and source archive supplied the same full-suite checks.
Twelve serial cases passed in 31.83 seconds. The five-worker run passed
4,553 with 102 conditional skips in 844.45 seconds. All 4,634 identified
cases in the previous full run had identical outcomes. Every one of the
33 additional checks in the timed set also passed in the regular suite.

[Round 2](review-code.md#review-round-2) verified FU-1-1, FU-1-2, FU-1-4,
FU-1-6 and the direct-proof change M-001. It retained FU-1-3 and FU-1-5
for the marked directory and automatic merge paths below.

<a id="review-treatment-2"></a>

## Treatment of [round 2](review-code.md#review-round-2)

[Round 1](#review-treatment-1) established the cache write checks and
original-index handoff. The second review found a similar renewal problem
at a different removal site, two unresolved obligations and four other
issues. All seven findings were independently checked.

### Worktree removal and discovery

- **F-001** — The ignored-file list was still compared only by name after
  the checkout scan. Unlike the cache path in round 1, this path hands
  removal to Git. A fresh check now covers the observed checkout and Git
  registration, current refs, occupancy, readers and the workspace record.
  Editing an approved file, adding another ignored file, changing the index
  or restoring a missing workspace all stop the affected action. The check
  runs immediately before Git. The filesystem and Git do not provide an
  atomic check-and-remove operation across ordinary writers. The assistant
  must still verify there are no active users.
- **F-005** — The branch name can disappear while the checkout remains.
  The delivery check now requires the old checkout and its registration
  to be absent before relying on integrated records alone. Tests cover
  renaming, detachment, a stale registration and an occupied old path.
- **F-006** — A private ref caused the disposal check to hide readable
  changes. The helper now accounts for all four file classes after checking
  the index is safe to read. Extra administrative files and private refs
  still prevent removal. A split index remains protected before inspection.

Sixteen Git cases reproduced the problems, then passed. A separate
index-replacement check showed why the single-link check must run again
after a long file walk. It now rejects the replacement before opening
the index. The additional 26 related cases and six index and metadata
checks passed.

### Cache attribution and handoff

- **F-002** — A valid directory marker previously bypassed contradictory
  provenance. This is distinct from treating an incomplete publication as
  a conflict in round 1. An intact publication moved from another feature,
  a standalone review or another repository now prevents selection. Tests
  use each independent publication record and keep incomplete rounds
  eligible when the directory ownership is clear.
- **F-003** — The creation time in the marker varied with the Python
  runtime. Normalize the Windows creation-time source using the
  [Python 3.11 stat fields](https://docs.python.org/3.11/library/os.html#os.stat_result.st_ctime)
  and [Python 3.12 birth time](https://docs.python.org/3.12/library/os.html#os.stat_result.st_birthtime).
  The check simulates the two representations and retains the original
  replacement checks. Native Windows execution remains unverified.
- **F-007** — After an operator changed only the spelling of the private
  directory, lexical filtering could miss a verified directory. Handoff
  and manual release now select the observed spelling by physical identity.
  The size comes from that same subtree when evidence survives.

Ten of twelve initial cases failed before these repairs. The moved-round,
creation-time and spelling cases and both controls then passed. Five
additional controls covered a separate remounted cache volume and a
private Git copy with a case-only spelling change. Two initially failed.
Only an independently verified marker can establish repository ownership
when the previous Git device cannot be recovered on a separate volume.
A distinct feature or standalone claim still blocks retirement.
The 32 focused checks passed. The cross-volume test used simulated device
values. The case-only tests exercised the local macOS volume.

### Automatic follow-up merge policy

**F-004** — The original checkout and index were correct after round 1.
The clean automatic merge still took the ordinary commit hook path.
A refusing `pre-merge-commit` hook allowed a commit in the initial
reproduction. The command contract and real Git test both failed.

The command now retains the observed preparation outcome. Only a clean
automatic merge uses the existing merge adapter through the shared
`commit-automatic-merge` action. Ordinary and conflict-resolution commits
keep the direct protocol. The action requires a pending merge, the original
index and the validated snapshot. Uncertain preparation requires a stop.
The refusal now keeps the snapshot and both tips available. The approved
retry verified the message hook arguments, post-merge notification and
resulting files. The three follow-up checks and the CLI denial check
passed. See the [merge design](../2026-1010-21225w-unified-staged-commit-analysis/design.md).

<a id="verification-after-second-repair"></a>

### Verification after the second review

The [same four-worker comparison](#implementation-6) includes the new
Git, ownership, handoff and commit protocol tests. Both runs passed all
1,439 cases, with matching identities and no skips. Counts and cumulative
case seconds include fixture costs.

| Responsibility | First run | Second run |
| --- | ---: | ---: |
| Git checks and local actions | 356 / 501.9 | 356 / 470.7 |
| Review lifetime and helper boundaries | 353 / 188.6 | 353 / 167.0 |
| Feature and standalone publications | 45 / 81.3 | 45 / 78.8 |
| Merge and review ownership policies | 27 / 44.0 | 27 / 42.4 |
| Workflow excluding installation | 19 / 19.8 | 19 / 18.6 |
| Installation and upgrade | 615 / 403.5 | 615 / 362.3 |
| Additional shared delivery checks | 24 / 26.1 | 24 / 23.2 |
| Total cases and cumulative seconds | 1439 / 1265.2 | 1439 / 1162.9 |
| Elapsed seconds | 320.29 | 292.87 |

Elapsed time fell by 73.3% and 75.6% against 1,201.16 seconds at the
base. The unchanged 42-case upgrade group took 80.0 and 70.3 cumulative
seconds. The main saving remains in local Git verification. The guarded
follow-up scenario now exercises additional hook behavior.

An installation parity check caught a helper copy generated just before
the final index guard. Repeating the normal installer synchronized the
runtime and commit helper for both hosts. The distribution, maintainer
generation, manifest, Markdown, source lint, type, Bandit and strict site
checks passed. The installed helper identified the same merged cache by
exact name without changing it.

The full suite ran with the newly built wheel and source archive. All
12 serial cases passed in 15.98 seconds. The parallel run passed 4,585
cases in 781.60 seconds with 102 conditional skips. The 4,667 earlier
test identities kept the same outcomes. The additional 32 timed checks
all passed again in the full run.

[Round 3](review-code.md#review-round-3) rechecked these decisions and
the adjacent paths.

<a id="review-treatment-3"></a>

## Treatment of [round 3](review-code.md#review-round-3)

The [second review](#review-treatment-2) established protection of the
live directory, direct names and ordinary writes. [Round 3](review-code.md#review-round-3)
confirmed FU-1-3, FU-1-5, FU-2-4 and FU-2-7 for those paths. It retained
five checks and identified seven concrete cases. The following repairs
address distinct operations or triggers in those paths.

### Last check of the approved files

**F-003** — The Git and cache guards checked identities and timestamps,
but a same-length update can preserve all visible times on Windows.
The Windows regression simulates the creation-time field and restores
the file modification time. A changed ignored file still reached Git,
and two cache controls allowed the new contents to be removed.
The helper now retains each approved content digest for a byte check
during renewal and manual removal. Directory membership is checked after
the content read. Automatic release still avoids reading private copies
for content approval. A shared run with the spelling and interruption
controls passed 29 cases.

### Workspace visibility and delivery

- **F-005** — A persistent worktree lock is distinct from an unsafe
  index or active Git operation. Keep the checkout protected with no
  removal estimate and list all four change classes when safe to read.
- **F-006** — Moving a checkout and renaming its branch together can
  preserve Git’s original administrative directory while changing both
  earlier identifiers. The helper now checks the surviving registration
  and registered basenames. A linked checkout still blocks removal of
  the cache and the workspace record.

Four tests reproduced these failures. The focused set passed all 23
cases after the changes.

### Attribution and path spelling

- **F-001** — Independent ledger claims need a conflict check even when
  a marker or round establishes ownership. This concerns the feature
  and repository only. Incomplete workflow state does not veto delivery.
- **F-002** — Restoring an intact review elsewhere changes its directory
  number. A conflicting claim can protect data without being enough to
  grant a removal. The two checks are now separate.
- **F-004** — The cache and Git volumes can change device numbers
  independently. Record the Git device used to derive the repository
  identity. This keeps the publication and ledger identity stable for
  the running workflow and allows subsequent ownership verification.
- **F-007** — The earlier case-alias change handled the work directory
  only. Two tests reproduced the same lookup error in its parent levels.
  The private Git exception now checks the physical spelling of the
  rounds container, round ID and work directory.

The attribution checks reproduced six copied-publication failures,
a misplaced ledger and a remount of the Git volume alone. Sixteen
checks then passed. Two further checks confirmed that a verified marker
can support the remaining ledger and that unproven ownership still
blocks removal. The remount workflow exercises a real publication with
simulated filesystem identifiers and replaces four synthetic variations.
It keeps separate controls for foreign features, standalone ownership,
no directory marker and independent changes to the cache volume.
The public repository value, standalone verification and live lock
checks are unchanged. Fourteen final byte and spelling checks passed.

<a id="verification-after-third-repair"></a>

### Verification after the third review

The [same four-worker comparison](#implementation-6) passed 1,445 cases
twice with no skips. Timings varied sharply during host contention.
The unchanged 42-case installation group took 75.71 and 409.38 cumulative
seconds against 72.85 at the base. On this eight-logical-CPU host,
the observed one-minute load average reached 160 during the second run.

| Responsibility | First run | Second run |
| --- | ---: | ---: |
| Git checks and local actions | 358 / 1100.1 | 358 / 1606.0 |
| Review lifetime and helper boundaries | 355 / 208.3 | 355 / 840.8 |
| Feature and standalone publications | 45 / 209.8 | 45 / 222.5 |
| Merge and review ownership policies | 27 / 153.3 | 27 / 83.7 |
| Workflow excluding installation | 19 / 18.3 | 19 / 46.7 |
| Installation and upgrade | 615 / 458.1 | 615 / 1749.6 |
| Additional shared delivery checks | 26 / 108.7 | 26 / 96.5 |
| Total cases and cumulative seconds | 1445 / 2256.5 | 1445 / 4645.7 |
| Elapsed seconds | 574.12 | 1174.53 |

The first run was 52.2% shorter than the 1,201.16-second baseline.
The second was only 2.2% shorter and had more than five times the
baseline cost in the unchanged installation group. This limits any
estimate of the exact savings on a loaded host. The two preceding
measurements apply to their respective earlier builds.

The installation was regenerated after a type annotation for the directory
marker. Source quality, type, template generation, manifest, both helper
copies, documentation lint, strict site and package build checks passed.
An exact read-only query again identified the 1,319,031-byte merged cache.
With the rebuilt packages, twelve serial cases passed in 27.37 seconds.
The five-worker run passed 4,591 cases in 3,272.97 seconds with the
same 102 conditional skips. Compared with the prior full run, 4,695
identities kept their outcomes. The four replaced remount cases and
ten additions account for the entire difference. Every timed case also
passed in the full run.

[Round 4](review-code.md#review-round-4) rechecked these changes.

<a id="review-treatment-4"></a>

## Treatment of [round 4](review-code.md#review-round-4)

[Round 3](#review-treatment-3) added byte-level renewal and physical name
checks. The independent reviewers verified FU-2-1, FU-3-3, FU-3-5 and
FU-3-7. Four earlier checks passed, eight remain open and eight new
obligations cover the seven findings and the missing measurement.
No new maintenance suggestions or pending scenario decisions were
reported. The 36 focused cases passed. The independent probes below
exercised additional cases in isolated disposable repositories.

### Why automatic repair stopped

The [second review](#review-treatment-2) and [third review](#review-treatment-3)
both required the same underlying checks. Two verified repair sets still
left the protected inventory incomplete (FU-2-6), retirement inferred
from names (FU-2-5) and contradictory review ownership under an approved
scope undetected (FU-2-2). The examples changed while the user-visible
faults survived. Another round of isolated exceptions would continue
the same cycle. Section 7.5 of the implementation workflow requires a
controlled stop. No additional repair, integration or deletion was performed
in the project. The branch is unsuitable for use or release.

### Findings at the fourth review and reproductions

- **F-001** — A disposable repository contained a separate bare clone
  under an ignored output directory. All twenty of its ignored paths
  were included in the simulated approval. Native removal deleted the
  nested store. Verify repository boundaries independently of disposal
  classification.
- **F-002 and F-003** — A restored foreign publication with a suffix and
  a valid foreign ownership record with another hardlink both produced
  actionable proposals. The scope proof cannot decide ownership of
  these entries by itself. Reconsider how to distinguish an unreadable
  boundary from an incomplete publication.
- **F-004** — A second disposable clone at the same path with simulated
  equal inode, different device and no creation time passed the original
  marker check. This was an identity simulation, without mounting a
  second filesystem. A durable proof must distinguish replacement
  from remount without relying on a unique inode across volumes.
- **F-005** — With a changed device and an authentic ledger, an injected
  failure at ledger removal left the ledger behind. Its last historical
  proof had gone. A fresh inspection could no longer authorize retry.
  Keep verifiable ownership until every approved component is gone.
- **F-006** — A native worktree with a name collision received a numeric
  suffix. Moving it and renaming its branch left the registration in place.
  Both the cache and workspace record became eligible despite undelivered
  changes. Establish retirement from the original registration identity.
- **F-007** — The stage-zero index after a clean no-commit merge remained
  readable. Native status showed staged, unstaged, untracked and ignored
  material. The helper returned only a refusal. Separate discovery from
  permission to remove throughout the registration checks.
- **G-001** — The [latest measurements](#verification-after-third-repair)
  lack a comparable second run. Repeat after load stabilizes. Keep the
  controls and report all results, including the slow sample.

### Decision after the stop

The maintainer revised the requirements and authorized continuation.
[Implementation 8](#implementation-8) retained the sixteen obligations
and [round 5](#review-treatment-5) reassessed them with the new evidence.

<a id="implementation-8"></a>

## Implementation 8 — Revised selection and dependency checks

After [round 4](#review-treatment-4), isolated comparisons held the contents
constant. Changing a directory suffix or linking a claim changed eligibility.
A Git-assigned suffix also changed the decision for a moved checkout with
one undelivered commit. Reading the stage-zero index returned all four
categories during a pending merge. Restoring the last round made a stranded
ledger recognizable. In the actual read-only query, all fourteen owner
records and all fourteen publication records matched when using the
recorded device number. The baseline reported no directory and the first
candidate reported 1,319,031 bytes.

On December 23 the maintainer approved [DEC-002 and DEC-003](requirements.md)
and requested continued automatic development. The revised [specification](spec.md),
[design](design.md), [plan](plan.md) and [tasks](tasks.md) cover 14 confirmed
entries, eight requirements and 13 scenarios. The four artifact reviews
passed. The consistency check found no unmapped entries or conflicts.
T08–T12 continue the same feature. The new manual cache boundary must be
checked independently against prior obligations. Earlier verdicts remain
unchanged and do not establish the revised implementation’s status.

### T08 — Feature cache selection

The new cases failed on ten of nineteen inputs. Three narrower checks
also reproduced the historical claim and interrupted-ledger failures.
Manual cleanup now selects the exact directory by common Git path and
feature name. It no longer publishes an ownership marker or interprets
the round and ledger claims. The existing reservation, result binding and
handoff checks remain independent. Snapshot renewal still protects the
current target. A fresh selection can include a previous clone’s cache.

E1–E3 passed all 19 initial cases and all 416 cases across the three
cache modules. Three separate publication fixtures then became one
multi-round case. Seventeen final focused checks passed, including
a restored publication, a linked claim, rejection of the preceding clone’s
approval, acceptance of a fresh observation, and retry with only a ledger.
See [round 4](#review-treatment-4) for the preceding evidence. F-002,
F-003 and F-004 required reassessment under DEC-002. F-005 still required
a working retry. See the [subsequent review](#review-treatment-5).

### T09 — Discovery and checkout protection

F1–F3 failed for the three isolated Git examples in
[round 4](#review-treatment-4), with two passing controls. A shared scan
of current Git registrations now includes possible original names when
Git resolves a collision by appending digits. A name ending in digits
can be ambiguous. The affected entry stays protected. The existing tree
walk recognizes independent repositories in ignored output. Discovery
reports safe file inventories before applying removal restrictions.
Pointer, active writer and unsafe index checks still precede index reads.

Five focused and 55 related checks passed. Two further failures showed
that an enclosing index and a nested registration could still conceal
readable changes. Both also passed after moving the disposal decisions.
The extended run passed twelve checks but three registration cost checks
detected repeated reads in T10. Sharing the existing registration mapping
fixed those failures. All three and the incomplete-registration control
then passed.

### T10 — Offline Git configuration checks

G1–G3 separate direct readers from configurations needing interpretation.
Effective named addresses come from Git. Complex cases identify the
checkout and the question. The agent must supply evidence for each
current check. A direct reader blocks removal regardless of that evidence.
The helper verifies the inputs again. Ordinary external remotes need no
additional assessment.

Nineteen of 26 initial cases and 47 of 52 configuration rule cases
failed before implementation. All 78 passed after the change. Another
case demonstrated that a changed local Git pointer required refreshed
evidence. It passed after binding that observation. The 200 other Git
cases produced 14 failures. Eight referenced an obsolete fixture variable.
A bare clone’s local origin needed evidence. Three registration cases
exposed the repeated reads described above. Two case-colliding branches
were correctly protected earlier by delivery assessment. Their tests
now check that specific reason and verify both refs remain unchanged.
The follow-up run passed 22 of 24 cases with only the reason assertions
remaining. The final nine checks passed, including both collision cases.

The tests keep real local readers, direct refusals, unresolved
configuration, changed input and verified independence. They move repeated
configuration combinations out of native checkout setup. Mixed cases
retain independently useful assertions. The matched suite measures
all retained and added tests.

### T11 — Instructions, installation and language checks

Both host renderings failed the two new instruction checks. All four
H1–H2 cases then passed. The assistant now explains directory selection,
the possible loss of original evidence and the separate reuse rules.
It verifies difficult dependency questions offline in the named checkout.
A direct dependency or uncertainty still preserves the affected item.
Approval must cover all current questions before execution.

The fragment and distribution checks, both-host installation, maintainer
skill check and byte comparison of both installed helper pairs passed.
The installer preserved the authored records. The command reference,
maintainer guide and repository layout reflect the revised rules. No
additional overview or workflow diagram changes were necessary.

The English command guide has SHA-256
`b618352d9a0ce9c03d12e17c57c10dec34f1cd27beb46f002c729846df9aae32`.
Translation verification and the strict site build passed. A separate
reading checked the cleanup instructions in each language, including
the corrected Korean and French terminology.

| Guide | Meaning | Natural wording | Navigation and markup |
| --- | --- | --- | --- |
| Chinese | Pass | Pass | Pass |
| Japanese | Pass | Pass | Pass |
| Korean | Pass | Pass | Pass |
| Spanish | Pass | Pass | Pass |
| French | Pass | Pass | Pass |
| German | Pass | Pass | Pass |
| Brazilian Portuguese | Pass | Pass | Pass |

These results concern cleanup. Older wording issues in other commands
remain outside this feature. On the same read-only inspection of the
delivered review-cache feature, the original helper returned no row.
The revised helper offered one 1,319,031-byte directory. No project cache
was removed.

### T12 — Integrated conflict verification

The first revised comparison had 1,359 passes and one failure in
1,029.51 seconds. The Git conflict fixture still protected both branches,
but the inspector returned no file inventory. Git reported three versions
of the conflicting path. The first nonzero stage stopped discovery before
the other files could be listed. The expanded test also failed with four
passing controls.

The helper now separates conflicted paths from ordinary index entries.
The conflict blocks removal even without a pending merge marker. The test
checks the three original versions, both refs, the conflicting file,
an independent staged and working version, an ignored file and an untracked
file. The five checks passed, including a clean pending merge and unsafe
index controls. Installation and distribution checks passed again. Both
helper pairs match the maintained sources.

### Scenario coverage after revision

The [initial scenario checks](#scenario-verification) were rechecked
against the current assertions. All 29 checks have observable outcomes.

| Checks | Evidence |
| --- | --- |
| A1–A4 | Delivery tests distinguish invalid inputs, initial tips, real delivery and retirement. Squash and rebase fixtures reject stale tips, incomplete recovery evidence and undisclosed commits. |
| B1–B5 | Feature, runtime and merge-policy tests compare directory contents, surviving files, independent publications, tokens, holds, denied standalone actions and measured retry outcomes. DEC-002 governs fresh selections. |
| C1–C5 | Real Git fixtures compare refs, registration files, primary index bytes, protected workspaces, exact ignored paths and distinct working versions. Remote and discard requests leave the branch intact. |
| D1–D4 | Host checks assert selection, ordered approval, conflicts and recovery. The separate branch case checks unrelated staging, hook refusal, commit contents, verified merge and preserved originals. |
| E1–E3 | The manual-selection test forbids publication reads, checks a linked claim and keeps its external name. The feature tests reject a stale clone grant and retry with a lone ledger. Binding and standalone tests retain independent denials. |
| F1–F3 | Delivery fixtures assert a numeric collision suffix, both blocked operations, change lists for pending merges, surviving Git data and successful disposal after moving an independent repository. |
| G1–G3 | Git fixtures verify direct refusal, an ordinary remote without any network operation, exact checkout questions and per-item evidence. Changed definitions, checkout history and Git pointers invalidate grants. |
| H1–H2 | Both host procedures order loss disclosure, separate reuse, read-only verification, direct denial, unresolved cases and evidence before execution. The Git fixtures exercise the outcomes. |

<a id="revised-verification"></a>

### T12 — Matched timings and verification

Using the [same four-worker command](#implementation-6), run the candidate,
then base `735dafd` in a detached local copy, then the candidate again.
Each had its own JUnit output. The old copy used the same interpreter and
dependencies with its own source import path. Its first setup lacked a
Python dynamic library. Copying the interpreter library restored startup
before testing. No other heavy validation job ran alongside these tests.

Both old runs had identical test identities. The revised runs matched
each other and the six suites in full verification. The three measurements
below had no failures or skips. Cells show counts and summed JUnit seconds.
Elapsed seconds are the actual pytest times. CPU totals come from child
process user and system times around the test runner.

| Responsibility | Revised first | Original repeated | Revised second |
| --- | ---: | ---: | ---: |
| Git checks and local actions | 279 / 1368.5 | 704 / 8273.8 | 279 / 1131.4 |
| Review lifetime and helper boundaries | 345 / 734.3 | 460 / 1821.0 | 345 / 681.4 |
| Feature and standalone publications | 42 / 384.0 | 139 / 1085.8 | 42 / 274.9 |
| Merge and review ownership policies | 27 / 238.4 | 89 / 734.7 | 27 / 184.6 |
| Workflow excluding installation | 21 / 81.8 | 20 / 54.3 | 21 / 44.6 |
| Installation and upgrade | 615 / 1678.6 | 639 / 1925.6 | 615 / 1469.7 |
| Additional shared delivery checks | 31 / 252.4 | included above | 31 / 178.6 |
| Total cases and cumulative seconds | 1360 / 4737.8 | 2051 / 13895.1 | 1360 / 3965.2 |
| Elapsed seconds | 1211.49 | 3498.79 | 1008.27 |
| Child CPU seconds | 1173.79 | 3737.50 | 1153.36 |
| Common 579 installation cases | 1616.95 | 1748.97 | 1402.62 |
| Included 42 index cases | 281.56 | 367.16 | 331.28 |

Elapsed time fell by 65.4% and 71.2% against the repeated base. The
original lower-load baseline took 1,201.16 seconds with just 435.28 seconds
for the same 579 installation cases. The failed conflict run had 1,287.52
and 265.98 seconds for the two controls. Load still varied. No correction
factor was applied. The broad control varied less than the total cost,
and both candidate runs used about 69% less CPU time. The largest change
was in the Git group. Standalone review, upgrade and real delivery checks
remain in the measurement. These results support a repeatable reduction
without predicting absolute times for other machines.

The [hook and CI analysis](#implementation-6) still applies. Local tests,
Python commits, merge checks and releases that run the full suite benefit.
An installed-copy check at push time or the distribution check in
`publish.sh` alone does not run the full affected group. No actual commit,
push, remote CI, merge or publication was timed.

The wheel and source archive built. The same serial and parallel split
as [the first baseline](#implementation-7) yielded 4,515 passes, 102
conditional skips and three timeouts in the unchanged review-context
script. The two installation checks and the control-character round trip
ran separately with their original 30- and 15-second limits. Successive
runs passed one, two and then all three together as load subsided. The
last run took 31.54 seconds. All 4,518 unique applicable tests passed
after retries. The 102 skips and all test identities outside the affected
suites match the preceding full run. Native Linux, Windows and PowerShell
execution remains unverified.

Ruff checks and formatting, mypy, Bandit, Markdown lint and Git whitespace
checks passed. Traceability covers all 14 confirmed decisions and needs,
eight requirements, 13 scenarios and twelve tasks. Independent review
and the separate record check determine delivery.

<a id="review-treatment-5"></a>

## Treatment of [round 5](review-code.md#review-round-5)

The [previous review](#review-treatment-4) stopped on the earlier directory
policy and incomplete Git discovery. The first review of the revised build
inspected every eligible path afresh. Its 113 focused tests passed in an
independent copy. Additional disposable repositories reproduced all five
findings. The observations below concern the approved version identified
in the report. Work resumed in [implementation 9](#implementation-9).

### Resolution of the previous checks

- DEC-002 supersedes FU-2-2, FU-3-1, FU-3-2, FU-3-4 and FU-4-2 through
  FU-4-4. The directory identifies the approved manual scope, including
  restored rounds, linked claims and earlier clones. Adjacent directories,
  live grants and independent publication rules still have protection.
- FU-2-3, FU-2-5, FU-4-1, FU-4-5 and FU-4-8 were verified. These cover live
  identity, the records-only path, the ignored bare repository, ledger-only
  retry and [matched timing](#revised-verification). The old measurement
  gap is closed.
- FU-2-6 and FU-4-7 still need complete safe discovery. FU-3-6 and FU-4-6
  still need registration checks with a restored ref. The five new checks
  FU-5-1 through FU-5-5 correspond to the following findings in order.

### Confirmed defects

1. **F-001, P1.** Replace a lone eight-byte ledger from a second path
   while the helper has the original open during the third digest read.
   The descriptor still refers to the approved file. Removal by name
   deletes the replacement and reports success. This later observation
   differs from the previously tested replacements before removal.
   Check the current object after the long read, including shared payload
   callers. Removal cannot generally be made atomic with independent
   writers. The approval still has to cover the file being removed.
2. **F-002, P2.** After inspecting a delivered feature, add a commit,
   rename the branch, move the checkout and recreate the former ref at its
   old tip. A missing ref protects the checkout, but the restored one
   bypasses registration reconciliation. Both ordinary and suffixed Git
   names reproduced the same old approval removing a 520-byte test cache.
   The new commit and working files survived. This is a separate path
   from the missing-ref check in T09.
3. **F-003, P2.** Git reported distinct staged and working versions of
   README.md, untracked notes and an ignored file. A tracked uninitialized
   submodule caused the parser to abort before returning any of them.
   Staging deletion of that entry exposed the same refusal in the
   committed tree. No access to the submodule is needed for the other paths.
4. **F-004, P2.** A real bisect left an explicit original branch claim
   and a detached HEAD. Matching required an attached branch before
   considering the operation. The same safely readable changes disappeared.
   Check the operation and actual tip independently of retirement.
5. **F-005, P2.** A literal local address correctly blocked cleanup.
   Configuring an anonymous rewrite to the surviving primary made Git
   resolve that address to the primary offline. The helper still blocked
   it before requesting an assessment. Preserve direct refusals and route
   genuinely complex inputs to the confirmed offline verification process.

### Maintenance and stop decision

**M-001, pending at this stop.** The automatic handoff records release
before calling the shared release routine. Standalone inspection excludes
active owners, and manual feature removal uses the directory directly.
The active-owner branch of the shared transition now obscures the actual
manual state change. Narrow it while retaining hold, retry and evidence
handling when work resumes.

The discovery rule has survived three repair sets. The [second](#review-treatment-2)
addressed private administration data. The [third](#review-treatment-3)
addressed persistent locks. [T09](#implementation-8) and the conflict
checks addressed pending merges and nested registrations. Each retained
a path where a removal restriction could suppress unrelated safe reads.
The gitlink examples reproduce that same failure in the index and tree.
The detached case additionally requires positive operation identification.

Section 7.5 of the implementation workflow and the debugging architecture
gate stopped automatic repair until the maintainer confirmed independent
file discovery. [Round 6](#review-treatment-6) reassessed all nine
checks and the maintenance item.

<a id="implementation-9"></a>

## Implementation 9 — Preserve the file list

Following the [fifth review](#review-treatment-5), the maintainer
confirmed [independent file discovery](requirements.md#dec-001--give-the-agent-and-the-helper-distinct-responsibilities)
and requested a simple repair and continued verification. T08–T12 retain
their original scope. The examples added to E2, F1, F2 and G2 make the
fifth review's checks explicit. Earlier results still identify the
versions on which they were obtained.

### Repairs after the inventory decision

- **F-001 and M-001.** The open stream could still refer to the approved
  bytes while a different file occupied its path. Two failing examples
  reproduced this for the last ledger read and direct proof removal. The
  helper now compares the path again after reading. It preserves the new
  file and restores earlier proof entries on failure. Authenticated handoff
  records release first. Manual release rejects active work and changes
  the state only for a hold with remaining evidence. All 35 targeted
  checks passed. Independent writes after the last check cannot be made
  atomic with unlink.
- **F-002.** The restored-ref fixture first accepted the original delivery.
  Registration discovery now connects the present checkout and original
  registration names to their live branches, including possible suffixes.
  A conflicting registration blocks both inventory paths even when the
  original ref has returned. All twelve targeted cases passed.
- **F-003 and F-004.** Four initial failures covered tracked submodules,
  a real bisect and rebase and a locked index. File discovery now precedes
  classification. When classification fails, the row keeps the known
  names and reason without an action. The inspector identifies the original
  branch of a paused operation in its own registration and compares against
  the actual checkout tip. Submodule entries in the index and committed
  tree have their own list. Eight checks passed. A separate failing check
  exposed traversal inside a populated submodule. The walk now stops at
  the nested repository boundary. Four further checks passed, including
  ignored bare storage and an enclosing checkout.
- **F-005.** Six of seven new checks first failed. A possible anonymous
  rewrite now triggers offline assessment instead of a literal veto. Git
  resolves the effective address. True direct readers remain protected.
  All 27 selected cases passed. A failing host check then verified the
  revised inventory guidance after the maintained command was updated.

### Verification after the fifth review

The command renderer, both-host installation, maintainer check and
distribution check passed. Installed helper pairs are byte-identical.
The new local wheel and source archive built. Each suite ran once in
the integrated check. The [four-worker matching selection](#implementation-6)
covered the six affected modules. Five workers ran the remaining tests
apart from the same twelve serial checks.

The matched run passed all 1,374 cases in 1,203.04 seconds with no skips.
Every previous case remained. Fourteen were added. The run was 65.6%
shorter than the [repeated base](#revised-verification). Across workers
the Git, runtime, workflow, installer, publication, merge-policy and
delivery groups respectively took 1,399.0, 757.6, 60.2, 1,668.3, 354.2,
206.2 and 253.5 cumulative seconds. The total was 4,699.0 seconds.
The 579 common controls took 1,608.76 seconds including 335.02 for
the 42 index cases. Child CPU time totaled 1,490.20 seconds. The two
measurements immediately before this repair remain separately identified.

The other groups passed 3,146 and 12 cases. All 4,532 applicable tests
passed without retries. The same 102 conditional skips remained. The
three earlier timeouts passed under their original limits. Native Linux,
Windows and PowerShell execution remains outside the local evidence.

<a id="review-treatment-6"></a>

## Treatment of [round 6](review-code.md#review-round-6)

The [fifth review](#review-treatment-5) led to [implementation 9](#implementation-9).
All 127 focused checks passed on the independent copy. Further probes
exercised file observations and late changes to delivery and dependencies.

### Disposition of incoming checks

- FU-3-6, FU-4-6 and FU-5-2 passed. Both original Git registration names
  survived a rename, move and recreation of a delivered ref. Neither
  previous approval could remove the cache.
- FU-5-1 passed for payload and proof replacement. FU-5-3 and FU-5-4
  passed for gitlink states and positively identified detached operations.
- **M-001 from round 5 was applied and verified.** Authenticated finish
  records the state. Only explicit release of retained work with evidence
  needs the remaining manual update. The independent retry checks passed.
- FU-2-6, FU-4-7 and FU-5-5 remain open for the cases below. The new
  checks FU-6-1 through FU-6-3 follow the findings in order.

### Independently reproduced findings

1. **F-001, P1.** A local Git pointer outside the selected checkout
   addressed the surviving primary during verification. After changing
   only that pointer to the selected registration, Git resolved the
   new target. Both an anonymous rewrite and a file-based definition
   retained the old approval and removed the needed registration. A
   named remote rejected the change. The previous fix distinguished
   a literal address from a rewritten address. This defect concerns
   which effective inputs the existing observation records.
2. **F-002, P2.** A single untracked file without read permission or a
   FIFO hid the other names. The checkout stayed intact. Earlier fixes
   addressed successful walks followed by Git refusal or classification.
   Here the walk itself stopped when reading one entry. The new content
   read for untracked files made this fail before classification began.
   The already confirmed independent inventory rule applies to this
   earlier step too. Preserve names on both sides of the failure.
3. **F-003, P2.** A root-only test repository could not demonstrate a
   rewind. In a real squash fixture the primary was rewound while the
   helper checked other readers. The feature became one commit ahead,
   yet branch deletion succeeded. Adding a checkout or replacing the
   record during this check also bypassed the initial observations.
   The two shorter actions lack the last renewal performed before
   retiring an actual worktree. All probes used disposable repositories.

<a id="implementation-10"></a>

### Implementation 10 — File discovery and final approval checks

The selected worktree resumed from [round 6](review-code.md#review-round-6).
The three regressions reproduced before the repair. No command options or
new approval steps were added.

- **F-001**. The dependency snapshot includes local Git pointers reached
  through a file-based definition or a matching anonymous rewrite. Git
  resolves file-based definitions offline. For anonymous addresses the
  helper observes candidates and leaves precedence to Git. Fetch and push
  rules differ. A push-only control caught an initial attempt to use a
  temporary remote that the installed Git could not query.
- **F-002**. Checkout discovery continues after a file read fails or an
  entry is a special file. A directory enumeration or metadata error
  preserves observed names and marks the inventory incomplete. The
  helper withholds removal and avoids classifying an incomplete tree.
- **F-003**. Branch and record removal now use the final check already
  required for checkout retirement. This covers registrations, references,
  delivery tips, readers, branch storage and the identity and content of
  an obsolete record. A disposable squash fixture retained its branch
  both after a default branch rewind and after a new checkout appeared.

The focused run passed 15 tests. On the first broader run, source changes
during verification left the installer comparing different helper versions.
45 workflow tests failed, along with the push-only control. After regeneration
and a clean rebuild, the unchanged checkout passed all 46 by exact test ID.
The wheel and source archive built. The two installed helper files match
the source byte for byte. Maintainer and distribution checks, Ruff lint
and format checks and Git whitespace validation passed.

On macOS with Python 3.11, the two serial reliability modules passed 12
tests in 32.53 seconds. The remaining five-worker work-stealing run passed
4,528 tests in 852.60 seconds, with 102 conditional skips. This is a full
verification run. It does not replace the four-worker matched comparison
in [implementation 9](#implementation-9). Native Windows, Linux and
PowerShell results remain unavailable locally.

<a id="review-treatment-7"></a>

## Treatment of [round 7](review-code.md#review-round-7)

Independent coordinator probes reproduced the three issues. After the
first reader scan, a new checkout or default rewind blocked deletion.
During the final reader scan a rewind left the branch one commit ahead,
yet it was deleted. An implicit Git directory suffix left approval
unchanged after a pointer change. A simulated nested mount suppressed
readable siblings. These outcomes affect S3, S7, S11 and S13.

The platform interrupted the command reviewer. The incomplete result
cannot replace round 6 or close its six follow-ups. Keep the evidence
and re-establish command review before accepting delivery. Repeated
failures of safe file discovery also require reviewing the approach
before further automatic repair. No integration was performed.

The helper declined to bind this incomplete result. Its scope check
requires complete requirements coverage for a complete feature selection.
The selection was complete but specialist coverage was partial. The
interrupted round retains its original records and 1,180 KiB of allocated
verification work in the local review cache.

### Correction after round 7

The maintainer clarified [NEED-003](requirements.md#need-003--establish-delivery-from-the-actual-changes).
Withdraw F-001 from round 7 and the default-rewind part of F-003 from
round 6. The experiment changed the default branch only. The feature
version remained merged. A new checkout, a replaced record or a new
unmerged feature commit still requires independent protection.

[T13](tasks.md#revision-for-the-current-feature-version) replaces the old
two-tip test. Verify eligibility after a default branch change and
retention after an unmerged feature commit. The Git address and nested
boundary findings remain open. The archived attempt retains the
interpretation under which it was conducted.

<a id="implementation-11"></a>

### Implementation 11 — Merge history and independent file discovery

The maintainer confirmed [NEED-003](requirements.md#need-003--establish-delivery-from-the-actual-changes)
and retained DEC-003. The agent resolves complex Git dependencies offline.
Preserve only the affected items on uncertainty. No new merge ledger or
command option was introduced.

T13 separates merge evidence from the moving default tip. Ordinary
ancestry can show delivery. An assessment may carry earlier evidence
or the user's explicit confirmation when the current graph is insufficient.
The feature name and commit bind that evidence across components. New work
on the branch invalidates it. Local files and pending changes still need
separate checks. Both hosts explain this distinction.

The checkout walk now treats a nested mount as an opaque entry and
preserves its siblings without classifying an incomplete tree. Git resolves
a remote without a configured URL. The helper observes the optional Git
suffix and declines paths with ambiguous parent traversal. The agent
continues to verify the effective address and its use.

Four tests first exposed the two default branch assumptions, the omitted
Git suffix and the nested mount. The next 14 focused checks passed. The
38 delivery and instruction checks included complete component retirement
after a rollback. Both helpers match the maintained source. The wheel,
source archive, command distribution, maintainer generation, Ruff,
Markdown lint, whitespace and 21 translation structure checks passed.

On macOS the two serial modules passed 12 cases in 28.23 seconds.
The five-worker run passed 4,530, skipped 102 and failed two in 1,032.17
seconds. Both failures expected an unrelated default commit to block
approved removal. Updated those assertions for S3 and verified preservation
of the default branch changes. All 13 variants of the two affected tests
passed in 11.04 seconds. The full and repeat reports account for 4,544
passing cases and 102 skips. This was a targeted rerun after test-only
changes. The earlier matched timing comparison remains separate.

<a id="review-treatment-8"></a>

## Treatment of [round 8](review-code.md#review-round-8)

The revised merge rule passed independent review. The two remaining
round 7 findings passed targeted verification. All three reviewers
completed the fresh review. The coordinator reproduced F-001 using two
embedded Git repositories and a file named visible. A normal checkout
reported only one root in its reason. A locked checkout reported neither.
The index lock fallback retained both. Repeated incomplete discovery in
protected inventories triggers the repair guard. Keep FU-2-6, FU-4-7 and
FU-8-1 open until all known roots survive successful classification too.

<a id="implementation-12"></a>

### Implementation 12 — Independent repository roots

After [round 8](review-code.md#review-round-8) the maintainer confirmed
directly exposing all discovered independent roots. A test with two
repositories first failed because no field returned both. The helper now
returns the sorted roots in `repositories` before Git classifies files.
Both installed commands require reporting this list even when a checkout
is locked or in use. The test exercises ordinary, worktree lock, bisect
and unsafe index cases without moving or deleting the repositories.

All 43 focused checks passed. A fresh build and unchanged full suite passed
12 serial cases in 34.84 seconds and 4,533 parallel cases in 1,143.52
seconds. There were 102 conditional skips and no retries.

<a id="review-treatment-9"></a>

## Treatment of [round 9](review-code.md#review-round-9)

The original disclosure tests passed. Both reviewers identified a
different issue in the subsequent Git query. The ignored bare repository
test expected an internal HEAD in the parent checkout. Changing that
expectation first exposed 17 extra entries, including configuration and
sample hooks. A second failing test showed that a tracked path below an
opaque directory was reported as a missing outer file. No source was
removed in either case.

<a id="implementation-13"></a>

### Implementation 13 — Classify only the outer files

For a checkout with independent repositories, restrict both line-ending
and ignored-file queries to the observed outer files. Skip these queries
when that list is empty. Preserve the outer Git index comparison and avoid
inferring a working-file deletion beneath an independent root. Keep the
existing fallback to known names when classification cannot complete.

The 336 Git, delivery and instruction checks passed. Both archives built
and 18 packaging checks passed. See [round 10](review-code.md#review-round-10).

<a id="review-treatment-10"></a>

## Treatment of [round 10](review-code.md#review-round-10)

The named-root test passed but the filesystem specialist identified
a spelling issue. In a disposable macOS checkout the directory name
changed from archive to Archive. Both spellings still referred to the
same directory. The index retained archive/tracked, which appeared
incorrectly as an unstaged change. The new control reproduced this
outcome. On a case-sensitive volume a genuinely absent outer path must
still appear as deleted.

<a id="implementation-14"></a>

### Implementation 14 — Respect local directory identity

Compare the device and file identifiers of the observed roots against
the existing parents of missing index entries. Stop at the first
boundary or missing directory. Ordinary checkouts without embedded
repositories avoid this comparison. Both installed copies were refreshed.

All 354 affected and packaging checks passed. See
[round 11](review-code.md#review-round-11).

<a id="review-treatment-11"></a>

## Treatment of [round 11](review-code.md#review-round-11)

The alias fix passed its original control. Both reviewers traced a
separate false refusal during the parent check. When the outer directory
docs became an ordinary file and an unrelated repository existed at
vendor, Git reported a modified README, a deleted docs/a and an untracked
docs file. The helper retained names but lost those classifications.
The coordinator reproduced this result in a temporary checkout and
then in the regression test.

<a id="implementation-15"></a>

### Implementation 15 — Stop at a non-directory parent

Check the existing parent entries from the outside inward without
following links. An ordinary file already establishes the absence of
the indexed descendant. Stop there and keep classifying the other
changes. Independent root identities still take precedence over any
assumption that their hidden files are deleted. The replacement
test passed with the other 354 affected and packaging checks.

<a id="review-treatment-12"></a>

## Treatment of [round 12](review-code.md#review-round-12)

Both isolated reviewers verified FU-10-1 and FU-11-1. The incremental
review passed. The same selected evidence proceeded to complete review.

<a id="review-treatment-13"></a>

## Treatment of [round 13](review-code.md#review-round-13)

The complete review found that the direct-review test wrote a requirements
file even though its name suggested otherwise. The coordinator reproduced
the refusal with only product code. A new regression test failed on the
merged version. This affects both inventories and conflicts with S3 and
[direct reviews without workflow documents](../2026-1220-1054uv-feature-review-cache/requirements.md#need-002--clean-up-a-merged-feature-independently).
The unchanged pre-repair suite passed 12 serial checks in 41.83 seconds
and 4,535 parallel checks in 2,290.53 seconds. It skipped 102 cases.

<a id="implementation-16"></a>

### Implementation 16 — Recognize direct work in a verified workspace

A ready workspace record can establish the feature identity for a
descendant of its starting commit. Preserve the starting-point check.
This alternate identity evidence does not establish a merge. Ancestry
or an assessment for the exact version must still establish delivery.
The assistant carries the verified version across component retirement
while the workspace record remains available. The installed helper
copies and both commands were regenerated. The wheel and source archive
built. All 399 selected Git, cache, delivery, instruction and packaging
tests passed in 187.43 seconds. These include starting, unmerged, merged,
rolled back and explicitly confirmed states for a product-only commit.

<a id="review-treatment-14"></a>

## Treatment of [round 14](review-code.md#review-round-14)

The primary reviewer identified a remaining order dependency. The
coordinator reproduced it by removing the worktree, branch and record
before the cache. The cache still existed but offered no operation even
with the same confirmed version. FU-13-1 remained open.

<a id="implementation-17"></a>

### Implementation 17 — Retain a confirmed version across both orders

After retirement, a missing workspace record no longer invalidates an
exact assessment for the remaining cache. The check still requires an
absent branch and checkout. A live branch still needs identity evidence.
The test exercises both orders using independent scopes and also checks
that no operation is offered without proof after record removal.

<a id="review-treatment-15"></a>

## Treatment of [round 15](review-code.md#review-round-15)

Both reviewers verified FU-13-1, including the cache-last order from
[round 14](#review-treatment-14). The two independent scopes returned
only their own inventories, so the test reads only the selected keys.
Both parameter cases passed. The four-worker run passed 396 cases in
148.55 seconds. Four package checks needed the archive location and
passed separately in 4.98 seconds with the new wheel and source archive.
The complete review follows on this same implementation.

<a id="review-treatment-16"></a>

## Treatment of [round 16](review-code.md#review-round-16)

The complete review passed on the same version as the
[incremental review](#review-treatment-15). No finding, maintenance
suggestion or scenario decision remains open. The corrected disclosure
and classification cases from [round 8](#review-treatment-8) through
[round 12](#review-treatment-12) remain covered. The two direct delivery
repairs from [round 13](#review-treatment-13) and
[round 14](#review-treatment-14) complete T13.

### Final evidence and limits

- I1. The ordinary merge test preserves eligibility across a revert and
  uses exact confirmation after a rewind. The squash fixture checks
  stable approval across an advance and rewind. The rebase test requires
  disclosure of recovery commits before removing each component.
- I2. A new feature commit invalidates the earlier assessment and both
  inventory approvals. The starting-point and unmerged controls remain
  protected even in a workspace without workflow files.
- I3. A confirmed version can outlive its workspace record. An absent
  branch alone still cannot prove delivery. Both orders require separate
  deletion authorization. No merge ledger was added.
- The [last full run](#review-treatment-13) preceded the direct review
  changes. The final selection covered Git, delivery, feature review
  cache, command selection and packaging. Both installed helpers matched
  the source. Wheel and source builds, Ruff, whitespace, distribution,
  maintainer generation, Markdown and 21 translation structure checks
  passed. Native Linux, Windows and PowerShell runs were unavailable.
- The [matched timing](#verification-after-the-fifth-review) measures an
  earlier build on this machine. Its 65.6% reduction applies only to
  the matched selection. Later fixes were verified for behavior without
  repeating the timing comparison.
- Both records link every review to its treatment. The interrupted
  attempt remains historical. The final evidence comparison excludes
  only these two process records. This delivery makes no Git commit
  and does not authorize cleanup of any user's project.

## Post-review commit verification

The product commit `4d82791` includes one mechanical correction after
[round 16](#review-treatment-16). In `configured_inputs`, mypy detected
that the string variable for a symbolic ref was reused for a transport
path. The path binding and its sole use now use `transport`. The original
review fingerprint predates this rename and regeneration of the two
installed helpers and their manifest. The Git queries are unchanged.

The review-context timeout passed in isolation under the original limit.
The product commit then passed the hooks with three pytest workers.
The hook report recorded zero failures, zero errors and 106 skips.
