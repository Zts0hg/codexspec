"""Review handoff and standalone checks that remain independent of delivery."""

import json
from pathlib import Path

import pytest

from tests import test_cleanup_runtime
from tests.cleanup_support import FEATURE, OTHER, approval, git, inspect, invoke, link
from tests.test_cleanup_runtime import cache_root, complete, snapshot, standalone_review
from tests.test_feature_review_cache import publish, reserve, review_key, scoped_result

_projects = test_cleanup_runtime._projects
project_root = test_cleanup_runtime.project_root
repo = test_cleanup_runtime.repo
windows_cache_root = test_cleanup_runtime.windows_cache_root


def test_empty_parent_prune_failure_preserves_measured_success(repo, monkeypatch):
    from codexspec import cleanup_runtime as rt

    target = standalone_review(repo)
    (row,) = inspect(repo)
    grant = approval(row, delete_result=row["fingerprint"])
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
    assert outcome["bytes_before"] == row["bytes"] > 0 and outcome["bytes_after"] == 0
    warning = outcome["prune_warning"]
    assert warning["path"] == str(parent) and isinstance(warning["reason"], str) and warning["reason"]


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
@pytest.mark.parametrize("conflict", ["duplicate", "own-redirect"])
def test_handoff_rejects_ambiguous_or_redirected_target(repo, monkeypatch, stage, conflict):
    from codexspec import cleanup_runtime as rt

    job = reserve(repo)
    work = Path(job["work"])
    output = scoped_result(repo, job)
    request = {"round": job["round"], "token": job["token"], "fingerprint": review_key(output)}
    if conflict == "duplicate":
        root = cache_root(repo)
        scope = root / "features" / OTHER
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
    assert before["operation"] == ("remove-feature-cache" if feature else "remove-result")
    _prune_review_base(repo, base)
    (row,) = inspect(repo, feature=feature)
    assert Path(row["path"]) == (Path(job["scope"]) if feature else folder) and row["feature"] == feature
    if feature is None:
        assert row["operation"] is None
        invoke(repo, "apply", approval(before, delete_result=review_key(folder)), error="changed")
        assert (folder / "report.md").is_file()
    else:
        assert row["merged"] is True and row["operation"] == "remove-feature-cache"
        invoke(repo, "apply", approval(row))
        assert not folder.exists()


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
    assert before["operation"] == ("remove-feature-cache" if feature else "remove-result")

    # Reclaim only the tag object. Its peeled commit remains on main.
    git(repo, "update-ref", "-d", "refs/tags/reviewed", tag)
    git(repo, "prune", "--expire=now")
    assert git(repo, "cat-file", "-e", tag, check=False).returncode != 0
    assert git(repo, "rev-parse", "main").stdout.strip() == head
    (row,) = inspect(repo, feature=feature)
    assert Path(row["path"]) == (Path(job["scope"]) if feature else folder) and row["feature"] == feature
    if feature is None:
        assert row["operation"] is None
        invoke(repo, "apply", approval(before, delete_result=review_key(folder)), error="changed")
        assert (folder / "report.md").is_file()
    else:
        assert row["merged"] is True and row["operation"] == "remove-feature-cache"
        invoke(repo, "apply", approval(row))
        assert not folder.exists()


def test_unrelated_directories_cannot_be_selected_as_review_cache(repo):
    root = cache_root(repo)
    for area in ("results", "loops", "rounds", "mirrors"):
        outside = root / area / FEATURE
        outside.mkdir(parents=True)
        (outside / "note").write_bytes(b"other material")
    before = snapshot(root)
    assert not inspect(repo)
    assert snapshot(root) == before
    job = reserve(repo)
    (row,) = inspect(repo)
    assert Path(row["path"]) == Path(job["scope"])
    grant = approval(row)
    grant.pop("dependencies_clear")
    assert invoke(repo, "apply", grant)["status"] == "removed"
    assert all(snapshot(root)[key] == value for key, value in before.items())


@pytest.mark.parametrize("state", ["active", "retained", "unknown"])
def test_standalone_use_prevents_stale_result_removal(repo, state):
    idle = standalone_review(repo)
    (row,) = inspect(repo)
    grant = approval(row, delete_result=row["fingerprint"])
    job = reserve(repo, None, uses=[row["fingerprint"]])
    if state == "retained":
        invoke(repo, "finish", {"round": job["round"], "token": job["token"], "hold": "requested"})
    elif state == "unknown":
        (Path(job["work"]).parent / "owner.json").write_bytes(b"incomplete")
    saved = snapshot(cache_root(repo))
    assert inspect(repo, feature=FEATURE) == []
    item = next(entry for entry in inspect(repo) if Path(entry["path"]) == idle)
    assert item["operation"] is None
    invoke(repo, "apply", grant, error="changed")
    assert snapshot(cache_root(repo)) == saved


def test_lone_ledger_needs_no_publication_and_cannot_extend_approval(repo):
    scope = cache_root(repo) / "features" / FEATURE
    scope.mkdir(parents=True)
    loop = scope / "loop.json"
    loop.write_bytes(b"{}")
    saved = snapshot(scope)
    (initial,) = inspect(repo, feature=FEATURE)
    assert initial["operation"] == "remove-feature-cache" and initial["bytes"] == 2
    assert snapshot(scope) == saved
    other = reserve(repo, OTHER)
    loop.write_text(json.dumps({"feature": OTHER, "repository": other["repository"]}))
    invoke(repo, "apply", approval(initial), error="changed")
    (fresh,) = inspect(repo, feature=FEATURE)
    assert fresh["operation"] == "remove-feature-cache"
    invoke(repo, "apply", approval(fresh))
    assert not scope.exists() and Path(other["work"]).is_dir()


def test_new_reservation_leaves_unrelated_cache_entries_untouched(repo):
    scope = cache_root(repo) / "features" / FEATURE
    rounds = scope / "rounds"
    rounds.mkdir(parents=True)
    note = rounds / "unverified"
    note.write_bytes(b"keep")
    saved = snapshot(scope)
    job = reserve(repo)
    assert Path(job["work"]).parent.parent == rounds
    invoke(repo, "finish", complete(job))
    assert snapshot(scope) == saved
    note.unlink()
    assert not any(rounds.iterdir())
    (row,) = inspect(repo, feature=FEATURE)
    assert row["operation"] == "remove-feature-cache"
