# CI/CD Verification Evidence

## Current Verification Scope

The current code has passed the complete local native serial hook and targeted
parallel controls. Exact-head six-combination Actions verification and independent
code review remain pending. Historical discovery is retained in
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
| Behavior/mixed code | Seven suites per ordinary CI | Same seven obligations; six matrix suites use two workers; native Actions pending |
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
| Current native serial hook | 2,988 passed, 106 platform/opt-in skips, 60 successful subtests; 980.540 s | Guarded code commit f010c8ffb859f33371668f8685a4edcb61e2163f; native JUnit/coverage |
| Initial complete parallel suite | 2,974 passed, 106 skips, 60 subtests; 2,264.211 s under contention | 3,080 unique JUnit cases; every original case present |
| Current policy/fixture/launcher controls | 71 passed | Actual Git repositories, API boundary controls and launcher probes |
| Original collection | 3,028 original IDs present in both complete runs; identical outcomes | [Case/line comparison](evidence/serial-parallel-comparison.json) |
| Product covered lines | Identical executed-line sets across 38 files; 5,828 / 6,795 statements | Same comparison; percentages alone are not used |
| Archive checks | 18 passed, including the opt-in archive cases | Actual wheel/sdist build and content verification |
| Maintainer/distribution | Both deterministic checks passed | Maintainer skill --check and --check-distribution |
| Strict docs | Passed | Eight-language MkDocs strict build |
| Twine | Both archives passed | Dedicated verification archive directory |
| Independent wheel install | Passed; default install excludes xdist; 27 Claude commands + 27 Codex skills; maintenance commands excluded | [Consumer evidence](evidence/consumer-install.json) |

The full parallel run predates 14 policy-only controls; the current targeted
parallel run and complete current native run include them. Current full native
Actions matrix execution is still required. Local serial/parallel elapsed times
have different resource/hook contexts and are not a scheduling speed ratio.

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

## Remaining Acceptance

Observe exact-head native Actions results and both required Windows sentinels;
compare actual controllable timing and coverage; complete scenario self-check,
independent review and process-record delivery validation.
