"""Scoped review storage across real, independently removable checkouts."""

import json
import shutil
from pathlib import Path

import pytest

from tests import test_cleanup_runtime
from tests.cleanup_support import FEATURE, OTHER, approval, git, inspect, invoke, link, workspace
from tests.test_cleanup_runtime import cache_root, complete, review_result, snapshot

_projects = test_cleanup_runtime._projects
project_root = test_cleanup_runtime.project_root
repo = test_cleanup_runtime.repo
windows_cache_root = test_cleanup_runtime.windows_cache_root


def reserve(repo, name=FEATURE, uses=()):
    return invoke(repo, "begin", {"uses": list(uses), **({"feature": name} if name else {})})


def review_key(folder):
    return json.loads((folder / "envelope.json").read_text())["target"]["fingerprint"]


def publish(repo, job, result):
    return invoke(
        repo,
        "bind-result",
        {"round": job["round"], "token": job["token"], "fingerprint": review_key(result)},
    )


def scoped_result(repo, job, name=FEATURE):
    return review_result(repo, name, folder=Path(job["work"]).parent)


def add_manifest(repo, checkout, result, name=FEATURE):
    path = checkout / ".codexspec/specs" / name
    path.mkdir(parents=True, exist_ok=True)
    head = git(repo, "rev-parse", "HEAD").stdout.strip()
    data = {
        "schema_version": "1",
        "status": "ok",
        "mode": "defect",
        "selector": "default",
        "repository": {"root": str(checkout), "head_sha": head, "current_branch": name},
        "feature": {"path": str(path), "source": "explicit", "status": "resolved"},
        "target": {"base_ref": "main", "merge_base_sha": head, "commit_sha": None, "parent_sha": None},
    }
    (result / "manifest.json").write_text(json.dumps(data))
    return path


def test_restored_ref_does_not_retire_a_moved_checkout(repo):
    path, record = workspace(repo)
    job = reserve(repo)
    (before,) = inspect(repo, feature=FEATURE)
    assert before["operation"] == "remove-feature-cache"
    (path / "README.md").write_text("undelivered")
    git(path, "commit", "-am", "Further development")
    git(path, "branch", "-m", "unfinished")
    moved = repo.parent / "moved"
    git(repo, "worktree", "move", str(path), str(moved))
    git(repo, "branch", FEATURE, "main")
    assert git(moved, "rev-list", "--count", "main..HEAD").stdout.strip() == "1"

    rows = invoke(repo, "inspect", {"scope": "all", "feature": FEATURE})
    for row in (rows["cache"][0], rows["branches"][0]):
        assert row["merged"] is not True and not row["operation"]
    invoke(repo, "apply", approval(before), error="changed")
    assert Path(job["work"]).exists() and record.exists()
    assert (moved / "README.md").read_text() == "undelivered"


def test_scoped_and_standalone_rounds(repo):
    other, _ = workspace(repo)
    jobs = [reserve(repo), reserve(other), reserve(repo, None)]
    for job, scope in zip(jobs, [Path("features") / FEATURE] * 2 + [Path("standalone")], strict=True):
        base = cache_root(repo) / scope
        assert Path(job["scope"]) == base
        assert Path(job["work"]) == base / "rounds" / job["round"] / "work"
        assert job["token"] not in (Path(job["work"]).parent / "owner.json").read_text()
    assert len({j["round"] for j in jobs}) == 3
    for job in jobs:
        invoke(other, "finish", complete(job))


def test_bind_result_validates_owner_and_survives_removal(repo):
    other, _ = workspace(repo)
    job = reserve(other)
    path = scoped_result(repo, job)
    add_manifest(repo, other, path)
    invoke(
        other,
        "bind-result",
        {"round": job["round"], "token": "a" * 64, "fingerprint": review_key(path)},
        error="ownership",
    )
    assert publish(other, job, path)["status"] == "bound"
    invoke(other, "finish", complete(job))
    git(repo, "worktree", "remove", str(other))
    git(repo, "branch", "-d", FEATURE)
    (row,) = inspect(repo, feature=FEATURE)
    assert row["operation"] == "remove-feature-cache"
    assert Path(row["path"]) == path.parents[1]
    invoke(repo, "apply", approval(row))
    assert not path.exists()


def test_scoped_redirect_and_ambiguous_owner(repo):
    root = cache_root(repo)
    root.mkdir(parents=True)
    outside = repo.parent / "outside"
    outside.mkdir()
    link(outside, root / "features")
    invoke(repo, "begin", {"feature": FEATURE, "uses": []}, error="unsafe")
    assert not list(outside.iterdir())
    (root / "features").unlink()
    job = reserve(repo)
    other = root / "standalone/rounds" / job["round"]
    other.mkdir(parents=True)
    invoke(repo, "finish", complete(job), error="round")
    assert Path(job["work"]).is_dir()


@pytest.mark.parametrize("new_revision", [False, True], ids=["unchanged", "new-commit"])
def test_round_results_preserve_distinct_reviews_of_same_content(repo, new_revision):
    paths = []
    for verdict in ("PASS", "FAIL"):
        if paths and new_revision:
            (repo / "revision.txt").write_text("new version")
            git(repo, "add", "revision.txt")
            git(repo, "commit", "-m", "Another revision")
        job = reserve(repo)
        folder = scoped_result(repo, job)
        report = folder / "envelope.json"
        data = json.loads(report.read_text())
        data["verdict"] = verdict
        if paths and new_revision:
            data["target"]["fingerprint"] = "sha256:" + "c" * 64
        report.write_text(json.dumps(data))
        (folder / "report.md").write_text(verdict)
        publish(repo, job, folder)
        invoke(repo, "finish", complete(job))
        assert not Path(job["work"]).exists()
        assert (folder / "report.md").read_text() == verdict
        paths.append(folder)
    targets = [json.loads((path / "envelope.json").read_text())["target"] for path in paths]
    assert (targets[0]["merge_base_sha"] != targets[1]["merge_base_sha"]) == new_revision
    assert (targets[0]["fingerprint"] != targets[1]["fingerprint"]) == new_revision
    assert not (Path(job["scope"]) / "results").exists()
    (row,) = inspect(repo, feature=FEATURE)
    assert Path(row["path"]) == Path(job["scope"])
    assert {path.parent.parent for path in paths} == {Path(job["scope"])}
    assert [path.joinpath("report.md").read_text() for path in paths] == ["PASS", "FAIL"]
    invoke(repo, "apply", approval(row))
    assert all(not path.exists() for path in paths)


def test_standalone_publication_keeps_evidence_after_release_hold(repo):
    job = reserve(repo, None)
    result = scoped_result(repo, job, None)
    publish(repo, job, result)
    invoke(repo, "finish", {"round": job["round"], "token": job["token"], "hold": "reproduction"})
    (row,) = inspect(repo)
    assert row["feature"] is None and row["operation"] == "release-hold"
    invoke(repo, "apply", approval(row), error="hold")
    invoke(repo, "apply", approval(row, release_hold=job["round"]))
    assert not Path(job["work"]).exists()
    assert (result / "report.md").is_file()
    assert inspect(repo)[0]["operation"] == "remove-result"


def set_publication_state(repo, job, state, monkeypatch):
    from codexspec import cleanup_runtime as rt

    if state == "retained":
        invoke(repo, "finish", {"round": job["round"], "token": job["token"], "hold": "requested"})
    elif state == "released":
        # Simulate an interrupted handoff after recording release but before removing work.
        def blocked(*args, **kwargs):
            raise rt.BlockedError("busy")

        with monkeypatch.context() as patch:
            patch.chdir(repo)
            patch.setattr(rt, "remove_tree", blocked)
            with pytest.raises(rt.BlockedError, match="busy"):
                rt.finish(rt.Repository(), complete(job))
    else:
        assert state == "active"
    assert Path(job["work"]).is_dir()


def test_standalone_bound_round_requires_explicit_result_approval_on_retry(repo, monkeypatch):
    job = reserve(repo, None)
    folder = scoped_result(repo, job, None)
    publish(repo, job, folder)
    set_publication_state(repo, job, "released", monkeypatch)
    (retry,) = inspect(repo)
    assert retry["operation"] == "remove-copy"
    invoke(repo, "apply", approval(retry))
    assert not Path(job["work"]).exists() and (folder / "report.md").exists()
    (row,) = inspect(repo)
    assert row["operation"] == "remove-result"
    invoke(repo, "apply", approval(row), error="explicit result approval")


@pytest.mark.parametrize("state", ["active", "retained", "complete", "incomplete"])
def test_standalone_status_is_independent_of_merged_features(repo, state, monkeypatch):
    initial = reserve(repo)
    result = scoped_result(repo, initial)
    key = review_key(result)
    publish(repo, initial, result)
    invoke(repo, "finish", complete(initial))
    (feature,) = inspect(repo, feature=FEATURE)
    grant = approval(feature)
    job = reserve(repo, None, [key])
    standalone = scoped_result(repo, job, None)
    if state == "incomplete":
        envelope = standalone / "envelope.json"
        data = json.loads(envelope.read_text())
        data.update(verdict="INCONCLUSIVE", verification={"status": "incomplete"})
        envelope.write_text(json.dumps(data))
    assert review_key(standalone) == key
    publish(repo, job, standalone)
    if state in ("active", "retained"):
        set_publication_state(repo, job, state, monkeypatch)
    else:
        invoke(repo, "finish", complete(job))
    assert inspect(repo, feature=FEATURE) == [feature]
    (item,) = [row for row in inspect(repo) if row["feature"] is None]
    assert Path(item["path"]) == standalone
    assert item["operation"] == {"retained": "release-hold", "complete": "remove-result"}.get(state)
    invoke(repo, "apply", grant)
    assert not result.exists() and (standalone / "report.md").is_file()
    if state == "complete":
        invoke(repo, "apply", approval(item, delete_result=key))
        assert not standalone.exists()


def completed_audit(repo, *logs):
    job = reserve(repo, None)
    work = Path(job["work"])
    folder = work.parent
    files = {"report.md": "Quality assessment", **dict.fromkeys(logs, "checks passed")}
    for name, content in files.items():
        (folder / name).write_text(content)
    invoke(repo, "finish", complete(job) | {"audit_files": list(files)})
    assert not work.exists() and not (folder / "envelope.json").exists()
    assert {name: (folder / name).read_text() for name in files} == files
    receipt = json.loads((folder / "owner.json").read_text())["audit"]
    assert set(receipt) == set(files)
    (row,) = inspect(repo)
    assert Path(row["path"]) == folder and row["feature"] is None
    assert row["operation"] == "remove-result" and row["fingerprint"]
    return folder, row


@pytest.mark.parametrize("logs", [("checks.log", "notes.txt"), ("PowerShell.log", "CI.txt")])
def test_standalone_audit_requires_explicit_approval_and_idle_use(repo, logs):
    folder, row = completed_audit(repo, *logs)
    assert inspect(repo, feature=FEATURE) == []
    invoke(repo, "apply", approval(row), error="explicit result approval")
    grant = approval(row, delete_result=row["fingerprint"])
    invoke(repo, "apply", grant | {"dependencies_clear": False}, error="dependenc")
    active = reserve(repo, None)
    (blocked,) = [item for item in inspect(repo) if item["id"] == row["id"]]
    assert blocked["operation"] is None
    invoke(repo, "apply", grant, error="changed")
    assert (folder / "report.md").read_text() == "Quality assessment"
    invoke(repo, "finish", complete(active))
    assert invoke(repo, "apply", grant)["status"] == "removed" and not folder.exists()


@pytest.mark.parametrize("changed", ["report.md", "unknown.log", "powershell.log"])
def test_standalone_audit_does_not_extend_a_grant(repo, changed):
    if changed == "powershell.log":
        folder, row = completed_audit(repo, "PowerShell.log")
        (folder / "PowerShell.log").rename(folder / "temp").rename(folder / changed)
    else:
        folder, row = completed_audit(repo)
        (folder / changed).write_text("keep")
    expected = (folder / changed).read_bytes()
    invoke(repo, "apply", approval(row, delete_result=row["fingerprint"]), error="changed")
    assert (folder / changed).read_bytes() == expected and (folder / "report.md").is_file()
    if changed != "report.md":
        assert inspect(repo)[0]["operation"] is None


def test_standalone_audit_needs_an_explicit_handoff(repo):
    job = reserve(repo, None)
    report = Path(job["work"]).parent / "report.md"
    report.write_text("Quality assessment")
    invoke(repo, "finish", complete(job))
    (row,) = inspect(repo)
    assert row["operation"] is None and report.read_text() == "Quality assessment"


@pytest.mark.parametrize(
    "case", ["feature", "reader", "hold", "defect", "extra", "missing", "escape", "private", "alias"]
)
def test_standalone_audit_rejects_invalid_handoff(repo, monkeypatch, case):
    from codexspec import cleanup_runtime as rt

    job = reserve(repo, FEATURE if case == "feature" else None, ["sha256:" + "a" * 64] if case == "reader" else [])
    work = Path(job["work"])
    folder = work.parent
    files = ["report.md"]
    request = complete(job)
    if case == "hold":
        request = {"round": job["round"], "token": job["token"], "hold": "requested"}
    if case == "defect":
        scoped_result(repo, job, None)
        files.append("verification.log")
    elif case == "missing":
        files = ["checks.log"]
        (folder / "checks.log").write_text("checks passed")
    else:
        (folder / "report.md").write_text("Quality assessment")
    if case == "extra":
        (folder / "other.log").write_text("not selected")
    if case == "alias":
        (folder / "PowerShell.log").write_text("case sensitive receipt")
        files.append("powershell.log")
    if case in {"escape", "private"}:
        files.append("../outside.log" if case == "escape" else "work/private.log")
        (folder / files[-1]).write_text("keep")
    before = {p: p.read_bytes() for p in folder.parent.rglob("*") if p.is_file()}
    monkeypatch.chdir(repo)
    with pytest.raises(rt.BlockedError):
        rt.finish(rt.Repository(), request | {"audit_files": files})
    assert work.is_dir() and {p: p.read_bytes() for p in folder.parent.rglob("*") if p.is_file()} == before


@pytest.fixture
def bare_cache_repo(tmp_path, monkeypatch, windows_cache_root):
    """Start with an ordinary default branch and no feature delivery evidence."""
    import tempfile

    from tests.cleanup_support import setup_repo

    if windows_cache_root is not None:
        tmp_path = Path(tempfile.mkdtemp(dir=windows_cache_root, prefix=""))
    return setup_repo(tmp_path, monkeypatch)


def test_direct_review_after_merge_without_workflow_records(bare_cache_repo):
    repo = bare_cache_repo
    checkout, registration = workspace(repo)
    docs = checkout / ".codexspec/specs" / FEATURE
    docs.mkdir(parents=True)
    (docs / "requirements.md").write_text("# Direct review feature")
    (checkout / "revision.txt").write_text("version two")
    git(checkout, "add", "--", str(docs), "revision.txt")
    git(checkout, "commit", "-m", "Deliver directly reviewed change")
    job = reserve(checkout)
    output = scoped_result(repo, job)
    publish(checkout, job, output)
    invoke(checkout, "finish", complete(job))
    (before,) = inspect(repo, feature=FEATURE)
    assert before["merged"] is False and before["operation"] is None
    git(repo, "merge", "--no-ff", "-m", "Integrate feature", FEATURE)
    (after,) = inspect(repo, feature=FEATURE)
    assert after["merged"] is True and after["operation"] == "remove-feature-cache"
    git(repo, "worktree", "remove", str(checkout))
    git(repo, "branch", "-d", FEATURE)
    registration.unlink()
    (retired,) = inspect(repo, feature=FEATURE)
    assert retired["merged"] is True and retired["operation"] == "remove-feature-cache"
    invoke(repo, "apply", approval(retired))
    assert not output.exists() and (repo / "revision.txt").read_text() == "version two"


@pytest.mark.parametrize("from_linked", [False, True], ids=["primary-to-linked", "linked-to-primary"])
def test_uncommitted_relative_feature_override(repo, from_linked):
    import os

    linked, _ = workspace(repo)
    source, context = (linked, repo) if from_linked else (repo, linked)
    job = reserve(source)
    folder = scoped_result(repo, job)
    spec = add_manifest(repo, context, folder)
    override = Path(os.path.relpath(spec, source))
    assert override.parts[0] == ".." and (source / override).samefile(spec)

    envelope = folder / "envelope.json"
    result = json.loads(envelope.read_bytes())
    result["target"].update(selector="uncommitted", base_ref=None, merge_base_sha=None, complete_feature=False)
    result["requirements_coverage"]["status"] = "partial"
    envelope.write_text(json.dumps(result))

    manifest = folder / "manifest.json"
    data = json.loads(manifest.read_bytes())
    data["selector"] = "uncommitted"
    data["target"].update(base_ref=None, base_sha=None, merge_base_sha=None, complete_feature=False)
    data["repository"].update(root=str(source), current_branch=git(source, "branch", "--show-current").stdout.strip())
    request = {"round": job["round"], "token": job["token"], "fingerprint": review_key(folder)}

    # A detour back through the feature directory and a different checkout with
    # the same feature name must both fail before the canonical argument binds.
    for invalid in (override / ".." / FEATURE, Path(".codexspec/specs") / FEATURE):
        data["arguments"] = {"feature_override": str(invalid)}
        manifest.write_text(json.dumps(data))
        invoke(source, "bind-result", request, error="feature")
        assert not (folder / "review-origin.json").exists()

    data["arguments"] = {"feature_override": str(override)}
    manifest.write_text(json.dumps(data))
    assert publish(source, job, folder)["status"] == "bound"
    invoke(source, "finish", complete(job))
    git(repo, "worktree", "remove", str(linked))
    git(repo, "branch", "-d", FEATURE)
    (row,) = inspect(repo, feature=FEATURE)
    assert Path(row["path"]) == folder.parents[1] and row["operation"] == "remove-feature-cache"
    invoke(repo, "apply", approval(row))
    assert not folder.exists()


def test_delivered_scope_survives_device_change_and_incomplete_rounds(repo):
    """Incomplete metadata and changed mount numbers do not change the approved directory."""
    import hashlib

    published = reserve(repo)
    result = scoped_result(repo, published)
    publish(repo, published, result)
    invoke(repo, "finish", complete(published))
    scope = Path(published["scope"])
    interrupted = reserve(repo)
    (Path(interrupted["work"]) / "copy").write_bytes(b"unfinished")
    (scope / "loop.json").write_bytes(b'{"feature":')

    # Simulate both directories being on a volume with a different device
    # number before restart. Recreate the corresponding repository identity.
    common = (repo / ".git").stat()
    previous = common.st_dev + 123
    key = cache_root(repo).name
    identity = json.dumps([key, [previous, common.st_ino]], separators=(",", ":")).encode()
    for name, field in (("owner.json", "folder"), ("review-origin.json", "directory")):
        proof = result / name
        packet = json.loads(proof.read_bytes())
        assert packet[field][1] == result.stat().st_ino
        packet[field][0] = previous
        packet["repository"] = hashlib.sha256(identity).hexdigest()
        proof.write_text(json.dumps(packet))
    (Path(interrupted["work"]).parent / "owner.json").write_bytes(b'{"folder":')

    other = reserve(repo, OTHER)
    elsewhere = Path(other["scope"])
    before = snapshot(cache_root(repo))
    preserved = snapshot(elsewhere)
    formal = repo / ".codexspec/specs" / FEATURE
    records = snapshot(formal)
    (row,) = inspect(repo, feature=FEATURE)
    assert snapshot(cache_root(repo)) == before
    assert row["id"] == f"features/{FEATURE}" and Path(row["path"]) == scope
    assert row["merged"] is True and row["operation"] == "remove-feature-cache"
    assert row["bytes"] == sum(len(value) for value in snapshot(scope).values() if isinstance(value, bytes))
    assert row in inspect(repo)
    outcome = invoke(repo, "apply", approval(row))
    assert outcome["status"] == "removed"
    assert outcome["bytes_before"] == row["bytes"] and outcome["bytes_after"] == 0
    assert not scope.exists() and inspect(repo, feature=FEATURE) == []
    assert snapshot(elsewhere) == preserved and snapshot(formal) == records


def test_new_feature_cache_needs_no_complete_round(repo):
    job = reserve(repo)
    scope = Path(job["scope"])
    (Path(job["work"]).parent / "owner.json").unlink()
    (Path(job["work"]) / "pending").write_bytes(b"only a partial copy")
    (scope / "loop.json").write_bytes(b"incomplete")
    (row,) = inspect(repo, feature=FEATURE)
    assert row["operation"] == "remove-feature-cache"
    saved = snapshot(scope)
    for change, reason in (
        ({"authorized": False}, "authorization"),
        ({"id": row["id"] + "/rounds"}, "invalid feature cache"),
        ({"snapshot": "1" * 64}, "changed"),
    ):
        invoke(repo, "apply", approval(row) | change, error=reason)
        assert snapshot(scope) == saved
    invoke(repo, "apply", approval(row))
    assert not scope.exists()


def test_fresh_selection_at_same_path_is_independent_of_round_ownership(repo):
    job = reserve(repo)
    scope = Path(job["scope"])
    (row,) = inspect(repo, feature=FEATURE)
    assert row["operation"] == "remove-feature-cache"
    previous = repo.rename(repo.parent / "original")
    git(previous, "clone", "--no-local", str(previous), str(repo))
    saved = snapshot(scope)
    assert git(previous, "rev-parse", "HEAD").stdout == git(repo, "rev-parse", "HEAD").stdout
    # Same integrated commit and location, different live Git directory.
    invoke(repo, "apply", approval(row), error="changed")
    invoke(repo, "finish", complete(job), error="ownership")
    (fresh,) = inspect(repo, feature=FEATURE)
    assert fresh["operation"] == "remove-feature-cache" and fresh["snapshot"] != row["snapshot"]
    assert snapshot(scope) == saved
    assert invoke(repo, "apply", approval(fresh))["status"] == "removed"
    assert not scope.exists()


@pytest.mark.parametrize("changed", ["same-size-edit", "directory", "link", "ledger", "mount"])
def test_changed_feature_or_unsafe_boundary_keeps_everything(repo, monkeypatch, changed):
    from codexspec import cleanup_runtime as rt

    job = reserve(repo)
    scope = Path(job["scope"])
    work = Path(job["work"])
    data = work / "draft"
    data.write_bytes(b"first")
    sibling = Path(reserve(repo, OTHER)["scope"])
    (row,) = inspect(repo, feature=FEATURE)
    assert row["operation"] == "remove-feature-cache"
    kept = scope
    if changed == "same-size-edit":
        data.write_bytes(b"later")
    elif changed in {"directory", "link"}:
        kept = scope.rename(repo.parent / "saved")
        if changed == "directory":
            shutil.copytree(kept, scope)
        else:
            link(kept, scope)
    elif changed == "ledger":
        (scope / "loop.json").write_bytes(b"{}")
    else:
        monkeypatch.setattr(rt, "mounts", lambda: {data})
    monkeypatch.chdir(repo)
    before = snapshot(cache_root(repo))
    selected = snapshot(kept)
    current = rt.Repository()
    with pytest.raises(rt.BlockedError, match="changed|mount"):
        rt.apply(current, approval(row))
    (fresh,) = rt.cache_inventory(current, FEATURE)
    assert (fresh["operation"] is not None) == (changed not in {"link", "mount"})
    assert snapshot(kept) == selected and snapshot(cache_root(repo)) == before and sibling.exists()


@pytest.mark.parametrize("busy", ["directory", "ledger"])
def test_partial_feature_removal_is_retryable_from_fresh_observation(repo, monkeypatch, busy):
    from codexspec import cleanup_runtime as rt

    monkeypatch.chdir(repo)
    current = rt.Repository()
    job = rt.begin(current, {"feature": FEATURE})
    scope = Path(job["scope"])
    # A remounted Git volume can leave a ledger tied to a previous device.
    ledger = scope / "loop.json"
    device, inode = current.common_id
    prior = rt.digest(rt.encode([current.key, [device + 1, inode]]))
    ledger.write_text(json.dumps({"feature": FEATURE, "repository": prior}))
    owner = Path(job["work"]).parent / "owner.json"
    record = json.loads(owner.read_bytes())
    record.update(repository=prior, git_device=device + 1)
    owner.write_text(json.dumps(record))
    (row,) = rt.cache_inventory(current, FEATURE)
    assert row["operation"] == "remove-feature-cache"
    target = ledger if busy == "ledger" else scope
    original = rt.unlink_file if busy == "ledger" else Path.rmdir

    def fail_once(path):
        if path == target:
            assert not (scope / "rounds").exists()
            raise PermissionError("busy")
        original(path)

    with monkeypatch.context() as fault, pytest.raises(rt.BlockedError, match="partial"):
        if busy == "ledger":
            fault.setattr(rt, "unlink_file", fail_once)
        else:
            fault.setattr(Path, "rmdir", fail_once)
        rt.apply(current, approval(row))
    assert scope.is_dir() and not (scope / "rounds").exists() and ledger.exists() == (busy == "ledger")
    before = snapshot(scope)
    invoke(repo, "apply", approval(row), error="changed")
    assert snapshot(scope) == before
    (fresh,) = inspect(repo, feature=FEATURE)
    assert fresh["operation"] == "remove-feature-cache"
    assert list(scope.iterdir()) == ([ledger] if busy == "ledger" else [])
    assert invoke(repo, "apply", approval(fresh))["bytes_before"] == fresh["bytes"]
    assert not scope.exists()


@pytest.mark.parametrize("advance", ["default", "feature", "neither"])
def test_cache_rechecks_delivery_assessment_before_removal(repo, advance):
    git(repo, "switch", "-c", FEATURE)
    (repo / "delivered").write_bytes(b"delivered")
    git(repo, "add", "delivered")
    git(repo, "commit", "-m", "feature")
    tip = git(repo, "rev-parse", "HEAD").stdout.strip()
    git(repo, "switch", "main")
    git(repo, "merge", "--squash", FEATURE)
    git(repo, "commit", "-m", "integrated")
    base = git(repo, "rev-parse", "HEAD").stdout.strip()
    scope = Path(reserve(repo)["scope"])
    before = snapshot(scope)
    (initial,) = inspect(repo, feature=FEATURE)
    assert initial["merged"] is False and initial["operation"] is None
    decision = {"feature": FEATURE, "default_tip": base, "tip": tip, "evidence": "Identical delivered file"}
    query = {"scope": "cache", "feature": FEATURE, "equivalence": decision}
    (row,) = invoke(repo, "inspect", query)["cache"]
    assert row["merged"] is True and row["operation"] == "remove-feature-cache"
    invoke(repo, "apply", approval(row), error="changed")
    grant = approval(row, equivalence=decision)
    if advance == "neither":
        assert invoke(repo, "apply", grant)["status"] == "removed" and not scope.exists()
        return
    if advance == "feature":
        git(repo, "switch", FEATURE)
    (repo / "delivered").write_bytes(b"later work")
    git(repo, "add", "delivered")
    git(repo, "commit", "-m", "later work")
    (pending,) = invoke(repo, "inspect", query)["cache"]
    if advance == "default":
        assert pending["merged"] and pending["snapshot"] == row["snapshot"]
        assert invoke(repo, "apply", grant)["status"] == "removed" and not scope.exists()
        assert (repo / "delivered").read_bytes() == b"later work"
        return
    assert pending["merged"] is False and pending["operation"] is None
    invoke(repo, "apply", grant, error="changed")
    assert snapshot(scope) == before
