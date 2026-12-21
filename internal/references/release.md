# Releasing CodexSpec

This is the single maintained procedure for `codexspec:release`. It publishes this
repository to PyPI and GitHub and updates its Claude marketplace entry. The Skill
coordinates the workflow; `publish.sh` performs deterministic checks, build, upload
and tag operations. All paths below are relative to the selected release workspace.

## Authority and workspace

A user instruction to release authorizes the necessary version preparation, commits,
pushes, publication and verification. Reuse that authorization throughout; do not ask
again at each step. A request to inspect, design or test release tooling does not authorize
a real publication. Do not automatically merge feature PRs.

Read the selected checkout's AGENTS/CLAUDE, constitution, configuration and relevant
release requirements. Use its interaction language. Load
`internal/command_templates/fragments/workspace-routing.md` before any mutation.
For a project release, start from the repository's main checkout and use
`codexspec _worktree-helper route`. Require its `ready` result and use the returned
absolute maintenance workspace for all writes and commands. If an explicit selected
feature is still unmerged, explain that release requires merged main; do not silently
publish it or merge it. Preserve other checkouts and caller-owned changes.

Read the destination's actual entry/reference files; a session launched in another
checkout may have older skills loaded. Use the destination's own Python environment:
`uv sync --locked --extra dev --extra docs`. Verify imported source and CLI paths.
Fetch origin, inspect concurrent changes, and fast-forward the clean maintenance
workspace to origin/main when needed. Never force-push or discard local changes.
A dirty workspace from an interrupted release is handled by Recovery, not reset.
Resolve any helper preparation handoff under the shared routing instructions.

## Determine release identity before editing

Inspect current source version, reachable tags, PyPI version state, GitHub Releases,
marketplace ref/version and pending release changes. Resolve the repository identity
from the selected origin; do not infer another repository from the current shell.

First decide whether this is a fresh release or continuation of a known interrupted one.
Retain the selected version, source commit, notes path, artifact directory and completed
steps in the active task context and every interruption report. Corroborate them against
Git/files/remote state on resume. A version already prepared in source/CHANGELOG but
not fully published is a continuation candidate, not a reason to increment it again.
If existing evidence leaves multiple plausible release identities, ask only for the
missing identity. Never infer that a failed network request means a version is absent.

For a fresh release, run:

```bash
uv run --locked python -m internal.release next-version
# Explicit user version:
uv run --locked python -m internal.release next-version --version X.Y.Z
```

Parse its JSON. The default keeps current major/minor and increments patch:
0.7.30 -> 0.7.31, 1.2.3 -> 1.2.4. An explicit canonical X.Y.Z version wins, including
a deliberate series change. Inspect that exact version's remote state before edits.
An existing release is inspected for continuation/completion; never replace it.

## Prepare version and release text

1. Invoke the selected host's `codexspec:release-notes` with the chosen `--version`,
   explicit previous release/base and target where needed, and an output file outside
   tracked source for the GitHub body. On recovery reuse an existing matching changelog
   entry/notes instead of generating duplicate entries.
2. Update `pyproject.toml` and `src/codexspec/__init__.py` to the chosen version,
   run `uv lock`, then refresh the destination environment with
   `uv sync --locked --extra dev --extra docs`.
3. Run the destination's `codexspec init . --force --ai both`. Inspect the complete
   resulting diff. Its installation inventory must carry the chosen version. Resolve
   unexpected derived changes at their authoritative source; do not hand-edit outputs.
4. Leave marketplace ref/version at the preceding published release until the new tag
   exists. Public command selections and hook/helper paths must remain valid for the
   tag they currently reference.
5. Run applicable local gates: maintainer `--check`, command
   `--check-distribution`, static lint/security hooks, strict docs build, package build,
   package-content tests and twine check. Prepare static hooks with
   `uv run --locked --extra dev pre-commit run --all-files --hook-stage manual`.
   The guarded version commit runs the full suite once. Avoid a duplicate
   preparation run. Record diagnostic experiments separately. Never use SKIP,
   disable hooks or accept stale results. Verify both Git hooks are installed.
   Install a missing `pre-commit` hook with `uv run --locked --extra dev pre-commit install`.
   Install the independent native `pre-push` hook with
   `uv run --locked --extra dev python -m internal.pre_push --install`.
   Preserve unrelated hooks and custom hook paths. Resolve any
   installation conflict before proceeding. A skipped or failed required
   gate blocks release. Build verification archives in a dedicated directory and retain
   the actual upload attempt's archives separately. See [CI verification](ci.md).

The publisher does not edit versions, CHANGELOG, the index or marketplace metadata.
It never makes a Git commit. Version agreement is executable in `internal.release.versions`.

## Commit, push and wait for exact-commit CI/CD

The caller stages only the reviewed version, notes and intended generated changes.
Set `CODEXSPEC_FULL_CHECKS=1` for the `codexspec:commit-staged` invocation
against that exact index, including the guarded commit helper process and any
retry. Keep hooks enabled. Verify that the native pre-commit hook ran the full
suite including `pytest.mark.self_bootstrap` checks. If a hook changes files,
inspect and restage the intended corrections, then invoke the skill again with
fresh analysis and a new message. Follow helper-owned index protocols
when applicable. This release workflow does not alter the commit skill's contract.

After applicable local checks pass, push the version commit to main with an explicit
refspec, then retain its SHA. The independent native `pre-push` hook checks each
outgoing version, including the subsequent release tag and marketplace update.
If it fails, inspect the exact target with
`uv run --locked --extra dev python -m internal.pre_push --check HEAD`,
substituting the target SHA for `HEAD`. Resolve the failure before retrying.

Inspect all workflow runs and check suites for that exact SHA, including
the full platform matrix, build and applicable docs deployment.
For example, use `gh run list --commit <sha>` and paginated Actions API results for
complete inventory, then `gh run watch <run-id> --exit-status`. Re-list after completion
to find later-triggered dependent workflows. Match the run SHA, not merely its branch.

The version commit changes pyproject and must have the repository's CI workflow.
No run, pending, cancelled, skipped required work, failure or unverifiable state is
not a passing version gate. Repair failures normally, run local checks, commit through
commit-staged, push and verify the new SHA. Never publish a previous or failed target
by mistake. A concurrent main change requires inspection and renewed preparation/checks,
not a force push. Record every applicable run URL and terminal result.

For confirmed runner-capacity or API/network failures, preserve the target SHA,
run IDs, successful results and archive identities. Continue automatic waiting
and retry of unpassed work until all applicable verification succeeds; there is
no automatic retry-stop budget. Inspect actual logs/annotations before classifying
an external fault. A code/test failure requires diagnosis and repair. Retry only
failed jobs when the retained successes still apply, and re-list all jobs after
recovery; carried successful records are not new executions.

## Publish packages and tag

From the clean, verified version workspace run:

```bash
./publish.sh
```

The script verifies version records, clean source/main identity, absence of the target
tag, internal skill/distribution consistency, archive contents and package metadata.
It creates a new `dist/release-<version>.*` directory and retains it. It checks online
state, uploads exactly the wheel and sdist, verifies their online hashes, rechecks source
identity and then creates/pushes `v<version>`. Failures stop subsequent operations.
An existing index file directs you to Recovery rather than silently reuploading it.

`./publish.sh --test` uses TestPyPI and never publishes tags or marketplace changes.
It still requires a clean workspace, matching versions and valid distribution.
`--skip-tag` performs production package upload/verification only; it does not mean
the full release is complete. Use it only when the authorized workflow requires that
separation. Both modes retain artifacts. Never print credentials.

## GitHub Release and marketplace

Verify the remote tag peels to the checked version commit, and inspect its actual
tree for required command/helper/hook/review resources. Existing local tags alone do
not prove publication.

Inspect `gh release view v<version> --json tagName,name,body,isDraft,isPrerelease,url`.
If absent, create it for the existing tag with the generated notes file:

```bash
gh release create v<version> --verify-tag --title v<version> --notes-file <notes-file>
```

Do not use auto-generated notes in place of release-notes output. Distinguish a genuine
not-found response from access/network errors. If already present, compare its target,
title, body and publication state; reuse an exact completed match and stop on a conflicting
publication instead of editing it in place.

Only after the tag exists, update the CodexSpec marketplace entry's ref,
version and explicit command list together. Take public names from the tag's
`templates/commands/*.md` plus the two plugin compatibility files. Resolve
each to its tagged `./.claude/commands/codexspec/` file. Verify the root,
hook and standalone helper bytes against that tag. A tag with `cleanup.md`
must include the matching `cleanup-helper.py`. Keep internal entries private.

The distribution check validates the next bundle independently. Before changing
a future command set, record the published selection in `OFFLINE_MENUS` in
`internal/release.py` for shallow checkouts. Reject paths containing CR or LF
so entry boundaries are unambiguous. Hash the sorted command paths joined
with LF, with no trailing newline, as UTF-8 using SHA-256. Verify this
against the real tag. A changed menu requires full CI. Only an otherwise
unchanged ref/version update can qualify for the existing proof-based reuse.
Use structured JSON editing; preserve other entries and settings. If already matching,
skip the mutation and commit. Otherwise run relevant checks, stage the intended change,
invoke commit-staged, push and observe the new SHA's applicable remote checks.
If no workflows trigger under their actual filters, explicitly report that fact.

## Completion checks

- Remote tag resolves to the version commit that passed required CI/CD.
- `uv run --locked python -m internal.release verify-upload <artifact-directory>`
  returns `complete: true`: both non-yanked filenames and SHA-256 values match.
- GitHub Release exists for that tag with the intended notes and published state.
- Marketplace source/ref/version/components match the published tag.
- In a new external temporary environment install exactly `codexspec==<version>`
  from PyPI, verify installed package metadata and `codexspec version`, then initialize
  a temporary project with `--ai both --no-git` (use `--force` for an existing empty
  directory). Verify installed command sets and absence of internal release entries.
  Use the published package, not an editable checkout or a fallback local wheel.
- Report version, commit/tag, PyPI/GitHub Release links, marketplace status, local and
  remote verification, and retained archive paths. State incomplete steps plainly.

## Recovery

Inspect real state before each retry and preserve original archive bytes. Never delete
published files, move tags, overwrite a conflicting Release, force-push, skip hooks or
discard unrelated changes. Retrying a read-only check is safe; repeating a mutation
requires verifying it has not already completed.

| Observed state | Required continuation |
|---|---|
| Version edits or failed commit hook | Keep chosen version; inspect index/worktree, repair only intended files, invoke commit-staged again after fresh analysis |
| Commit exists, push failed | Verify its exact contents and current origin/main; push that commit after local checks, then observe its CI |
| CI incomplete/failed | Wait or fix; no upload until the intended version commit passes |
| No online files, no tag | Revalidate release identity and gates; a fresh script attempt is allowed |
| One online file | Run verify-upload on retained archives; require existing bytes to match, then upload only its reported missing filename with twine; recheck until both match |
| Both online files, no remote tag | Do not upload again; verify both hashes, clean version source, merged-main ancestry and exact-commit CI, then create a missing local tag at that SHA or push an existing equal local tag |
| Remote tag exists | Peel and compare to the verified release SHA; skip tag operations if equal, stop if different |
| GitHub Release exists | Compare publication state and notes; reuse an exact match, stop on differences |
| Marketplace already updated | Verify its tag/components and pushed commit/checks; skip duplicate edit/commit |
| Original archives unavailable after partial upload | Stop with the missing-evidence explanation; a rebuild is not proof of byte equality |
| HTTP/auth/network error | Preserve state and retry inspection when access recovers; never treat it as absence |

For partial upload, pass only filenames returned by the verified inventory, as separate
quoted arguments under the retained directory; never evaluate response text as shell code.
After any recovery upload, run verify-upload again and require `complete: true` before
tagging. An index propagation delay is an incomplete verification, not proof of failure
or permission to reupload. If main advanced, inspect that the release SHA remains merged,
confirm its exact CI and original archives, and tag that SHA rather than the newer HEAD.
If another actor publishes during a retry, re-read and compare state; stop on any mismatch.
