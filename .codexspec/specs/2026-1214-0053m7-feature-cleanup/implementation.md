# Implementation record for feature cleanup

## Current status

**Code review PASS. Delivery complete.** [Round 15](review-code.md#round-15)
rechecked every selected file after the review standard changed. All nine
[tasks](tasks.md) and the 24 scenario variants have verification evidence.
The [combined checks](#event-28) and the independent suite each recorded
4,848 passing tests, 102 skips and 60 passing subtests. Native Windows and
PowerShell remain outside these local results.

The [review record](review-code.md) links each original finding to its treatment
and later review. [Event 29](#event-29) records acceptance.
[Event 30](#event-30) covers evidence integrity and retained copies.

The [requirements](requirements.md) require separate approval for manual
removal. These checks used disposable repositories. No user checkout, branch
or stored review result was deleted. No release was published.

## Initial implementation

<a id="implementation-1"></a>

### Implementation 1 — Review ownership and manual inspection

The [design](design.md) assigns disposal of round copies to the verified handoff.
Manual removal requires a separate observation and authorization. All destructive
examples use isolated data.

**T01.** Six standalone fixture tests passed after reproducing the missing
runtime. Two linked checkouts received distinct private work areas. Replays,
swapped tokens, missing handoffs, redirected paths, replaced directories and
shared control files preserved the protected data. The verified owner released
only its own copy. A nested link's destination and independent evidence survived.

**T02.** The first read-only inventory failed on the missing operation. All
14 cache tests passed after adding scoped observations and per-item checks.
The cases cover legacy clones, unknown owners, unresolved consumers, ledgers,
result-specific authorization, explicit holds and a failed release followed by a
changed snapshot and safe retry. Counts are logical file bytes.

**T03.** The initial inventory lacked Git support. Added separate worktree,
registration, branch and preparation-record checks. Adversarial fixtures
exposed a detached rebase claim and a false change on legitimate CRLF
checkouts. Both are now covered, alongside stale staged data, local-only
history after squash, redirected paths and bare primaries. The combined
27 cases passed after resolving the [fixture timeout](issues.md).

**T04.** The first named remote query reproduced the missing operation. All
six remote cases passed against temporary local bare repositories. A simulated
move after the final check was rejected by Git's exact lease. The approved
deletion left the local branch, unrelated refs and local tags alone. Missing
objects, wrong endpoints, ambiguous ownership and absent consent blocked use.

<a id="implementation-2"></a>

### Implementation 2 — Host and distribution support

**T05.** Both required command sources first failed the lifetime and
authorization contracts. Seven workflow and routing tests then passed.
The mixed fixture preserved an ignored asset at an independently checked
destination and applied a staged commit and divergent integration with the
guarded runtime. The fixture's owner finished unrelated staging separately.
Deletion waited for a verified service redirection. A real merge conflict
kept both original tips and the working files.

**T06.** The first isolated initialization tests showed missing helpers
and unrecorded destinations. The shared catalog now covers 28 commands in
eight languages. Fresh single-host and dual-host installs ran the helper
using only Python and Git. The two initially missing derived copies were
generated with the selected CLI. Initialization verified 108 managed files and
preserved the 687 checked records, configuration and marketplace inputs. The
installer, template and translation rerun passed.

**T07.** The previous gates rejected the pending helper and compared the
published selection to unreleased commands. Separate checks now validate the
published tag, the offline selection and the upcoming installation. The
targeted 13 cases passed, followed by 302 passes and one skip with a fresh
wheel and sdist. A changed menu requires full CI. The active marketplace file
and release versions are unchanged.

**T08.** Six English documents and their 42 translations now cover the new
command, continued feature retention and handoff conditions. The language
review also restored existing scan and review archive instructions. All 42
translation checks passed. The strict eight-language build passed, and 4,360
local links on 40 generated pages resolved, including 4,320 fragment links.
The documentation and workflow test selection recorded 131 passes and five
skips. A [heading regression](issues.md) was fixed at the source. Regeneration
preserved all 687 protected inputs and the 108 managed outputs matched. The
release procedure still updates the public selection only after tagging.
The local profile convention records that evidence in a separate commit.

<a id="implementation-3"></a>

### Implementation 3 — Safety and verification

The [verification issues](issues.md) led to more checks for shared evidence,
locks, replacement paths, private Git data, ancestry and installation collisions.
After source regeneration, the two installed helpers matched the maintained
module. `codexspec init . --force --ai both` preserved 689 protected inputs,
including feature and profile records. All 108 managed outputs were consistent.

**Scenario coverage.** Each of the 24 examples in the nine tasks maps to a
passing test with an outcome assertion. The test names in
`tests/test_cleanup_{runtime,git,workflow}.py`, `tests/test_ci_policy.py`
and `tests/test_release.py` identify the scenarios. The mixed case includes
independent file checks, preservation of unrelated staging, integration and
reinspection. Command contracts check the assistant's instructions. They do
not simulate a human deciding which files have value.

**Live fixtures.** A child process held a worktree as its working directory
and kept `README.md` open. The test used `lsof` on that process. Changing just
the configuration, then moving just the working directory, both left a live
dependency. Only after reopening the file at its new location did the test
confirm the dependency was gone. The selected worktree was removed. The
service continued reading and the branch and preparation record survived.

Eight simultaneous reservations and handoffs succeeded. In a separate
13-round exercise, each mirror held 4 MiB. Peak additional logical size was
4,194,814 bytes. The sum of the round sizes before removal was 54,532,582
bytes. After each release the live sibling and separate evidence remained.
All 13 evidence files were verified. These are logical directory measurements.

**Verification before review.** The second `python -m tests.run_pytest -n 2`
run used the verified local wheel and source distribution. It recorded 3,133
passes, 102 skips and 60 passing subtests. All 69 tests in the three cleanup
modules passed, as did all three previously failing cases. The non-ignored
changes had identical hashes before and after the run. Statement coverage
was 82.79% across the package. Most portable invocations deliberately disable
site initialization. A separate standard-library line trace retained
`-I -S` and verified identical helper bytes for 160 child calls across all
five actions. All 69 tests passed again. Combining the executed statement
lines with the parent report gives 790 of 835 for the helper (94.61%).

Both Ruff versions passed lint and formatting checks. Project mypy, Bandit,
Markdown lint, `git diff --check`, `internal.maintainer_doc_skills --check`,
distribution validation, the strict documentation build and the offline
package checks passed. An additional stricter type check found the same
nine diagnostics in six modules on the starting commit and the selected
checkout. No new diagnostics appeared. The new module passed separately.

Verification ran on macOS with Python 3.11 and Apple Git 2.39.5. The skips
include unavailable PowerShell, platform and filesystem cases. Windows
behavior was exercised through isolated simulations. Remote operations
used local bare repositories. No actual project was cleaned or published.

## Review and repairs

Counts in each event describe that round. The [review index](review-code.md)
links the original findings to the later reviews that closed them.

<a id="event-1"></a>

### Event 1 — First complete review

[Round 1](review-code.md#round-1) failed with five P1, twelve P2 and
three P3 findings. The gate validated both structured results and retained
20 neutral follow-up obligations plus three separate maintenance suggestions.
The suite passed on the reviewed code but missed these cases. The review
used separate checks and temporary repositories. The treatments below were independently
verified by the implementer and passed the [combined checks](#event-2).

After all review consumers exited, the caller verified the report, results,
ledger, receipts and source identity. The normal release operation reduced
this round's directory from 378,190,744 logical bytes to zero. The directory
was absent and all 63 independent evidence files still matched their digests.

<a id="r1-integration"></a>

#### Integration and commit preparation

Round 1 · [F-001](review-code.md#r1-f-001), [F-016](review-code.md#r1-f-016).

An ignored file at an incoming tracked path survived neither default merge.
With Git 2.39.5 the ignore guard alone protected only the fast-forward.
The command now compares actual files and write targets in both receiving
checkouts, stops on ambiguity, requires a disposition for collisions and
adds the Git guard. A separate fixture proved that the staged helper strips
original-history environment settings. A replacement commit then hid real
tree changes from analysis. The integration instructions now require stopping
on unresolved replacements or grafts before any staging, commit or merge.

All three new checks failed at the missing instructions. Seven tests selected
by `-k s9` then passed. Both real merges kept the verified independent copy
after a separately approved transfer. The history check verifies the command
contract. The shared commit helper and its manual merge policy are unchanged.

<a id="r1-storage"></a>

#### Review storage and recovery

Round 1 · [F-002](review-code.md#r1-f-002), [F-003](review-code.md#r1-f-003), [F-004](review-code.md#r1-f-004), [F-008](review-code.md#r1-f-008), [F-009](review-code.md#r1-f-009).

The first twelve checks reproduced unguarded store boundaries, private test
pipes blocking release, lost clone and result identity, ambiguous ledger
completion and missing absolute feature paths. The store checks mounts before
accessing the lock or records. Private round measurements use metadata for
pipes and sockets without opening them. Other resources retain their
special-file restrictions. Feature resolution accepts verified checkout
paths and native relative spec paths. The producing workflow now signals the
end of all use after delivery. Pending maintenance and incomplete or uncertain
records continue to protect referenced results.

Keeping discovery files until after payload removal passed those twelve
checks. Three additional failures exposed a smaller window during removal of
the last control entries. The helper now restores only the identity entries
it just removed in the same directory, with exclusive creation on failure.
It never restores the deleted payload. A retry requires fresh inspection,
a new snapshot on change and explicit result authorization. Unrecoverable
identity loss still protects unknown remnants.

The combined runtime and workflow selection passed 55 tests. Fault injection
covered occupied payloads, final metadata and the private directory. The Linux
mount table and busy resources were simulated. No mount privileges were used.

<a id="r1-install"></a>

#### Installation and distribution

Round 1 · [F-005](review-code.md#r1-f-005), [F-006](review-code.md#r1-f-006), [F-018](review-code.md#r1-f-018), [F-019](review-code.md#r1-f-019), [F-020](review-code.md#r1-f-020).

The direct installer and Claude adapter wrote the helper before checking
the overwrite policy. Legacy discovery could also move a non-command into
that destination after preflight. Both paths now reject unsafe targets
before migration or other writes and restrict migration to Markdown commands.
The upgrade planner previously accepted a clean, tracked custom file as
managed. Initialization and upgrades now share the ownership check for the
two helpers and the two newly introduced command entries. Existing recorded
upgrades and matching content remain supported. Parent components are
normalized only after checking the traversed directories for redirection.

Eleven new cases first failed on unsafe writes, unowned entries or incomplete
installation. The same cases passed after the repair. Regeneration preserved
692 inputs and verified all 108 managed files. Before synchronization the
offline release check correctly stopped at the stale bundled helper. After
synchronization it reproduced the faulty acceptance of 28 paths in place of
29. Rejecting embedded line breaks preserves the published LF digest and
makes the entry boundaries unambiguous. The installer, release, retirement,
guidance and workflow selection then passed 164 tests. Publication remained
out of scope.

<a id="r1-remote"></a>

#### Remote identity and side effects

Round 1 · [F-007](review-code.md#r1-f-007), [F-010](review-code.md#r1-f-010), [F-015](review-code.md#r1-f-015).

Repository and worktree configuration could select an executable transport
before approval. Intercepted calls demonstrated that SSH, askpass, proxy
and credential-helper settings reached that boundary. Effective local
program settings now stop observation before transport. These tests never
opened a real connection.

Local bare repositories proved that a leased deletion could follow a symbolic
tracking ref and remove another branch. Another fixture changed the local
repository behind an unchanged outer directory and equal tips. The command
now rejects symbolic tracking relationships and rechecks the mapped ref,
endpoint and actual Git directory. The endpoint checks cover paths and file
URIs with spaces. The tests first failed on the affected paths. All 17
remote cases then passed, including normal leased deletion, stale authority
and a concurrent change rejected by Git.

Three more failures involved two distinct uses of HEAD. A local worktree
could use the remote-tracking ref directly as its HEAD. Also, a clone
could advertise its own tracking HEAD alongside its actual default.
The helper checks every registration before changing the tracking ref
and considers only the advertised HEAD and branch namespace for remote
ancestry. Both endpoint variants, the dependent worktree and the ordinary
leased deletion then passed together.

<a id="r1-worktrees"></a>

#### Worktree observations

Round 1 · [F-011](review-code.md#r1-f-011), [F-012](review-code.md#r1-f-012), [F-013](review-code.md#r1-f-013), [F-014](review-code.md#r1-f-014), [F-017](review-code.md#r1-f-017).

The local default lookup lost a pruned tracking target and used main
instead of trunk. Two inspections also changed the timestamp of each shared
index, including in a missing checkout. The helper now reads the symbolic
default directly and stops before Git reads a possible split index.
Unmeasured protected directories report unknown usage. A verified branch
reference alone still accounts for zero directory bytes.

The checkout comparison now uses the effective text conversion policy,
including core.eol for text and automatic text attributes. A symlink
materialized as a plain file under core.symlinks=false is compared against
its literal target bytes. The seven new tests failed on the original cases.
The 25 local Git cases then passed. Hidden byte edits remained visible,
the default stayed trunk after pruning and both index snapshots remained
unchanged.

<a id="r1-maintenance"></a>

#### Documentation and test maintenance

Round 1 · [M-001](review-code.md#r1-m-001), [M-002](review-code.md#r1-m-002), [M-003](review-code.md#r1-m-003).

The enabled maintenance review confirmed that eight command guides each
included two copies of the cleanup overview outside its own entry. All
eight now keep that overview and the examples together in the dedicated
section. The original headings, options, authorization and retention
rules are intact. The seven translations match the revised English source.

The previous test could find the right keywords outside the required
handoff. It now compares the two lifetime sections and checks reservation,
consumer exit, evidence preservation, independent delivery, retention and
release in order. It also checks each mode's procedure. A separate comparison
of both installed helpers detected the pending runtime changes before
regeneration. The three focused tests passed after installation with the
updated sources. All 108 managed files matched and 692 protected inputs
retained their original contents.

<a id="event-2"></a>

### Event 2 — Verification after first-round repairs

The [first-round treatments](#event-1) were tested together against the
[reported issues](review-code.md#round-1). With the new local wheel and
source distribution, `python -m tests.run_pytest -n 0 --ff` recorded 3,181 passes,
102 skips and 60 passing subtests. Both initial installation checks, the language check
and all five [resolver methods affected by timeouts](issues.md) passed.
All 117 cleanup cases passed. The scenario check traced the 24 variants
to assertions in 89 distinct passing test functions. The source and record
hashes matched before and after the suite.

Package statement coverage was 83.63%. The separate `-I -S` trace ran the
117 cleanup cases and observed 235 calls across all five actions on the
same helper bytes. In combination with the package run, 916 of 962 helper
statements ran (95.22%). The service and 13-round exercises reproduced
the [earlier outcomes](#implementation-3), including the surviving live
sibling and independent evidence.

Both Ruff versions, project mypy, Bandit, Markdown lint, whitespace,
maintainer skills, distribution and package checks passed. The optional
stricter type comparison still found only the nine existing diagnostics.
The strict site build passed in eight languages. All 4,344 local links on
40 affected pages resolved, including 4,304 fragment links. All 42 translation
pairs were checked again after the documentation changes.

<a id="event-3"></a>

### Event 3 — Incremental verification and follow-up

[Round 2](review-code.md#round-2) returned **FAIL** for the incremental review.

The 33 changed entries required another check of all five partitions. Independent checks confirmed the file changes, reference changes and loss of evidence in disposable fixtures. The HTTP test intercepted Git before any network request. Twelve previous obligations closed. Eight remained open and twelve were added, including G-001. The three previous maintenance changes were verified separately.

The original isolated run and two retries exceeded the 30-second installed-script limit on two, one and two cases respectively. All 3,283 test identities matched the green [implementation baseline](#event-2), with the same other outcomes. These timeouts blocked acceptance. [Round 3](review-code.md#round-3) later verified the same deadlines.

All reviewers and verification processes finished. The release token for round `26e731fa8e87f00f27705f76e873ae62` was lost during a coordinator interruption. Retain its private area under the repository's review store. Two measurements counted 385,021,721 regular-file bytes. Evidence is independent of that area. No removal was attempted.

<a id="install-ownership-2"></a>

#### Installation and language updates

Round 2 · [F-001](review-code.md#r2-f-001), [F-002](review-code.md#r2-f-002), [F-011](review-code.md#r2-f-011).

**Confirmed and repaired.** Both the discovery filter and the migration API
used the legacy name transformation. A custom Markdown command was moved into
the installation target before the template writer replaced it. The new name
is excluded in both paths, including mixed case and repeated prefixes.

A recorded path alone also allowed initialization to overwrite the shared
helper before a command prompt. Non-forced updates now compare the helper
with its recorded digest before any write. Changing the interaction language
checks whether the cleanup command belongs to this installation. Earlier
custom commands keep their descriptions, argument hints and bodies.

Seven cases failed before these changes. All eight cases passed afterward,
including the installed-command translation control. The initialization
checks cover Claude, Codex, both together and explicit regeneration.

<a id="evidence-lifetime-2"></a>

#### Proof files and active reviewers

Round 2 · [F-003](review-code.md#r2-f-003), [F-004](review-code.md#r2-f-004).

**Confirmed and repaired.** A restoration limit was enforced only after
payload removal. The inventory and final preflight now check proof files
before touching logs or other data. A report, clone configuration or clone
HEAD over 32 MiB prevents the operation and leaves the payload intact.

On this volume, `Rounds` and `rounds` denoted one directory. The writer
reserved it successfully, but directory enumeration missed its active user.
The reader now compares actual directory identities, including when applying
an earlier grant. All four new cases failed initially. They and the four
related retry, active-use and concurrent reservation checks then passed.

<a id="transport-observation-2"></a>

#### Read-only transport settings

Round 2 · [F-005](review-code.md#r2-f-005).

**Confirmed and repaired.** Git can save HTTP cookies while only querying
references. The helper checks ordinary and URL-specific settings, including
inherited configuration, and blocks HTTPS when persistence is enabled.
All three new offline checks initially reached the interception point. They
now stop beforehand. No request or real cookie update was needed.

<a id="reference-destinations-2"></a>

#### Reference storage and deletion targets

Round 2 · [F-006](review-code.md#r2-f-006), [F-008](review-code.md#r2-f-008), [F-009](review-code.md#r2-f-009).

**Confirmed and repaired.** The Git directory check stopped above the actual
ref and reflog locations. A matching commit could survive a storage swap.
Approval now covers the real parent directories, packed store, loose ref and
reflog for local branches, client tracking updates and local receivers.

Git protocol v0 also advertised an alias as a direct commit. An exact lease
then matched the wrong destination. A local receiver now proves the actual
ref directly. Network observations require evidence that symbolic references
were requested under a negotiated protocol supporting them. Only captured
negotiation evidence is used, without logging the packet stream.

The direct removal, replacement, tracking and alias fixtures initially
reproduced unintended changes or grants. The existing client ref guard
already stopped one redirected path. The new network test rejected
insufficient protocol evidence after initially accepting it. The positive
network control simulated negotiation offline. The 22 passing Git cases
also exercised real leased deletion in a local bare repository and a tip
change between observation and mutation.

<a id="default-destination-2"></a>

#### Default branch ancestry

Round 2 · [F-007](review-code.md#r2-f-007).

**Confirmed and repaired.** Both new cases initially classified a feature
against an intermediate branch. Following the remote-tracking HEAD chain
through its final target selects the correct local default, even with a
pruned tracking ref. Both cases now list the missing commit and require
separate discard authority. A cyclic chain failed Git resolution in an
independent temporary repository.

<a id="upgrade-decision-2"></a>

#### Previous-caller upgrade decision

Round 2 · [F-010](review-code.md#r2-f-010).

**Confirmed behavior, clarified requirement.** The published caller used
its own Git checks and replaced a clean, tracked file under the new tool
name. The user chose to preserve the one-step upgrade after reviewing this
concrete example. [DEC-003](requirements.md) limits this exception to the
previous caller at the four named installation paths. The current planner,
initialization and cleanup keep their ownership protections.

A protocol 1 compatibility fixture used the current both-host render. It
preserved a separate custom command, blocked an edited tool, upgraded the
four committed extensions and left the original contents accessible in Git.
The current planner rejected the same unowned paths before writing.
The eight CLI references explain the exception and recovery. [Round 3](review-code.md#round-3)
verified both incoming upgrade obligations against DEC-003.

<a id="guide-maintenance-2"></a>

#### Maintainer reference

Round 2 · [M-001](review-code.md#r2-m-001).

**Applied under automatic maintenance.** The two tables each listed 26
distributed commands, omitting different entries. The implementation status
section now links to the single complete public list and the separate internal
tools. A comparison against template stems established 28 unique public names.
This documentation change leaves the installed entrypoints unchanged.

<a id="event-4"></a>

### Event 4 — Verification after second-round repairs

The [second-round treatments](#event-3) and the
[previous-caller decision](#upgrade-decision-2) were checked together.
The two installed resolver invocations passed separately with their original
deadlines. The serial run of `python -m tests.run_pytest -n 0 --ff` used the
local wheel and source distribution. It recorded 3,210 passes, 102 skips
and 60 passing subtests. It retained all earlier test identities and
added 29 regression cases. The 24 variants in [tasks.md](tasks.md)
map to assertions in 102 distinct passing functions. All 146 cleanup
cases passed. Source and record hashes matched across the suite.
The previous run stopped at 69% during a host restart and produced no
final report. The rerun kept the same sources, archives, assertions and
timeouts. All 102 skipped test identities and reasons matched the preceding
green suite, including 92 PowerShell cases. No cleanup case was skipped.

Package statement coverage reached 83.75%. A separate run of
the same 146 cleanup cases traced 269 isolated helper invocations
across all five actions. Combined helper coverage was 973 of 1,017
statements (95.67%). Git service and network behavior was exercised
in local fixtures or at intercepted boundaries. Native Windows and live
network execution remain outside this local evidence.

The final type check used explicit overloads for the required root and
optional descendants. The archived second report uses a Markdown fence to
preserve the original source path punctuation. Both Ruff versions, project
mypy, Bandit, Markdown lint, whitespace, maintainer, distribution and package
checks passed. The stricter source comparison matched the same nine
diagnostics on the base. Both host installations matched all 108 managed
files while retaining 693 protected inputs. The eight upgrade notes preserve
the command and paths. A strict site build and inspection of 48 pages
resolved 4,596 local links, including 4,556 fragment links.

<a id="event-5"></a>

### Event 5 — Third review and repairs

[Round 3](review-code.md#round-3) returned **FAIL** for the incremental review.

The review repeated all five partitions after the [combined verification](#event-4).
The Codex installation refresh initially exceeded its 30-second resolver deadline.
A serial rerun of both complete resolver modules met the same deadlines, including
fresh installation and refresh. The disjoint checks matched all 3,312 prior
test identities and outcomes. This closes the timing gap from
[round 2](review-code.md#round-2). It does not validate Windows text handling.

Sixteen incoming obligations were verified. Four remained open alongside thirteen
new findings. The remaining cases concern historical proof recovery and ledger
references from [review storage](#r1-storage), tracking dependencies from
[remote operations](#r1-remote) and local newline edits from
[installation](#install-ownership-2). The earlier [inventory correction](#guide-maintenance-2)
was independently verified. The new maintenance suggestion concerns proof ordering.

<a id="helper-edits-3"></a>

#### Local edits during normal initialization

Round 3 · [F-001](review-code.md#r3-f-001).

**Confirmed and repaired.** A normalized inventory digest established the
previous content but could not prove a Git-visible line ending edit absent.
Five cases reproduced an early installation write with text conversion
disabled. The control used a fresh Git checkout under `text eol=crlf`.
Non-forced refresh of differing recorded helper bytes in a checkout now
uses the existing index, blob and conversion checks before installation.
The shared and Claude plugin copies have the same protection. Explicit
regeneration and the previous-caller exception in DEC-003 are unchanged.

The focused installation and portability run passed all 15 cases, including
the five refusals, the allowed conversion, the edited-content controls and
the one-step previous-caller upgrade. A refusal preserves metadata, helper
bytes and a sentinel in another installation path.

<a id="ref-dependencies-3"></a>

#### Bare and linked checkout dependencies

Round 3 · [F-002](review-code.md#r3-f-002), [F-003](review-code.md#r3-f-003), [F-004](review-code.md#r3-f-004), [F-005](review-code.md#r3-f-005).

**Confirmed and repaired together.** A primary bare checkout contributes
no branch field to the registration list. Each linked checkout also has a
private namespace omitted by the other checkouts' reference listings.
A differently spelled symbolic target could name the same loose file.
The former approval therefore survived a new dependency in all three
repositories involved in local removal or a named push.

The helper inspects HEAD and symbolic targets in the primary and each
verified linked Git directory. Loose reference comparisons include physical
identity. Detached rebase and bisect users are checked in the affected
repository too. The checks run at inventory and on fresh observation before
execution, including tracking and locally accessible receiving refs.

Both bare invocation modes and the nine combinations of dependency and
location reproduced removal before the repair. All eleven now invalidate
the old approval and keep the dependent user resolvable. The 25-case
selection also covered default branches, aliases, separate component
removal and a successful leased deletion against a private local remote.

<a id="record-remnants-3"></a>

#### Preparation evidence for ambiguous branches

Round 3 · [F-006](review-code.md#r3-f-006).

**Confirmed and repaired.** Git's reference list omitted a dangling
symbolic branch. On the selected volume a differently spelled loose ref
also lacked an exact listing key. Both cases let a stale grant remove the
preparation record. Record removal now checks the storage and lock state,
the loose path, symbolic identity and users before treating the branch as
absent. Both regressions preserve the exact record and ref bytes. A truly
obsolete record still clears in the separate component workflow.

<a id="owner-write-3"></a>

#### Recoverable publication of round ownership

Round 3 · [F-007](review-code.md#r3-f-007).

**Confirmed and repaired.** Failing to publish ownership left temporary
data in the round namespace. A failed reservation without a usable owner
also made independent historical results appear busy. The writer now tracks
exclusive creations and unwinds unpublished files and empty directories
on failure. A retry retains the previous active record, private data and
token. An unexpected replacement stays in place and blocks handoff.

Four faults failed before the change. Reservation, marker creation, hold
and accepted handoff now recover. The replacement control also passes.
The joint lifecycle and ledger selection passed 18 cases.

<a id="cache-identity-3"></a>

#### Pending ledgers and repository boundaries

Round 3 · [F-008](review-code.md#r3-f-008), [F-009](review-code.md#r3-f-009).

**Confirmed and repaired.** A pending ledger could refer to a result
through a differently spelled path. Lookup now accepts the ASCII prefix
and digest in either case and compares the canonical fingerprint during
locked revalidation. Each of three path variants and a fingerprint variant
now invalidates a prior grant and preserves the result.

A differently spelled bare repository also bypassed a lexical cache check.
Cache selection checks actual existing ancestors in both directions and
compares Linux mount origins for aliases above the configured base. The
native bare alias and modeled mount into Git storage failed first. The
12 boundary cases then passed, including an independent mounted location
and checks before the first lock or reservation. Linux mount evidence
uses controlled mountinfo input on macOS.

<a id="proof-recovery-3"></a>

#### Consistent proof identity and retry

Round 3 · [F-010](review-code.md#r3-f-010).

**Confirmed and repaired.** Lookup could resolve an alternate file spelling
while the removal walk looked for a literal name. The recovery set now
uses the actual entries with verified file identities. It keeps them through
payload deletion, validates again before removal and restores those names
if the final proof is busy. Missing, ambiguous and redirected entries
remain protected.

Three equivalent report, configuration and object-directory spellings
failed before the repair. A fourth case interrupted final removal and
checked the original spelling, bytes and retry. All passed in the 26-case
selection covering release, interruptions, oversized controls and recovery.

<a id="proof-maintenance-3"></a>

#### Ordered proof requirements

Round 3 · [M-001](review-code.md#r3-m-001).

**Applied.** Previously, discovery, preflight and removal each described
part of the same proof layout. Ordered layouts now specify required files
and directories for each artifact. Historical discovery and preflight
independently call the same validation. Removal follows the declared order
and restoration reverses it. The 32 MiB file bound, ownership protocol and
refusal of unknown entries are unchanged. The oversized-proof tests use
the actual layout and still check that payload bytes survive refusal.

<a id="native-newlines-3"></a>

#### Portable newline fixtures and assertions

Round 3 · [F-011](review-code.md#r3-f-011), [F-012](review-code.md#r3-f-012), [F-013](review-code.md#r3-f-013).

**Confirmed and repaired.** Under simulated platform text writes, all three
legacy command names failed the new command comparison on 294 line endings.
The mixed workflow failed on its fixture's extra byte. A CRLF initial README
made a hidden edit test start without any actual change.

The command test now checks the emitted bytes against installation rendering
and the entire template with uniform LF or CRLF. The legacy command still
has an exact byte assertion. The workflow seeds binary LF content. The
hidden-edit test commits and verifies an LF blob before requesting a CRLF
checkout. Replaying the same simulated writes now passes for all three names,
the mixed workflow and both README seeds. The subsequent dependency checks
run in full. This is local simulation on macOS, not native Windows execution.

<a id="event-6"></a>

### Event 6 — Verification after third-round repairs

The [third review treatments](#event-5) were checked together. The
third private review round was removed after verified handoff. Its
directory usage went from 381,292,284 bytes to zero. Independent evidence
remained readable. The [second round](#event-3) remained protected after losing its handoff credentials.

The serial run of `python -m tests.run_pytest -n 0 --ff` with the verified
wheel and source distribution recorded 3,245 passes, 102 skips and
60 passing subtests. All earlier cases were present, with 35 new
regressions and controls. All 181 cleanup cases passed. The 24 scenario
variants in [tasks.md](tasks.md) map to explicit checks in 113 distinct
passing functions. The 121 working file hashes matched before and after.

Package statement coverage reached 84.01%. Tracing 322 isolated
helper invocations across the five actions in a separate run of the same
cleanup cases gave combined helper coverage of 1,068 of 1,110
statements (96.22%). Native filesystem tests ran on macOS. Windows text
writes and Linux mount origins used controlled simulations. Git remotes
used temporary local fixtures or intercepted calls.

Both Ruff versions, project mypy, Bandit, Markdown lint, whitespace,
maintainer, distribution and archive checks passed. The stricter source
comparison matched the nine existing diagnostics on the base. The two
host installations matched all 108 managed files and preserved 694 inputs.
Published menu metadata and the eight-language documentation were unchanged
from the [previous site and link checks](#event-4).

<a id="event-7"></a>

### Event 7 — Fourth review and repairs

[Round 4](review-code.md#round-4) returned **FAIL** for the incremental review.

The [combined checks](#event-6) were independently repeated in an
isolated copy. Every one of 3,347 test identities and outcomes matched.
All eleven additional probes completed offline. Eight of seventeen
incoming obligations were verified. Nine remained open alongside eleven
new findings. The prior [proof layout](#proof-maintenance-3) maintenance
item was independently verified.

The [newline checks](#helper-edits-3) and the earlier changed-content
checks pass. The new deletion and executable cases use separate branches
of the ownership check. The original tracking alias target and the
[private namespace cases](#ref-dependencies-3) also pass. Neither case
covers omitted root names, configured upstreams or a second direct name
sharing storage. The [publication check](#owner-write-3) now covers
replacement failure. The new interruption precedes rollback registration.
The [location checks](#cache-identity-3) still reject existing aliases.
A future missing ancestor has no file identity to compare.

These differences explain the continued obligations without discarding
earlier evidence. No previously repaired trigger was found to survive
two verified fixes. The shared causes require another search across
callers and independent regression checks.

<a id="custom-write-4"></a>

#### Custom command destinations

Round 4 · [F-011](review-code.md#r4-f-011).

**Confirmed and repaired.** The custom installer reached the new Markdown
command without the standard directory's path check. A forced install
overwrote an unrelated file through either a hard link or a symbolic
link. A dangling link created a file on an ordinary install. The guard
now checks the command and the helper before retirement or any output.
Both layouts rejected all three links and installed the complete command
set in regular directories. The independent file stayed unchanged.

<a id="init-dirty-4"></a>

#### Deleted files and mode changes during initialization

Round 4 · [F-001](review-code.md#r4-f-001), [F-003](review-code.md#r4-f-003).

**Confirmed and repaired.** A missing file in a checkout can be a local
deletion. The index and the cached diff together distinguish these cases
from a new destination, including an unborn branch. The checks run before
other writes for all four cleanup locations. Direct command and skill
installers use the same guard for non-forced copies.

Git's effective boolean and the owner's execute bit determine whether
a mode differs from the index. Both helper destinations use the same
preflight and preserve ordinary permissions across replacement.

Thirty of the first 36 cases in these two installation groups failed
before repair. All 36 then passed. An additional whole-directory test
found the new guard did not receive an explicit force request for an
absent Claude directory. Removing that installer change in isolation
restored the control. The corrected caller passes the flag through.
The resulting 71 installation cases passed, including that recovery,
the one-step older upgrade and a fresh checkout without a first commit.

<a id="direct-names-4"></a>

#### Distinct names sharing loose storage

Round 4 · [F-010](review-code.md#r4-f-010).

**Confirmed and repaired.** Direct ref enumeration can distinguish two
names that resolve through one loose file. The dependency check compares
candidate names against physical reference and reflog storage. This
protects the second name before either a local update or a named push.

All six combinations of role and object equality exposed an unsafe offer.
The first rerun found an incorrect test assumption about which value
`rev-parse` returns for the packed name. The fixture now records both
the actual lookup before approval and Git's independently enumerated
values. Both observations survive the refusal. On case-sensitive filesystems
with distinct names the other name must remain usable after removal.

<a id="users-4"></a>

#### Root symbolic users and configured upstreams

Round 4 · [F-007](review-code.md#r4-f-007), [F-008](review-code.md#r4-f-008).

**Confirmed and repaired.** Each verified Git directory contributes
root-level symbolic users and effective upstreams in addition to its
ordinary symbolic references. Git resolves symbolic chains. A worktree
with its own private symbolic root entry is protected from removal.

Local, client tracking and accessible receiving checks now reject a new
dependency and reject the previous approval. In the receiver, rewriting
branch configuration could already invalidate the first snapshot. A fresh
inspection previously authorized the same harmful deletion. Tests cover
both steps, worktree-only configuration, equivalent spelling, chained
root symbols and three independent upstream controls.

<a id="ref-reader-4"></a>

#### Shared reference reader

Round 4 · [M-001](review-code.md#r4-m-001).

**Verified and applied under the configured maintenance policy.** The
inventory and tracking checks duplicated their Git argument and field
decoding. Both now consume fresh rows from one parser. The dependency
check also consumes its upstream field. The inventory still validates
every object ID. The tracking check validates the selected target only.
No snapshot is cached across approvals.

<a id="advertised-4"></a>

#### Remote symbolic users outside branches

Round 4 · [F-009](review-code.md#r4-f-009).

**Confirmed and repaired.** The protocol check required v2 but restricted
the response to branches and HEAD. The helper now considers all advertised
symbolic users before retaining the branch and default information used
in the lease workflow. Local file transport exercised the network parsing
path with a real v2 advertisement. Dependent tags and notes blocked
deletion, the existing branch-alias control stayed protected, and an
independent direct tag survived a permitted deletion.

Eighteen of 23 new Git cases failed before repair. All 23 passed in
the 232-case combined Git, installation, command and retirement run.
No external provider was contacted.

<a id="cache-parent-4"></a>

#### Future workspace boundaries

Round 4 · [F-002](review-code.md#r4-f-002).

**Confirmed and repaired.** A cache path could create a missing worktree
parent through an equivalent spelling. The location check now compares
the closest existing ancestors and their remaining path components.
An existing sibling can establish case sensitivity without a probe write.
The original spelling and its equivalent were rejected before reservation.
An independent location supported inspection, creation and release.

<a id="identity-read-4"></a>

#### Failures just after exclusive creation

Round 4 · [F-004](review-code.md#r4-f-004).

**Confirmed and repaired.** Rollback registration followed the first
fallible path check. The helper now captures the identity immediately,
using an open file descriptor where supported. A single retry can supply
an identity for rollback after a transient failure. It cannot resume
publication. A changed object or nonempty foreign directory is retained.

Faults after directory, work area, marker and initial owner creation,
and during both handoff outcomes, previously left residue. All six cases
now permit retry and leave the independent result usable. Separate tests
cover an error on the first descriptor or directory identity read.

<a id="live-origin-4"></a>

#### Legacy origin access and registration identity

Round 4 · [F-005](review-code.md#r4-f-005), [F-006](review-code.md#r4-f-006).

**Confirmed and repaired together.** The legacy clone check used to
inspect an arbitrary recorded path before testing membership. A stale
registration could still match a checkout that belonged to a different
repository. The helper admits only known origins before accessing them,
checks the live checkout and reciprocal Git pointers, and includes the
source identity in the approval. It refreshes repository state under
the cleanup lock.

Two further reproductions showed that absolute feature paths in formal
results needed the same check. Replacing the checkout with one using
the same registration or copying another worktree's pointer allowed an
earlier result approval to delete the fixture. Both changes now invalidate
it. A valid replacement can be inspected afresh. The 84-case cache run
and the subsequent 13-case origin and retry run passed. Accepted controls
include primary, common Git directory, linked, detached and bare sources.

<a id="event-8"></a>

### Event 8 — Verification after fourth-round repairs

The [fourth review treatments](#event-7) were checked together. The
fourth private review round was removed after verified handoff. Its
directory usage went from 380,428,419 bytes to zero. Independent evidence
remained readable. The [second round](#event-3) remained protected after losing its handoff credentials.

The serial run of `python -m tests.run_pytest -n 0 --ff` with the verified
wheel and source distribution recorded 3,328 passes, 102 skips and
60 passing subtests. All earlier cases were present, with 83 new
regressions and controls. All 264 cleanup cases passed. The 24 scenario
variants in [tasks.md](tasks.md) map to explicit checks in 132 distinct
passing functions. The 122 working file hashes matched before and after.

Package statement coverage reached 84.04%. Tracing 399 isolated
helper invocations across the five actions in a separate run of the same
cleanup cases gave combined helper coverage of 1,150 of 1,198
statements (95.99%). Native filesystem tests ran on macOS. Windows text
writes and Linux mount origins used controlled simulations. Git remotes
used temporary local fixtures or intercepted calls.

Both Ruff versions, project mypy, Bandit, Markdown lint, whitespace,
maintainer, distribution and archive checks passed. The stricter source
comparison found eight existing diagnostics and no new ones. Checking
for absent file modes removed one earlier diagnostic. Both installations
matched all 108 managed files and preserved 696 inputs.
Published menu metadata and the eight-language documentation were unchanged
from the [previous site and link checks](#event-4).

<a id="event-9"></a>

### Event 9 — Fifth review and repairs

[Round 5](review-code.md#round-5) returned **FAIL** for the incremental review.

The [combined checks](#event-8) ran independently in an isolated
environment. All 3,430 test identities and outcomes matched. The
coordinator retained 22 diagnostic runs. Two initial mount experiments
took registration information too early. The renewed experiment covers
all eleven variants. A synthetic pair of relative pointers was not
accepted as a registration by this Git. A genuine forward relative
pointer with a verified registration independently demonstrated F-007.

Twelve of twenty incoming obligations and the separate
[reference reader](#ref-reader-4) assessment were verified. Eight
open items and fourteen new findings require further work. The
[earlier body edits](#install-ownership-2) and
[explicit conversion cases](#helper-edits-3) are protected. The
legacy attribute in F-012 instead exposes an incorrect policy fallback
inside the Git preflight. The [absent file check](#init-dirty-4)
covers the enclosing project but misses nested repository ownership.

The [direct ref checks](#direct-names-4) and [upstream checks](#users-4)
are effective for the demonstrated local layouts. A default lookup,
a network advertisement, a reader of the registration directory and
a second configured merge input each have distinct missing evidence.
Neither these cases nor the earlier installation issues reproduce a
specific defect after two verified repairs. Each shared cause called for a check across its callers.

<a id="default-5"></a>

#### Effective default branch and unmerged history

Round 5 · [F-008](review-code.md#r5-f-008).

**Confirmed and repaired.** A packed default could retain an old
enumerated tip even when Git looked up a different branch through a
loose spelling. Checking the feature alone left the other ancestry
operand unverified. Both must resolve directly to their enumerated tips.
A conflicting direct or symbolic default now stops the operation before
an earlier containment decision can authorize removal. The two reproductions
failed before the fix. The 34-case default and remote run passed.

<a id="remote-names-5"></a>

#### Spelling conflicts in server advertisements

Round 5 · [F-009](review-code.md#r5-f-009), [F-010](review-code.md#r5-f-010).

**Confirmed and repaired together.** Literal comparison of advertised
names missed equivalent direct names and symbolic users on a receiver
whose filesystem is unknown. The network path now compares normalized,
case-folded names for the selected ASCII ref and advertised symbolic
targets, across namespaces. Directly accessible repositories retain the
physical identity checks. Five failing cases covered equal and unequal
tips, tags, notes and indirection. The same 34-case run checked those
cases and independent controls with local protocol fixtures.

<a id="git-users-5"></a>

#### Registration users and multiple merge inputs

Round 5 · [F-001](review-code.md#r5-f-001), [F-002](review-code.md#r5-f-002).

**Confirmed and repaired together.** Recursive resolution hid a
worktree administration directory in the middle of a reference chain.
A formatted upstream described only one merge input. The locked
recheck now inspects direct symbolic edges and local merge sources
in the surviving checkouts before deleting either a worktree or a stale
registration. For branch and tracking removals, it considers every
configured merge source and asks Git to map additional inputs using
process-local configuration. A pruned tracking ref does not erase a
configured consumer.

The first run exposed 23 missed dependencies. A control changed the
remote inventory and needed a fresh observation. Rerunning that control
with comparable cases separated the refusal from three real failures.
Two more failures covered prior pruning. All 46 related cases passed
after the fix. No configuration was written to the fixtures by the
mapping check.

<a id="proof-mounts-5"></a>

#### Mounted usage and identity evidence

Round 5 · [F-005](review-code.md#r5-f-005), [F-006](review-code.md#r5-f-006).

**Confirmed and repaired together.** A single mounted file could hide
a live consumer or supply identity bytes before the tree check. The
helper checks the relevant paths against mount information before it
reads evidence, including loop records, result envelopes, reports and
legacy Git metadata. It repeats the check when applying an approval.
Two obscured-ledger cases and five read guards failed before repair.
All passed in the 48-case rerun. These fixtures simulated mount entries
without requiring privileged filesystem changes.

<a id="pointer-5"></a>

#### Relative worktree registration pointers

Round 5 · [F-007](review-code.md#r5-f-007).

**Confirmed and repaired.** Comparing the pointer text directly to an
absolute path rejected valid Git-relative registrations. Resolve each
pointer from its containing directory and require the expected reciprocal
paths and common directory before trusting the checkout. Reject ambiguous
components and redirected paths. Two valid layouts failed initially.
The 48-case rerun passed with valid and adversarial layouts. Git 2.39.5
accepted the relative forward pointer in these tests. They do not establish
native behavior for every newer Git relative-worktree format.

<a id="language-5"></a>

#### Language updates and project-owned data

Round 5 · [F-003](review-code.md#r5-f-003), [F-004](review-code.md#r5-f-004).

**Confirmed and repaired together.** Text-mode reads normalized line
endings across the entire command. A whitespace match after an empty
key also consumed the next field. Language refresh now reads and writes
UTF-8 bytes, replacing only top-level YAML scalar spans for the two
translated fields. The parser supplies boundaries without serializing
the document. An alias referring to another field cannot authorize
editing its definition. Seven reproductions failed alongside two passing
controls. The 81-case run passed, including mixed line endings, comments,
empty values, restricted tools, aliases and ordinary translations.

<a id="new-install-5"></a>

#### Nested Git owners and effective conversion policy

Round 5 · [F-011](review-code.md#r5-f-011), [F-012](review-code.md#r5-f-012).

**Confirmed and repaired.** The old missing-file check started at
the installation root. The new check finds each destination's Git
owners, including nested and enclosing worktrees, and checks their
indexes and staged deletions. The existing-file check also compares
the index, blob, mode and conversion policy for the owning worktree.
When `text` is unspecified, effective legacy `crlf` settings take
precedence over `eol` and `core.autocrlf`.

Twelve nested deletion cases, three upgrade variants and nine legacy
conversion cases failed before repair. A real Git diff distinguished
the edits from legitimate conversions before the tests set an index
optimization flag. The 49-case installation rerun passed. Additional
cases exposed six missed changes to existing nested helpers, two
rejected clean conversions and three overwritten command edits. For
the conversion controls, diff against the index and HEAD resolved a
misleading stat-only status. The subsequent 46-case rerun passed.
The earlier caller's [narrow exception](#upgrade-decision-2)
is unchanged.

<a id="scan-owner-5"></a>

#### Inventory during interactive upgrade

Round 5 · [F-013](review-code.md#r5-f-013).

**Confirmed and repaired.** The interactive scan replaced a plan's
inputs, losing the ownership record when the record itself required
no update. Capture it before rendering, retain the prepared inputs
and recheck the original evidence after confirmation. Two of five
scan variants failed before this change. The 49-case run passed with
both stable and changed inventories.

The same search found four late changes during initialization that
could overwrite a newly created or edited command or restore a deleted
helper. Confirmation now rechecks the installation record, destination
states and Git protection. The 46-case run verified those refusals and
a stable installation.

<a id="target-mounts-5"></a>

#### Mounted command destinations

Round 5 · [F-014](review-code.md#r5-f-014).

**Confirmed and repaired.** File type and link count did not expose
mounted destinations. The inventory and the cleanup files now use
component checks against the mount table and mount points before
writing. Direct installations and forced updates also check their
destinations. Nine of ten simulated cases failed before repair. The
49-case installation run passed.

Expanding the tests exposed a platform conflict. Rendering Linux
scripts changed the process platform and triggered a read of Linux
mount data on macOS. The reciprocal case could skip the Linux check
when targeting Windows. Both focused cases failed before correction.
The renderer now limits its target override to its own module. Mount
detection uses the running system and still rejects unavailable Linux
mount data. After correction the only remaining failure in the
distribution rerun was the expected stale installed helper, refreshed
by the repository's own initialization command.

The same mount checks were then exercised against Git administration.
Simulated mounts over a workspace record directory, a lock, checkout
parents or other worktree metadata left obsolete approvals usable.
Other probes observed Git identity reads through a mounted path. The
helper now checks those boundaries before opening the preparation
lock, reading a source pointer and trusting other worktrees' references
during local or remote removal. Seventeen failing cases and two
independent controls all passed with the fix. Mounts were simulated
and the remote was a temporary local Git repository.

<a id="event-10"></a>

### Event 10 — Verification after fifth-round repairs

The [fifth review treatments](#event-9) were checked together. The
fifth private review round was removed after verified handoff. Its
directory usage went from 380,574,491 bytes to zero. Independent evidence
remained readable. The [second round](#event-3) remained protected after losing its handoff credentials.

The first combined run passed all 391 cleanup cases and 3,455 tests
overall. After the additional Git mount checks, we rebuilt both archives
and repeated the entire suite.

The serial run of `python -m tests.run_pytest -n 0 --ff` with the verified
wheel and source distribution recorded 3,474 passes, 102 skips and
60 passing subtests. All earlier cases were present, with 146 new
regressions and controls. All 410 cleanup cases passed. The 24 scenario
variants in [tasks.md](tasks.md) map to explicit checks in 154 distinct
passing functions. The 124 working file hashes matched before and after.

Package statement coverage reached 86.56%. Tracing 505 isolated
helper invocations across the five actions in a separate run of the same
cleanup cases gave combined helper coverage of 1,252 of 1,300
statements (96.31%). Native filesystem tests ran on macOS. Windows text
writes and Linux mount origins used controlled simulations. Git remotes
used temporary local fixtures or intercepted calls.

Both Ruff versions, project mypy, Bandit, Markdown lint, whitespace,
maintainer, distribution and archive checks passed. The stricter source
comparison found eight existing diagnostics and no new ones. Checking
for absent file modes removed one earlier diagnostic. Both installations
matched all 108 managed files and preserved 698 inputs.
Published menu metadata and the eight-language documentation were unchanged
since the [previous site and link checks](#event-4).

<a id="event-11"></a>

### Event 11 — Sixth review and repair evidence

[Round 6](review-code.md#round-6) returned **FAIL** for the incremental review.

The four receipts match the selected fingerprint. I checked all
nineteen findings against the caller and reproduced their observable
effects in disposable projects. Seven of twenty-two incoming
obligations were verified. Fifteen remained open alongside nineteen new
obligations. Both maintenance proposals have independent evidence.
There are no open scenario decisions. The accepted
[previous-caller exception](#upgrade-decision-2) remains unchanged.

The [earlier root-symbol check](#users-4) finds visible users. This
round found another prefix for the same file and users hidden behind
directory mounts. The [prior merge-input work](#git-users-5) handles
multiple mapped values. A separate actual fetch demonstrates a
dependency that can outlive the tracking name. The
[mount-table checks](#proof-mounts-5) correctly reject reported files. The
current directory cases have no Linux mount table.

The [previous attribute repair](#new-install-5) handles a disabled
legacy conversion. A literal value with the same display as a boolean
introduces a distinct ambiguity. The [prompt checks](#scan-owner-5)
hold at confirmation but later writes depend on stale inputs. The
outer deletion, sibling writer and block comment cases were checked
against individual positive controls. No single demonstrated defect
has survived two verified repairs. The next repairs must trace each
shared cause through all affected callers.

<a id="tracking-history-6"></a>

#### Local history affected by a remote request

Round 6 · [F-011](review-code.md#r6-f-011).

**Confirmed and repaired.** A named push can remove a mapped local
tracking ref even when the server lease is exact. Report its tip and
require containment of any distinct affected history in the selected
default branch. Recheck the mapping, lease and tracking outcome. The
original seven tracking cases and one guidance assertion exposed the
unreported consequence. The 48-case Git and five-case command selections
passed with divergent, contained, absent and unaffected tracking refs.

<a id="pull-sources-6"></a>

#### Pull inputs across remote names and local repositories

Round 6 · [F-001](review-code.md#r6-f-001), [F-015](review-code.md#r6-f-015), [F-016](review-code.md#r6-f-016).

**Confirmed and repaired.** A pull can still consume the branch after
Git stops mapping it to a tracking ref. Real fetches into disposable
repositories demonstrated this through alternate names, short merge
sources, a URL rewrite and a repository used as its own remote. Compare
the effective first fetch URL and actual source names across surviving
contexts. Keep credentials out of diagnostics. The independent control
now uses a separate receiving repository. A separate test covers the
former self-reference. Two selections produced 24 and seven failures
before repair. The combined 84-case selection passed.

<a id="git-identity-6"></a>

#### Physical reference lookup

Round 6 · [F-012](review-code.md#r6-f-012).

**Confirmed and repaired.** A resolving user could spell the directory
prefix as `REFS/` or `ReFs/`. Compare the storage of loose refs even
when that prefix has a different equivalent spelling. The 48-case Git
selection compared receivers, tracking and local references, including
late users and physically independent names.

<a id="remote-checks-6"></a>

#### Bare clients and independent symbolic branches

Round 6 · [F-013](review-code.md#r6-f-013), [F-014](review-code.md#r6-f-014).

**Confirmed and repaired.** Resolve relative file endpoints from the
invocation directory in a bare client. Validate symbolic advertisements
together with their object rows. Keep ordinary symbolic names usable
when they do not refer to the target. The initial combined selection
had 13 failures in 25 cases, including the tracking and reference
cases above. The expanded 48-case selection passed, including malformed
and conflicting advertisements.

<a id="portable-mounts-6"></a>

#### Mount boundaries around evidence and readers

Round 6 · [F-007](review-code.md#r6-f-007), [F-008](review-code.md#r6-f-008), [F-009](review-code.md#r6-f-009).

**Confirmed and repaired.** On hosts without a mount table, the first
read of a legacy proof or Git registration could precede detection of
a mounted directory. Check available mount, device and directory
evidence before reading the proof, attributing a feature or enumerating
reference users. Repeat the checks after approval. Cover both common
and worktree-specific ref trees, rebase directories and reachable local
receivers. The combined mount and grant selection exposed 18 failures
with seven controls. All 88 cases passed after repair. Tests substitute
observable mount signals without creating privileged mounts.

<a id="repo-grants-6"></a>

#### Manual grants after repository replacement

Round 6 · [F-010](review-code.md#r6-f-010).

**Confirmed and repaired.** Moving a repository aside and creating
another at its previous path left the external files unchanged. Bind
the physical common directory identity to each manual cache decision
while keeping the shared store key stable. The 88-case selection
includes five rejected replacements and five accepted linked-checkout
controls across active or released rounds and historical results.

<a id="owner-sequence-6"></a>

#### Ownership throughout an upgrade

Round 6 · [F-002](review-code.md#r6-f-002).

**Confirmed and repaired.** After the first payload was written, a
replacement inventory could withdraw the authority to update or retire
the next helper. Retain the original inputs through application. Recheck
the pending destination and its Git evidence at publication, including
the ownership record and the final result of same-version repair. Report
interrupted updates as partial. Nine variants failed with a stable
control. The 34-case selection passed. A later check during temporary
file preparation exposed four additional interleavings covered by the
[publication checks](#publication-inputs-6).

<a id="header-comments-6"></a>

#### Comments on translated YAML values

Round 6 · [F-003](review-code.md#r6-f-003).

**Confirmed and repaired.** The YAML parser places a comment on a
block scalar's first line inside its value span. Keep that comment,
spacing and line break when replacing the scalar, and indent rendered
blocks to match the receiving key. Fifteen variants failed initially.
A separate empty scalar transitioning to a block also required a space
after the key. The 54-case language selection and all 18 expanded YAML
variants passed. They compare unrelated fields and body bytes, parse
the result and repeat translation to test stability.

<a id="sibling-writers-6"></a>

#### Physical command and helper destinations

Round 6 · [F-004](review-code.md#r6-f-004), [F-005](review-code.md#r6-f-005).

**Confirmed and repaired.** A sibling command could reach another
file through an existing link or through a dangling link that became
live during installation. Check command, helper and hook outputs as a
group and before writing. A language refresh skips unsafe or changed
files and continues translating independent commands. Seventeen
variants failed initially with eight controls. The 173-case run passed.
Additional Codex checks cover the context file, a late alias and a
mounted skill alongside the [publication checks](#publication-inputs-6).

<a id="git-attributes-6"></a>

#### Git attribute values and worktree edits

Round 6 · [F-006](review-code.md#r6-f-006).

**Confirmed and repaired.** Git can display literal `text=set` and
boolean `text` identically while applying different conversions.
Read the resolved attribute column for the exact indexed path and
use the automatic conversion and binary checks only where applicable.
Git diff established expected outcomes before index flags hid edits.
Eighteen of 33 variants failed across three installation choices. All
70 cases passed with literal values, clean conversions, explicit
binary handling and the earlier legacy controls.

<a id="role-paths-6"></a>

#### Maintenance of role-specific installation paths

Round 6 · [M-001](review-code.md#r6-m-001).

**Verified and applied.** Define the four installation roles together
and build the protected set from them. Rendering, initialization and
the host writers use those names. Keep the distributed helper
independent of the Python package. The installation and catalog
selections retained the four paths, host selection, previous-caller
behavior and the command inventory.

<a id="registration-reads-6"></a>

#### Repeated registration dependency checks

Round 6 · [M-002](review-code.md#r6-m-002).

**Verified and applied.** Collect the surviving registration users
lazily within one inventory. Preserve uncertainty for an unreadable
context and repeat discovery for a new operation. With one, three
and six worktrees, the measured full-inventory dependency checks
decreased from 3, 27 and 108 Git calls to 3, 12 and 21. The corresponding
scoped counts remained 3, 9 and 18. The 42-case selection passed,
including a reader introduced after inspection.

<a id="enclosing-owners-6"></a>

#### Deletions still recorded outside a nested repository

Round 6 · [F-017](review-code.md#r6-f-017).

**Confirmed and repaired.** Walking only to the closest checkout
missed a recorded deletion when an inner repository had an empty
index. Check the index and cached diff in each enclosing checkout
using its own relative paths. Verify existing files in additional
owners while allowing an independent submodule. Eleven variants failed
with eleven controls. The 54-case selection passed with tracked
deletions, staged and unstaged edits, new files and explicit restoration.

<a id="publication-inputs-6"></a>

#### Changes between inspection and installation

Round 6 · [F-018](review-code.md#r6-f-018), [F-019](review-code.md#r6-f-019).

**Confirmed and repaired.** The shared helper, plugin helper and
both command writers could adopt a save made after an earlier
installation step. Carry the approved bytes, mode, absence and
inventory through prompts, retirement and publication. Advance each
input only after verifying its own output. The initial 49 cases had
36 failures. Four further variants changed the target while preparing
its replacement. All 82 cases then passed. The 186-case selection
passed after limiting repeated Git inspection to the imminent write.
In first installations the measured inspection calls fell from
14 to 8 for Claude, 12 to 6 for Codex and 22 to 10 for both hosts.
Unchanged and explicitly forced controls made zero such calls.

Two corresponding checks during upgrade and Codex installation
reproduced eight more failures in eleven cases. An inventory change
while staging a replacement no longer authorizes its publication.
The final record also depends on rechecking the outputs and retirement
results. Preflight and recheck the Codex skill and context paths so
another writer cannot reach the protected command. The 138-case
selection passed, including independent and stable controls. These
checks cover the verified interleavings. Separate files still publish
individually and a partial update remains possible.

<a id="event-12"></a>

### Event 12 — Verification after sixth-round repairs

The [sixth review treatments](#event-11) were checked together. The
private review directory went from 380,814,315 bytes to zero after all
consumers exited and independent evidence was verified. The separate
[second round](#event-3) still lacks the original handoff credential.

The serial run of `python -m tests.run_pytest -n 0 --ff` with the verified
wheel and source distribution recorded 3,727 passes, 102 skips and
60 passing subtests. All earlier cases were present, with 253 new
regressions and controls. All 663 cleanup cases passed. The 24 scenario
variants in [tasks.md](tasks.md) map to explicit checks in 177 distinct
passing functions. The 127 working file hashes matched before and after.

Of the 102 skips, 92 were PowerShell cases, two required native Windows
junctions and six depended on filesystem spelling rules. One relied on
module-load configuration and one on a directory Git cannot track.

An earlier full run had four failures, 3,713 passes and 102 skips.
One failure involved `refs/heads` on systems without a mount table.
The nested check stopped the inventory before it could return a
protected branch. The same failure reproduced on its own. Reverting
only that traversal restored four reference-storage checks. Six new
cases then exposed attempts to enumerate redirected references, both
with and without a mount table. The revised check reports independently
visible names as protected, marks the list incomplete and rejects
the old grant before mutation. All 102 related checks passed.

The other three failures concerned older command retirement. Moving
path validation earlier in both installers lost the specific reason
for refusing a redirected parent. Reverting just that preflight for
bundles without cleanup restored four checks. Four new cases reproduced
the missing detail with the full bundle. The shared check now names
symbolic links and reparse points without printing private paths.
Both hosts keep the early check. All eight checks passed, followed by
264 passing cases across both repairs.

Package statement coverage reached 87.18%. Tracing 656 isolated
helper invocations across the five actions in a separate run of the same
cleanup cases gave combined helper coverage of 1,373 of 1,426
statements (96.28%). Native filesystem tests ran on macOS. Windows text
writes and Linux mount origins used controlled simulations. Git remotes
used temporary local fixtures or intercepted calls.

Both Ruff versions, project mypy, Bandit, Markdown lint, whitespace,
maintainer, distribution and archive checks passed. The stricter source
comparison verified seven pre-existing diagnostics and no new ones.
Two previous diagnostics in the upgrade code were resolved by checking
absent modes and rejecting a missing metadata payload. Both installations
matched all 108 managed files and preserved 700 inputs.
Published menu metadata and the eight-language documentation were unchanged
since the [previous site and link checks](#event-4).

<a id="event-13"></a>

### Event 13 — Seventh review and repairs

[Round 7](review-code.md#round-7) returned **FAIL** for the incremental review.

The four completed component receipts correspond to the same target.
I checked all 17 findings and the evidence for 2 maintenance proposals.
For the 34 incoming obligations, 19 were verified and 15 remained
open alongside 17 new checks. Both earlier maintenance changes
were independently verified. There are no open scenario decisions.

The [previous tracking check](#tracking-history-6) stops current
divergent tips. Older tips in logs are a separate loss. The
[earlier grant checks](#repo-grants-6) protect against reuse of old
grants. Fresh requests require evidence of the original round owner
too. The [previous mount tests](#portable-mounts-6) covered linked
checkout pointers and proof files. Direct primary and common sources
take earlier returns.

The [prior input checks](#pull-sources-6) cover ordinary repository
URLs. We checked the actual merge inputs reached through administration
directories, client tracking names and a bare caller's working
directory. The [previous registration change](#registration-reads-6)
removed repeated enumeration for worktree candidates. M-001 concerns
a different query for branch and record candidates.

The [publication checks](#publication-inputs-6) prevent late changes
during helper and command installation. Translation and configuration
publish through separate writers. The [prior Git owner checks](#enclosing-owners-6)
covered exact deletion names. The same physical path can use an
alternate spelling in an owning Git index.

The [previous checks during an upgrade](#owner-sequence-6) correctly
protect cleanup outputs. With a changed index and identical working
bytes, the next ordinary script can still change before the final
failure. Keep O-6-002 open and test both updates and removals.

These are new observable failure cases. No single defect or
maintenance problem has survived two verified repairs. No previously
refuted issue recurred. The accepted [previous client behavior](#upgrade-decision-2)
is unchanged. The next steps follow the existing authorization,
retention and implementation rules.

<a id="history-records-7"></a>

#### Unique commits discoverable only in administrative records

Round 7 · [F-011](review-code.md#r7-f-011), [F-012](review-code.md#r7-f-012), [F-013](review-code.md#r7-f-013), [F-014](review-code.md#r7-f-014).

**Confirmed and repaired.** The latest tip did not account for
detached or older commits recorded only in files scheduled for
removal. Check both object columns of affected reflogs, private
checkout logs, `ORIG_HEAD` and all `FETCH_HEAD` entries. Compare
their history with direct tips in the appropriate repository. Keep
the resource if a commit lacks coverage or the evidence is unreadable.
Current tips still require their independent ancestry or local
discard decision. This also covers an accessible receiving repository
and a mapped client ref. No claim is made about private logs on a
network server.

Seventeen of 25 new cases failed before the repair. All 38 selected
cases then passed, including the old column alone, missing objects
and withdrawal of a retaining reference after inspection.

<a id="cache-origin-7"></a>

#### Live primary and shared Git origins

Round 7 · [F-002](review-code.md#r7-f-002).

**Confirmed and repaired.** Early returns for primary and bare
origins could avoid the mount check used for linked origins. Inspect
the common directory, primary and actual source boundaries first,
including direct mount evidence when the mount table is empty.
The joint origin and ownership selection had 13 failures in 23 new
cases. All 140 runtime cases passed after the two corrections.

<a id="round-owner-7"></a>

#### Ownership of existing rounds after a repository move

Round 7 · [F-004](review-code.md#r7-f-004).

**Confirmed and repaired.** Invalidating the previous approval
did not prevent a new repository at the old path from claiming a
retained round. Bind the ownership proof at reservation to the
common Git directory identity as well as its path. Check that
binding on fresh inspection, lifecycle operations and recovery.
Keep unverifiable earlier records. The runtime selection above
also checked shared access from linked checkouts and replacement
before handoff, reinspection or completion of a partial release.

<a id="merge-serving-7"></a>

#### Actual repositories supplying merge inputs

Round 7 · [F-005](review-code.md#r7-f-005), [F-010](review-code.md#r7-f-010).

**Confirmed and repaired.** A local fetch may use a linked Git
directory or a gitfile that serves shared branches. Resolve the
effective URL and inspect the identities of the actual local Git
directories, including the invocation directory of a bare caller.
Compare those identities with all verified registrations on the
affected side. The Git selection below exercised different URL
spellings, real fetches, independent repositories and changes made
after approval.

<a id="worktree-serving-7"></a>

#### Checkout paths serving fetches

Round 7 · [F-006](review-code.md#r7-f-006).

**Confirmed and repaired.** The registration itself can supply
a surviving checkout's configured fetch, even when its target branch
will remain. Include the effective addresses in the immediate
registration dependency check. Protect both an existing worktree
and a remaining registration used as an address. Independent
addresses still allow removal.

<a id="merge-tracking-7"></a>

#### Receivers and client tracking names

Round 7 · [F-007](review-code.md#r7-f-007), [F-008](review-code.md#r7-f-008).

**Confirmed and repaired.** Check the receiving branch as an
input on its own repository. Check a client tracking name as a
second input and local destination only when the push changes it.
The 48 new source, tracking, registration and suffix cases produced
34 failures and 14 controls.

The first revision made 101 of 102 checks pass. It attempted an
upstream lookup before recognizing the real input on a remote
without a fetch mapping. Git returned 128 and obscured the reason
for protecting that input. Reverting only this revision restored
both prior checks and reproduced two new failures. Defer additional
upstream lookups until checking the affected local ref. All 102
cases then passed with the original diagnostics and assertions.

<a id="suffix-7"></a>

#### Local transport directory selection

Round 7 · [F-015](review-code.md#r7-f-015).

**Confirmed and repaired.** Git accepted a local receiving
directory whose configured path omitted the `.git` suffix.
Consider the suffixed location only when the literal directory
is absent. Verify the real path, bind the endpoint to the observation
and recheck it before action. The selection included redirected
paths and a change of endpoint after inspection.

<a id="branch-queries-7"></a>

#### Repeated dependency reads for local branches and obsolete records

Round 7 · [M-001](review-code.md#r7-m-001).

**Applied.** Collect root, branch and configuration dependencies
once per inventory. Keep one-target inspection and renewed checks
under the operation lock. In three Git contexts, the measured
dependency commands for 1, 3 and 6 candidates fell from 9, 27
and 54 to 9 in each case. A scoped lookup still took 9 commands.
The same counts held for branches, records and mixed inventories.
Results agreed with the scoped selection, and introducing a new
reader invalidated approval.

<a id="refresh-window-7"></a>

#### Language changes while publishing translations

Round 7 · [F-001](review-code.md#r7-f-001).

**Confirmed and repaired.** A second read before preparing the
temporary translation still left a window for edits. Compare the
text, mode, file identity and applicable installation ownership
immediately before publication. Skip just the changed command and
count only actual updates. Twelve of 14 new direct and CLI cases
failed first. All 43 selected tests passed, including independent
sibling changes, replacement with identical bytes and withdrawal
of ownership.

<a id="configuration-path-7"></a>

#### Configuration and new command files

Round 7 · [F-003](review-code.md#r7-f-003).

**Confirmed and repaired.** A dangling configuration link became
live when initialization installed its destination. Check the name
before creating outputs and again at use. Create a fresh configuration
exclusively and retain the existing sparse update policy. All ten
initial link cases failed before the fix. Two later configuration
changes and a save during the context prompt also failed before the
fix. The 83-case installation run passed, including ordinary retries
after removing the alias.

<a id="deleted-spelling-7"></a>

#### Git spelling of a deleted output

Round 7 · [F-009](review-code.md#r7-f-009).

**Confirmed and repaired.** A literal Git lookup could miss
the recorded spelling of a deleted destination on a case-insensitive
volume. Determine case behavior from an existing path, then use
explicit literal pathspecs for the index and cached diff in each
applicable owner. Include a different parent spelling and a deletion
hidden behind a nested checkout. Twenty-four of 28 new cases failed
before the change. The 123-case upgrade and ownership selection
passed on macOS, including direct installers, ordinary unrelated
names and authorized restoration.

<a id="later-writers-7"></a>

#### Installation writers after provisioning the shared helper

Round 7 · [F-016](review-code.md#r7-f-016).

**Confirmed and repaired.** Preflight alone could not protect
a helper once another output began referring to it. Check the
destination before copying platform scripts, applying permissions,
writing templates and updating Claude instructions. Recheck after
the compliance prompt. Six of twelve later-writer cases failed,
including a configuration alias. The 83-case selection above
verified the helper's original bytes and mode and the absence of
a success record following a blocked write.

<a id="scan-parent-7"></a>

#### Clean upgrade from a real parent directory

Round 7 · [F-017](review-code.md#r7-f-017).

**Confirmed and repaired.** A lexical parent component made a
single Git owner appear twice. Validate the traversed directories
before normalizing the root for the owner walk. Six of eighteen CLI
cases failed for upgrades and retirement from child directories.
The 123-case selection covered clean and edited projects, absent
helpers, recursive scans and redirected parents.

The retained obligation `O-6-002` also exposed a pending ordinary
script change outside the four cleanup paths. A staged change to
the authority record or destination could bypass a comparison of
working bytes. Recheck both Git states at each pending write and
retirement. Six of nine additional cases failed before this change.
All passed in the same selection, preserving staged data and reporting
partial application when the earlier file had already changed.

<a id="menu-lists-7"></a>

#### Internal and compatibility command lists

Round 7 · [M-002](review-code.md#r7-m-002).

**Applied.** Keep the four repository-only names and two
compatibility names in the standard-library CI policy. Use those
sets in distribution checks. Syntax-tree inspection now finds each
set in one module. Both consumers use the same objects. All four
private entries remain excluded and the only additions to the
template names are the two compatibility commands. Direct script
and module execution, installation synchronization, the distribution
check and both offline package builds passed. The published menu
and its version are unchanged.

<a id="event-14"></a>

### Event 14 — Verification after seventh-round repairs

The [seventh review treatments](#event-13) were checked together. The
private review directory went from 381,130,162 bytes to zero after all
consumers exited and independent evidence was verified. The separate
[second round](#event-3) still lacks the original handoff credential.

The serial run of `python -m tests.run_pytest -n 0 --ff` with the verified
wheel and source distribution recorded 3,918 passes, 102 skips and
60 passing subtests. All earlier cases were present, with 191 new
regressions and controls. All 854 cleanup cases passed. The 24 scenario
variants in [tasks.md](tasks.md) map to explicit checks in 196 distinct
passing functions. The 127 working file hashes matched before and after.

The unpacked wheel also initialized both hosts in a disposable project
with a non-ASCII path containing a space. With the CLI off PATH, the
two installed helpers shared an inventory. Releasing one round reduced
its directory from 1,049,086 bytes to zero. The second stayed active,
and the separate report remained intact. Seventeen ignored assets added
after inspection invalidated removal. The files, the primary checkout's
unrelated staged edit and the other feature's changes all survived.

Package statement coverage reached 87.34%. Tracing 839 isolated
helper invocations across the five actions in a separate run of the same
cleanup cases gave combined helper coverage of 1,484 of 1,535
statements (96.68%). Native filesystem tests ran on macOS. Windows text
writes and Linux mount origins used controlled simulations. Git remotes
used temporary local fixtures or intercepted calls.

Both Ruff versions, project mypy, Bandit, Markdown lint, whitespace,
maintainer, distribution and archive checks passed. The stricter source
comparison verified seven pre-existing diagnostics and no new ones.
The helper passed its extra type checks. Both host installations matched
all 108 managed files and preserved 701 inputs.
Published menu metadata and the eight-language documentation were unchanged
since the [previous site and link checks](#event-4).

<a id="event-15"></a>

### Event 15 — Eighth review and independent reproductions

[Round 8](review-code.md#round-8) returned **FAIL** for the incremental review.

The four receipts and all independent checks matched the selected
fingerprint. I confirmed the seventeen distinct defects and both
maintenance proposals in disposable repositories. Twenty-one of
thirty-two incoming obligations were verified. Eleven remained open
alongside seventeen new obligations. There are no pending scenario
decisions. The [prior caller exception](#upgrade-decision-2) is unchanged.

The [round owner check](#round-owner-7) rejects a different owner
present at discovery. The queued case changes the common directory
during contention. The earlier history examples use a new selection
for a different kind of resource. The [previous fetch checks](#worktree-serving-7)
covered a configured merge. A named fetch can depend on the whole
checkout or an additional input before a branch is ever configured.
A [working default history in the sender](#history-records-7) also
cannot establish what a shallow receiver retains.

The [earlier secondary writer checks](#later-writers-7) handle an
alias present before the first write. Here a later writer reopens
the destination. The [language refresh checks](#refresh-window-7)
keep edits saved during preparation. The parser case instead starts
with unchanged input. The [first dependency optimization](#branch-queries-7)
reuses a successful observation. This round measured a failed read
and the distinct cost of scanning cached resources. These are new
triggers. No individual defect or maintenance issue survived two
verified repairs.

<a id="history-attribution-8"></a>

#### Provenance of earlier results and local review copies

Round 8 · [F-008](review-code.md#r8-f-008), [F-009](review-code.md#r8-f-009).

**Confirmed and repaired.** A new repository occupying the same
path could authorize a fresh selection using its predecessor's result
or copy. Check the recorded selector and exact commit objects in the
current repository. Compare any resolver manifest, require its
recorded HEAD for an uncommitted result and keep uncertain cases.
Check the recorded checkout tip in loose or packed storage. Preserve
the supporting files and their parents until removal succeeds.

Nine of eighteen new attribution cases and twelve of fourteen
history and retry cases failed initially. A resolver-shaped fixture
then exposed the manifest's top-level selector. All 178 runtime
cases passed with the corrected check, including missing commits,
invalid objects, inconsistent evidence, linked callers, protected
paths and retries after a partial removal.

<a id="lock-identity-8"></a>

#### Repository identity while waiting for the review lock

Round 8 · [F-010](review-code.md#r8-f-010).

**Confirmed and repaired.** A caller could wait for a lifecycle
lock while the repository was replaced. Read the caller again under
the lock and check both the common directory identity and store at
reservation, hold and finish. Three replacement cases failed before
the change and the linked controls passed. A recycled checkout
identity test caught a coupling to the generic file marker. Reverting
that change alone reproduced the three original failures. The
revised check uses Git directory identity independently. All 39 selected cases passed.

<a id="cache-lookups-8"></a>

#### Repeated metadata reads across rounds

Round 8 · [M-001](review-code.md#r8-m-001).

**Applied.** Reuse the common Git metadata check and each
source and commit observation within one inventory. Retain failure
for that input only. Each result still needs its own evidence.
With one or six results, the common directory was checked once.
Two distinct live sources required two source queries. Foreign
results stayed protected. A single selection queried just its own
source and a new mount invalidated the grant. All six cost and
renewal cases passed in the 415-case runtime and Git selection.

<a id="receiver-history-8"></a>

#### Default history in the receiving repository

Round 8 · [F-014](review-code.md#r8-f-014).

**Confirmed and repaired.** The sender's full history can show
containment beyond the receiver's shallow boundary. For a locally
accessible endpoint, require ancestry in the receiving repository
too and repeat the check before the leased push. Four of six cases
failed initially. The corrected checks kept the tip even with an
extra holding ref, a linked checkout or a late shallow boundary.
Complete history and equality still permitted removal.

<a id="sender-grant-8"></a>

#### Sender identity in a remote approval

Round 8 · [F-015](review-code.md#r8-f-015).

**Confirmed and repaired.** A grant without a local tracking
mapping survived replacement of the sender at the same path. Bind
the approval to its common Git directory and recheck that identity
when resolving the endpoint. One of eight cases failed initially.
Both remote repair groups passed in the 415-case combined run.
A genuine linked checkout of the sender still reached the same
repository.

<a id="configured-inputs-8"></a>

#### Configured transport addresses and explicit input references

Round 8 · [F-001](review-code.md#r8-f-001), [F-002](review-code.md#r8-f-002), [F-006](review-code.md#r8-f-006), [F-007](review-code.md#r8-f-007).

**Confirmed and repaired.** Worktree configuration can select
a fetch or push address without a branch merge. A transfer can
also require a specific source, including a revision based on
that name. Resolve the effective fetch and push addresses and
index their exact sources separately. Keep the ordinary behavior
for wildcard mappings, explicit object IDs and independent sources.

Twelve address cases, twenty exact fetch cases and fifteen push
cases failed before the checks. A premature type reference then
prevented startup. Reverting just that group reproduced the
twelve address failures with 43 passing controls. The revised
code defines the origin reader after its return type. All 124 targeted cases and all 443
Git tests passed, including real fetches and dry-run pushes.

<a id="reverse-consumer-8"></a>

#### A receiving checkout reading from the client

Round 8 · [F-003](review-code.md#r8-f-003).

**Confirmed and repaired.** A receiving checkout can fetch the
client's tracking ref that a named push would remove. Compare its
inputs with both affected repositories whenever the client maps
that ref. Four of seven dedicated cases failed before the repair.
Mapped consumers now prevent removal. Unmapped, unrelated and
independent inputs remained usable in the full Git selection.

<a id="unborn-inputs-8"></a>

#### A pull configured before the first commit

Round 8 · [F-011](review-code.md#r8-f-011).

**Confirmed and repaired.** Branch enumeration omitted a
checkout whose symbolic HEAD already named a branch without a
first commit. Include that name when reading the checkout's
effective inputs. Ten of fifteen cases failed initially. Primary
and additional merge sources were preserved on both sides of a
push. All five independent suppliers remained usable.

<a id="local-selection-8"></a>

#### Repository selection beyond a non-repository sibling

Round 8 · [F-012](review-code.md#r8-f-012), [F-013](review-code.md#r8-f-013).

**Confirmed and repaired.** An ordinary directory, even one
containing HEAD, could hide the repository Git actually served.
Use the same local repository selection for dependency checks and
the requested endpoint. Validate the Git layout and identity,
including the suffix fallback, and keep ambiguous or redirected
paths protected. Six supplier and nine endpoint cases failed
initially. All 42 selected cases passed, including file URLs,
literal repositories, a bare subdirectory and an address that
changed after inspection.

<a id="failed-readers-8"></a>

#### Repeated dependency reads after a failed observation

Round 8 · [M-002](review-code.md#r8-m-002).

**Applied.** Keep a failed query alongside successful observations
for one inventory. Retain separate scopes for enumeration, additional
merge mappings and individual origins. With four or eight candidates,
six checks observed repeated failures. Each affected query now runs
once. All thirteen selected cases passed with one, four and eight
candidates, recovery in the next inventory and a new obstruction
before execution. An independent readable checkout stayed eligible.

<a id="later-publications-8"></a>

#### Context and review standard updates after the first successful write

Round 8 · [F-004](review-code.md#r8-f-004), [F-005](review-code.md#r8-f-005).

**Confirmed and repaired.** One AGENTS.md check authorized
several independent writers. A single check of the review standards
likewise preceded several copies. Recheck the actual path for every
managed section and at each copy, including link and mount checks.
Keep the complete preflight before the first standard.

Sixty-four of 92 new cases failed before the repair. Ordinary
paths, skipped files and unrelated mounts served as controls.
The marketplace comparison also detected an outdated installed
helper. Regenerating the installation preserved all 701 protected
files and brought both copies in sync. All 131 selected tests passed.

<a id="authority-index-8"></a>

#### Installation authority tracked by more than one repository

Round 8 · [F-016](review-code.md#r8-f-016).

**Confirmed and repaired.** Additional Git owners were checked
only for the cleanup files. A second index could change the
authority record or a pending ordinary file without a difference
on disk. Check the actual owning indexes for all affected files
before the operation, again at publication or retirement, and
before reporting a verified installation. Include an unchanged
manifest. Keep unrelated enclosing repositories independent.

Twenty-six of 42 new cases failed initially. All 178 selected cases
passed, including earlier and later staged changes, unchanged
versions, independent projects, gitlinks and partial upgrades.

<a id="empty-keys-8"></a>

#### Explicit YAML keys without a value indicator

Round 8 · [F-017](review-code.md#r8-f-017).

**Confirmed and repaired.** For an explicit YAML key without
a colon the parser placed an implicit null at the next token.
Leave that form untouched. An ordinary empty value after a colon
can still receive a translation. Thirty-two of 56 cases failed
initially. All 111 translation and language checks passed across
direct and CLI refreshes, both field names, comments, tool
restrictions, bodies and LF or CRLF input.

<a id="event-16"></a>

### Event 16 — Verification after eighth-round repairs

The [eighth review treatments](#event-15) were checked together. The
private review directory went from 381,330,196 bytes to zero after all
consumers exited and independent evidence was verified. The separate
[second round](#event-3) still lacks the original handoff credential.

The serial run of `python -m tests.run_pytest -n 0 --ff` with the verified
wheel and source distribution recorded 4,362 passes, 102 skips and
60 passing subtests. All earlier cases were present, with 444 new
regressions and controls. All 1,298 cleanup cases passed. The 24 scenario
variants in [tasks.md](tasks.md) map to explicit checks in 222 distinct
passing functions. The 128 working file hashes matched before and after.

Further real Git checks reproduced loss of a direct transport
address or registration used as a push source, and a loose
reference could resolve with different capitalization. One
unrelated HTTP address also prevented local cleanup. Consult
effective branch and push defaults, URL rewrites and the actual
loose reference identity. Include unnamed addresses and worktree
revisions without opening a network connection. Of 46 new cases,
34 initially failed. All passed with 211 related controls.

A separate clone can share every commit with the current project.
Check the actual origin and feature in an available resolver
manifest and any companion fingerprint before granting removal.
Ten of fifteen scenarios exposed contradictory ownership or a
changed feature directory. Two of three malformed records also
interrupted inventory. All eighteen now preserve unrelated or
uncertain records and allow verified primary and linked callers.

The same dependency measurement also covered Git operations in
progress. Eight candidates initially caused nine administration
scans for a readable observer and eight failed scans for one
uncertain observer. The revised inventory took two and one,
respectively. All nine cases preserved existing reasons for a
bisect or rebase, rechecked during execution and recovered when
the control file was repaired.

The wheel installed both hosts in a disposable project with a Chinese
path. With no CLI on PATH one round released 1,049,086 bytes while
another remained active. Adding 17 ignored assets invalidated a
worktree grant. We verified individual copies at their destination
and simulated the assistant's dependency decision with a live child
process. A negative dependency check stopped removal. The child read
the same assets after redirection and after the worktree went from
1,786,535 bytes to zero. The branch remained. Reusing the worktree
grant and denying branch authorization both failed. Fresh, separate
approvals removed the merged branch and its record while preserving
unrelated staging, the other checkout and the independent report.

To check [DEC-003](requirements.md) beyond the historical fixture, we
ran the scan command from tag `v0.7.33`. Only release acquisition
was replaced with an offline handoff to the worker in the local wheel.
Both still reported the same version. The tagged caller installed
108 managed files for both hosts, 79 for Claude and 76 for Codex.
In the dual installation it refused each of four local edits, replaced
all four committed extensions on a clean retry and kept the originals
available from Git. Two ordinary same-name commands and a requirements
file were unchanged in all three projects.

Package statement coverage reached 87.48%. Tracing 1,316 isolated
helper invocations across the five actions in a separate run of the same
cleanup cases gave combined helper coverage of 1,753 of 1,799
statements (97.44%). Native filesystem tests ran on macOS. Windows text
writes and Linux mount origins used controlled simulations. Git remotes
used temporary local fixtures or intercepted calls.

Both Ruff versions, project mypy, Bandit, Markdown lint, whitespace,
maintainer, distribution and archive checks passed. The stricter source
comparison verified seven pre-existing diagnostics and no new ones.
The helper passed its extra type checks. Both host installations matched
all 108 managed files and preserved 702 inputs.
Published menu metadata and the eight-language documentation were unchanged
since the [previous site and link checks](#event-4).

<a id="event-17"></a>

### Event 17 — Ninth review and independent reproductions

[Round 9](review-code.md#round-9) returned **FAIL** for the incremental review.

I confirmed ten distinct findings and three maintenance suggestions
against the frozen target. Nine incoming obligations were verified.
Nineteen remained open, with ten new follow-ups and no pending
scenario decisions. The two prior maintenance obligations passed
their independent measurements. The [earlier upgrade decision](#upgrade-decision-2)
continues to apply.

The [earlier unborn case](#unborn-inputs-8) retained the exact source.
Here the affected name is the first mapped destination.
The [configured readers](#configured-inputs-8) now handle ordinary
configuration and named sources. Previous checkouts and Git's
file-based definitions use different inputs. The [local selection
case](#local-selection-8) involved a plain directory. A real bare
repository can itself contain an unusable marker. The [sender
grant](#sender-grant-8) held identity fixed between checks. F-007
compares the two directories within one check.

The [earlier history tests](#history-attribution-8) covered absent
commits. This review exercises visible commits, actual comparison
edges and an empty tree. The [lock tests](#lock-identity-8) kept
the store external. The [earlier cache](#cache-lookups-8) and
[reader](#failed-readers-8) measurements covered different operations.

The [additional index checks](#authority-index-8) protect staged
changes. M-003 measures the cost of doing so for several files in
one repository. None of these specific triggers has survived two
verified repairs.

<a id="mapped-upstreams-9"></a>

#### Mapped upstream of a branch with no first commit

Round 9 · [F-001](review-code.md#r9-f-001).

**Confirmed and repaired.** A checked-out branch can have an
upstream before Git lists its first commit. Keep its first mapped
merge destination as well as the source. For branches with a ref,
Git supplies the first mapping and the remaining configured merge
positions still need individual checks.

Six cases initially allowed removal. All 57 focused checks passed,
including a distinct source and destination, linked views, a client
tracking ref, a receiving branch and dependencies added after
approval.

<a id="history-edges-9"></a>

#### Historical base, comparison parent and root commit

Round 9 · [F-002](review-code.md#r9-f-002), [F-003](review-code.md#r9-f-003), [F-004](review-code.md#r9-f-004).

**Confirmed and repaired together.** A result can name genuine
objects and still describe a different comparison. Check the
recorded base and its merge relationship with the historical head.
Read the ordered parents directly from the commit, including at a
shallow boundary. For a true root, compute Git's empty tree ID in
the current object format. Reconcile the available parent number,
comparison segments and selector across the result and manifest.
Retain support for older records with fewer fields.

The initial graph checks exposed 24 failures. Ten more cases
exposed conflicting metadata. All 157 focused checks passed.
Resolver runs in SHA-1 and SHA-256 repositories preserved valid
roots, both merge parents and later advances of a branch. Wrong
edges, conflicting indices and unrelated histories stayed protected.

<a id="history-membership-9"></a>

#### History membership for results and older copies

Round 9 · [F-005](review-code.md#r9-f-005).

**Confirmed and repaired.** An exact object lookup also sees
borrowed and unreachable commits. Require the recorded commit to
be part of the current repository's history via a reference,
checkout or reflog. Use this test for results, older copies and
retries after a partial removal.

Ten of the new cases initially allowed a foreign history. All 97
focused checks passed. Separate probes distinguished an alternate
alone from one with a local branch. Annotated tags, detached linked
checkouts and reflog-only history remained usable.

<a id="foreign-store-9"></a>

#### Cache paths within another Git administration directory

Round 9 · [F-006](review-code.md#r9-f-006).

**Confirmed and repaired.** A cache can lie inside Git metadata
even when no ancestor has a child named `.git`. Reject bare,
separate and linked administration directories along the selected
store path. Renew that check on entry to a locked operation.

Eight cases initially failed, followed by three more with another
repository introduced while the operation waited for a lock.
All 32 focused checks passed, including the ordinary external store,
creation, handoff and a changed target after approval.

<a id="proof-enumeration-9"></a>

#### Repeated enumeration of proof siblings

Round 9 · [M-001](review-code.md#r9-m-001).

**Verified and applied.** Group proof entries by parent within
one verification. Check every required identity and retain the
parent-before-child order. Start a new enumeration on reinspection.

Across 15 measurements, three checks of a full result with 64
unrelated siblings went from nine scans and 621 entries to three
scans and 207 entries. Older copies went from eight or nine scans
to two. Late changes still stopped removal in every case.
All 301 runtime checks passed.

<a id="endpoint-identity-9"></a>

#### Sender identity and the repository actually selected by Git

Round 9 · [F-007](review-code.md#r9-f-007), [F-008](review-code.md#r9-f-008).

**Confirmed and repaired together.** Compare the physical sender
and receiver identities before contacting a local transport. Resolve
the actual Git directory, including a valid bare repository at the
literal address with an unusable inner marker, before considering
a suffixed address. Use this resolution for local readers too.

Five sender cases and 22 repository selection and reader cases
initially failed. All 65 focused checks passed. The checks cover
address aliases, independent senders, both valid repository layouts,
tracking refs and readers on both sides.

<a id="context-push-9"></a>

#### Previous checkouts used by a configured push

Round 9 · [F-009](review-code.md#r9-f-009).

**Confirmed and repaired.** Resolve a push source that starts
with a previous-checkout expression in the observing worktree's
Git context. Retain the selected branch even with a revision suffix.

Twelve cases initially lost a reader. All 79 focused checks passed.
Separate local and receiving probes kept ten working dependencies.
Six independent controls still allowed removal. Two alias forms
were already unusable before cleanup and supplied no positive
evidence.

<a id="remote-records-9"></a>

#### Dependencies supplied by named Git remote files

Round 9 · [F-010](review-code.md#r9-f-010).

**Confirmed and repaired.** Git can supply an address and exact
fetch or push inputs through a named file in `remotes` or
`branches`. Inspect the effective definition in each checkout,
including the implicit branch and configured overrides. Keep
unverifiable paths protected.

The initial tests exposed 23 failures, two more for precedence
and eight for unsafe definition paths. A new control expecting
removal failed after the change. I reverted that repair and
reproduced the problem with real local fetches. Overriding the
address in just one checkout left the other dependent. The control
now uses a common override and still requires removal. Separate
tests cover each one-sided override and overrides in both checkouts.

Four of the nine precedence cases failed before reapplying the
repair. All 161 focused checks then passed. Fetches remained usable
in both checkouts after every allowed removal in the paired probe.

<a id="provider-lookups-9"></a>

#### Target identity checks shared across local providers

Round 9 · [M-002](review-code.md#r9-m-002).

**Verified and applied.** Visit a target's administration
directories as needed within one inventory. Stop at the first
match and remember previously verified identities. An incomplete
walk blocks a decision that still needs the unreadable portion.

With eight candidate sources, the target walk count fell from eight
to one and identity checks from sixteen to two. Independent names
caused no walk. New inventories repeated the checks. The same
five failure and recovery controls kept their decisions, including
early matches, unresolved providers and a later successful read.
Late dependencies stopped removal. All 154 focused checks passed.

<a id="additional-owners-9"></a>

#### Repeated queries for one additional installation owner

Round 9 · [M-003](review-code.md#r9-m-003).

**Verified and applied.** Group existing upgrade paths by each
additional repository after identifying all owners. Keep the
enclosing ownership decision and content comparison specific to
each file. Renew the checks before publishing the next change.

For six files in one extra nested repository, each query of the
root, index, tree and conversion setting fell from six calls to
one. All six blob checks remained. The second nested repository
had its own query. Untracked outer siblings still passed and all
12 staged changes blocked publication, even with clean working
bytes. All 160 focused installation and workflow checks passed.

<a id="event-18"></a>

### Event 18 — Verification after ninth-round repairs

The [ninth review treatments](#event-17) passed the combined checks.
After the review consumers exited and the independent evidence was
verified, the round helper rejected release and hold. The device
identity of both the common Git directory and the private copy had
changed across a restart. The copy for round
`a8de50d1f9d44a586a444e7054ecea14` was retained with its original
active metadata and 381,652,307 bytes. The independent review
report and ledger were intact. The [second round](#event-3) still
lacks its original handoff credential. Neither area was removed.

The serial run of `python -m tests.run_pytest -n 0 --ff` with the verified
wheel and source distribution recorded 4,573 passes, 102 skips and
60 passing subtests. All earlier cases were present, with 211 new
regressions and controls. All 1,509 cleanup cases passed. The 24 scenario
variants in [tasks.md](tasks.md) map to explicit checks in 238 distinct
passing functions. The 128 working file hashes matched before and after.
The locally built wheel passed an end-to-end check with both hosts
in a disposable project. One round released 1,049,086 bytes of
directory contents while the other stayed active. A late addition
of 17 ignored assets invalidated approval. The original assets and
a real child process moved to the verified destination before
separate authorizations for the worktree, branch and registration.
The worktree went from 1,807,521 bytes to zero. Unrelated staging,
the other checkout and the independent report stayed intact.

The tagged `v0.7.33` upgrade command used the local worker in
place of release acquisition. All three host selections passed.
The dual installation blocked each local edit and replaced the
four clean committed customizations under [DEC-003](requirements.md).
Their content remained available through Git. Three unrelated
files were unchanged in each installation.

Package statement coverage reached 87.12%. Tracing 1,766 isolated
helper invocations across the five actions in a separate run of the same
cleanup cases gave combined helper coverage of 1,882 of 1,938
statements (97.11%). Native filesystem tests ran on macOS. Windows text
writes and Linux mount origins used controlled simulations. Git remotes
used temporary local fixtures or intercepted calls.

Both Ruff versions, project mypy, Bandit, Markdown lint, whitespace,
maintainer, distribution and archive checks passed. The stricter source
comparison verified seven pre-existing diagnostics and no new ones.
The helper passed its extra type checks. Both host installations matched
all 108 managed files and preserved 702 inputs.
Published menu metadata and the eight-language documentation were unchanged
since the [previous site and link checks](#event-4).

<a id="event-19"></a>

### Event 19 — Tenth review and independent reproductions

[Round 10](review-code.md#round-10) returned **FAIL** for the incremental review.

I reproduced all eight findings in disposable locations. The
[earlier mapping](#mapped-upstreams-9) now protects a normal
first upstream. The remaining prune is selected by the transport
itself from a named file. The [previous checkout](#context-push-9)
is resolved, but an additional push selector names another ref.
These are new effective inputs. They leave broader obligations
open without repeating a previously verified failing case.

The [recorded comparisons](#history-edges-9) now check actual
object relationships. The additional constraints are explicit
resolver input and feature status. The [store](#foreign-store-9)
already rejects visible Git ancestors. The shared child and a
second view of a mounted source require separate checks. The
list probes use an unmodified existing project. They do not
change the accepted legacy upgrade exception.

All three earlier savings were measured again. The additional
costs arise between proof calls, before enclosing content checks
and during pointer resolution. Each can be tested within one
observation. The confirmed behavior still determines the remedy.
No decision or repeated-failure stop condition arose.

<a id="resolver-inputs-10"></a>

#### Recorded parent and commit selection

Round 10 · [F-001](review-code.md#r10-f-001).

**Confirmed and repaired.** The target had the correct Git parent
edge while the resolver arguments explicitly selected a different
edge. Validate each recorded position, including type, against
the ordered commit parents. An explicit default selects the first
parent or the canonical root comparison. An omitted field adds
no such assertion. A concrete input ID can name an annotated tag.
Verify its peeled commit. Check historical HEAD against the recorded
checkout and avoid looking up a moving branch in today's repository.

The two attribution changes together exposed 44 failures in 73
new checks. All 73 passed after repair. I repeated the Bash resolver
cases, including changed inputs, stale and renewed grants, both
object formats and events after the selected commit. The explicit
type probe covers a Boolean that an earlier equality test had
treated as the integer one.

<a id="resolver-scope-10"></a>

#### Explicit feature attribution

Round 10 · [F-002](review-code.md#r10-f-002).

**Confirmed and repaired.** Compare the recorded resolution status,
source, path, explicit argument and branch with the envelope.
An explicit absence cannot enter a named selection. When both
sides specify a physical feature directory, check its identity.
An explicit directory in a linked checkout remains valid when
the evidence agrees. Branch resolution uses the original checkout.

The 73 checks above include 29 feature cases. Repeating the
real resolver comparison left contradictory results in place
and outside the named inventory. Consistent unattributed records
remained available only in the repository-wide view. Older
records with omitted optional fields remained usable.

<a id="push-tracking-10"></a>

#### Effective push tracking expressions

Round 10 · [F-003](review-code.md#r10-f-003).

**Confirmed and repaired.** A configured push expression can
refer to a different tracking ref even with no upstream configured.
Keep the base name and resolve symbolic prefixes in the reading
checkout before an ancestor or type suffix yields a plain object.
This includes previous checkouts, implicit names, push defaults
and file-based definitions.

Of 27 new checks, 22 reproduced an unprotected source. All passed
after repair. Twelve previously broken expressions and five
current-branch variants retained their successful dry runs.
Independent destinations remained usable and the empty export
repositories stayed empty. Two originally unavailable expressions
were recorded separately.

<a id="shared-rounds-10"></a>

#### Ownership of the shared directory and its mounted source

Round 10 · [F-004](review-code.md#r10-f-004), [F-005](review-code.md#r10-f-005).

**Confirmed and repaired.** The repository-level cache check
missed an independent Git owner at the shared rounds directory.
Check that directory before and inside the lifecycle lock and when
renewing manual authority. Keep its contents protected during
inventory. Permit private verification copies within a real round.

A mount above the cache base could also hide the owning repository.
Compare the device and filesystem path across visible mount points
and exclude paths shadowed by a deeper mount. I used real Git
repositories and a simulated mount table. I corrected an absent
fixture parent for the separate Git directory and repeated the
unmodified implementation. There were 33 behavioral failures
among 46 cases. All 46 passed after repair. The contention probe
preserved original work on rejection and allowed linked callers.

<a id="mapped-effects-10"></a>

#### Local effects of deleting a named remote branch

Round 10 · [F-006](review-code.md#r10-f-006).

**Confirmed and repaired.** Git's named push can prune a local
tracking ref selected by a legacy Pull rule. Neither a push URL
nor another configured fetch rule excludes that source. Derive
mappings from both applicable inputs. Use the established checks
for the disclosed tip, local history, client and receiving users,
changed authority and the result of the leased deletion. Retain
ambiguous mappings. A configured fetch URL takes precedence.

Of 33 new checks, 24 failed before repair and all passed afterward.
The 15 endpoint probes no longer removed any undisclosed local
ref. The twelve previously lost fetches remained usable. The
first upstream of an unborn branch also survived, including a
late mapping. Ordinary disclosed removal and genuinely unmapped
or overridden definitions remained available.

<a id="list-descriptions-10"></a>

#### Existing local descriptions in the command list

Round 10 · [F-007](review-code.md#r10-f-007), [F-008](review-code.md#r10-f-008).

**Confirmed and repaired.** Reading optional command descriptions
before an upgrade can encounter an unrelated directory, pipe,
linked file, unreadable file or invalid text. Check local file
type and location, avoid waiting on pipes and fall back separately
for each command. Render descriptions as literal terminal text,
including brackets. Escape terminal controls.

Thirteen of 19 cases failed before repair. The 19 passed afterward,
including a time-bounded pipe test. The real CLI listed all 28
commands in ten existing project layouts and kept ordinary local
translations. A first adjacent-suite command named an absent test
file and collected no tests. With the actual installer test path,
all 189 CLI, translation, retirement and installer cases passed.

<a id="proof-layout-10"></a>

#### Proof checks across optional records

Round 10 · [M-001](review-code.md#r10-m-001).

**Verified and applied.** Resolve the known result proof files
together. For an older copy, verify the metadata path and the
source before using HEAD to identify additional proof entries.
Resolve the actual names together, retaining the removal and
restoration order. Locked inspection and removal verify afresh.

With 64 additional siblings a full result visited 69 entries
instead of 207. A loose or packed branch visited 74 instead of
148. The first change also inspected branches of four copies
with invalid origins. I added an ordering check and rolled back
the affected change alone. Early rejection returned and six cost
checks reproduced the previous scans. After restoring the order
and sharing the final enumeration, all 62 focused checks passed.
Only the four eligible branches in the mixed group were read.

<a id="enclosing-owner-10"></a>

#### Membership in an enclosing checkout

Round 10 · [M-002](review-code.md#r10-m-002).

**Verified and applied.** Batch the index and staged-name queries
for each enclosing checkout. Preserve tracked-first deletion
diagnostics and consider both sets, including staged-only changes.
Resolve ambiguous spellings individually. Repeat ownership checks
before each publication.

All 16 cost cases reproduced excess queries. For six paths the
enclosing repository required two index calls and one difference
query instead of seven and six respectively. All six blob checks
remained when it owned all six paths. An independent enclosing
repository required only the two membership queries. Mixed, staged,
alias, independent and second-owner controls passed.

<a id="registration-index-10"></a>

#### Worktree registration pointer lookups

Round 10 · [M-003](review-code.md#r10-m-003).

**Verified and applied.** Within one inventory, group registrations
by their pointer and cache each observed worktree path resolution.
Keep duplicate matches and failed observations. Verify the selected
checkout's reciprocal links, branch, index and operation state
individually. Start over for reinspection and locked execution.

Six of nine new cases exposed repeated reads. For one, four and
eight registrations the pointer counts fell from 1, 16 and 64 to
1, 4 and 8. The separate path-resolution counts fell from 1, 16
and 64 to 1, 5 and 9, including the primary checkout. All nine
checks passed. Duplicate, inaccessible and changed pointers stayed
protected. A later inspection recovered after a read failure.

<a id="event-20"></a>

### Event 20 — Verification after tenth-round repairs

After all consumers exited and the independent report, obligations
and receipts were verified, the round helper removed 381,842,495
bytes of private directory contents. No copy remained for this
round. The [two retained copies](#event-18) were left intact.

A read-only check of the ten archived results recognized nine
matching feature names and fingerprints. Protection of the second
was consistent with its incomplete verification field. All seals
still matched. This checked attribution only. The active ledger
continues to protect results independently.

The [tenth review treatments](#event-19) passed the combined checks.
An initial installation run caught a stale helper before regeneration.
After refreshing the two local installations, all 682 workflow and
installation checks passed. I corrected the command list test labels
to refer to S15a and S15b and ran those 19 cases again.
Of the 141 obligations across ten rounds, 119 have independent
verification. At that point 22 checks remained open, eight new and fourteen from
earlier rounds. No scenario decision was pending.

The serial run of `python -m tests.run_pytest -n 0 --ff` with the verified
wheel and source distribution recorded 4,813 passes, 102 skips and
60 passing subtests. All earlier cases were present, with 240 new
regressions and controls. All 1,749 cleanup cases passed. The 24 scenario
variants in [tasks.md](tasks.md) map to explicit checks in 256 distinct
passing functions. The 128 working file hashes matched before and after.
The same 102 tests were skipped as in the prior run. PowerShell or
Windows requirements accounted for 94, filesystem spelling for six,
module loading for one and Git's handling of empty directories for one.

The locally built wheel passed an end-to-end check with both hosts
in a disposable project. One round released 1,049,086 bytes of
directory contents while the other stayed active. A late addition
of 17 ignored assets invalidated approval. The original assets and
a real child process moved to the verified destination before
separate authorizations for the worktree, branch and registration.
The worktree went from 1,823,627 bytes to zero. Unrelated staging,
the other checkout and the independent report stayed intact.

In a separate trial, four workers used the two installed helpers
across three checkouts for 13 reservations. The first eight released
2,363,370 bytes. Each of the four supported hold reasons kept its
copy until separate reinspection and authorization. A thirteenth
round stayed active until its own handoff. Replay, mismatched
identifiers and a late change failed safely. All 13 independent
reports, registrations, an unrelated edit and staging survived.

The tagged `v0.7.33` upgrade command used the local worker in
place of release acquisition. All three host selections passed.
The dual installation blocked each local edit and replaced the
four clean committed customizations under [DEC-003](requirements.md).
Their content remained available through Git. Three unrelated
files were unchanged in each installation.

In eight additional installations from the wheel, both command entries
matched the cleanup description for each language. The command list
displayed 28 distinct names in the same order. Each listing preserved
all 118 files outside Git metadata, including timestamps and modes.

Package statement coverage reached 86.96%. Tracing 2,095 isolated
helper invocations across the five actions in a separate run of the same
cleanup cases gave combined helper coverage of 2,000 of 2,057
statements (97.23%). Native filesystem tests ran on macOS. Windows text
writes and Linux mount origins used controlled simulations. Git remotes
used temporary local fixtures or intercepted calls.

Both Ruff versions, project mypy, Bandit, Markdown lint, whitespace,
maintainer, distribution and archive checks passed. The stricter source
comparison verified six pre-existing diagnostics and no new ones.
The initial assertion expected seven. An updated comparison with the
original nine diagnostics confirmed three resolutions, including the
optional description type in the installer.
The helper passed its extra type checks. Both host installations matched
all 108 managed files and preserved 702 inputs.
Published menu metadata and the eight-language documentation were unchanged
since the [previous site and link checks](#event-4).

<a id="event-21"></a>

### Event 21 — Eleventh review and verified cases

[Round 11](review-code.md#round-11) returned **FAIL** for the incremental review.

The earlier session ended after the distribution specialist finished.
The resumed coordinator confirmed the four receipts, the source and mirror identities,
the selected manifest and the test population. The existing reports and their evidence remained intact.
Seventeen of 22 incoming obligations were verified. The other five and nine new checks
required reinspection. Earlier proof layout, enclosing index and registration cost checks passed.
The three previous maintenance changes were rechecked separately from the two new suggestions.
The earlier reservation belongs to the interrupted invocation and remains protected.

<a id="storage-11"></a>

#### Known storage owners and historical evidence

Round 11 · [F-001](review-code.md#r11-f-001), [F-005](review-code.md#r11-f-005).

The original grant survived a new enclosing index. A simulated mount also provided the only reachable log for two types of historical data. The independent result and legacy controls distinguish this from ordinary, local history.

Cache inspection now accounts for bare repositories, files tracked by another index and staged deletions. It checks primary reflog paths when using historical evidence. Ordinary local history and unrelated untracked candidates still work.

<a id="attribution-11"></a>

#### Feature and comparison identity

Round 11 · [F-002](review-code.md#r11-f-002), [F-003](review-code.md#r11-f-003), [F-004](review-code.md#r11-f-004).

The corrected topic-branch fixture admitted contradictory coverage. The missing-base fixture had the merge base but lacked the named commit. A full ID with a peeling suffix also selected the wrong commit. The checks concern explicit evidence in saved records. Moving branch names cannot establish earlier tips.

The helper checks an explicit coverage status against feature attribution. A feature inferred from a branch must belong to its recorded checkout. Git resolves a fixed object name or parent expression against the recorded tip, including an explicit base without a separate manifest. The comparison leaves moving names and omitted optional fields alone.

<a id="readers-11"></a>

#### Worktree contents needed elsewhere

Round 11 · [F-006](review-code.md#r11-f-006), [F-007](review-code.md#r11-f-007).

An independent staging area kept its index but lost its working file. A named fetch through a tracked pointer changed from success to exit 128. An independent address remained usable. Both changes preceded execution.

The same literal index checks apply to worktrees and historical caches. They leave the enclosing index untouched. A tracked address used by another checkout remains a dependency even if its provider is elsewhere. An unrelated staged sibling and an independent address still allow removal.

<a id="installation-11"></a>

#### Current installation authority

Round 11 · [F-008](review-code.md#r11-f-008), [F-009](review-code.md#r11-f-009).

Direct forced installation replaced three different project files. Upgrade created a directory over both staged and unstaged parent deletions. The control with an unrelated deletion succeeded.

Direct installation checks the unrecorded destination against the selected host and language. Upgrade distinguishes a deleted file on the actual path from a deleted sibling. Initial guards also rejected identical repeat installs and an unrelated missing sibling directory. Three failing controls exposed that regression. Comparing the actual rendered content and limiting ancestor checks to matching paths restored those cases.

<a id="maintenance-11"></a>

#### Specification scope and repeated observations

Round 11 · [M-001](review-code.md#r11-m-001), [M-002](review-code.md#r11-m-002).

The specification report predates DEC-003. The present specification lists all sixteen decisions. Two registrations and one branch-only candidate also led to six ref scans and six configuration reads across three Git directories in one inspection.

The [specification review](review-spec.md) now identifies its historical scope. Each inventory shares ref and configuration observations per Git directory. The mixed fixture now measures three of each. The next inspection detects a newly configured reader.

<a id="event-22"></a>

### Event 22 — Verification after eleventh-round repairs

The focused run for [Round 11](review-code.md#round-11) exposed 20 failures
alongside 36 passing cases. All 27 cases in the initial repair selection
then passed. The [repeat installation and deletion controls](#installation-11)
identified three further failures. All 43 checks in the final installer
selection passed after narrowing the checks.

The complete project suite passed with 4,840 tests, 102 skips and 60 passing
subtests. The resolver and installation reliability cases ran separately.
All prior passing cases still passed. The 24 variants in [tasks.md](tasks.md)
have 268 distinct passing test functions with assertions on outcomes.
Package statement coverage was 86.76%. The host was macOS. The checks
used temporary repositories, local remotes and controlled substitutes
for other platforms.

Both installed entry points and the manifest matched the product.
Self-bootstrap checked 108 installed files and preserved 702 inputs.
The sdist and wheel built offline. In isolated projects the wheel installed
both hosts for each of eight languages. Each catalog listed the same 28
commands with one cleanup entry. Listing preserved all 118 files per project,
including their modes and timestamps. Strict site generation succeeded.
Across 48 pages, 4,596 internal links resolved, including 4,556 anchors.
Both Ruff versions, project mypy, Bandit, Markdown lint, whitespace,
maintainer and distribution checks passed.

The interrupted Round 11 reservation retained 382,058,083 bytes.
Fourteen checks and the two applied maintenance changes were ready for independent review.

<a id="event-23"></a>

### Event 23 — Twelfth review and independent comparisons

[Round 12](review-code.md#round-12) returned **FAIL** for the incremental review.

Eleven of fourteen incoming checks and both maintenance changes were verified. The three cases below concern distinct parts of the selected result or installation. Only the limited comparison produced a difference in reviewer assessments.

<a id="result-root-12"></a>

#### Independent Git ownership at the result root

Round 12 · [F-001](review-code.md#r12-f-001).

An ordinary result and a versioned result were both removed under fresh approval. Only the second lost an independent staging area. The enclosing-index checks worked in the earlier cases.

The existing Git storage check now runs on the result itself, before examining the enclosing container. The staged report remains in its own index. A fresh look rejects removal and applying an old grant leaves it untouched. Ordinary unversioned results remain eligible.

<a id="limited-scope-12"></a>

#### Limits of a single comparison

Round 12 · [F-002](review-code.md#r12-f-002).

The primary review identified a conflict between explicit coverage and the selector. The lifetime specialist found no effect on the repository identity. The confirmed selector rule still applies. With a real parent, both the partial control and the conflicting whole-feature claim led to deletion.

The shared comparison check now rejects a whole-feature claim from either restricted selector. Valid partial results still pass, as do legacy records that omit the field. The change does not impose a new archive format.

<a id="managed-spelling-12"></a>

#### Two spellings of one destination

Round 12 · [F-003](review-code.md#r12-f-003).

The standard and capitalized names identified the same directory. The standard spelling retained the project command. Forced installation through the alias replaced it. A distinct custom directory remained independent.

The installer and language refresh use the managed directory spelling when the filesystem confirms that both names identify the same directory. The manifest can then protect both command and helper. A separate custom directory still accepts a direct installation, and identical localized installations can run twice.

<a id="event-24"></a>

### Event 24 — Verification after twelfth-round repairs

[Round 12](review-code.md#round-12) retained its reports and independent
receipts. Its disposable copy went from 382,111,980 directory bytes to zero.

The three findings produced four failing cases with fourteen passing controls.
The scope check failed for both commit and uncommitted review. All eighteen
cases passed with the repairs. The full suite then passed with 4,847 tests,
102 skips and 60 passing subtests, including the separately run reliability
modules. The previous passing cases remained green. Across 24 scenario
variants, 269 distinct passing functions checked outcomes. Package statement
coverage was 86.78%.

Both Ruff versions, mypy, Bandit, whitespace, Markdown lint, maintainer and
distribution checks passed. Self-bootstrap matched 108 installed files and
preserved 702 inputs. Both archives built offline. In temporary projects
the wheel installed matching helper copies and localized commands for both
hosts in all eight languages. Each list contained 28 unique names and
preserved all 118 non-Git files. Documentation sources were unchanged from
the [strict build and link checks](#event-22).

Three original checks and their three narrower follow-ups required fresh review.

<a id="event-25"></a>

### Event 25 — Thirteenth review and disposition of outstanding checks

[Round 13](review-code.md#round-13) returned **PASS** for the incremental review.

The primary reviewer and three independent specialists completed all five passes.
The [result ownership](#result-root-12), [comparison scope](#limited-scope-12)
and [managed installation](#managed-spelling-12) checks resolved all six
obligations from [Round 11](review-code.md#round-11) and
[Round 12](review-code.md#round-12). The isolated suite matched the
[verified baseline](#event-24) case by case.

The directory comparison protects ordinary case variants. On this macOS
volume the separate Unicode probe in the review also identified a limitation
for custom direct Python callers. Only such a caller supplying its own
nonstandard directory spelling reached the overwrite. The shipped entry
points use the fixed managed spelling. [Event 28](#event-28) records the
correction and its controls.

<a id="event-26"></a>

### Event 26 — Handoff to complete review

[Round 13](review-code.md#round-13) closed the remaining checks without
new findings or suggestions. The coordinator verified the two result formats,
the four review receipts, the runnable checks and all retained evidence
before release. The temporary directory went from 382,115,901 bytes to zero.
[Round 14](review-code.md#round-14) subsequently covered all non-record evidence afresh.

<a id="event-27"></a>

### Event 27 — Complete review of the feature after incremental clearance

[Round 14](review-code.md#round-14) returned **FAIL** for the complete review.

The complete review covered all 144 non-record entries, including the
60 outside the previous incremental scope. It found two issues outside the
earlier follow-ups. The [incremental report](review-code.md#round-13) remains
an independent record for the same code state. Its evidence is preserved under
the complete result's attempts directory.

<a id="resolver-proof-14"></a>

#### Evidence for standalone uncommitted reviews

Round 14 · [F-001](review-code.md#r14-f-001).

A real resolver returned the repository and original tip. The result file list omitted that evidence. Without it, a scoped lookup found nothing. With the exact manifest, lookup and explicit removal worked. The missing-proof restriction is necessary for old results.

The review resource now requires the validated manifest for uncommitted results. The template and project copy agree. The resolver schema, envelope and rejection of legacy results without proof remain unchanged.

<a id="command-codec-14"></a>

#### Translated command assertions

Round 14 · [F-002](review-code.md#r14-f-002).

Both assertions passed on macOS with the default UTF-8 codec. With CP1252 as the implicit read codec, the ordinary and owned-link fixtures failed at byte offsets 49 and 39. The installed files already contained the expected UTF-8.

The two assertions now read the installed commands as UTF-8. Both the separate file and the owned-link control passed with CP1252 and UTF-8 defaults. No operating system setting changed.

<a id="worktree-history-14"></a>

#### Private worktree recovery paths

Round 14 · [M-001](review-code.md#r14-m-001).

The registration check accepts nine metadata files. Four of those files carry history scanned before removal. Repeating those four names 818 lines apart made the relationship difficult to check. The separate scan must keep both sides of each reflog entry.

The allowed metadata set and the reachability check now share WORKTREE_RECOVERY_PATHS. Its four members, scan order, remaining five allowed entries and private-ref policy are unchanged. All 21 history cases passed, including the live and stale paths.

<a id="event-28"></a>

### Event 28 — Verification after complete review

The [complete review](review-code.md#round-14) was archived with the earlier
incremental evidence intact. Its disposable directory decreased from
382,111,126 bytes to zero after all four consumers finished.

The new manifest instruction and a directory alias control both failed before
the changes, with seven passing controls. The alias came from the scoped
observation in [Round 13](review-code.md#round-13). A direct Python caller
using U+017F reached the same directory on macOS and could replace local
content. The directory comparison now uses the project's case-folding
convention and still requires physical identity. This also addresses the
observed spelling without a character-specific rule. All nine controls passed.
A separate project with its own output directory still installs normally.

The project suite passed with 4,848 tests, 102 skips and 60 passing subtests.
All earlier cases retained their results. The 24 scenario variants in
[tasks.md](tasks.md) have 269 distinct passing test functions with outcome
checks. Package statement coverage was 86.80%. The two reliability
modules ran separately. Other checks covered offline source and wheel builds,
both Ruff versions, mypy, Bandit, Markdown, whitespace, command distribution,
maintainer generation and installation parity. Regeneration matched 108 files
and preserved 702 inputs. Dual-host installs in eight languages from the wheel
each listed the 28 expected commands and kept the 118 installed files unchanged.

The changed review standard required a [fresh complete review](review-code.md#round-15)
of the entire selection, both follow-ups and the maintenance change.

<a id="event-29"></a>

### Event 29 — Complete acceptance review

[Round 15](review-code.md#round-15) returned **PASS** for the complete review.

The [review standard](#resolver-proof-14) changed after
[Round 14](review-code.md#round-14), so the primary reviewer and three
specialists examined all 144 selected files without carrying over prior
coverage. The checks covered eight contracts, five areas of the feature
and all 24 scenario variants.

The [standalone resolver check](#resolver-proof-14) found one eligible result
with the saved manifest and none without it. Removal required a separate
grant in the fixture. The [translated command assertions](#command-codec-14)
passed with both CP1252 and UTF-8 as defaults. The [worktree history check](#worktree-history-14)
confirmed that registration and recovery use the same four paths and retain
the existing rules for private refs and both reflog columns.

The isolated test groups matched the [project suite](#event-28) case by case.
Remote checks used local fixtures and controlled observations. Windows and
PowerShell were unavailable. The complete review closed both follow-ups and
the maintenance item without new findings or suggestions.

<a id="event-30"></a>

### Event 30 — Delivery and retained work

The [final report](review-code.md#round-15) and these records were checked
against the actual selected files, all 15 formal reports, the separate
maintenance results, component receipts and evidence digests. The history
accounts for 154 findings, 21 maintenance items and 155 follow-up checks.
The extra check was the installation timeout in [Round 2](review-code.md#round-2),
verified in [Round 3](review-code.md#round-3). No follow-up, maintenance item
or user decision remains open. Only the two process records changed during
publication. The selected fingerprint remained `sha256:728d7034533329d8cdc01aa0057d00a52c0da369ba29932ab3a5b84271f80856`.

After the final evidence handoff, the last disposable directory went from
382,113,095 bytes to zero. Three copies from interrupted rounds remain
under `/Users/xiaoming/.cache/codexspec/review/797fd308835574ea54a57974956066b8573c8b3d70922981ed7081842e60bc75/rounds`. At the last checks they held 1,148,732,111 bytes
in total. The reports and verification logs remain independent of these copies.

| Round | Directory | Bytes retained | Reason |
| --- | --- | ---: | --- |
| [Round 2](review-code.md#round-2) | `26e731fa8e87f00f27705f76e873ae62` | 385,021,721 | The original release credential was lost after interruption. |
| [Round 9](review-code.md#round-9) | `a8de50d1f9d44a586a444e7054ecea14` | 381,652,307 | A device identity change prevented a verified handoff. |
| [Round 11](review-code.md#round-11) | `0a83734977a03279e78b7c86c313d95b` | 382,058,083 | The original coordinator stopped. Its release authority did not transfer. |
