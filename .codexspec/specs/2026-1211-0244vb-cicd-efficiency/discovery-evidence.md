# CI/CD Discovery Evidence

**Feature**: 2026-1211-0244vb-cicd-efficiency
**Inspected source**: e74b0ae4871ff4403f02fc38805321933b960fd1
**Collected**: 2026-12-11
**Status**: Verified discovery facts and bounded optimization candidates; not an approved design.

## Observed Delivery Time

Elapsed time below is workflow creation to final completion, including queueing,
retries and intervals between attempts. It is not CPU time. Parallel job durations
must not be added to claim wall-clock delay. Raw job records carried into a retry
are not new executions when runner, execution times and steps remain identical.

| Run | Elapsed minutes | Attempts | Observed full-suite executions |
| --- | ---: | ---: | ---: |
| [PR #90 before merge](https://github.com/Zts0hg/codexspec/actions/runs/48555134879) | 33.27 | 1 | 7 |
| [PR #90 after merge](https://github.com/Zts0hg/codexspec/actions/runs/48562147731) | 27.93 | 1 | 7 |
| [PR #88 final pre-merge run](https://github.com/Zts0hg/codexspec/actions/runs/47131762340) | 50.98 | 2 | 7 |
| [PR #88 after merge](https://github.com/Zts0hg/codexspec/actions/runs/47152723131) | 31.78 | 1 | 7 |
| [v0.7.32 version preparation](https://github.com/Zts0hg/codexspec/actions/runs/48593326913) | 53.83 | 2 | 8 |
| [v0.7.32 marketplace update](https://github.com/Zts0hg/codexspec/actions/runs/48605603962) | 64.13 | 3 | 7 |

The two release CI runs alone account for 117.96 minutes of sequential workflow
elapsed time. The local all-file pre-commit log spans approximately 32.03 minutes;
the version-commit helper log spans approximately 23.49 minutes. These local
figures are file creation-to-final-write estimates for whole commands, not precise
pytest durations. Both invocations selected the full pytest entry point without
an intervening implementation change.

## Verified Repetition and Its Limits

1. **Local release and commit hook**: `internal/references/release.md` requires
   local full tests/lint/hooks before committing; `.pre-commit-config.yaml` invokes
   `python -m tests.run_pytest -x --tb=short` again for a staged Python file. The
   release ran all-file pre-commit and then a guarded commit with native hooks.
   A check result was not reused between those invocations. Local hook input,
   index safety and interpreter/PATH isolation remain distinct obligations.
2. **CI lint includes a full suite**: `.github/workflows/ci.yml` runs all-file
   pre-commit in `Lint (Pre-commit)`. Its pytest hook runs the full suite, confirmed
   by the successful hook in the downloaded lint log. Six additional jobs each
   run the full suite with coverage. This establishes seven suite invocations
   in a normal CI run; it does not prove all seven environments interchangeable.
3. **Pre-merge and post-merge execution**: both triggers run the same CI workflow.
   PR #90's Linux log checks out synthetic merge commit
   `7cad5a0711985cd4e04082e3e87f081d9efdc54a`, not merely the API's PR head SHA.
   Its tree is `ec7c76e35f8e834a03341aa89f81222f9ac8ca48`, equal to PR head
   `7f79217` and final main commit `54414b5`. Both complete CI runs executed.
   PR #88's final head and merged main trees also match
   (`787f09bca33b40b4afa55536b82763b0f46d72c8`); its synthetic checkout has not
   been independently retrieved. Tree equality alone does not prove equality of
   every verification input, especially Git context, dependencies and environment.
4. **Release metadata triggers**: the version commit changes five files; its only
   Python change is `__version__`, with package/lock/installation versions and
   CHANGELOG synchronized. The marketplace commit changes only ref/version in
   `.claude-plugin/marketplace.json`. Both trigger the full matrix. Narrower
   verification is a candidate only after mapping all affected obligations,
   including the newly referenced immutable tag and package installation.
5. **Documentation builds**: main changes under `docs/**` or `mkdocs.yml` can
   trigger strict MkDocs builds in both Docs i18n Checks and Deploy Docs. The
   former currently performs a strict build and artifact upload, rather than
   additional translation-semantic checks. Dependency/environment differences
   must be accounted for before consolidating them. These builds were short
   relative to the Windows test path in the sampled runs.
6. **Package checks add real coverage**: four opt-in package tests in
   `test_package_contents.py` and `test_distill_review_packaging.py` skip when
   `CODEXSPEC_DIST_DIR` is absent. Building archives and exercising those cases
   is not equivalent to rerunning only the ordinary full suite. Local verification,
   remote CI and the publisher also build/check packages separately. Reusing a
   verified artifact requires exact byte/source identity and publication safeguards.
7. **No CI cancellation policy**: CI has no concurrency group for obsolete PR
   heads. New pushes can leave older PR checks running. That differs from the
   docs deployment's explicitly serialized, non-cancelling deployment policy.
   Changes that actually repair defects need fresh validation; their runs are not
   automatically redundant merely because they belong to the same PR.

## Long Execution and External Waiting

- Windows full-suite steps take approximately 23–32 minutes in this sample;
  Linux generally takes about 4–7 minutes and macOS about 8–15 minutes. Dependency
  installation is a small fraction of the Windows job span. A normal CI's critical
  path is usually Windows testing, so removing an extra Linux suite may reduce
  resource use without materially shortening that run's wall time.
- Version CI attempt 1 has one Windows HTTP client timeout. The unchanged rerun
  passed. The client in `tests/test_distill_review_interfaces.py` has a 3-second
  timeout; this observation does not establish the underlying scheduling or I/O
  root cause. Do not weaken the tested preview/staging behavior to hide it.
- macOS cancelled jobs had no runner and no executed test steps. GitHub annotations
  explicitly report hosted macOS arm64 capacity constraints and inability to acquire
  a runner. Each cancelled scheduling attempt lasted about 15 minutes. Successful
  results carried across retry records are not additional test runs.
- The package build job takes roughly 0.35–0.48 minutes in these runs and waits for
  lint plus every matrix result. Its wait is different from its own execution cost.

## Evidence Limits and Required Follow-up

- Current CI does not request pytest's per-case duration report. Gaps between
  timestamped verbose outcome lines are estimates affected by buffering, fixture
  setup and module transitions; they do not establish a slow individual test.
- Precise case/fixture/process profiling and a before/after experiment are still
  required before changing the expensive test implementation.
- Current branch protection returns an explicit “Branch not protected” 404 and
  repository rulesets are empty. The project's constitutional gates remain binding;
  absence of server-side rules does not authorize bypassing them.
- Check selection and reuse must preserve native Windows cases, Python/platform
  obligations, launcher isolation, package contents, installed behavior and failure
  semantics. Missing or untrusted evidence cannot count as a pass.
- No CI configuration, test behavior, release sequence or production setting has
  been changed during discovery.

## Sources and Retained Evidence

- [CI](../../../.github/workflows/ci.yml), `.pre-commit-config.yaml`,
  `.github/workflows/docs.yml`, `.github/workflows/docs-i18n.yml`,
  `internal/references/release.md`, `publish.sh`, and `tests/run_pytest.py` at the
  inspected source commit.
- [Extracted run/job baseline](evidence/ci-baseline.json), including source run URLs.
- Raw Actions run/job responses and selected job logs are retained, untracked,
  at `dist/cicd-efficiency-evidence/` in the selected feature workspace.
- Original release command logs and artifacts remain in the maintenance
  workspace's `dist/` directory, as recorded by `release-state-0.7.32.json` there.
