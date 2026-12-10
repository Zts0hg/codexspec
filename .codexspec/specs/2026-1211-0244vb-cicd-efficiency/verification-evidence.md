# Verification Obligations and Acceptance Evidence

## Status

Implementation acceptance remains pending: final serial hook, full parallel result,
native Actions matrix and fresh independent code review.
Historical discovery is preserved in [discovery-evidence.md](discovery-evidence.md).
No hosted execution-time improvement is claimed before observing the new target.

## Preserved Obligations

| Existing obligation | Full change | Proved marketplace pointer update | Equivalence limit |
| --- | --- | --- | --- |
| Static lint, formatting, security and dependency audit | Native hooks and full lint job | Applicable metadata hooks | No SKIP or hook bypass |
| Locked uv launcher/Git environment suite | Full serial lint job and local native hook | Successful immutable tag-source full proof | Distinct from floated pip matrix; retained for broad changes |
| Linux/macOS/Windows × Python 3.11/3.12 behavior | Every full suite, two matrix workers | Same tag-source full proof, exact relevant inventory | No generic PR/main result cache |
| Native Windows junction denial | Three real non-skipped cases on each Windows job | Same immutable tag's successful native steps | Local models never replace native execution |
| Package contents/build/Twine | Fresh actual archives and opt-in cases | Full tag-source build proof and fresh distribution/ref contract | Ordinary pytest skips four archive cases without CODEXSPEC_DIST_DIR |
| Marketplace ref/root/components/version | Independent committed-tag validation whenever changed | Independent validation plus trusted full proof | Full fallback does not hide a broken reference |
| Documentation build/deploy | Existing applicable workflows remain | Their unchanged trigger policy remains | Different dependency resolution not proved equivalent |
| Publisher integrity, installation, original bytes and ordering | Existing release gates remain | Existing release gates remain | Package → tag → marketplace; no new publication in this feature |
| Caller-owned index and native hooks | Fresh sanitized fixture environments, explicit identity, guarded commit | Same ownership rules | Cache holds variable names only, bounded by native Git binary/selectors |
| Exact-target remote observation | Observe every applicable target check | Aggregate applicable checks plus source provenance | Pending/cancelled/unpassed work is blocking |

## Representative Flows

| Flow | Historical execution | Implemented routing / evidence | Current evidence limit |
| --- | --- | --- | --- |
| Behavior or mixed code | Seven full suites per ordinary CI | Same seven obligations; six matrix suites use two workers | Exact feature CI pending |
| Documentation only | Strict i18n build and applicable deploy build | Retained; no unproved consolidation | Local strict build passed; no new docs publication |
| Version preparation | Full local preparation plus full native hook, then full CI | Manual static preparation; native full hook owns testing once; full CI retained | Native hook and CI pending |
| Marketplace ref/version only | Seven full suites; sampled run elapsed 64.13 min with capacity retries | Closed proof plus applicable current-target contracts | [Historical real-Git/API replay](evidence/marketplace-replay.json); new live publication outside scope |
| PR then equal-tree main | Seven full suites on each, despite equal source trees | Both complete; PR-only obsolete-run cancellation | Git/runtime/dependency equivalence not universally proved |

## Actual Local Checks

- Initial conservative policy controls: 35 passed; expected missing-module red captured first.
- Policy/fixture/launcher controls before the final boundary additions: 57 passed in 150.30 s.
- API incomplete-read/unexpected failure initially escaped assessment; reproductions retained;
  current fallback controls must pass before acceptance. No failed proof authorizes reuse.
- Referenced-tag validation initially required an unrelated unreleased current resource;
  real-Git regression failed, then the tag-owned resource graph fix passed both focused cases.
- Built wheel and sdist: success using isolated build tools/Hatchling 1.33.0.
- Real archive/distribution checks: 18 passed, including the opt-in archive cases.
- Twine: both archives passed.
- Strict eight-language MkDocs build: exit 0.
- Maintainer skill and command distribution checks: exit 0.
- Static preparation initially repaired whitespace/Markdown. Concurrent source edits also
  caused whole-tree pre-commit mutation detection; those attempts are not accepted as
  green. A stable, sequential final static pass is required.

## Timing and Coverage Controls

[Baseline case inventory](evidence/baseline-collection.json) contains 3,028 original
node IDs and product source hashes. Compare every original identity/outcome with
final executed JUnit; count additional controls separately. Compare actual covered
product lines between serial and parallel evidence, not just headline percentages.

[Git profiles](evidence/git-profile.json) retain the same 14 real cases, all passed.
Parent subprocess.run calls decrease from 1,368 to 1,081; variable-name discovery
no longer starts a process on each of 288 helper calls. The optimized first sample
was contended by full parallel tests/docs/static/build work and took 528.13 s;
it cannot establish isolated wall-time improvement over the 136.83 s baseline.
The isolated follow-up passed all 14 cases in 125.10 s versus 136.83 s (8.57% lower).
Catalogue discovery subprocesses are 288 → 1; fresh environment construction
cumulative time is 10.6071 → 0.4632 s. These measure this local sample and cannot
predict hosted runner queue time. Queue/retry intervals remain separate
from executed test time in all remote reporting.

## Existing Dependency Audit Scope Gap

The configured `uv tool run pip-audit` checks its isolated tool environment. Its
warning states that the active project environment is not being audited. The
configured hook passed, but this is not evidence of project dependency safety.
A separate locked dev+docs export audit reports advisories in ten existing
packages. Every affected version is unchanged from the baseline; newly added
pytest-xdist/execnet are not among those reported packages. No advisory is waived
or represented as a successful project-lock audit. See the retained
[report and version comparison](evidence/dependency-audit.json). Entries include
marker duplicates and are not independent exploit confirmations. Updating the
existing dependency set and correcting that pre-existing audit target need
separate dependency-governance work; this change preserves the existing hook and
discloses its actual coverage rather than expanding that claim.

## Self-Check Repair Before Acceptance

A real-Git regression exposed binary float rounding: an additional metadata field
changed from 1.0000000000000001 to 1.0 but appeared equal after parsing. The policy
now preserves exact decimal tokens and selects full verification for floating-point
metadata outside the closed proof. The interrupted first native hook is retained
as partial evidence only (660 passed, 58 skipped); its unchanged HEAD/staged tree
was confirmed. Final acceptance requires a fresh current-tree native run.

## Completed Local Milestones

The initial full parallel run passed 2,974 cases with 106 platform/opt-in skips
and 60 successful subtests in 2,264.31 s. Its JUnit has exactly 3,080 unique case
identities. [All 3,028 original collection identities are present](evidence/parallel-original-cases.json).
Later policy-only boundary repairs and actual-API fixture controls passed 71
focused policy/fixture/launcher cases; current-tree serial and native CI remain
pending. The long parallel elapsed time includes contention and is not an
isolated scheduling speed comparison.

[Independent wheel installation](evidence/consumer-install.json) resolved code
inside a fresh consumer environment, excluded xdist from the default install,
created 27 Claude commands and 27 Codex skills, retained both record templates
and excluded all maintainer commands. The consumer directory was temporary.

[Windows serial coverage](evidence/windows-serial-coverage.json) retains baseline
missing-line ranges intersected with the unchanged-source statement universe.
All 32 files' statement/missing counts match. It is a diagnostic reconstruction
from terminal output, not an original baseline JSON archive.

## Pending Acceptance

Final case/outcome/coverage comparison, isolated profile, serial native guarded
commit, stable static pass, exact-head Actions/native Windows observation, scenario
self-check, independent review and record-delivery reconciliation remain required.
