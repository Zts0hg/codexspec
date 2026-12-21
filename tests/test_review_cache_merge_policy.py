"""Merged feature inventories with direct reviews and older workflow evidence."""

import json
import shutil
from pathlib import Path, PureWindowsPath

import pytest

from tests import test_cleanup_runtime, test_feature_review_cache
from tests.cleanup_support import FEATURE, OTHER, approval, git, inspect, invoke, link, workspace
from tests.test_cleanup_runtime import cache_root, complete, review_result
from tests.test_feature_review_cache import (
    _commit_delivery,
    _historical_delivery,
    add_manifest,
    by_kind,
    finished,
    ledger,
    publish,
    reserve,
    review_key,
    scoped_result,
    set_publication_state,
)

_projects = test_cleanup_runtime._projects
project_root = test_cleanup_runtime.project_root
repo = test_cleanup_runtime.repo
windows_cache_root = test_cleanup_runtime.windows_cache_root
bare_cache_repo = test_feature_review_cache.bare_cache_repo


def test_older_direct_result_with_ledger(bare_cache_repo):
    repo = bare_cache_repo
    (first, second, loop), _ = _historical_delivery(repo)
    direct = first.with_name("sha256-" + "c" * 64)
    shutil.copytree(first, direct)
    fp = direct / "envelope.json"
    fp.write_text(fp.read_text().replace("a" * 64, "c" * 64))
    proposal = {Path(row["path"]): row for row in inspect(repo, feature=FEATURE)}
    invoke(repo, "apply", approval(proposal[loop], delete_ledger=proposal[loop]["id"]))
    after = {Path(row["path"]): row for row in inspect(repo, feature=FEATURE)}
    assert after[direct]["operation"] == "remove-result"
    assert proposal[direct]["operation"] == "remove-result"
    grant = approval(proposal[direct], delete_result=review_key(direct))
    grant.pop("dependencies_clear")
    invoke(repo, "apply", grant)
    assert not direct.exists() and first.exists() and second.exists()


@pytest.mark.parametrize("round_field", ["number", "none", "old-id"])
@pytest.mark.parametrize("declared", [True, False])
def test_ledger_presence_and_layout(repo, round_field, declared):
    _commit_delivery(repo, OTHER)
    job = reserve(repo, OTHER)
    other = scoped_result(repo, job, OTHER)
    publish(repo, job, other)
    invoke(repo, "finish", complete(job))
    own = review_result(repo)
    loop = ledger(cache_root(repo) / "loops" / (FEATURE[:16] + ".json"), [review_key(own)])
    data = json.loads(loop.read_text())
    if not declared:
        data.pop("feature")
    if round_field != "none":
        data["rounds"][0]["round"] = 1 if round_field == "number" else "c" * 32
    loop.write_text(json.dumps(data))
    items = by_kind(repo)
    assert "ledger" in items and items["ledger"]["operation"] == "remove-ledger", "initial"
    invoke(repo, "apply", approval(items["result"], delete_result=review_key(own)))
    invoke(repo, "apply", approval(items["ledger"], delete_ledger=items["ledger"]["id"]))
    assert other.exists() and not loop.exists()


@pytest.mark.parametrize(
    "change", ["normal", "base-null", "base-empty", "base-null-committed", "partial", "complete", "late-null"]
)
def test_attribution_metadata(bare_cache_repo, change):
    repo = bare_cache_repo
    (first, second, loop), _ = _historical_delivery(repo)
    env = first / "envelope.json"
    manifest = first / "manifest.json"
    data = json.loads(env.read_text())
    meta = json.loads(manifest.read_text())
    if change.startswith("base"):
        meta["target"]["base_ref"] = data["target"]["base_ref"] = "" if change == "base-empty" else None
        if change == "base-null-committed":
            data["target"]["selector"] = meta["selector"] = "committed"
    if change == "late-null":
        meta["target"]["base_ref"] = None
    if change in ("partial", "complete"):
        data["requirements_coverage"]["status"] = change
        meta["target"]["complete_feature"] = change == "partial"
    env.write_text(json.dumps(data))
    manifest.write_text(json.dumps(meta))
    rows = {Path(row["path"]): row for row in inspect(repo)}
    assert (rows[first]["operation"] == "remove-result") == (change == "normal"), rows[first]["reason"]


def test_feature_grant_does_not_ask_for_occupancy(repo, monkeypatch):
    from codexspec import cleanup_runtime as rt

    result, loop, key = finished(repo)
    monkeypatch.chdir(repo)

    def unexpected(*args):
        pytest.fail("A merged feature does not require standalone use checks")

    monkeypatch.setattr(rt, "complete_ledger", unexpected)
    monkeypatch.setattr(rt, "references_in", unexpected)
    current = rt.Repository()
    rows = {r["kind"]: r for r in rt.cache_inventory(current, FEATURE)}
    grant = approval(rows["result"], delete_result=key)
    grant.pop("dependencies_clear")
    rt.apply(current, grant)
    assert not result.exists() and loop.exists()


@pytest.mark.parametrize("declared", [True, False], ids=["named", "timestamp"])
@pytest.mark.parametrize("layout", ["direct", "ledger-output", "unbound-round"])
def test_reachable_history_keeps_verified_legacy_ledger_selectable(bare_cache_repo, declared, layout):
    repo = bare_cache_repo
    (first, second, loop), _ = _historical_delivery(repo)
    if declared:
        record = json.loads(loop.read_text())
        record["feature"] = FEATURE
        loop.write_text(json.dumps(record))

    # Retired absolute feature paths remain identifiable without consulting the
    # loop. The same fingerprint can also appear in an unrelated modern round.
    manifest = json.loads((first / "manifest.json").read_text())
    data = json.loads((first / "envelope.json").read_text())
    data["requirements_coverage"]["feature"] = manifest["feature"]["path"]
    if layout == "unbound-round":
        job = reserve(repo)
        output = Path(job["work"]).parent
        (output / "report.md").write_text("independent round")
    else:
        output = first
        if layout == "direct":
            output = first.with_name("sha256-" + "c" * 64)
            shutil.copytree(first, output)
            data["target"]["fingerprint"] = output.name.replace("-", ":")
        (output / "manifest.json").unlink()
    (output / "envelope.json").write_text(json.dumps(data))
    if layout == "unbound-round":
        invoke(repo, "finish", complete(job))
        assert review_key(output) == review_key(first)

    rows = {Path(row["path"]): row for row in inspect(repo, feature=FEATURE)}
    assert rows[output]["operation"] is None and rows[second]["operation"] == "remove-result"
    assert rows[loop]["merged"] is True and rows[loop]["operation"] == "remove-ledger"
    invoke(repo, "apply", approval(rows[loop], delete_ledger=rows[loop]["id"]))
    assert not loop.exists() and first.is_dir() and second.is_dir()
    after = {Path(row["path"]): row for row in inspect(repo, feature=FEATURE)}
    assert after[output]["operation"] is None and (output / "report.md").is_file()


@pytest.mark.parametrize("bound", [False, True], ids=["work-only", "published"])
@pytest.mark.parametrize("state", ["active", "retained", "released"])
def test_interrupted_after_work_removal_requires_fresh_approval(repo, monkeypatch, state, bound):
    from codexspec import cleanup_runtime as rt

    job = reserve(repo)
    work = Path(job["work"])
    folder = work.parent
    if bound:
        publish(repo, job, scoped_result(repo, job))
    set_publication_state(repo, job, state, monkeypatch)
    (before,) = inspect(repo, feature=FEATURE)

    def grant(row):
        if bound:
            assert row["operation"] == "remove-result"
            return approval(row, delete_result=review_key(folder))
        if row["operation"] == "release-hold":
            assert state == "retained"
            return approval(row, release_hold=job["round"])
        assert row["operation"] == "remove-copy"
        return approval(row)

    original = grant(before)
    remove_tree = rt.remove_tree

    def interrupt_after_work(path, *args, **kwargs):
        result = remove_tree(path, *args, **kwargs)
        if path == work:
            raise OSError("interrupted after work removal")
        return result

    with monkeypatch.context() as patch:
        patch.chdir(repo)
        patch.setattr(rt, "remove_tree", interrupt_after_work)
        with pytest.raises(OSError, match="interrupted after work removal"):
            rt.apply(rt.Repository(), original)
    assert not work.exists() and (folder / "owner.json").is_file()
    (retry,) = inspect(repo, feature=FEATURE)
    assert Path(retry["path"]) == folder and retry["round"] == job["round"]
    invoke(repo, "apply", original, error="changed")
    refreshed = grant(retry)
    invoke(repo, "apply", {**refreshed, "authorized": False}, error="authorization")
    if bound:
        assert (folder / "report.md").read_text() == "report"
        invoke(repo, "apply", approval(retry), error="explicit result approval")
    outcome = invoke(repo, "apply", refreshed)
    assert outcome["status"] == "removed" and not folder.exists()


def test_retired_direct_checkout_accepts_native_and_git_windows_paths():
    from codexspec import cleanup_runtime as rt

    checkout = PureWindowsPath("C:/src/project-codexspec-worktrees") / FEATURE
    spec = checkout / ".codexspec/specs" / FEATURE
    manifest = {
        "repository": {"root": checkout.as_posix(), "current_branch": FEATURE},
        "feature": {"path": str(spec)},
    }
    assert rt.direct_checkout(manifest, checkout, FEATURE)
    manifest["repository"]["root"] = str(checkout)
    manifest["feature"]["path"] = spec.as_posix()
    assert rt.direct_checkout(manifest, checkout, FEATURE)
    manifest["feature"]["path"] = str(spec.with_name(OTHER))
    assert not rt.direct_checkout(manifest, checkout, FEATURE)
    manifest["feature"]["path"] = str(spec)
    manifest["repository"]["root"] = str(checkout.with_name(OTHER))
    assert not rt.direct_checkout(manifest, checkout, FEATURE)
    manifest["repository"].update(root=str(checkout), current_branch=OTHER)
    assert not rt.direct_checkout(manifest, checkout, FEATURE)


@pytest.mark.parametrize("kind", ["result", "ledger"])
def test_empty_parent_prune_failure_preserves_measured_success(repo, monkeypatch, kind):
    from codexspec import cleanup_runtime as rt

    folder, loop, key = finished(repo)
    rows = by_kind(repo)
    grant = approval(rows["result"], delete_result=key)
    if kind == "ledger":
        invoke(repo, "apply", grant)
        grant = approval(rows[kind], delete_ledger=rows[kind]["id"])
    target = folder if kind == "result" else loop
    parent = target.parent
    rmdir = Path.rmdir

    def deny_empty_parent(path):
        if path == parent:
            assert not target.exists() and not any(path.iterdir())
            raise PermissionError("cannot remove empty parent")
        return rmdir(path)

    monkeypatch.chdir(repo)
    monkeypatch.setattr(Path, "rmdir", deny_empty_parent)
    outcome = rt.apply(rt.Repository(), grant)
    assert not target.exists() and parent.is_dir()
    assert outcome["status"] == "removed"
    assert outcome["bytes_before"] == rows[kind]["bytes"] > 0 and outcome["bytes_after"] == 0
    warning = outcome["prune_warning"]
    assert warning["path"] == str(parent) and isinstance(warning["reason"], str) and warning["reason"]


@pytest.mark.parametrize("neighbor", ["file", "redirect", "ordinary"])
def test_unavailable_sibling_preserves_measured_removal(repo, neighbor):
    folder, loop, key = finished(repo)
    sibling = loop.parent / ("notes" if neighbor == "ordinary" else "results")
    if neighbor == "redirect":
        external = repo.parent / "unrelated"
        external.mkdir()
        note = external / "notes"
        link(external, sibling)
    else:
        note = sibling
    note.write_text("keep this")
    row = by_kind(repo)["result"]
    assert row["operation"] == "remove-result" and row["bytes"] > 0
    outcome = invoke(repo, "apply", approval(row, delete_result=key))
    assert outcome["status"] == "removed"
    assert outcome["bytes_before"] == row["bytes"] and outcome["bytes_after"] == 0
    assert not folder.exists() and loop.is_file() and note.read_text() == "keep this"
    if neighbor == "redirect":
        assert sibling.is_symlink()


@pytest.mark.parametrize("stage", ["bind", "finish"])
@pytest.mark.parametrize("redirect", ["scope", "rounds"])
def test_handoff_ignores_redirected_sibling(repo, stage, redirect):
    other = reserve(repo, OTHER)
    scope = Path(other["scope"])
    path = scope if redirect == "scope" else scope / "rounds"
    moved = path.rename(repo.parent / "relocated")
    link(moved, path)
    job = reserve(repo)
    work = Path(job["work"])
    if stage == "bind":
        output = scoped_result(repo, job)
        assert publish(repo, job, output)["status"] == "bound"
        assert (output / "review-origin.json").is_file() and work.is_dir()
    else:
        assert invoke(repo, "finish", complete(job))["status"] == "removed"
        assert not work.parent.exists()
    assert path.is_symlink() and (moved / Path(other["work"]).relative_to(path)).is_dir()


@pytest.mark.parametrize("stage", ["bind", "finish"])
@pytest.mark.parametrize("conflict", ["duplicate", "legacy-duplicate", "own-redirect"])
def test_handoff_rejects_ambiguous_or_redirected_target(repo, monkeypatch, stage, conflict):
    from codexspec import cleanup_runtime as rt

    job = reserve(repo)
    work = Path(job["work"])
    output = scoped_result(repo, job)
    request = {"round": job["round"], "token": job["token"], "fingerprint": review_key(output)}
    if conflict in ("duplicate", "legacy-duplicate"):
        root = cache_root(repo)
        scope = root if conflict == "legacy-duplicate" else root / "features" / OTHER
        (scope / "rounds" / job["round"]).mkdir(parents=True)
    else:
        scope = Path(job["scope"])
        moved = scope.rename(repo.parent / "relocated")
        link(moved, scope)
        work = moved / work.relative_to(scope)
    monkeypatch.chdir(repo)
    with pytest.raises(rt.BlockedError, match="round|unsafe"):
        if stage == "bind":
            rt.bind_result(rt.Repository(), request)
        else:
            rt.finish(rt.Repository(), complete(job))
    assert work.is_dir() and not (work.parent / "review-origin.json").exists()
    assert json.loads((work.parent / "owner.json").read_text())["state"] == "active"


def obstruct_legacy_rounds(repo, obstacle):
    rounds = cache_root(repo) / "rounds"
    rounds.parent.mkdir(parents=True, exist_ok=True)
    moved = repo.parent / "old-rounds"
    if rounds.is_dir():
        rounds.rename(moved)
    else:
        moved.mkdir()
    if obstacle == "redirect":
        link(moved, rounds)
        note = moved / "unrelated"
    else:
        note = rounds
    note.write_text("keep this")
    return moved, note


@pytest.mark.parametrize("obstacle", ["file", "redirect"])
@pytest.mark.parametrize("stage", ["begin", "bind", "finish", "apply"])
def test_scoped_round_skips_unavailable_legacy_container(repo, obstacle, stage):
    if stage == "apply":
        folder, loop, key = finished(repo)
        grant = approval(by_kind(repo)["result"], delete_result=key)
    elif stage != "begin":
        job = reserve(repo)
    _, note = obstruct_legacy_rounds(repo, obstacle)
    if stage == "begin":
        job = reserve(repo)
        assert Path(job["work"]).is_dir() and Path(job["scope"]) == cache_root(repo) / "features" / FEATURE
    elif stage == "bind":
        output = scoped_result(repo, job)
        assert publish(repo, job, output)["status"] == "bound"
        assert (output / "review-origin.json").is_file()
    elif stage == "finish":
        assert invoke(repo, "finish", complete(job))["status"] == "removed"
        assert not Path(job["work"]).parent.exists()
    else:
        assert by_kind(repo)["result"]["operation"] == "remove-result"
        assert invoke(repo, "apply", grant)["status"] == "removed"
        assert not folder.exists() and loop.is_file()
    assert note.read_text() == "keep this"
    if obstacle == "redirect":
        assert (cache_root(repo) / "rounds").is_symlink()


@pytest.mark.parametrize("obstacle", ["file", "redirect"])
def test_legacy_round_still_rejects_its_own_unavailable_container(repo, monkeypatch, obstacle):
    from codexspec import cleanup_runtime as rt

    job = invoke(repo, "begin", {"feature": FEATURE})
    (row,) = inspect(repo, feature=FEATURE)
    assert row["operation"] == "remove-copy"
    moved, note = obstruct_legacy_rounds(repo, obstacle)
    folder = moved / job["round"]
    owner = (folder / "owner.json").read_bytes()
    monkeypatch.chdir(repo)
    current = rt.Repository()
    with pytest.raises(rt.BlockedError):
        rt.begin(current, {"feature": FEATURE})
    with pytest.raises(rt.BlockedError):
        rt.finish(current, complete(job))
    with pytest.raises(rt.BlockedError):
        rt.apply(current, approval(row))
    assert (folder / "owner.json").read_bytes() == owner and (folder / "work").is_dir()
    assert note.read_text() == "keep this"


def test_unreadable_legacy_entries_keep_independent_feature_grant(repo, monkeypatch):
    from codexspec import cleanup_runtime as rt

    folder, loop, key = finished(repo)
    standalone = review_result(repo, None)
    monkeypatch.chdir(repo)
    current = rt.Repository()
    request = {"scope": "cache"}
    before = {Path(row["path"]): row for row in rt.inspect(current, request)["cache"]}
    grant = approval(before[folder], delete_result=key)
    grant.pop("dependencies_clear")
    idle = approval(before[standalone], delete_result=review_key(standalone))

    # Deny specific lookups without depending on directory modes or the test user's privileges.
    root = cache_root(repo)
    rounds = root / "rounds"
    rounds.mkdir()
    loops = root / "loops"
    loops.mkdir()
    result = root / "results" / ("sha256-" + "b" * 64)
    mirror = root / "mirrors" / "old"
    for path in (result, mirror):
        path.mkdir(parents=True)
        (path / "note").write_bytes(b"keep")
    denied = {rounds / ".git", loops / ".git", result}
    seen = set()
    lstat, iterdir = Path.lstat, Path.iterdir

    def limited_stat(path):
        if path in denied:
            seen.add(path)
            raise PermissionError("lookup denied")
        return lstat(path)

    def limited_listing(path):
        if path == mirror:
            seen.add(path)
            raise PermissionError("listing denied")
        return iterdir(path)

    with monkeypatch.context() as patch:
        patch.setattr(Path, "lstat", limited_stat)
        patch.setattr(Path, "iterdir", limited_listing)
        rows = {Path(row["path"]): row for row in rt.inspect(current, request)["cache"]}
        assert seen == denied | {mirror}
        assert rows[standalone]["operation"] is None
        with pytest.raises(rt.BlockedError, match="changed"):
            rt.apply(current, idle)
        selected = rt.inspect(current, request | {"feature": FEATURE})["cache"]
        assert {Path(row["path"]) for row in selected} == {folder, loop}
        assert next(row for row in selected if row["id"] == grant["id"])["snapshot"] == grant["snapshot"]
        assert rt.apply(current, grant)["status"] == "removed"

    assert not folder.exists() and loop.is_file() and (standalone / "report.md").read_text() == "report"
    for path in (result, mirror):
        assert (path / "note").read_bytes() == b"keep"


def _review_with_fixed_base(repo, folder, feature_path=None, *, suffix=""):
    # A temporary branch adds a commit above the reviewed HEAD. Its tip is
    # disposable, while the recorded merge base stays reachable from main.
    base = git(repo, "commit-tree", "HEAD^{tree}", "-p", "HEAD", "-m", "temporary comparison").stdout.strip()
    git(repo, "branch", "review-base", base)
    assert not (folder / "manifest.json").exists()
    envelope = folder / "envelope.json"
    data = json.loads(envelope.read_text())
    assert git(repo, "merge-base", "HEAD", base).stdout.strip() == data["target"]["merge_base_sha"]
    data["target"]["base_ref"] = base + suffix
    if feature_path is not None:
        data["requirements_coverage"]["feature"] = str(feature_path)
    envelope.write_text(json.dumps(data))
    return base


def _prune_review_base(repo, base):
    # This branch was never checked out. Removing its ref also retires its
    # own reflog, so the temporary repository needs no global reflog expiry.
    git(repo, "update-ref", "-d", "refs/heads/review-base", base)
    assert base not in git(repo, "rev-list", "--all", "--reflog").stdout.splitlines()
    git(repo, "prune", "--expire=now")
    assert git(repo, "cat-file", "-e", base, check=False).returncode != 0


@pytest.mark.parametrize("feature", [FEATURE, None], ids=["merged", "standalone"])
@pytest.mark.parametrize("suffix", ["", "^0", "^{commit}", "~1"])
def test_bound_result_after_fixed_base_is_pruned(repo, feature, suffix):
    job = reserve(repo, feature)
    folder = scoped_result(repo, job, feature)
    base = _review_with_fixed_base(repo, folder, suffix=suffix)
    assert publish(repo, job, folder)["status"] == "bound"
    invoke(repo, "finish", complete(job))
    (before,) = inspect(repo, feature=feature)
    assert before["operation"] == "remove-result"
    _prune_review_base(repo, base)
    (row,) = inspect(repo, feature=feature)
    assert Path(row["path"]) == folder and row["feature"] == feature
    if feature is None:
        assert row["operation"] is None
        invoke(repo, "apply", approval(before, delete_result=review_key(folder)), error="changed")
        assert (folder / "report.md").is_file()
    else:
        assert row["merged"] is True and row["operation"] == "remove-result"
        invoke(repo, "apply", approval(row, delete_result=review_key(folder)))
        assert not folder.exists()


@pytest.mark.parametrize("suffix", ["", "^0"])
def test_retired_result_needs_ledger_after_fixed_base_is_pruned(repo, suffix):
    checkout, registration = workspace(repo)
    folder = review_result(repo)
    base = _review_with_fixed_base(repo, folder, checkout / ".codexspec/specs" / FEATURE, suffix=suffix)
    loop = ledger(cache_root(repo) / "loops" / (FEATURE[:16] + ".json"), [review_key(folder)])
    git(repo, "worktree", "remove", str(checkout))
    git(repo, "branch", "-d", FEATURE)
    registration.unlink()

    before = {Path(row["path"]): row for row in inspect(repo, feature=FEATURE)}
    assert before[folder]["operation"] is None and before[loop]["operation"] == "remove-ledger"
    grant = approval(before[loop], delete_ledger=before[loop]["id"])
    _prune_review_base(repo, base)
    after = {Path(row["path"]): row for row in inspect(repo, feature=FEATURE)}
    assert set(after) == {folder, loop}
    assert all(row["merged"] is True and row["operation"] is None for row in after.values())
    invoke(repo, "apply", grant, error="changed")
    assert loop.is_file() and (folder / "report.md").is_file()


@pytest.mark.parametrize("selector", ["default", "commit"], ids=["base", "commit"])
@pytest.mark.parametrize("feature", [FEATURE, None], ids=["merged", "standalone"])
def test_bound_manifest_after_annotated_tag_is_pruned(repo, selector, feature):
    parent = git(repo, "rev-parse", "HEAD").stdout.strip()
    git(repo, "commit", "--allow-empty", "-m", "reviewed commit")
    head = git(repo, "rev-parse", "HEAD").stdout.strip()
    job = reserve(repo, feature)
    folder = scoped_result(repo, job, feature)
    envelope = folder / "envelope.json"
    result = json.loads(envelope.read_bytes())

    def record_tag(name, revision):
        git(repo, "tag", "-a", name, "-m", "review selection", revision)
        oid = git(repo, "rev-parse", "refs/tags/" + name).stdout.strip()
        assert oid != revision and git(repo, "rev-parse", oid + "^{commit}").stdout.strip() == revision
        if selector == "commit":
            args = {"commit": oid, "parent": None}
            target = dict(base_ref=None, merge_base_sha=None, commit_sha=head, parent_sha=parent)
            comparison = dict(target, parent_number=1)
        else:
            args = {"base_override": oid}
            target = dict(base_ref=oid, merge_base_sha=head, commit_sha=None, parent_sha=None)
            comparison = dict(target, base_sha=head)
        result["target"].update(selector=selector, **target)
        envelope.write_text(json.dumps(result), encoding="utf-8")
        manifest = {
            "schema_version": "1",
            "status": "ok",
            "mode": "defect",
            "selector": selector,
            "repository": {"root": str(repo), "head_sha": head},
            "arguments": args,
            "target": comparison,
        }
        (folder / "manifest.json").write_text(json.dumps(manifest), encoding="utf-8")
        return oid

    if feature:
        record_tag("wrong", parent)
        request = {"round": job["round"], "token": job["token"], "fingerprint": review_key(folder)}
        invoke(repo, "bind-result", request, error="conflicting historical object")
        assert not (folder / "review-origin.json").exists()

    tag = record_tag("reviewed", head)
    assert publish(repo, job, folder)["status"] == "bound"
    invoke(repo, "finish", complete(job))
    (before,) = inspect(repo, feature=feature)
    assert before["operation"] == "remove-result"

    # Reclaim only the tag object. Its peeled commit remains on main.
    git(repo, "update-ref", "-d", "refs/tags/reviewed", tag)
    git(repo, "prune", "--expire=now")
    assert git(repo, "cat-file", "-e", tag, check=False).returncode != 0
    assert git(repo, "rev-parse", "main").stdout.strip() == head
    (row,) = inspect(repo, feature=feature)
    assert Path(row["path"]) == folder and row["feature"] == feature
    if feature is None:
        assert row["operation"] is None
        invoke(repo, "apply", approval(before, delete_result=review_key(folder)), error="changed")
        assert (folder / "report.md").is_file()
    else:
        assert row["merged"] is True and row["operation"] == "remove-result"
        invoke(repo, "apply", approval(row, delete_result=review_key(folder)))
        assert not folder.exists()


@pytest.mark.parametrize("layout", ["scoped", "legacy"])
def test_replaced_checkout_does_not_inherit_ledger_attribution(repo, layout):
    _, loop, key = finished(repo)
    if layout == "legacy":
        owner = json.loads(loop.read_text())["repository"]
        loop = ledger(cache_root(repo) / "loops" / (FEATURE[:16] + ".json"), [key], repository=owner)
    before = {Path(r["path"]): r for r in inspect(repo, feature=FEATURE)}
    grant = approval(before[loop], delete_ledger=before[loop]["id"])

    previous = repo.rename(repo.parent / "original")
    git(previous, "clone", "--no-local", str(previous), str(repo))
    items = {Path(r["path"]): r for r in inspect(repo)}
    assert items[loop]["operation"] is None and items[loop].get("feature") is None
    assert items[loop].get("merged") is None and "repository" in items[loop]["reason"]
    assert not inspect(repo, feature=FEATURE)
    invoke(repo, "apply", grant, error="changed")
    assert loop.is_file()


@pytest.mark.parametrize(
    "mode", ["different-owner", "same-owner", "other-id", "modern", "numbered", "numbered-released"]
)
def test_legacy_ledger_checks_its_recorded_reservation_owner(repo, mode):
    name = FEATURE if mode == "same-owner" else FEATURE[:16] + "-different"
    source, registration = workspace(repo, name)
    if name != FEATURE:
        _commit_delivery(source, name)
    job = reserve(source, name) if mode == "modern" else invoke(source, "begin", {"feature": name})
    if mode != "numbered-released":
        invoke(source, "finish", {"round": job["round"], "token": job["token"], "hold": "reproduction"})
    loop = cache_root(repo) / "loops" / (FEATURE[:16] + ".json")
    loop.parent.mkdir()
    record = {
        "round": "a" * 32 if mode == "other-id" else job["round"],
        "fingerprint": "sha256:" + "c" * 64,
        "review_scope": {"kind": "complete", "since": None},
        "verdict": "FAIL",
    }
    if mode in {"numbered", "numbered-released"}:
        # A historical caller kept the ordinal and the helper identity separately.
        record.update(round=1, reservation=job["round"])
    if mode == "numbered-released":
        invoke(source, "finish", complete(job))
    loop.write_text(json.dumps({"rounds": [record]}))
    git(repo, "worktree", "remove", str(source))
    git(repo, "branch", "-D", name)
    registration.unlink()

    # Only the integrated name remains in Git. A matching old ID can contradict it.
    row = next(r for r in inspect(repo) if Path(r["path"]) == loop)
    selected = {Path(r["path"]) for r in inspect(repo, feature=FEATURE)}
    if mode in {"different-owner", "numbered"}:
        assert loop not in selected and row["operation"] is None
    else:
        assert loop in selected and row["operation"] == "remove-ledger"
        invoke(repo, "apply", approval(row, delete_ledger=row["id"]))
        assert not loop.exists()
    assert Path(job["work"]).is_dir() == (mode != "numbered-released")


@pytest.mark.parametrize(
    "state",
    [
        "replaced",
        "same-repository",
        "released",
        "other-id",
        "branch",
        "relative",
        "other-output",
        "explicit-owner",
        "numbered-branch",
        "numbered-detached",
    ],
)
def test_surviving_legacy_id_after_repository_replacement(repo, state):
    checkout, registration = workspace(repo)
    output = review_result(repo)
    if state != "relative":
        feature = add_manifest(repo, checkout, output)
        if state not in {"branch", "other-output", "explicit-owner", "numbered-branch"}:
            git(checkout, "switch", "--detach")
            manifest = output / "manifest.json"
            data = json.loads(manifest.read_text())
            data["repository"]["current_branch"] = None
            data["arguments"] = {"feature_override": str(feature)}
            manifest.write_text(json.dumps(data))
    job = invoke(checkout, "begin", {"feature": FEATURE})
    if state in {"released", "explicit-owner"}:
        invoke(checkout, "finish", complete(job))
    else:
        invoke(checkout, "finish", {"round": job["round"], "token": job["token"], "hold": "requested"})
    loop = cache_root(repo) / "loops" / (FEATURE[:16] + ".json")
    loop.parent.mkdir()
    reservation = job["round"] if state != "other-id" else "b" * 32
    record = {"round": reservation, "fingerprint": review_key(output)}
    if state == "other-output":
        record["fingerprint"] = "sha256:" + "b" * 64
    contents = {"rounds": [record]}
    if state.startswith("numbered-"):
        record.update(round=1, reservation=reservation)
        contents["feature"] = FEATURE
    if state == "explicit-owner":
        contents["repository"] = job["repository"]
    loop.write_text(json.dumps(contents))
    git(repo, "worktree", "remove", str(checkout))
    git(repo, "branch", "-d", FEATURE)
    registration.unlink()

    before = {Path(row["path"]): row for row in inspect(repo, feature=FEATURE)}
    assert before[loop]["operation"] == "remove-ledger" and before[output]["operation"] == "remove-result"
    if state != "same-repository":
        previous = repo.rename(repo.parent / "original")
        git(previous, "clone", "--no-local", str(previous), str(repo))
        invoke(repo, "apply", approval(before[loop], delete_ledger=before[loop]["id"]), error="changed")
        invoke(repo, "apply", approval(before[output], delete_result=review_key(output)), error="changed")
    rows = {Path(row["path"]): row for row in inspect(repo)}
    if state in {"same-repository", "released", "other-id"}:
        assert rows[loop]["operation"] == "remove-ledger" and rows[output]["operation"] == "remove-result"
        return

    selected = {Path(row["path"]) for row in inspect(repo, feature=FEATURE)}
    assert rows[loop]["operation"] is None and rows[loop].get("feature") is None and loop not in selected
    if state == "other-output":
        assert output in selected and rows[output]["operation"] == "remove-result"
        invoke(repo, "apply", approval(rows[output], delete_result=review_key(output)))
        assert not output.exists() and loop.is_file()
    else:
        assert rows[output]["operation"] is None and output not in selected
        assert output.is_dir() and loop.is_file()


@pytest.mark.parametrize("state", ["foreign", "original", "removed"])
def test_legacy_ledger_distinguishes_rejected_and_removed_output(repo, state):
    checkout, _ = workspace(repo)
    output = review_result(repo)
    add_manifest(repo, checkout, output)
    job = invoke(checkout, "begin", {"feature": FEATURE})
    invoke(checkout, "finish", complete(job))
    loop = cache_root(repo) / "loops" / (FEATURE[:16] + ".json")
    loop.parent.mkdir()
    loop.write_text(json.dumps({"rounds": [{"fingerprint": review_key(output), "verdict": "PASS"}]}))
    before = {Path(row["path"]): row for row in inspect(repo, feature=FEATURE)}
    grant = approval(before[loop], delete_ledger=before[loop]["id"])
    if state == "removed":
        invoke(repo, "apply", approval(before[output], delete_result=review_key(output)))
    if state != "original":
        previous = repo.rename(repo.parent / "original")
        git(previous, "worktree", "repair", str(checkout))
        git(previous, "clone", "--no-local", str(previous), str(repo))
        invoke(repo, "apply", grant, error="changed")

    rows = {Path(row["path"]): row for row in inspect(repo)}
    if state == "foreign":
        assert rows[output]["operation"] is None
        assert rows[loop]["operation"] is None and rows[loop].get("feature") is None
        assert not inspect(repo, feature=FEATURE)
        assert loop.is_file() and output.is_dir()
    else:
        assert rows[loop]["operation"] == "remove-ledger"
        invoke(repo, "apply", approval(rows[loop], delete_ledger=rows[loop]["id"]))
        assert not loop.exists() and output.exists() == (state == "original")
