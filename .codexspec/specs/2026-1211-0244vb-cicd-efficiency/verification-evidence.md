# CI/CD Verification Evidence

## Current Verification Scope

These receipts are a source-bound snapshot for the code repair at 31c6c24.
Later commits that publish evidence and review records receive separate exact-head
checks. Their results and final acceptance are tracked in the two process records;
this snapshot does not claim verification of a later Git head.

The current reference-boundary repair passes all 93 policy cases, including 17
new source/format controls. Before repair, 14 of those new cases fail and three
positive controls pass. After repair all 17 pass, including real-Git cross-job
source movement, missing/malformed outputs, invalid tagged Python and no-execution
sentinels. The existing actual v0.7.32 reference also passes and exports its real
commit ([reference repair](evidence/reference-repair.json)). The normal full native
hook now passes at 31c6c24: 3,036 passes, 106 existing skips and 60 subtests in
2,452.212 seconds, preserving all original outcomes and covered unchanged product
lines. Exact-head run 48729254499 passes all six complete 3,141-case suites,
both three-pass/zero-skip native Windows reports, locked lint, real build, 18
archive cases, both Twine archives and aggregate. Every original CI outcome and
covered unchanged product line remains. All 3,125 native and 3,124 per-platform
cases from the prior accepted feature source also retain their outcomes/covered
unchanged lines; all 17 additional policy controls pass per suite. Fresh independent
acceptance remains required. The noncontemporaneous local duration is not a
claimed speedup.

The preceding complete source verification is a8e1c1c before this reference repair:
3,019 native passes, 106 existing skips and 60 subtests in 927.323 seconds;
every original case outcome and covered unchanged product line is retained.
Run 48703437857 succeeds on six complete 3,124-case suites, both zero-skip native
Windows reports, lint/build, 18 archive checks, Twine and aggregate. Those results
remain source-bound historical evidence, not acceptance of the new policy delta.
Public package/install inputs and the fa0040 runtime are byte-identical, so the
actual consumer/archive proof remains applicable to those unchanged inputs. The
proof-selection/Git/API function sources are unchanged; the historical replay is
retained at its original scope rather than claimed as a new live publication.

Earlier corrected-runtime head 8a62210 passes complete run 48686576879 attempt 1:
all six suites report 3,114 cases, all 3,027 original CI outcomes are retained and
no formerly covered unchanged product line is missing. Both native Windows reports
have three passes and zero skips. Lint, all 18 actual archive checks, build and
aggregate pass. Ten completed successful job logs and source-bound merge checkout
proof are retained in [Actions evidence](evidence/current-actions.json).

Historical run 48674014542 failed Linux 3.11 index ownership and macOS 3.11 detached
Git maintenance snapshot cases. Both defects were diagnosed and repaired while
retaining original assertions. No blind rerun of that failed source is used.

The initial implementation at f010c8f passed the complete local native serial
hook and targeted parallel controls; head 1a8b217 passed all six native Actions
combinations. Measurements below retain those explicit source identities.
Current code-review and
process-record delivery states are maintained separately in the two process
records. This audit reports verification observations, not a code-review verdict. Historical discovery is retained in
[discovery-evidence.md](discovery-evidence.md). Review/repair history belongs in
the separately maintained implementation and code-review process records.

## Preserved Obligations

| Obligation | Broad changes | Proved marketplace pointer update |
| --- | --- | --- |
| Static lint, format, security and dependency hook | Native hooks and full lint lane | Applicable metadata hooks |
| Locked uv launcher/Git environment suite | Full serial lint suite and native local hook | Trusted immutable tag-source full proof |
| Linux/macOS/Windows × Python 3.11/3.12 behavior | All six complete matrix suites, two workers | Same tag-source full proof with exact relevant Git inventory |
| Native Windows junction denial | Three non-skipped cases on each Windows job | Tag-source successful native verification steps |
| Package build/contents/Twine | Actual fresh archives and opt-in cases | Successful tag-source build proof and fresh ref/distribution contracts |
| Marketplace ref/root/components/version | Independent check whenever metadata changes | Independent ref check plus trusted full proof |
| Documentation build/deploy | Existing applicable workflows retained | Existing trigger policy retained |
| Publisher/install/bytes/ordering | Existing release safeguards retained | Existing release safeguards retained |
| Caller-owned index/native hooks | Guarded commits; fresh fixture environments and explicit identity | Same rules; cache payload contains variable names only |
| Exact-target remote observation | Every applicable target check | Current-target aggregate plus source provenance |

Unproved overlaps remain: the locked and floated dependency lanes, generic PR/main
reuse, separately resolved documentation builds and publisher source/integrity
checks. No SKIP, hook bypass, reduced matrix or paid runner expansion is introduced.

## Representative Flows

| Flow | Historical work | Current implementation / evidence |
| --- | --- | --- |
| Behavior/mixed code | Seven suites per ordinary CI | Same seven obligations; six complete two-worker matrix suites passed |
| Documentation only | Applicable strict build and deploy build | Both retained; local strict build passed |
| Version preparation | Full local preparation and full native hook before full CI | Manual-stage static preparation, then one native full hook; full CI retained |
| Marketplace ref/version only | Seven suites; sampled elapsed 64.13 minutes including capacity retries | Closed source proof and fresh metadata/ref contracts; [historical real-Git/API replay](evidence/marketplace-replay.json) |
| PR/equal-tree main | Seven suites on each target | Both complete; obsolete runs cancelled only within a PR |

A new live marketplace publication and a post-merge run of this unmerged feature
are outside the current experiment. Replay and static routing evidence are not
reported as live deployment results. Hosted queueing is not a completion-time SLA.

## Local Outcomes

| Check | Actual result | Evidence |
| --- | --- | --- |
| Initial native serial hook | 2,988 passed, 106 platform/opt-in skips, 60 successful subtests; 980.540 s | Guarded code commit f010c8ffb859f33371668f8685a4edcb61e2163f; native JUnit/coverage |
| Initial complete parallel suite | 2,974 passed, 106 skips, 60 subtests; 2,264.211 s under contention | 3,080 unique JUnit cases; every original case present |
| Initial policy/fixture/launcher controls | 71 passed | Actual Git repositories, API boundary controls and launcher probes |
| Original collection | 3,028 original IDs present in both complete runs; identical outcomes | [Case/line comparison](evidence/serial-parallel-comparison.json) |
| Product covered lines | Identical executed-line sets across 38 files; 5,828 / 6,795 statements | Same comparison; percentages alone are not used |
| Archive checks | 18 passed, including the opt-in archive cases | Actual wheel/sdist build and content verification |
| Maintainer/distribution | Both deterministic checks passed | Maintainer skill --check and --check-distribution |
| Strict docs | Passed | Eight-language MkDocs strict build |
| Twine | Both archives passed | Dedicated verification archive directory |
| Independent wheel install | Passed; default install excludes xdist; 27 Claude commands + 27 Codex skills; maintenance commands excluded | [Consumer evidence](evidence/consumer-install.json) |

The initial full parallel run predates 14 policy-only controls; the initial
71-control run and complete native f010c8f run include them. The six-combination
Actions execution passed for head 1a8b217 as recorded below. Local serial/parallel elapsed times
have different resource/hook contexts and are not a scheduling speed ratio.

## Retained Report Scope

The original f010c8f native XML is no longer available: a later nested probe
replaced the mutable default hook report. Its counts and original-case comparison
were extracted at completion; the source-bound coverage JSON and complete initial
parallel XML/log remain. The raw original collection plus that complete parallel
report establishes the 3,028 original identities. Native d469390 contains all
3,028 with identical outcomes and is retained as an immediate immutable XML copy.
Future retained execution reports are captured before any later probe can run.

The d469390 full native run completed 3,104 cases (2,998 successes, 106 existing skips,
60 successful subtests) in 791.684 seconds. Product totals match the earlier run,
but its response/deadline interleaving executes two different lines. A separate
native socket control deterministically executes both deadline shutdown and
late-write denial paths. Full current execution and final delivery remain gated
by the source-bound process records; matching percentages alone are not proof.

## Profile Measurements

The same 14 real Git/hook cases passed in every profile. Parent subprocess calls
are 1,368 → 1,081; catalogue discovery subprocesses are 288 → 1. The isolated
sample is 136.83 → 125.10 seconds (8.57% lower); fresh environment construction
cumulative time is 10.6071 → 0.4632 seconds. A contended optimized sample took
528.13 seconds and is retained separately. See [profiles](evidence/git-profile.json).
These are local observations, not projected hosted-runner queue savings.

[Windows serial coverage](evidence/windows-serial-coverage.json) reconstructs
baseline missing statement sets by intersecting terminal ranges with unchanged
source statement identities. All 32 nonempty files' statement/missing counts
match; this diagnostic is not an original baseline JSON archive.

## Existing Dependency Audit Scope Gap

The configured uv tool run pip-audit checks its isolated tool environment and
warns that the active project environment is not audited. Its passing result
is not evidence of project dependency safety. A separate locked dev+docs export
audit reports advisories in ten existing packages; every affected version is
unchanged by this feature. Newly added pytest-xdist/execnet are not among those
reported packages. No advisory is waived or presented as a green project-lock
audit. [The raw report and version comparison](evidence/dependency-audit.json)
retain marker duplicates and distinguish database findings from exploit proof.
Dependency upgrades and correction of that pre-existing audit target remain
separate dependency-governance work.

## Native Actions Outcomes

[Run 48646461313](https://github.com/Zts0hg/codexspec/actions/runs/48646461313)
passed on attempt 1 for PR head 1a8b2177743fcfc7c374443e247c5aaca6fdcdad.
The actually checked-out merge 01dedbad2f850811aea1cc15a0b6b65334f2895f has
exactly the same file tree (34fe45f3e5a1475146daf1222084c27523bb0b0c), with the
current main and PR head as its parents. Assessment, lint, all six suites, actual
archive build/content/Twine checks and aggregate verification passed. The two
marketplace-specific jobs are expected skips in this full-mode run. Both separate
native Windows sentinels contain three successes and zero skips/errors/failures.
[API identities, artifact IDs, hashes and measurements](evidence/native-actions.json).

| Platform / Python | Actual full-test step | Start delay after assessment |
| --- | --- | --- |
| Linux / 3.11 | 154 s | 2 s |
| Linux / 3.12 | 245 s | 2 s |
| macOS / 3.11 | 474 s | 603 s |
| macOS / 3.12 | 498 s | 303 s |
| Windows / 3.11 | 717 s | 2 s |
| Windows / 3.12 | 1,117 s | 2 s |

The run elapsed 1,229 seconds including hosted waiting and sequential build.
Historical Windows test steps range roughly 23–32 minutes; this observation is
11.95 / 18.62 minutes. Host load, source and environment differ, so these are
observed samples rather than a controlled hosted speed ratio. No retry was needed.
The macOS start delays are waiting, not test execution or failed attempts.

Every matrix suite reports 3,093 JUnit cases with zero failures/errors. Existing
platform/optional skips are 55 on macOS, 85 on Linux and 227 on Windows. The floated
dev-only environment's existing module-level mkdocs skip replaces two separately
collected docs tests with one module record; local dev+docs collected 3,094 cases.
Pytest 9.2 also renders several parameter IDs differently from locked local
pytest 9.0.2; raw string inequality is not reported as a dropped test. Original assertions remain; the launcher probe also asserts private report
ownership, and a native socket control checks deadline/disconnect interleaving. The local same-environment comparison
still proves every original case; actual Windows 3.11 missing-line sets match
the serial baseline exactly across all 32 nonempty product files.

## Scenario Self-Check

| Obligations | Verification |
| --- | --- |
| T02/T03 S1–S5; spec S04/S05/S07 | 69 real-Git/API/reference/aggregate controls; strict parsing, provenance and full fallback; source-bound marketplace replay |
| T04/T05 S1–S4; spec S08 | Eight cache/environment controls, unchanged original cases/lines and isolated 14-case profile |
| T06 S1/S3/S5; T08 S1–S3 | Six actual full matrix suites, locked lint, negative aggregate controls, serial native sentinels, hashed per-job JUnit/coverage; local archives/install/docs |
| T06 S2; spec S04 | Historical actual-object/API replay; no new live marketplace publication claimed |
| T06 S4; spec S06 | PR-only concurrency contract controls; distinct main verification retained; exact merge/head tree proof; generic cross-target reuse declined |
| T07; spec S02/S03/S09 | Hook-stage ownership inspected and exercised by guarded code commit; separate build/environment obligations and publisher integrity retained |
| T08 S4; spec S01/S11 | Six historical profiles and current live run; carried results, replay/live distinctions, queue versus executed timing explicitly recorded |
| T08 S5; spec S10 | Historical capacity recovery retained; actual run 48674014542 code failure was diagnosed as recycled lock identity and repaired, with original assertions retained; refreshed gates remain required |

Independent code review, its findings and treatment, and archive-delivery checks
are recorded only in [review-code.md](review-code.md) and
[implementation.md](implementation.md).

## Coverage across the ownership correction

The product source was unchanged during the earlier serial/parallel comparisons.
The subsequent ownership repair replaces `_distill_locked_index` in `commit_runtime.py`.
For that change, compare source hashes and map exact unchanged lines before/after
the replaced function, requiring every formerly covered unchanged product line
still to execute. Report the replaced function's actual coverage separately and
verify all preserved caller-index/foreign-lock/recovery assertions plus the added
recycled-identity and vanished-reservation controls. A raw line-number comparison
across edited code is not evidence of preserved or lost coverage. This method
keeps all other product source byte-identical and rejects unaccounted source edits.

The earlier b2f030 runtime passed the same 14 original profile IDs in 56.47
seconds, with 1081 parent subprocess calls and one catalogue discovery. Its
retained JSON reports python=3.9.6 without establishing that field's interpreter
role. The producing pytest log reports Python 3.11.13 at .venv/bin/python. Both
observations are retained; the metadata value is not assigned to a profiler or
collector without evidence.

The later fa0040 runtime has a separate 14-case observation: 73.89 seconds,
1081 parent subprocess calls and one catalogue discovery. Its pytest session log
confirms Python 3.11.13. These samples retain distinct runtime sources and do not
establish equivalent complete environments or a causal speed ratio. Agent-owned
heavy work was serialized; host/filesystem warmth and noncontemporaneous sampling
remain limits.

## Packaged ownership verification and historical capture

[Current consumer evidence](evidence/current-consumer.json) records actual old-to-new
wheel installation, normal helper update, fresh-project initialization and native
standalone partial-staging/idempotence checks. All 18 archive cases and both Twine
checks pass. Runtime/copies match the fa0040 source, public command counts remain
27 per host, and default installation excludes xdist. Wheel metadata and members
are unchanged; only the corrected runtime and RECORD bytes differ. The reference
policy repair does not change these public package/install inputs.

At the earlier bcaa616 capture on 2026-12-11, its native gate passed and its
exact-head matrix was pending. That completed run 48692809735 subsequently failed
the added Windows snapshot key, as retained in [Actions history](evidence/current-actions.json).
This is a historical observation. Use [Current Verification Scope](#current-verification-scope)
for the present source and remaining gates; package smoke checks never replace
native or platform obligations.
