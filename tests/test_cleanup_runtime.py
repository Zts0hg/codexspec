"""Round lifetime and repository-scoped manual cache safety."""

import hashlib
import json
import os
import tempfile
from pathlib import Path

import pytest

from tests.cleanup_git_seed import seed_factory
from tests.cleanup_support import (
    FEATURE,
    OTHER,
    approval,
    git,
    inspect,
    invoke,
    link,
    pristine_repos,
    project_path,
    rewrite_gitfile,
    setup_repo,
    workspace,
)


@pytest.fixture(scope="module")
def windows_cache_root():
    # Git init and clone need room for their own files below both full
    # cache hashes. The default pytest worker and test names can use 110
    # characters before the cache even starts.
    if os.name != "nt":
        yield None
        return
    with tempfile.TemporaryDirectory(dir=os.getenv("RUNNER_TEMP"), prefix="cs-") as root:
        yield root


@pytest.fixture(scope="module")
def _projects(tmp_path_factory, isolated_git_config, windows_cache_root):
    return pristine_repos(tmp_path_factory, isolated_git_config, parent=windows_cache_root, prepare=delivered_repo)


@pytest.fixture
def project_root(tmp_path, windows_cache_root):
    if windows_cache_root is not None:
        return Path(tempfile.mkdtemp(dir=windows_cache_root, prefix=""))
    return tmp_path


@pytest.fixture
def repo(project_root, monkeypatch, _projects):
    return _projects(project_root, monkeypatch)


def stage_delivery(repo):
    docs = repo / ".codexspec/specs" / FEATURE
    docs.mkdir(parents=True)
    for name in ("requirements.md", "implementation.md", "review-code.md"):
        (docs / name).write_text(f"# {FEATURE}\n", encoding="utf-8")
    git(repo, "add", "--", str(docs))


def delivered_repo(repo):
    # Keep the fixture's first HEAD a root commit for the parent-selector tests.
    stage_delivery(repo)
    git(repo, "commit", "--amend", "--no-edit")
    return repo


def complete(start):
    return {
        "round": start["round"],
        "token": start["token"],
        "consumers_done": True,
        "evidence_saved": True,
        "accepted": True,
    }


def test_s1_s2_same_target_two_owners(repo):
    other, _ = workspace(repo)
    a = invoke(repo, "begin", {"feature": FEATURE})
    b = invoke(other, "begin", {"feature": FEATURE})
    first, second = Path(a["work"]), Path(b["work"])
    key = hashlib.sha256(str(repo / ".git").encode()).hexdigest()
    store = repo.parent / "cache/codexspec/review" / key
    assert first == store / "rounds" / a["round"] / "work"
    assert first != second and first.parents[1] == second.parents[1]
    assert a["token"] not in (first.parent / "owner.json").read_text()
    (first / "copy").write_bytes(b"a" * 99)
    (second / "copy").write_bytes(b"b")
    evidence = store / "results/report.md"
    evidence.parent.mkdir()
    evidence.write_text("evidence")
    invoke(other, "finish", {**complete(a), "token": b["token"]}, error="ownership")
    assert first.is_dir()
    done = invoke(other, "finish", complete(a))
    assert done["status"] == "removed" and done["bytes_before"] >= 99 and done["bytes_after"] == 0
    assert not first.parent.exists() and evidence.read_text() == "evidence"
    assert (second / "copy").read_bytes() == b"b"
    invoke(repo, "finish", complete(a), error="round")
    assert invoke(repo, "finish", complete(b))["status"] == "removed"


@pytest.mark.parametrize("field", ["accepted", "consumers_done", "evidence_saved"])
def test_s3_missing_handoff_retains_copy(repo, field):
    a = invoke(repo, "begin")
    packet = complete(a)
    del packet[field]
    invoke(repo, "finish", packet, error="request")
    invoke(repo, "finish", {**packet, field: 1}, error="handoff")
    assert Path(a["work"]).is_dir()
    hold = {"round": a["round"], "token": a["token"], "hold": "reproduction"}
    assert invoke(repo, "finish", hold)["status"] == "retained"
    invoke(repo, "finish", complete(a), error="ownership")
    assert Path(a["work"]).is_dir()


def test_s14a_reject_replaced_work_and_metadata(repo):
    start = invoke(repo, "begin")
    work = Path(start["work"])
    work.rename(work.with_name("original"))
    work.mkdir()
    (work / "unique").write_text("precious")
    invoke(repo, "finish", complete(start), error="identity")
    marker = work.parent / "owner.json"
    os.link(marker, work.parent / "shared")
    invoke(repo, "finish", complete(start), error="unsafe")
    assert (work / "unique").read_text() == "precious"


def test_s14a_foreign_environment_and_path_boundaries(repo, monkeypatch):
    env = os.environ.copy()
    env.update(GIT_DIR=str(repo.parent / "elsewhere"), GIT_INDEX_FILE=str(repo / "alien"))
    a = invoke(repo, "begin", env=env)
    outside = repo.parent / "outside"
    outside.mkdir()
    (outside / "kept").write_text("kept")
    link(outside, Path(a["work"]) / "shortcut")
    invoke(repo, "finish", complete(a))
    assert (outside / "kept").read_text() == "kept"
    assert not (repo / "alien").exists()
    redirect = repo.parent / "alias"
    link(outside, redirect)
    for base in (redirect, repo / ".cache"):
        monkeypatch.setenv("XDG_CACHE_HOME", str(base))
        monkeypatch.setenv("LOCALAPPDATA", str(base))
        invoke(repo, "begin", error="unsafe")
        assert not (base / "codexspec").exists()


def cache_root(repo):
    return repo.parent / "cache/codexspec/review" / hashlib.sha256(str(repo / ".git").encode()).hexdigest()


def review_result(repo, feature=FEATURE):
    folder = cache_root(repo) / "results" / ("sha256-" + "a" * 64)
    folder.mkdir(parents=True)
    report = {
        "schema_version": "3",
        "mode": "defect",
        "target": {
            "fingerprint": folder.name.replace("-", ":"),
            "selector": "default",
            "base_ref": "main",
            "merge_base_sha": git(repo, "rev-parse", "HEAD").stdout.strip(),
            "commit_sha": None,
            "parent_sha": None,
        },
        "requirements_coverage": {"feature": f".codexspec/specs/{feature}" if feature is not None else None},
        "verdict": "PASS",
        "verification": {"status": "complete"},
    }
    (folder / "envelope.json").write_text(json.dumps(report))
    (folder / "report.md").write_text("report")
    (folder / "verification.log").write_text("original")
    return folder


def standalone_result(rows):
    (item,) = [row for row in rows if row["kind"] == "result"]
    assert item["feature"] is None
    return item


def test_s4a_read_only_and_selectors(repo):
    root = cache_root(repo)
    assert inspect(repo) == [] and not root.parent.exists()
    for packet in ({}, {"scope": "any"}, {"scope": "cache", "path": "../"}, {"scope": "all", "feature": ""}):
        invoke(repo, "inspect", packet, error="invalid")
    assert not root.parent.exists()
    result = review_result(repo)
    original = {p: p.stat().st_mtime_ns for p in root.rglob("*")}
    assert inspect(repo, feature=OTHER) == []
    (item,) = inspect(repo, feature=FEATURE)
    assert item["kind"] == "result" and item["path"] == str(result)
    assert item["bytes"] == sum(p.stat().st_size for p in result.iterdir())
    assert original == {p: p.stat().st_mtime_ns for p in root.rglob("*")}


def test_s5a_distinguish_provenance_from_name(repo):
    root = cache_root(repo)
    mirror = root / "prepare-2026-1214-abcd" / "workspace"
    mirror.parent.mkdir(parents=True)
    git(repo, "clone", "--no-local", str(repo), str(mirror))
    unknown = root / "work" / "mirror"
    unknown.mkdir(parents=True)
    (unknown / "assets").write_bytes(b"a" * 12)
    outside = repo.parent / "foreign"
    outside.mkdir()
    link(outside, root / "replacement")
    assert inspect(repo, feature=FEATURE) == []
    rows = {item["path"]: item for item in inspect(repo)}
    assert rows[str(mirror)]["operation"] == "remove-copy"
    assert all(not item["operation"] for key, item in rows.items() if key != str(mirror))
    invoke(repo, "apply", approval(rows[str(mirror)]))
    assert not mirror.exists() and (unknown / "assets").read_bytes() == b"a" * 12
    assert outside.is_dir()


def test_s5a_merged_result_ignores_unrelated_round_and_pending_ledger(repo):
    result = review_result(repo)
    start = invoke(repo, "begin", {"feature": OTHER})
    (item,) = inspect(repo, feature=FEATURE)
    assert item["kind"] == "result" and item["operation"] == "remove-result" and item["merged"] is True
    grant = approval(item, delete_result=item["fingerprint"])
    del grant["dependencies_clear"]
    (active,) = inspect(repo, feature=OTHER)
    assert not active["operation"] and active["state"] == "active" and "token" not in str(active)
    invoke(repo, "finish", complete(start))
    ledger = cache_root(repo) / "loops" / "ledger.json"
    ledger.parent.mkdir()
    ledger.write_text(json.dumps({"rounds": [{"fingerprint": result.name.replace("-", ":")}]}))
    (item,) = inspect(repo, feature=FEATURE)
    assert item["operation"] == "remove-result"
    assert invoke(repo, "apply", grant)["status"] == "removed"
    assert not result.exists() and ledger.is_file()


@pytest.mark.parametrize("feature", [FEATURE, None], ids=["merged", "standalone"])
def test_s5b_specific_express_approval_and_use_checks(repo, feature):
    result = review_result(repo, feature)
    (item,) = inspect(repo)
    assert item["operation"] == "remove-result"
    invoke(repo, "apply", approval(item), error="result")
    approved = approval(item, delete_result=item["fingerprint"])
    invoke(repo, "apply", {**approved, "authorized": 1}, error="authorization")
    if feature is None:
        invoke(repo, "apply", {**approved, "dependencies_clear": False}, error="dependenc")
    else:
        approved["dependencies_clear"] = False
    invoke(repo, "apply", {**approved, "delete_result": "yes"}, error="result")
    assert result.is_dir()
    before = item["bytes"]
    done = invoke(repo, "apply", approved)
    assert done["bytes_before"] == before and done["bytes_after"] == 0
    assert inspect(repo) == []


def test_s13a_observation_and_partial_release_retry(repo, monkeypatch):
    from codexspec import cleanup_runtime as runtime

    start = invoke(repo, "begin", {"feature": FEATURE})
    work = Path(start["work"])
    (work / "mirror").mkdir()
    (work / "mirror/copy").write_text("copy")
    other = invoke(repo, "begin", {"feature": OTHER})
    with monkeypatch.context() as patch:
        patch.chdir(repo)
        patch.setattr(runtime.shutil, "rmtree", lambda *a, **k: (_ for _ in ()).throw(PermissionError()))
        with pytest.raises(ValueError, match="partial"):
            runtime.finish(runtime.Repository(), complete(start))
    (old,) = inspect(repo, feature=FEATURE)
    assert old["state"] == "released" and old["operation"] == "remove-copy"
    (work / "mirror/copy").write_text("edit")
    invoke(repo, "apply", approval(old), error="changed")
    assert (work / "mirror/copy").read_text() == "edit"
    (new,) = inspect(repo, feature=FEATURE)
    invoke(repo, "apply", approval(new))
    assert not work.parent.exists() and Path(other["work"]).is_dir()


def test_s3_no_release_while_in_use_and_acknowledge_hold(repo):
    start = invoke(repo, "begin")
    invoke(repo, "finish", {k: start[k] for k in ("round", "token")} | {"hold": "requested"})
    (row,) = inspect(repo)
    assert row["reason"] == "requested"
    invoke(repo, "apply", approval(row), error="hold")
    invoke(repo, "apply", approval(row, release_hold=start["round"]))
    assert not Path(start["work"]).exists()


def test_s14a_invalid_result_and_alias_are_protected(repo):
    result = review_result(repo)
    (result / "envelope.json").write_text('{"target":{"fingerprint":123}}')
    link(result, result.with_name("alias"))
    assert all(not row["operation"] for row in inspect(repo))
    assert result.exists()


def test_s5a_retain_when_legacy_origin_has_gone(repo):
    other, _ = workspace(repo)
    mirror = cache_root(repo) / "work" / "trial"
    mirror.parent.mkdir(parents=True)
    git(repo, "clone", "--no-local", str(other), str(mirror))
    git(repo, "worktree", "remove", str(other))
    other.mkdir()
    (item,) = inspect(repo)
    assert not item["operation"]


@pytest.mark.parametrize("name", ["results", "rounds", "loops"])
def test_s5a_control_containers_are_never_deletion_targets(repo, name):
    container = cache_root(repo) / name
    container.parent.mkdir(parents=True)
    git(repo, "clone", "--no-local", str(repo), str(container))
    result = review_result(repo)
    entries = inspect(repo)
    assert all(not row["operation"] for row in entries if row["path"] == str(container))
    assert result.exists()
    if name == "results":
        assert any(row["path"] == str(result) and row["operation"] == "remove-result" for row in entries)


def test_s5b_unrecognized_result_schema_is_retained(repo):
    result = review_result(repo)
    metadata = result / "envelope.json"
    metadata.write_text(json.dumps(json.loads(metadata.read_text()) | {"schema_version": "future"}))
    (item,) = inspect(repo)
    assert not item["operation"] and result.exists()


@pytest.mark.parametrize("unsafe", [False, True], ids=["regular", "externally-linked"])
def test_s14a_lock_created_after_the_initial_probe(tmp_path, monkeypatch, unsafe):
    from codexspec import cleanup_runtime as runtime

    folder = tmp_path.resolve()
    lock = folder / "cleanup.lock"
    private = folder / "separate"
    original_open = Path.open
    expected = b"competing process"
    events = []
    if unsafe:
        private.write_bytes(expected)

    def open_after_competitor(path, mode="r", *args, **kwargs):
        if path == lock:
            events.append(mode)
            if mode == "x+b":
                assert not path.exists()
                if unsafe:
                    os.link(private, lock)
                else:
                    with original_open(lock, "xb") as stream:
                        stream.write(expected)
        return original_open(path, mode, *args, **kwargs)

    with monkeypatch.context() as patch:
        patch.setattr(Path, "open", open_after_competitor)
        if unsafe:
            with pytest.raises(runtime.BlockedError, match="unsafe control file"):
                with runtime.locked(lock):
                    pytest.fail("An externally linked file must not guard cleanup")
            assert events == ["x+b"]
        else:
            with runtime.locked(lock):
                assert events == ["x+b", "r+b"]
            with runtime.locked(lock):
                assert events == ["x+b", "r+b", "r+b"]
    assert lock.read_bytes() == expected
    if unsafe:
        assert private.samefile(lock)
        assert private.read_bytes() == expected


def test_s14a_windows_lock_compares_same_source_identities(tmp_path, monkeypatch):
    import sys
    from types import SimpleNamespace

    from codexspec import cleanup_runtime as runtime

    lock = tmp_path.resolve() / "cleanup.lock"
    lock.write_bytes(b"\0")
    calls = []

    def windows_fstat(fd):
        info = os.fstat(fd)
        return SimpleNamespace(
            st_mode=info.st_mode, st_size=info.st_size, st_dev=info.st_dev + 1, st_ino=info.st_ino + 1, st_nlink=1
        )

    def acquire(fd, mode, length):
        calls.append((mode, length))

    monkeypatch.setattr(runtime, "os", SimpleNamespace(name="nt", fstat=windows_fstat))
    monkeypatch.setitem(sys.modules, "msvcrt", SimpleNamespace(locking=acquire, LK_NBLCK=1))
    with runtime.locked(lock):
        assert calls == [(1, 1)]


@pytest.mark.skipif(os.name == "nt", reason="POSIX lock replacement")
def test_s14a_replacement_while_locking_is_rejected(tmp_path, monkeypatch):
    import fcntl

    from codexspec import cleanup_runtime as runtime

    lock = tmp_path.resolve() / "cleanup.lock"
    lock.touch()

    def replace(*args):
        lock.rename(lock.with_suffix(".old"))
        lock.touch()

    monkeypatch.setattr(fcntl, "flock", replace)
    with pytest.raises(ValueError, match="lock"):
        with runtime.locked(lock):
            pytest.fail("a replaced lock must not protect an operation")


def test_s14a_review_tree_and_ledgers_on_python311_windows(repo, monkeypatch):
    from codexspec import cleanup_runtime as runtime

    def unavailable(*args):
        raise NotImplementedError("WindowsPath.is_mount on Python 3.11")

    root = cache_root(repo)
    (root / "loops").mkdir(parents=True)
    (root / "loops" / "current.json").write_bytes(b"{}")
    monkeypatch.setattr(Path, "is_mount", unavailable)
    assert runtime.tree(root)[0] == 2
    assert runtime.ledger_evidence(root) == {root / "loops" / "current.json": {}}


def test_s5a_incomplete_clone_is_not_proof_of_disposable_contents(repo):
    incomplete = cache_root(repo) / "work/partial"
    admin = incomplete / ".git"
    admin.mkdir(parents=True)
    git(repo, "config", "--file", str(admin / "config"), "remote.origin.url", str(repo))
    (admin / "HEAD").write_bytes(b"ref: refs/heads/main\n")
    (incomplete / "test").write_text("only copy")
    (item,) = inspect(repo)
    assert not item["operation"] and (incomplete / "test").exists()


def test_s8_wrong_approval_fields_do_not_authorize_cache_removal(repo):
    result = review_result(repo)
    (item,) = inspect(repo)
    packet = approval(item, delete_result=item["fingerprint"], discard_tip=True)
    invoke(repo, "apply", packet, error="request")
    assert result.exists()


def test_s14a_recycled_directory_identity_cannot_take_over_a_round(repo, monkeypatch):
    import shutil
    import stat

    from codexspec import cleanup_runtime as runtime

    monkeypatch.chdir(repo)
    repository = runtime.Repository()
    actual = runtime.identity
    monkeypatch.setattr(runtime, "identity", lambda info: [1, 1] if stat.S_ISDIR(info.st_mode) else actual(info))
    start = runtime.begin(repository, {})
    work = Path(start["work"])
    shutil.rmtree(work)
    work.mkdir()
    (work / "foreign").write_bytes(b"only copy")
    with pytest.raises(ValueError, match="identity|ownership"):
        runtime.finish(repository, complete(start))
    assert (work / "foreign").read_bytes() == b"only copy"


def test_s13a_remove_read_only_git_object_from_private_mirror(repo):
    import stat

    start = invoke(repo, "begin")
    work = Path(start["work"])
    mirror = work / "mirror"
    git(repo, "clone", "--no-local", str(repo), str(mirror))
    payload = mirror / "immutable"
    payload.write_bytes(b"test")
    payload.chmod(stat.S_IREAD)
    assert invoke(repo, "finish", complete(start))["status"] == "removed"
    assert not work.exists()


@pytest.mark.parametrize("target", ["active", "retained"])
def test_s3_state_edit_without_release_proof_cannot_authorize_removal(repo, target):
    start = invoke(repo, "begin")
    if target == "retained":
        invoke(repo, "finish", {k: start[k] for k in ("round", "token")} | {"hold": "requested"})
    work = Path(start["work"])
    marker = work.parent / "owner.json"
    data = json.loads(marker.read_text())
    data.pop("reason", None)
    data["state"] = "released"
    marker.write_text(json.dumps(data))
    (item,) = inspect(repo)
    assert not item["operation"] and work.is_dir()


def test_s1_simultaneous_rounds_serialize_ownership_and_handoff(repo, monkeypatch):
    import threading
    from concurrent.futures import ThreadPoolExecutor

    from codexspec import cleanup_runtime as runtime

    monkeypatch.chdir(repo)
    selected = runtime.Repository()
    start = threading.Barrier(4)

    def reserve(_):
        start.wait()
        return runtime.begin(selected, {"feature": FEATURE})

    def handoff(item):
        start.wait()
        return runtime.finish(selected, complete(item))

    with ThreadPoolExecutor(4) as pool:
        rounds = list(pool.map(reserve, range(4)))
        assert len({item["work"] for item in rounds}) == 4
        assert all(Path(item["work"]).is_dir() for item in rounds)
        outcomes = list(pool.map(handoff, rounds))
        assert all(item["status"] == "removed" for item in outcomes)
    assert not list((cache_root(repo) / "rounds").iterdir())


def test_s5a_pending_ledger_can_refer_to_a_result_by_directory(repo):
    result = review_result(repo, None)
    ledger = cache_root(repo) / "loops/pending.json"
    ledger.parent.mkdir()
    ledger.write_text(json.dumps({"status": "pending", "record": str(result)}))
    item = standalone_result(inspect(repo))
    assert not item["operation"] and "ledger" in item["reason"]


def test_s8_manual_removal_stops_at_a_busy_lock(repo, monkeypatch):
    from codexspec import cleanup_runtime as runtime

    result = review_result(repo)
    monkeypatch.chdir(repo)
    selected = runtime.Repository()
    (item,) = runtime.inspect(selected, {"scope": "cache"})["cache"]
    with runtime.locked(cache_root(repo) / "cleanup.lock"):
        with pytest.raises(ValueError, match="busy"):
            runtime.apply(selected, approval(item, delete_result=item["fingerprint"]))
    assert result.is_dir()


@pytest.mark.parametrize("level", ("base", "codexspec", "review", "repository", "rounds"))
def test_s14a_cache_mounts_block_read_and_write_before_the_lock(repo, monkeypatch, level):
    from codexspec import cleanup_runtime as runtime

    result = review_result(repo)
    root = cache_root(repo)
    mounts = dict(
        base=root.parents[2], codexspec=root.parents[1], review=root.parent, repository=root, rounds=root / "rounds"
    )
    mounts[level].mkdir(parents=True, exist_ok=True)
    monkeypatch.chdir(repo)
    selected = runtime.Repository()
    (item,) = runtime.inspect(selected, {"scope": "cache"})["cache"]
    monkeypatch.setattr(runtime, "mounts", lambda: {mounts[level]})
    with pytest.raises(ValueError, match="mount"):
        runtime.inspect(selected, {"scope": "cache"})
    with pytest.raises(ValueError, match="mount"):
        runtime.begin(selected, {})
    with pytest.raises(ValueError, match="mount"):
        runtime.apply(selected, approval(item, delete_result=item["fingerprint"]))
    assert not (root / "cleanup.lock").exists()
    assert (result / "report.md").read_text() == "report"


@pytest.mark.skipif(not hasattr(os, "mkfifo"), reason="POSIX test fixtures")
@pytest.mark.parametrize("hold", [False, True])
def test_s1_s3_release_quiescent_private_fifos_without_opening_streams(repo, monkeypatch, hold):
    from codexspec import cleanup_runtime as runtime

    start = invoke(repo, "begin", {"feature": FEATURE})
    private = Path(start["work"]) / "test.fifo"
    os.mkfifo(private)
    foreign = review_result(repo)
    os.mkfifo(foreign / "unknown")
    monkeypatch.chdir(repo)
    repository = runtime.Repository()
    original = Path.open

    def guarded(path, *args, **kwargs):
        assert path not in (private, foreign / "unknown")
        return original(path, *args, **kwargs)

    monkeypatch.setattr(Path, "open", guarded)
    if hold:
        runtime.finish(repository, {k: start[k] for k in ("round", "token")} | {"hold": "reproduction"})
        items = runtime.inspect(repository, {"scope": "cache"})["cache"]
        item = next(i for i in items if i["kind"] == "round")
        assert item["operation"] == "release-hold"
        done = runtime.apply(repository, approval(item, release_hold=start["round"]))
    else:
        done = runtime.finish(repository, complete(start))
    assert done["status"] == "removed" and not private.parent.exists()
    (row,) = runtime.inspect(repository, {"scope": "cache"})["cache"]
    assert row["operation"] is None and (foreign / "unknown").is_fifo()


@pytest.mark.parametrize("legacy", [False, True])
def test_s13a_history_retry_preserves_identity_until_payload_is_gone(repo, monkeypatch, legacy):
    from codexspec import cleanup_runtime as runtime

    if legacy:
        folder = cache_root(repo) / "mirrors/old"
        folder.parent.mkdir(parents=True)
        git(repo, "clone", "--no-local", str(repo), str(folder))
        proof = folder / ".git/config"
        payload = folder / ".git/objects/pack/locked"
    else:
        folder = review_result(repo)
        proof = folder / "envelope.json"
        payload = folder / "verified/data/locked"
    payload.parent.mkdir(parents=True, exist_ok=True)
    payload.write_bytes(b"occupied")
    original = proof.read_bytes()
    monkeypatch.chdir(repo)
    selected = runtime.Repository()
    (item,) = inspect(repo)

    def approve(row):
        return approval(row) if legacy else approval(row, delete_result=row["fingerprint"])

    real_unlink, real_scan = os.unlink, os.scandir

    def fail_payload(name, *args, **kwargs):
        if Path(name).name == "locked":
            raise PermissionError("fixture in use")
        return real_unlink(name, *args, **kwargs)

    # Force the unlucky ordering in the original unsorted recursive traversal.
    class ProofFirst:
        def __init__(self, path):
            with real_scan(path) as entries:
                self.entries = iter(
                    sorted(
                        entries,
                        key=lambda e: (e.name not in {".git", "config", "HEAD", "envelope.json", "report.md"}, e.name),
                    )
                )

        def __iter__(self):
            return self

        def __next__(self):
            return next(self.entries)

        def __enter__(self):
            return self

        def __exit__(self, *args):
            pass

    with monkeypatch.context() as patch:
        patch.setattr(os, "scandir", ProofFirst)
        patch.setattr(os, "unlink", fail_payload)
        with pytest.raises(ValueError, match="partial"):
            runtime.apply(selected, approve(item))
    assert payload.read_bytes() == b"occupied" and proof.read_bytes() == original
    (next_item,) = inspect(repo)
    assert next_item["operation"] == item["operation"]
    payload.write_bytes(b"changed")
    invoke(repo, "apply", approve(next_item), error="changed")
    assert payload.read_bytes() == b"changed"
    (fresh,) = inspect(repo)
    if not legacy:
        invoke(repo, "apply", approval(fresh), error="result")
    assert invoke(repo, "apply", approve(fresh))["status"] == "removed"
    assert not folder.exists()


def test_s5a_ledger_needs_explicit_completed_use_and_empty_queues(repo):
    result = review_result(repo, None)
    fp = result.name.replace("-", ":")
    ledger = cache_root(repo) / "loops/feature.json"
    ledger.parent.mkdir()
    closed = {
        "status": "complete",
        "rounds": [{"fingerprint": fp, "review_scope": {"kind": "complete", "since": None}, "verdict": "PASS"}],
        "pending": [],
        "obligations": [],
        "pending_maintenance": [],
    }
    for update in (
        {"status": "active"},
        {"obligations": [{}]},
        {"pending": None},
        {"pending_maintenance": [{"id": "M-1"}]},
        {"rounds": [{"fingerprint": fp, "verdict": "FAIL"}]},
    ):
        ledger.write_text(json.dumps(closed | update))
        item = standalone_result(inspect(repo))
        assert not item["operation"] and "ledger" in item["reason"], update
    ledger.write_text(json.dumps(closed))
    item = standalone_result(inspect(repo))
    assert item["operation"] == "remove-result" and item["fingerprint"] == fp
    ledger.write_text(json.dumps(closed | {"status": "active"}))
    invoke(repo, "apply", approval(item, delete_result=fp), error="changed")
    assert result.is_dir()


def test_s5b_results_accept_resolver_paths_only_in_verified_worktrees(repo):
    other, _ = workspace(repo)
    result = review_result(repo)
    report = result / "envelope.json"
    original = json.loads(report.read_bytes())

    def rows(feature):
        data = original | {"requirements_coverage": {"feature": str(feature)}}
        report.write_text(json.dumps(data))
        return inspect(repo, feature=FEATURE)

    relative = Path(".codexspec/specs") / FEATURE
    primary = repo / relative
    secondary = other / relative
    foreign = repo.parent / "different" / relative
    foreign.mkdir(parents=True)
    for feature in (primary, secondary, relative, FEATURE):
        (item,) = rows(feature)
        assert item["operation"] == "remove-result" and item["feature"] == FEATURE
    for invalid in (foreign, repo / "different" / relative, repo / ".." / repo.name / relative):
        assert rows(invalid) == []
    secondary.rename(secondary.with_name("original"))
    link(foreign, secondary)
    assert rows(secondary) == [] and foreign.is_dir()


@pytest.mark.parametrize("kind", ["legacy", "result", "round"])
def test_s13a_retry_even_if_last_control_file_or_directory_is_busy(repo, monkeypatch, kind):
    from codexspec import cleanup_runtime as runtime

    if kind == "legacy":
        folder = cache_root(repo) / "mirrors/interrupted"
        folder.parent.mkdir(parents=True)
        git(repo, "clone", "--no-local", str(repo), str(folder))
        blocked = folder / ".git/config"
    elif kind == "result":
        folder = review_result(repo)
        blocked = folder / "envelope.json"
    else:
        start = invoke(repo, "begin")
        folder = Path(start["work"]).parent
        blocked = folder / "work"
    monkeypatch.chdir(repo)
    selected = runtime.Repository()
    real_remove = os.rmdir if kind == "round" else os.unlink

    def fail_control(name, *args, **kwargs):
        if Path(name) == blocked:
            raise PermissionError("fixture in use")
        return real_remove(name, *args, **kwargs)

    def confirmed(row):
        return approval(row, delete_result=row["fingerprint"]) if kind == "result" else approval(row)

    (item,) = inspect(repo)
    with monkeypatch.context() as patch:
        patch.setattr(os, "rmdir" if kind == "round" else "unlink", fail_control)
        with pytest.raises(ValueError, match="partial"):
            if kind == "round":
                runtime.finish(selected, complete(start))
            else:
                runtime.apply(selected, confirmed(item))
    (fresh,) = inspect(repo)
    assert fresh["operation"] == ("remove-result" if kind == "result" else "remove-copy")
    assert invoke(repo, "apply", confirmed(fresh))["status"] == "removed"
    assert not folder.exists()


@pytest.mark.parametrize("proof", ["report.md", ".git/config", ".git/HEAD"])
def test_s13a_oversized_proof_is_rejected_before_any_deletion(repo, proof):
    from codexspec import cleanup_runtime as runtime

    if proof == "report.md":
        folder = review_result(repo)
        proofs = runtime.RESULT_PROOF
    else:
        folder = cache_root(repo) / "mirrors/clone"
        folder.parent.mkdir(parents=True)
        git(repo, "clone", "--no-local", str(repo), str(folder))
        proofs = runtime.LEGACY_PROOF
    marker = folder / proof
    with marker.open("ab") as stream:
        stream.write(b" " * (32 * 1024**2 + 1 - marker.stat().st_size))
    other = folder / "verification.log"
    other.write_bytes(b"must survive")
    (item,) = inspect(repo)
    assert item["operation"] is None and "oversized" in item["reason"]
    assert item["bytes"] >= marker.stat().st_size
    with pytest.raises(ValueError, match="oversized"):
        runtime.remove_tree(folder, item["bytes"], proof_paths=proofs)
    assert other.read_bytes() == b"must survive" and marker.stat().st_size == 32 * 1024**2 + 1


def test_s5a_new_round_via_aliased_directory_blocks_old_grant(repo):
    result = review_result(repo, None)
    root = cache_root(repo)
    (item,) = inspect(repo)
    grant = approval(item, delete_result=item["fingerprint"])
    alternate = root / "Rounds"
    alternate.mkdir()
    started = invoke(repo, "begin")
    if alternate.samefile(root / "rounds"):
        assert (alternate / started["round"]).exists()
    # A standalone reader must be detected under either spelling.
    row = standalone_result(inspect(repo))
    assert row["operation"] is None and "active" in row["reason"]
    invoke(repo, "apply", grant, error="changed")
    assert (result / "verification.log").read_text() == "original"
    invoke(repo, "finish", complete(started))
    row = standalone_result(inspect(repo))
    assert row["operation"] == "remove-result"


def assert_protected_until_release(runtime, repository, start):
    rows = runtime.cache_inventory(repository, None)
    protected = standalone_result(rows)
    (hold,) = [r for r in rows if r["kind"] == "round"]
    assert protected["operation"] is None and hold["operation"] == "release-hold"
    assert runtime.apply(repository, approval(hold, release_hold=start["round"]))["status"] == "removed"


@pytest.mark.parametrize("stage", ["begin", "marker", "finish", "hold"])
def test_s1_s3_retry_failed_owner_publication(repo, monkeypatch, stage):
    from codexspec import cleanup_runtime as runtime

    monkeypatch.chdir(repo)
    selected = runtime.Repository()
    review_result(repo, None)
    root = selected.store()
    if stage in {"finish", "hold"}:
        start = runtime.begin(selected, {})
        copy = Path(start["work"]) / "copy"
        copy.write_bytes(b"private")
        owner = copy.parents[1] / "owner.json"
        before = owner.read_bytes()
        request = complete(start)
        if stage == "hold":
            request = {"round": start["round"], "token": start["token"], "hold": "reproduction"}
    original_replace = Path.replace
    original_open = Path.open

    def reject_owner(path, target):
        if Path(target).name == "owner.json":
            raise PermissionError("busy owner")
        return original_replace(path, target)

    def reject_marker(path, *args, **kwargs):
        if path.name == runtime.WORK_MARKER:
            raise PermissionError("busy marker")
        return original_open(path, *args, **kwargs)

    with monkeypatch.context() as fault, pytest.raises(PermissionError, match="busy"):
        fault.setattr(Path, "replace", reject_owner)
        if stage == "marker":
            fault.setattr(Path, "open", reject_marker)
        if stage in {"begin", "marker"}:
            runtime.begin(selected, {})
        else:
            runtime.finish(selected, request)
    if stage in {"begin", "marker"}:
        assert not list((root / "rounds").iterdir())
        start = runtime.begin(selected, {})
        request = complete(start)
    else:
        assert owner.read_bytes() == before and copy.read_bytes() == b"private"
        assert runtime.round_owner(selected, owner.parent)["state"] == "active"
    outcome = runtime.finish(selected, request)
    assert outcome["status"] == ("retained" if stage == "hold" else "removed")
    if stage == "hold":
        assert_protected_until_release(runtime, selected, start)
    (item,) = [r for r in runtime.cache_inventory(selected, None) if r["kind"] == "result"]
    assert item["operation"] == "remove-result"


def test_s3_failed_publication_preserves_an_unexpected_replacement(repo, monkeypatch):
    from codexspec import cleanup_runtime as runtime

    monkeypatch.chdir(repo)
    selected = runtime.Repository()
    start = runtime.begin(selected, {})
    folder = Path(start["work"]).parent
    original = (folder / "owner.json").read_bytes()
    unexpected = []

    def replace_with_foreign(path, target):
        path.rename(folder / "moved")
        unexpected.append(path)
        path.write_bytes(b"foreign")
        raise PermissionError("interrupted")

    monkeypatch.setattr(Path, "replace", replace_with_foreign)
    with pytest.raises((PermissionError, runtime.BlockedError)):
        runtime.finish(selected, complete(start))
    assert unexpected[0].read_bytes() == b"foreign"
    assert (folder / "owner.json").read_bytes() == original
    with pytest.raises(runtime.BlockedError, match="unexpected"):
        runtime.finish(selected, complete(start))


@pytest.mark.parametrize("style", ["prefix", "digest", "both", "fingerprint"])
def test_s5a_pending_ledger_spelling_invalidates_result_approval(repo, style):
    result = review_result(repo, None)
    item = standalone_result(inspect(repo))
    grant = approval(item, delete_result=item["fingerprint"])
    prefix, value = result.name.split("-")
    name = (prefix if style == "digest" else prefix.upper()) + "-" + (value if style == "prefix" else value.upper())
    target = result.with_name(name)
    if style != "fingerprint" and not target.exists():
        pytest.skip("requires equivalent result paths")
    if style != "fingerprint":
        assert target.samefile(result)
    ledger = cache_root(repo) / "loops/pending.json"
    ledger.parent.mkdir()
    record = item["fingerprint"].upper() if style == "fingerprint" else str(target)
    ledger.write_text(json.dumps({"status": "pending", "record": record}))
    invoke(repo, "apply", grant, error="changed")
    protected = standalone_result(inspect(repo))
    assert not protected["operation"] and "ledger" in protected["reason"]
    assert (result / "verification.log").read_text() == "original"


def test_s14a_cache_must_be_outside_bare_git_alias(repo, monkeypatch):
    bare = repo.parent / "bare.git"
    git(repo, "clone", "--bare", "--no-local", str(repo), str(bare))
    alternate = bare.with_name(bare.name.upper())
    if not alternate.exists() or not alternate.samefile(bare):
        pytest.skip("requires equivalent repository spellings")
    for key in ("XDG_CACHE_HOME", "LOCALAPPDATA"):
        monkeypatch.setenv(key, str(alternate / "cache"))
    invoke(bare, "inspect", {"scope": "cache"}, error="unsafe")
    invoke(bare, "begin", error="unsafe")
    assert not (bare / "cache").exists()


@pytest.mark.parametrize("name", ["report.md", ".git/config", ".git/objects"])
def test_s13a_removal_uses_verified_proof_entry_spelling(repo, name):
    if name == "report.md":
        folder = review_result(repo)
    else:
        folder = cache_root(repo) / "mirrors/local"
        folder.parent.mkdir(parents=True)
        git(repo, "clone", "--no-local", str(repo), str(folder))
    marker = folder / name
    alternate = marker.with_name(marker.name.title())
    if not alternate.exists() or not alternate.samefile(marker):
        pytest.skip("requires equivalent proof spellings")
    marker.rename(marker.with_name("transition")).rename(alternate)
    assert marker.samefile(alternate)
    (item,) = inspect(repo)
    assert item["operation"] == ("remove-result" if name == "report.md" else "remove-copy")
    packet = approval(item, delete_result=item["fingerprint"]) if name == "report.md" else approval(item)
    assert invoke(repo, "apply", packet)["status"] == "removed"
    assert not folder.exists()


@pytest.mark.skipif(os.name == "nt", reason="Linux mountinfo uses POSIX paths")
@pytest.mark.parametrize("inside", [True, False])
def test_s14a_mount_above_cache_base_uses_underlying_location(repo, monkeypatch, inside):
    from codexspec import cleanup_runtime as runtime

    monkeypatch.chdir(repo)
    selected = runtime.Repository()
    mount = repo.parent / "cache mount"
    mount.mkdir()
    monkeypatch.setenv("XDG_CACHE_HOME", str(mount / "user/cache"))
    source = repo / ".git/objects" if inside else repo.parent / "external"
    real_read = Path.read_bytes

    def escaped(path):
        return str(path).replace(" ", "\\040")

    def mount_table(path):
        if path == Path("/proc/self/mountinfo"):
            return (
                "10 1 8:7 / / rw - ext4 /dev/example rw\n"
                f"11 10 8:7 {escaped(source)} {escaped(mount)} rw - ext4 /dev/example rw\n"
            ).encode()
        return real_read(path)

    monkeypatch.setattr(runtime.platform, "system", lambda: "Linux")
    monkeypatch.setattr(Path, "read_bytes", mount_table)
    if inside:
        with pytest.raises(runtime.BlockedError, match="unsafe"):
            runtime.begin(selected, {})
        assert not (mount / "user").exists()
    else:
        start = runtime.begin(selected, {})
        assert runtime.finish(selected, complete(start))["status"] == "removed"


def test_s13a_busy_result_restores_verified_report_spelling(repo, monkeypatch):
    from codexspec import cleanup_runtime as runtime

    result = review_result(repo)
    expected = result / "report.md"
    actual = result / "Report.MD"
    expected.rename(result / "transition").rename(actual)
    if not expected.exists():
        (item,) = inspect(repo)
        assert not item["operation"] and actual.read_text() == "report"
        return
    assert expected.samefile(actual)
    (item,) = inspect(repo)
    packet = approval(item, delete_result=item["fingerprint"])
    original = os.unlink

    def busy(name, *args, **kwargs):
        if Path(name) == result / "envelope.json":
            raise PermissionError("busy envelope")
        return original(name, *args, **kwargs)

    monkeypatch.chdir(repo)
    with monkeypatch.context() as fault, pytest.raises(runtime.BlockedError, match="partial"):
        fault.setattr(os, "unlink", busy)
        runtime.apply(runtime.Repository(), packet)
    assert actual.name in {entry.name for entry in result.iterdir()}
    assert actual.read_text() == "report"
    (fresh,) = inspect(repo)
    assert fresh["operation"] == "remove-result"
    invoke(repo, "apply", approval(fresh, delete_result=fresh["fingerprint"]))
    assert not result.exists()


@pytest.mark.parametrize("spelling", ["same", "alternate", "separate"])
def test_s14a_keep_prospective_workspaces_outside_cache(repo, monkeypatch, spelling):
    parent = repo.with_name(repo.name + "-codexspec-worktrees")
    assert not parent.exists()
    home = {
        "same": parent,
        "alternate": parent.with_name(parent.name.upper()),
        "separate": parent.with_name(parent.name + "-other"),
    }[spelling]
    cache = home / "worktree-for-codexspec-maintenance" / "cache"
    for key in ("XDG_CACHE_HOME", "LOCALAPPDATA"):
        monkeypatch.setenv(key, str(cache))
    alternate = repo.with_name(repo.name.upper())
    aliases = alternate.exists() and repo.samefile(alternate)
    if spelling == "same" or (spelling == "alternate" and aliases):
        invoke(repo, "inspect", {"scope": "cache"}, error="unsafe")
        invoke(repo, "begin", error="unsafe")
        assert not home.exists()
    else:
        assert inspect(repo) == [] and not home.exists()
        start = invoke(repo, "begin")
        assert invoke(repo, "finish", complete(start))["status"] == "removed"
    assert not parent.exists()


@pytest.mark.parametrize("stage", ["folder", "work", "marker", "initial", "finish", "hold"])
def test_s1_s3_first_metadata_failure_keeps_handoff_retryable(repo, monkeypatch, stage):
    import errno

    from codexspec import cleanup_runtime as runtime

    monkeypatch.chdir(repo)
    current = runtime.Repository()
    review_result(repo, None)
    rounds = current.store() / "rounds"
    update = stage in {"finish", "hold"}
    if update:
        start = runtime.begin(current, {})
        packet = complete(start)
        if stage == "hold":
            packet = {"round": start["round"], "token": start["token"], "hold": "requested"}
    seen = []
    original = Path.lstat

    def interrupt(path, *args, **kwargs):
        info = original(path, *args, **kwargs)
        if seen or not path.is_relative_to(rounds):
            return info
        owner_temp = path.name.startswith(".") and len(path.name) == 33
        if (
            (stage == "folder" and path.parent == rounds)
            or (stage == "work" and path.name == "work")
            or (stage == "marker" and path.name == runtime.WORK_MARKER)
            or ((update or stage == "initial") and owner_temp)
        ):
            seen.append(path)
            raise OSError(errno.EIO, "temporary metadata fault")
        return info

    with monkeypatch.context() as fail, pytest.raises(OSError):
        fail.setattr(Path, "lstat", interrupt)
        if update:
            runtime.finish(current, packet)
        else:
            runtime.begin(current, {})
    assert len(seen) == 1 and not seen[0].exists()
    if not update:
        assert not list(rounds.iterdir())
        packet = complete(runtime.begin(current, {}))
    assert runtime.finish(current, packet)["status"] == ("retained" if stage == "hold" else "removed")
    if stage == "hold":
        assert_protected_until_release(runtime, current, start)
    (result,) = [item for item in runtime.cache_inventory(current, None) if item["kind"] == "result"]
    assert result["operation"] == "remove-result"


@pytest.mark.skipif(os.name == "nt", reason="Windows creation identity is obtained from the path")
def test_s1_first_descriptor_failure_reclaims_unpublished_file(repo, monkeypatch):
    from contextlib import ExitStack

    from codexspec import cleanup_runtime as runtime

    target = repo.parent / "publication"
    original = os.fstat
    failures = []

    def fail_once(descriptor):
        if not failures:
            failures.append(descriptor)
            raise OSError("transient descriptor failure")
        return original(descriptor)

    with monkeypatch.context() as fault, pytest.raises(OSError, match="transient descriptor"), ExitStack() as recovery:
        fault.setattr(os, "fstat", fail_once)
        runtime.create_control(target, b"payload", recovery)
    assert failures and not target.exists()


def legacy_clone(repo, origin):
    mirror = cache_root(repo) / "mirrors" / "old"
    mirror.parent.mkdir(parents=True)
    git(repo, "clone", "--no-local", str(origin), str(mirror))
    return mirror


def test_s5a_unlisted_origin_never_touches_foreign_filesystem(repo, monkeypatch):
    from codexspec import cleanup_runtime as runtime
    from tests.automation_test_support import make_repo

    foreign = make_repo(repo.parent / "foreign")
    copy = legacy_clone(repo, foreign)
    monkeypatch.chdir(repo)
    current = runtime.Repository()
    accesses = []
    original = Path.lstat

    def record(path, *args, **kwargs):
        if path == foreign or path.is_relative_to(foreign):
            accesses.append(path)
        return original(path, *args, **kwargs)

    with monkeypatch.context() as watch:
        watch.setattr(Path, "lstat", record)
        (row,) = runtime.cache_inventory(current, None)
        assert not runtime.cache_inventory(current, FEATURE)
    assert not row["operation"] and copy.is_dir()
    assert not accesses


@pytest.mark.parametrize("replacement", ["previous", "late", "same-repository", "other-pointer"])
def test_s5a_live_origin_identity_required_for_legacy_copy(repo, replacement):
    from tests.automation_test_support import make_repo

    source, _ = workspace(repo)

    def reuse():
        moved = source.with_name("moved")
        source.rename(moved)
        if replacement == "same-repository":
            source.mkdir()
            (source / ".git").write_bytes((moved / ".git").read_bytes())
        elif replacement == "other-pointer":
            other, _ = workspace(repo, OTHER)
            source.mkdir()
            (source / ".git").write_bytes((other / ".git").read_bytes())
        else:
            make_repo(source)

    if replacement == "previous":
        reuse()
    mirror = legacy_clone(repo, source)
    saved = (mirror / ".git/config").read_bytes()
    (row,) = inspect(repo)
    if replacement != "previous":
        assert row["operation"] == "remove-copy"
        reuse()
        invoke(repo, "apply", approval(row), error="changed")
    (fresh,) = inspect(repo)
    if replacement == "same-repository":
        assert fresh["operation"] == "remove-copy" and fresh["snapshot"] != row["snapshot"]
    else:
        assert not fresh["operation"]
    assert (mirror / ".git/config").read_bytes() == saved


@pytest.mark.parametrize("kind", ["primary", "common", "linked", "detached", "bare"])
def test_s5a_accept_live_legacy_clone_origins(repo, kind):
    source = repo
    if kind == "common":
        source = repo / ".git"
    elif kind == "linked":
        source, _ = workspace(repo)
    elif kind == "detached":
        source = repo.parent / "linked"
        git(repo, "worktree", "add", "--detach", str(source))
    elif kind == "bare":
        source = repo.parent / "source.git"
        git(repo, "clone", "--bare", "--no-local", str(repo), str(source))
        repo = source
    if kind == "bare":
        mirror = repo.parent / "cache/codexspec/review" / hashlib.sha256(str(repo).encode()).hexdigest() / "work/old"
        mirror.parent.mkdir(parents=True)
        git(repo, "clone", "--no-local", str(source), str(mirror))
    else:
        mirror = legacy_clone(repo, source)
    (row,) = inspect(repo)
    assert row["operation"] == "remove-copy"
    assert invoke(repo, "apply", approval(row))["status"] == "removed"
    assert source.is_dir() and not mirror.exists()


@pytest.mark.parametrize("same_admin", [True, False])
def test_s5b_bind_absolute_result_evidence_to_the_verified_checkout(repo, same_admin):
    source, _ = workspace(repo)
    relative = Path(".codexspec/specs") / FEATURE
    folder = review_result(repo)
    report = folder / "envelope.json"
    result = json.loads(report.read_bytes())
    result["requirements_coverage"]["feature"] = str(source / relative)
    report.write_text(json.dumps(result))
    (original,) = inspect(repo, feature=FEATURE)
    assert original["operation"] == "remove-result"
    moved = source.with_name("moved")
    source.rename(moved)
    (source / relative).mkdir(parents=True)
    other = moved if same_admin else workspace(repo, OTHER)[0]
    (source / ".git").write_bytes((other / ".git").read_bytes())
    packet = approval(original, delete_result=original["fingerprint"])
    invoke(repo, "apply", packet, error="changed")
    assert report.is_file()
    fresh = inspect(repo, feature=FEATURE)
    if same_admin:
        assert fresh[0]["operation"] == "remove-result" and fresh[0]["snapshot"] != original["snapshot"]
    else:
        assert not fresh


def test_s1_rollback_after_first_directory_identity_read_fails(repo, monkeypatch):
    from codexspec import cleanup_runtime as runtime

    monkeypatch.chdir(repo)
    current = runtime.Repository()
    rounds = current.store() / "rounds"
    original = Path.stat
    failures = []

    def first_read(path, *args, **kwargs):
        result = original(path, *args, **kwargs)
        if path.parent == rounds and not failures:
            failures.append(path)
            raise OSError("first identity read failed")
        return result

    with monkeypatch.context() as fault, pytest.raises(OSError, match="first identity read"):
        fault.setattr(Path, "stat", first_read)
        runtime.begin(current, {})
    assert len(failures) == 1 and not list(rounds.iterdir())
    start = runtime.begin(current, {})
    assert runtime.finish(current, complete(start))["status"] == "removed"


@pytest.mark.parametrize("concealed", ["unrelated", "closed", "visible", "ordinary"])
def test_s5a_mounted_ledger_file_does_not_release_a_result(repo, monkeypatch, concealed):
    from codexspec import cleanup_runtime as runtime

    monkeypatch.chdir(repo)
    result = review_result(repo, None)
    current = runtime.Repository()
    item = standalone_result(runtime.cache_inventory(current, None))
    fp = item["fingerprint"]
    packet = approval(item, delete_result=fp)
    ledger = cache_root(repo) / "loops/feature.json"
    ledger.parent.mkdir()
    closed = {
        "status": "complete",
        "rounds": [{"fingerprint": fp, "review_scope": {"kind": "complete", "since": None}, "verdict": "PASS"}],
        "pending": [],
        "obligations": [],
        "pending_maintenance": [],
    }
    ledger.write_text(json.dumps(closed | {"status": "active"}))
    assert not standalone_result(runtime.cache_inventory(current, None))["operation"]
    if concealed != "visible":
        ledger.write_text(json.dumps({} if concealed == "unrelated" else closed))
    reads = []
    original = Path.open

    def observe(path, *args, **kwargs):
        if path == ledger:
            reads.append(path)
        return original(path, *args, **kwargs)

    if concealed in {"unrelated", "closed"}:
        # A file bind mount can have the same device and a single hard link.
        monkeypatch.setattr(runtime, "mounts", lambda: {ledger})
    monkeypatch.setattr(Path, "open", observe)
    fresh = standalone_result(runtime.cache_inventory(current, None))
    if concealed == "ordinary":
        assert fresh["operation"] == "remove-result" and reads
        assert runtime.apply(current, packet)["status"] == "removed"
    else:
        assert not fresh["operation"] and "ledger" in fresh["reason"]
        with pytest.raises(runtime.BlockedError, match="changed"):
            runtime.apply(current, packet)
        assert result.is_dir()
        assert bool(reads) == (concealed == "visible")


@pytest.mark.parametrize("relative", ["envelope.json", "report.md", ".git", ".git/config", ".git/HEAD"])
def test_s4a_no_mounted_proof_reads_during_cache_inspection_or_retry(repo, monkeypatch, relative):
    from codexspec import cleanup_runtime as runtime

    monkeypatch.chdir(repo)
    clone = relative.startswith(".git")
    folder = legacy_clone(repo, workspace(repo)[0]) if clone else review_result(repo)
    current = runtime.Repository()
    (item,) = runtime.cache_inventory(current, None)
    assert item["operation"] == ("remove-copy" if clone else "remove-result")
    request = approval(item) if clone else approval(item, delete_result=item["fingerprint"])
    mounted = folder / relative
    assert mounted.exists()
    accesses = []
    original_open = Path.open
    original_git = runtime.git

    def observe(path, *args, **kwargs):
        if path.is_relative_to(mounted):
            accesses.append(path)
        return original_open(path, *args, **kwargs)

    def observe_git(cwd, *args, **kwargs):
        if "--file" in args:
            config = Path(args[args.index("--file") + 1])
            if config.is_relative_to(mounted):
                accesses.append(config)
        return original_git(cwd, *args, **kwargs)

    monkeypatch.setattr(runtime, "mounts", lambda: {mounted})
    monkeypatch.setattr(Path, "open", observe)
    monkeypatch.setattr(runtime, "git", observe_git)
    (row,) = runtime.cache_inventory(current, None)
    filtered = runtime.cache_inventory(current, FEATURE)
    runtime.cache_inventory(current, OTHER)
    with pytest.raises(runtime.BlockedError, match="changed"):
        runtime.apply(current, request)
    assert not accesses
    assert not filtered and not row["operation"] and "origin" not in row and "feature" not in row
    assert folder.is_dir()


@pytest.mark.parametrize("variant", ["relative", "absolute-common", "redirect", "wrong", "moved"])
def test_s5a_s7_relative_git_pointers_preserve_verified_identity(repo, monkeypatch, variant):
    from codexspec import cleanup_runtime as runtime

    relative = Path(".codexspec/specs") / FEATURE
    source, record = workspace(repo)
    admin = Path(git(source, "rev-parse", "--absolute-git-dir").stdout.strip())
    marker = source / ".git"
    mirror = legacy_clone(repo, source)
    assert Path(git(mirror, "config", "remote.origin.url").stdout.strip()).as_posix() == source.as_posix()
    result = review_result(repo)
    envelope = result / "envelope.json"
    data = json.loads(envelope.read_bytes())
    data["requirements_coverage"]["feature"] = str(source / relative)
    envelope.write_text(json.dumps(data))

    monkeypatch.chdir(repo)
    initial = runtime.Repository()
    original = runtime.cache_inventory(initial, None)
    assert {row["operation"] for row in original} == {"remove-copy", "remove-result"}
    (before,) = runtime.branch_inventory(initial, FEATURE)
    assert before["operation"] == "remove-worktree"
    target = admin
    if variant == "redirect":
        target = repo.parent / "redirect"
        link(admin, target)
    elif variant == "wrong":
        target = repo / ".git"
    elif variant == "moved":
        (admin / "gitdir").write_text(str(repo.parent / "other" / ".git") + "\n")
    elif variant == "absolute-common":
        (admin / "commondir").write_text(str(repo / ".git") + "\n")
    rewrite_gitfile(marker, "gitdir: " + Path(os.path.relpath(target, source)).as_posix() + "\n")
    valid = variant in {"relative", "absolute-common"}
    if valid:
        facts = git(
            source, "rev-parse", "--path-format=absolute", "--show-toplevel", "--absolute-git-dir", "--git-common-dir"
        ).stdout
        assert [Path(line) for line in facts.splitlines()] == [source, admin, repo / ".git"]
    current = runtime.Repository()
    rows = runtime.cache_inventory(current, None)
    (after,) = runtime.branch_inventory(current, FEATURE)
    with pytest.raises(runtime.BlockedError, match="changed"):
        runtime.apply(current, approval(before))
    if valid:
        assert {row["operation"] for row in rows} == {"remove-copy", "remove-result"}
        assert after["operation"] == "remove-worktree"
        assert runtime.apply(current, approval(after))["status"] == "removed"
        assert not source.exists() and record.is_file()
    else:
        assert not any(row["operation"] for row in rows) and not after["operation"]
        assert source.exists()
    assert envelope.is_file() and mirror.is_dir()


@pytest.mark.parametrize("kind", ["relative", "short", "none", "hold", "residue"])
@pytest.mark.parametrize("replacement", [True, False], ids=["replacement", "linked"])
def test_s4a_s8_manual_grant_requires_the_same_repository(repo, monkeypatch, kind, replacement):
    from codexspec import cleanup_runtime as runtime
    from tests.automation_test_support import make_repo

    linked, _ = workspace(repo)
    extra = {}
    if kind in {"hold", "residue"}:
        start = invoke(repo, "begin", {"feature": FEATURE})
        if kind == "hold":
            invoke(repo, "finish", {"round": start["round"], "token": start["token"], "hold": "reproduction"})
            extra["release_hold"] = start["round"]
        else:
            with monkeypatch.context() as patch:
                patch.chdir(repo)
                # The release handoff has succeeded but the data is still on disk.
                patch.setattr(runtime, "release", lambda *_: {"status": "pending"})
                runtime.finish(runtime.Repository(), complete(start))
    else:
        result = review_result(repo)
        envelope = result / "envelope.json"
        content = json.loads(envelope.read_bytes())
        if kind != "relative":
            content["requirements_coverage"]["feature"] = FEATURE if kind == "short" else None
            envelope.write_text(json.dumps(content))
        extra["delete_result"] = content["target"]["fingerprint"]

    (item,) = inspect(repo)
    request = approval(item, **extra)
    path = Path(item["path"])
    if replacement:
        repo.rename(repo.parent / "original")
        delivered_repo(make_repo(repo))
        invoke(repo, "apply", request, error="changed")
        assert path.is_dir()
    else:
        assert invoke(linked, "apply", request)["status"] == "removed"
        assert not path.exists()


@pytest.mark.parametrize("point", ["clone", "namespace", "specs", "feature", "registration", "ordinary"])
def test_s4a_s14a_proofs_without_a_mount_table(repo, monkeypatch, point):
    from codexspec import cleanup_runtime as runtime

    linked, _ = workspace(repo)
    admin = Path(git(linked, "rev-parse", "--absolute-git-dir").stdout.strip())
    feature = linked / ".codexspec" / "specs" / FEATURE
    if point == "clone":
        target = legacy_clone(repo, linked)
    else:
        target = review_result(repo)
        envelope = target / "envelope.json"
        data = json.loads(envelope.read_bytes())
        data["requirements_coverage"]["feature"] = str(feature)
        envelope.write_text(json.dumps(data))
    monkeypatch.chdir(repo)
    current = runtime.Repository()
    (item,) = runtime.cache_inventory(current, FEATURE)
    packet = approval(item) if point == "clone" else approval(item, delete_result=item["fingerprint"])
    mounted = {
        "clone": target / ".git",
        "namespace": feature.parent.parent,
        "specs": feature.parent,
        "feature": feature,
        "registration": admin,
        "ordinary": repo.parent / "unrelated",
    }[point]
    ismount, opening, command = os.path.ismount, Path.open, runtime.git
    reads = []

    def track(path, *args, **kwargs):
        if path.is_relative_to(mounted):
            reads.append(path)
        return opening(path, *args, **kwargs)

    def track_git(cwd, *args, **kwargs):
        if "--file" in args:
            config = Path(args[args.index("--file") + 1])
            if config.is_relative_to(mounted):
                reads.append(config)
        return command(cwd, *args, **kwargs)

    monkeypatch.setattr(runtime, "mounts", set)
    monkeypatch.setattr(os.path, "ismount", lambda path: Path(path) == mounted or ismount(path))
    monkeypatch.setattr(Path, "open", track)
    monkeypatch.setattr(runtime, "git", track_git)
    (row,) = runtime.cache_inventory(current, None)
    filtered = runtime.cache_inventory(current, FEATURE)
    if point == "ordinary":
        assert filtered == [row] and runtime.apply(current, packet)["status"] == "removed"
    else:
        assert not row["operation"] and "feature" not in row and not filtered
        with pytest.raises(runtime.BlockedError, match="changed"):
            runtime.apply(current, packet)
        assert target.is_dir()
    assert not reads


@pytest.mark.parametrize("state", ["active", "retained", "released", "marker-only"])
@pytest.mark.parametrize("caller", ["replacement", "linked"])
def test_s3_s4a_s8_new_grant_requires_the_original_round_owner(repo, monkeypatch, state, caller):
    from codexspec import cleanup_runtime as runtime
    from tests.automation_test_support import make_repo

    linked, _ = workspace(repo)
    start = invoke(repo, "begin", {"feature": FEATURE})
    work = Path(start["work"])
    marker = work.parent / "owner.json"
    (work / "evidence").write_bytes(b"still needed")
    if state == "retained":
        invoke(repo, "finish", {"round": start["round"], "token": start["token"], "hold": "requested"})
    elif state != "active":
        with monkeypatch.context() as patch:
            patch.chdir(repo)
            patch.setattr(runtime, "release", lambda *_: {"status": "pending"})
            runtime.finish(runtime.Repository(), complete(start))
        if state == "marker-only":
            import shutil

            shutil.rmtree(work)
    original = marker.read_bytes()
    if caller == "replacement":
        repo.rename(repo.parent / "original")
        make_repo(repo)
        if state == "active":
            invoke(repo, "finish", complete(start), error="ownership")
        (item,) = inspect(repo)
        assert not item["operation"] and not item.get("snapshot")
        assert not inspect(repo, feature=FEATURE)
        assert marker.read_bytes() == original
        if state != "marker-only":
            assert (work / "evidence").read_bytes() == b"still needed"
    else:
        if state == "active":
            result = invoke(linked, "finish", complete(start))
        else:
            (item,) = inspect(linked, feature=FEATURE)
            extra = {"release_hold": start["round"]} if state == "retained" else {}
            result = invoke(linked, "apply", approval(item, **extra))
        assert result["status"] == "removed" and not marker.parent.exists()


@pytest.mark.parametrize("kind", ["primary", "common", "bare", "linked", "result"])
@pytest.mark.parametrize("signal", ["portable", "table", "unrelated"])
def test_s5a_s14a_recheck_live_git_origin_mounts(repo, monkeypatch, kind, signal):
    from codexspec import cleanup_runtime as runtime

    caller = repo
    if kind == "linked":
        source, _ = workspace(repo)
    else:
        git(repo, "branch", FEATURE)
        if kind == "bare":
            caller = repo.parent / "project.git"
            git(repo, "clone", "--bare", "--no-local", str(repo), str(caller))
        source = repo / ".git" if kind == "common" else caller
    monkeypatch.chdir(caller)
    current = runtime.Repository()
    if kind == "result":
        feature = repo / ".codexspec/specs" / FEATURE
        target = review_result(repo)
        envelope = target / "envelope.json"
        data = json.loads(envelope.read_bytes())
        data["requirements_coverage"]["feature"] = str(feature)
        envelope.write_bytes(runtime.encode(data))
    else:
        target = current.store() / "mirrors/old"
        target.parent.mkdir(parents=True)
        git(repo, "clone", "--no-local", "--branch", FEATURE, str(source), str(target))
    (item,) = runtime.cache_inventory(current, FEATURE)
    assert item["operation"] == ("remove-result" if kind == "result" else "remove-copy")
    packet = approval(item, **({"delete_result": item["fingerprint"]} if kind == "result" else {}))

    mounted = repo if kind in {"primary", "result"} else current.common
    if signal == "unrelated":
        mounted = repo.parent / "independent"
    real = os.path.ismount
    monkeypatch.setattr(runtime, "mounts", lambda: {mounted} if signal == "table" else set())
    monkeypatch.setattr(os.path, "ismount", lambda p: (signal != "table" and Path(p) == mounted) or real(p))
    if signal == "unrelated":
        assert runtime.apply(current, packet)["status"] == "removed" and not target.exists()
        return
    (item,) = runtime.cache_inventory(current, None)
    assert not item["operation"] and not item.get("snapshot")
    assert not runtime.cache_inventory(current, FEATURE)
    with pytest.raises(runtime.BlockedError, match="changed"):
        runtime.apply(current, packet)
    assert target.is_dir()


@pytest.mark.parametrize("action", ["begin", "hold", "finish"])
@pytest.mark.parametrize("changed", [True, False], ids=["replacement", "linked"])
def test_s1_s3_repository_is_checked_after_waiting_for_lifecycle_lock(repo, monkeypatch, changed, action):
    from codexspec import cleanup_runtime as runtime
    from tests.automation_test_support import make_repo

    linked, _ = workspace(repo)
    monkeypatch.chdir(repo)
    initial = runtime.Repository()
    job = runtime.begin(initial, {"feature": FEATURE}) if action != "begin" else None
    replacement = make_repo(repo.parent / "replacement")
    if not changed:
        monkeypatch.chdir(linked)
    caller = runtime.Repository()
    lock = runtime.acquire_lock
    observed = []

    def acquire(handle, wait):
        # A competing operation can finish before this coordinator acquires the lock.
        if changed:
            initial.common.rename(repo.parent / "saved.git")
            (replacement / ".git").rename(initial.common)
        lock(handle, wait)
        observed.append(wait)

    def run():
        if job is None:
            return runtime.begin(caller, {"feature": FEATURE})
        request = complete(job)
        if action == "hold":
            request = {"round": job["round"], "token": job["token"], "hold": "reproduction"}
        return runtime.finish(caller, request)

    with monkeypatch.context() as patch:
        patch.setattr(runtime, "acquire_lock", acquire)
        if changed:
            with pytest.raises(runtime.BlockedError, match="repository|identity"):
                run()
        else:
            result = run()
    assert observed == [True]
    root = initial.store() / "rounds"
    if changed:
        assert runtime.Repository().owner_id != initial.owner_id
        if job is None:
            assert not root.exists() or not list(root.iterdir())
            return
        work = Path(job["work"])
        assert work.is_dir() and json.loads((work.parent / "owner.json").read_bytes())["state"] == "active"
        assert not any(row["operation"] for row in runtime.cache_inventory(runtime.Repository(), None))
        initial.common.rename(repo.parent / "other.git")
        (repo.parent / "saved.git").rename(initial.common)
        assert runtime.finish(runtime.Repository(), complete(job))["status"] == "removed"
    elif job is None:
        assert result["status"] == "active"
        assert runtime.finish(initial, complete(result))["status"] == "removed"
    elif action == "finish":
        assert result["status"] == "removed" and not Path(job["work"]).parent.exists()
    else:
        assert result["status"] == "retained" and Path(job["work"]).is_dir()


@pytest.mark.parametrize("replaced", [True, False], ids=["new-repository", "linked"])
@pytest.mark.parametrize(
    "kind", ["relative", "short", "none", "absolute", "commit", "checkout", "common", "detached", "packed"]
)
def test_s4a_s5b_fresh_inspection_needs_historical_provenance(repo, monkeypatch, kind, replaced):
    from codexspec import cleanup_runtime as runtime
    from tests.automation_test_support import make_repo

    git(repo, "commit", "--allow-empty", "-m", "distinct original repository")
    oid = git(repo, "rev-parse", "HEAD").stdout.strip()
    monkeypatch.chdir(repo)
    original = runtime.Repository()
    approval_extra = {}
    feature = repo / ".codexspec/specs" / FEATURE
    if kind in {"checkout", "common", "detached", "packed"}:
        folder = legacy_clone(repo, original.common if kind == "common" else repo)
        if kind == "detached":
            git(folder, "checkout", "--detach", oid)
        if kind == "packed":
            git(folder, "pack-refs", "--all", "--prune")
        assert git(folder, "rev-parse", "HEAD").stdout.strip() == oid
    else:
        folder = review_result(repo)
        path = folder / "envelope.json"
        data = json.loads(path.read_bytes())
        target = data["target"]
        data["requirements_coverage"]["feature"] = {"none": None, "absolute": str(feature), "short": FEATURE}.get(
            kind, f".codexspec/specs/{FEATURE}"
        )
        if kind == "commit":
            target.update(
                selector="commit",
                base_ref=None,
                merge_base_sha=None,
                commit_sha=oid,
                parent_sha=git(repo, "rev-parse", "HEAD^").stdout.strip(),
            )
        else:
            target.update(selector="default", base_ref="main", merge_base_sha=oid, commit_sha=None, parent_sha=None)
        path.write_text(json.dumps(data))
        approval_extra["delete_result"] = target["fingerprint"]
    (before,) = runtime.cache_inventory(original, None)
    assert before["operation"]
    if replaced:
        monkeypatch.chdir(repo.parent)
        repo.rename(repo.parent / "original")
        make_repo(repo)
        if kind == "absolute":
            feature.mkdir(parents=True)
        assert git(repo, "cat-file", "-e", oid + "^{commit}", check=False).returncode
        monkeypatch.chdir(repo)
    else:
        # Change the caller without changing the reviewed feature's branch evidence.
        linked, _ = workspace(repo, OTHER)
        monkeypatch.chdir(linked)
    current = runtime.Repository()
    (row,) = runtime.cache_inventory(current, None)
    if replaced:
        assert not row["operation"] and not row.get("snapshot")
        assert not runtime.cache_inventory(current, FEATURE)
        with pytest.raises(runtime.BlockedError, match="changed"):
            runtime.apply(current, approval(before, **approval_extra))
        assert folder.is_dir()
    else:
        assert row == before
        assert runtime.apply(current, approval(row, **approval_extra))["status"] == "removed"
        assert not folder.exists()


@pytest.mark.parametrize("case", ["missing", "uncommitted", "no-anchor", "old-head", "blob", "invalid", "parent"])
def test_s5b_require_local_commit_evidence_for_the_recorded_target(repo, monkeypatch, case):
    from codexspec import cleanup_runtime as runtime

    monkeypatch.chdir(repo)
    current = runtime.Repository()
    folder = review_result(repo)
    path = folder / "envelope.json"
    data = json.loads(path.read_bytes())
    target = data["target"]
    head = git(repo, "rev-parse", "HEAD").stdout.strip()
    if case == "missing":
        data["target"] = {"fingerprint": target["fingerprint"]}
    elif case == "parent":
        target.update(selector="commit", base_ref=None, merge_base_sha=None, commit_sha=head, parent_sha="1" * 40)
    elif case in {"no-anchor", "uncommitted"}:
        target.update(selector="uncommitted", base_ref=None, merge_base_sha=None, commit_sha=None, parent_sha=None)
    else:
        target.update(
            selector="default",
            base_ref="main",
            merge_base_sha={
                "invalid": "HEAD",
                "blob": git(repo, "rev-parse", "HEAD:README.md").stdout.strip(),
                "old-head": head,
            }[case],
        )
    if case in {"uncommitted", "old-head"}:
        value = head if case == "uncommitted" else "1" * len(head)
        (folder / "manifest.json").write_text(
            json.dumps(
                {
                    "schema_version": "1",
                    "mode": "defect",
                    "status": "ok",
                    "selector": target["selector"],
                    "repository": {"root": str(repo), "head_sha": value},
                    "target": {k: v for k, v in target.items() if k not in {"selector", "fingerprint"}},
                }
            )
        )
    path.write_text(json.dumps(data))
    (row,) = runtime.cache_inventory(current, None)
    if case == "uncommitted":
        assert row["operation"] == "remove-result"
        assert runtime.apply(current, approval(row, delete_result=row["fingerprint"]))["status"] == "removed"
    else:
        assert row["operation"] is None and folder.is_dir()
        assert not runtime.cache_inventory(current, FEATURE)


@pytest.mark.parametrize("case", ["unknown", "missing", "malformed", "packed", "loose", "hidden", "aliased"])
def test_s5a_s13a_copy_identity_is_checked_before_use_and_preserved_on_retry(repo, monkeypatch, case):
    from codexspec import cleanup_runtime as runtime

    monkeypatch.chdir(repo)
    current = runtime.Repository()
    folder = legacy_clone(repo, repo)
    marker = folder / ".git/refs/heads/main"
    if case == "packed":
        git(folder, "pack-refs", "--all", "--prune")
        marker = folder / ".git/packed-refs"
    (before,) = runtime.cache_inventory(current, None)
    assert before["operation"] == "remove-copy" and marker.is_file()
    if case in {"packed", "loose"}:
        locked = folder / ".git/config"
        unlink = os.unlink

        def deny(name, *args, **kwargs):
            if Path(name) == locked:
                raise PermissionError("busy proof")
            return unlink(name, *args, **kwargs)

        saved = marker.read_bytes()
        with monkeypatch.context() as patch:
            patch.setattr(os, "unlink", deny)
            with pytest.raises(runtime.BlockedError, match="partial"):
                runtime.apply(current, approval(before))
        assert marker.read_bytes() == saved
        (retry,) = runtime.cache_inventory(current, None)
        assert runtime.apply(current, approval(retry))["status"] == "removed"
        return
    if case == "missing":
        marker.unlink()
    elif case == "hidden":
        monkeypatch.setattr(runtime, "mounts", lambda: {marker.parent})
    elif case == "aliased":
        marker.unlink()
        link(repo / ".git/refs/heads/main", marker)
    elif case == "unknown":
        marker.write_text("1" * 40 + "\n")
    else:
        marker.write_text("ref: refs/other/alias\n")
    (row,) = runtime.cache_inventory(current, None)
    assert row["operation"] is None
    with pytest.raises(runtime.BlockedError, match="changed"):
        runtime.apply(current, approval(before))
    assert folder.is_dir()


@pytest.mark.parametrize("count", [1, 6])
@pytest.mark.parametrize("source", ["single", "both", "foreign"])
def test_s4a_s5b_origin_probes_are_shared_only_within_one_inventory(repo, monkeypatch, source, count):
    from codexspec import cleanup_runtime as runtime

    linked, _ = workspace(repo)
    relative = Path(".codexspec/specs") / FEATURE
    for base in (repo, linked):
        (base / relative).mkdir(parents=True, exist_ok=True)
    monkeypatch.chdir(repo)
    current = runtime.Repository()
    for i in range(count):
        base = (linked if source == "both" else repo.parent / "foreign") if i % 2 and source != "single" else repo
        path = review_result(repo)
        fingerprint = f"{i + 1:064x}"
        envelope = path / "envelope.json"
        data = json.loads(envelope.read_bytes())
        data["target"]["fingerprint"] = "sha256:" + fingerprint
        data["requirements_coverage"]["feature"] = str(base / relative)
        envelope.write_text(json.dumps(data))
        (path / "manifest.json").write_text(
            json.dumps(
                {
                    "schema_version": "1",
                    "selector": "default",
                    "mode": "defect",
                    "status": "ok",
                    "target": {
                        "merge_base_sha": data["target"]["merge_base_sha"],
                        "commit_sha": None,
                        "parent_sha": None,
                    },
                    "repository": {"head_sha": data["target"]["merge_base_sha"], "root": str(base)},
                }
            )
        )
        path.rename(path.with_name("sha256-" + fingerprint))

    scans = []
    origins = []
    original = runtime.check_git_mounts
    original_line = runtime.line

    def scan(*args, **kwargs):
        scans.append(args[0])
        return original(*args, **kwargs)

    def observe(where, *args, **kwargs):
        if "--show-toplevel" in args:
            origins.append(where)
        return original_line(where, *args, **kwargs)

    monkeypatch.setattr(runtime, "line", observe)
    monkeypatch.setattr(runtime, "check_git_mounts", scan)
    rows = runtime.cache_inventory(current, None)
    available = [row for row in rows if row["operation"]]
    assert len(rows) == count
    assert len(available) == ((count + 1) // 2 if source == "foreign" else count)
    assert scans == [current.common]
    assert len(origins) == (2 if source == "both" and count > 1 else 1)
    assert set(origins) <= {repo, linked}
    origins.clear()
    scans.clear()
    first = available[0]
    assert runtime.cache_inventory(current, None, target=first["id"]) == [first]
    assert origins == [repo] and scans == [current.common]
    monkeypatch.setattr(runtime, "mounts", lambda: {current.common})
    with pytest.raises(runtime.BlockedError, match="changed"):
        runtime.apply(current, approval(first, delete_result=first["fingerprint"]))
    assert Path(first["path"]).is_dir()


@pytest.mark.parametrize(
    "case",
    [
        "primary",
        "linked",
        "linked-feature",
        "no-manifest",
        "no-companion",
        "foreign-checkout",
        "foreign-feature",
        "different-feature",
        "replaced-feature",
        "schema",
        "status",
        "mode",
        "base",
        "other-companion",
        "unknown-companion",
        "bad-target",
        "bad-feature",
        "bad-repository",
    ],
)
def test_s5b_s8_result_records_must_agree_on_ownership(repo, case):
    linked, _ = workspace(repo)
    foreign = repo.parent / "another"
    git(repo, "clone", "--no-local", str(repo), str(foreign))
    head = git(repo, "rev-parse", "HEAD").stdout.strip()
    assert all(git(path, "rev-parse", "HEAD").stdout.strip() == head for path in (linked, foreign))
    checkout = {"linked": linked, "foreign-checkout": foreign}.get(case, repo)
    feature_root = {"foreign-feature": foreign, "linked-feature": linked}.get(case, checkout)
    feature = feature_root / ".codexspec/specs" / (OTHER if case == "different-feature" else FEATURE)
    feature.mkdir(parents=True, exist_ok=True)
    folder = review_result(repo)
    fingerprint = folder.name.replace("-", ":")
    manifest = {
        "schema_version": "9" if case == "schema" else "1",
        "mode": "audit" if case == "mode" else "defect",
        "status": "error" if case == "status" else "ok",
        "selector": "default",
        "feature": {"path": str(feature), "status": "resolved", "source": "explicit"},
        "repository": {"root": str(checkout), "head_sha": head},
        "target": {
            "base_ref": "other" if case == "base" else "main",
            "merge_base_sha": head,
            "commit_sha": None,
            "parent_sha": None,
        },
    }
    if case.startswith("bad-"):
        manifest[case.removeprefix("bad-")] = []
    companion = {
        "schema_version": "9" if case == "unknown-companion" else "1",
        "target_fingerprint": "sha256:" + "b" * 64 if case == "other-companion" else fingerprint,
        "suggestions": [],
    }
    if case != "no-manifest":
        (folder / "manifest.json").write_text(json.dumps(manifest))
    if case != "no-companion":
        (folder / "maintenance.json").write_text(json.dumps(companion))
    before = {path.name: path.read_bytes() for path in folder.iterdir()}
    (row,) = inspect(linked)
    if case in ("primary", "linked", "linked-feature", "no-manifest", "no-companion"):
        assert row["operation"] == "remove-result"
        response = invoke(repo, "apply", approval(row, delete_result=fingerprint))
        assert response["status"] == "removed" and not folder.exists()
        return
    if case == "replaced-feature":
        assert row["operation"] == "remove-result"
        feature.rename(feature.with_name("previous"))
        feature.mkdir()
        invoke(repo, "apply", approval(row, delete_result=fingerprint), error="changed")
    else:
        assert not row["operation"] and not inspect(repo, "cache", FEATURE)
    assert before == {path.name: path.read_bytes() for path in folder.iterdir()}


def _historical_comparison(repo, selector, *, manifest=True, recorded=None, **changes):
    """Keep the resolver's comparison details separate from the result envelope."""
    folder = review_result(repo)
    path = folder / "envelope.json"
    data = json.loads(path.read_bytes())
    target = data["target"]
    # review_result recorded HEAD before the case substitutes its comparison base.
    head = target["merge_base_sha"]
    target.update(selector=selector, **changes)
    path.write_text(json.dumps(data))
    if manifest:
        comparison = {key: value for key, value in target.items() if key not in {"selector", "fingerprint"}}
        comparison.update(recorded or {})
        (folder / "manifest.json").write_text(
            json.dumps(
                {
                    "schema_version": "1",
                    "status": "ok",
                    "mode": "defect",
                    "selector": selector,
                    "repository": {"root": str(repo), "head_sha": head},
                    "target": comparison,
                }
            )
        )
    return folder


def _comparison_cases(cases):
    return pytest.mark.parametrize("case,blocked_by", [pytest.param(case, reason, id=case) for case, reason in cases])


def _assert_comparison(repo, folder, *, blocked_by):
    (item,) = inspect(repo)
    assert item["path"] == str(folder)
    if blocked_by is None:
        assert item["operation"] == "remove-result"
        assert inspect(repo, feature=FEATURE) == [item]
        assert invoke(repo, "apply", approval(item, delete_result=item["fingerprint"]))["status"] == "removed"
        assert not folder.exists()
        return

    # The CLI intentionally hides the cause. Observe it during the second,
    # feature-scoped inspection so an unrelated error cannot satisfy the test.
    from codexspec import cleanup_runtime as runtime

    assert not item["operation"] and not item.get("snapshot")
    assert item["reason"] == "unverified identity or use"
    original = runtime.result_facts
    failures = []

    def observe(sources, path, proof):
        assert path == folder
        try:
            return original(sources, path, proof)
        except (runtime.BlockedError, TypeError) as exc:
            failures.append(exc)
            raise

    with pytest.MonkeyPatch.context() as patch:
        patch.chdir(repo)
        patch.setattr(runtime, "result_facts", observe)
        response = runtime.inspect(runtime.Repository(), {"scope": "cache", "feature": FEATURE})
    assert response["status"] == "inspected" and "branches" not in response and response["cache"] == []
    (failure,) = failures
    if blocked_by is TypeError:
        assert isinstance(failure, TypeError)
    else:
        assert isinstance(failure, runtime.BlockedError) and str(failure).startswith(blocked_by)
    assert (folder / "report.md").read_text() == "report"


@pytest.fixture(scope="module")
def _histories(tmp_path_factory, isolated_git_config, windows_cache_root):
    def build(root, patch, prepare, *args):
        return prepare(delivered_repo(setup_repo(root, patch)), *args)

    return seed_factory(tmp_path_factory, isolated_git_config, build, parent=windows_cache_root)


@pytest.fixture
def history(project_root, monkeypatch, _histories):
    """Each case can change refs, objects and worktrees without touching its siblings."""

    def restore(prepare, *args):
        repo = project_path(project_root, monkeypatch)
        seed, commits = _histories(prepare, *args)
        seed.restore(repo.parent)
        return repo, *commits

    return restore


def _empty_commit(repo, message):
    git(repo, "commit", "--allow-empty", "-m", message)
    return git(repo, "rev-parse", "HEAD").stdout.strip()


def _divergent_history(repo):
    merge = git(repo, "rev-parse", "HEAD").stdout.strip()
    git(repo, "switch", "-c", "topic")
    tip = _empty_commit(repo, "topic only")
    git(repo, "switch", "main")
    base = _empty_commit(repo, "default only")
    git(repo, "switch", "topic")
    return merge, tip, base


@pytest.mark.parametrize("selector", ["default", "committed"])
@_comparison_cases(
    [
        ("advanced", None),
        ("linked", None),
        ("missing", "historical commit unavailable"),
        ("blob", "conflicting historical object type"),
        ("wrong-base", "conflicting merge base"),
        ("wrong-merge", "conflicting merge base"),
        ("legacy", None),
    ]
)
def test_s5b_result_depends_on_the_recorded_divergent_base(history, selector, case, blocked_by):
    repo, merge, tip, base = history(_divergent_history)
    assert git(repo, "merge-base", tip, base).stdout.strip() == merge
    other = {"wrong-base": tip}
    if case == "blob":
        other["blob"] = git(repo, "rev-parse", "HEAD:README.md").stdout.strip()
    folder = _historical_comparison(
        repo,
        selector,
        merge_base_sha=base if case == "wrong-merge" else merge,
        recorded={} if case == "legacy" else {"base_sha": other.get(case, base)},
    )
    caller = repo
    if case == "missing":
        (original,) = inspect(repo)
        assert original["operation"] == "remove-result"
        previous = repo.rename(repo.parent / "previous")
        git(previous, "clone", "--no-local", "--no-tags", "--single-branch", "-b", "topic", str(previous), str(repo))
        git(repo, "branch", "main", merge)
        assert git(repo, "cat-file", "-e", base, check=False).returncode
        assert git(repo, "rev-parse", "HEAD").stdout.strip() == tip
        invoke(repo, "apply", approval(original, delete_result=original["fingerprint"]), error="changed")
    if case == "advanced":
        git(repo, "switch", "main")
        _empty_commit(repo, "later default")
        git(repo, "switch", "topic")
    if case == "linked":
        # A separate caller can point at the divergent topic without reopening FEATURE.
        caller, _ = workspace(repo, OTHER)
    _assert_comparison(caller, folder, blocked_by=blocked_by)


def _object_format_history(repo, algorithm):
    where = repo.parent / algorithm
    git(repo, "init", "-b", "main", "--object-format=" + algorithm, str(where))
    git(where, "config", "user.name", "History")
    git(where, "config", "user.email", "history@example.invalid")
    (where / "file").write_text("initial")
    git(where, "add", "file")
    stage_delivery(where)
    root = _empty_commit(where, "root")
    empty = where.parent / "empty"
    empty.write_bytes(b"")
    tree = git(where, "hash-object", "-t", "tree", str(empty)).stdout.strip()
    assert len(tree) == len(root)
    child = _empty_commit(where, "child")
    git(where, "switch", "-c", "side", root)
    side = _empty_commit(where, "side")
    git(where, "switch", "main")
    return root, tree, child, side


@pytest.mark.parametrize("algorithm", ["sha1", "sha256"])
@_comparison_cases(
    [
        ("root", None),
        ("root-envelope", None),
        ("child", None),
        ("child-envelope", None),
        ("merge-first", None),
        ("merge-second", None),
        ("merge-envelope", None),
        ("self", "conflicting comparison parent"),
        ("unrelated", "conflicting comparison parent"),
        ("wrong-index", "conflicting parent position"),
        ("invalid-index", "invalid recorded parent"),
        ("false-root", "conflicting comparison parent"),
        ("shallow-boundary", "conflicting comparison parent"),
        ("root-index", "conflicting parent position"),
        ("root-successor", "conflicting root comparison"),
        ("nonempty-tree", "conflicting parent position"),
        ("wrong-merge", "conflicting merge base"),
    ]
)
def test_s5b_verify_the_commit_graph_in_the_repository_object_format(history, algorithm, case, blocked_by):
    repo, root, tree, child, side = history(_object_format_history, algorithm)
    where = repo.parent / algorithm
    assert git(where, "merge-base", "main", "side").stdout.strip() == root
    if case == "wrong-merge":
        folder = _historical_comparison(where, "default", recorded={"base_sha": side}, merge_base_sha=side)
        _assert_comparison(where, folder, blocked_by=blocked_by)
        return
    commit, parent, number = child, root, 1
    if case.startswith("root") or case == "nonempty-tree":
        commit, parent, number = root, tree, 0
        if case == "root-index":
            number = 1
        if case == "root-successor":
            parent, number = child, 1
        if case == "nonempty-tree":
            parent = git(where, "rev-parse", root + "^{tree}").stdout.strip()
    elif case.startswith("merge") or case == "wrong-index":
        git(where, "merge", "--no-ff", "--no-edit", "side")
        commit = git(where, "rev-parse", "HEAD").stdout.strip()
        parent = child if case in {"merge-first", "wrong-index"} else side
        number = 1 if case == "merge-first" else 2
    elif case in {"false-root", "shallow-boundary"}:
        parent, number = tree, 0
        if case == "shallow-boundary":
            (where / ".git/shallow").write_text(child + "\n")
            assert git(where, "rev-list", "--parents", "-1", child).stdout.strip() == child
    elif case in {"self", "unrelated"}:
        parent = child if case == "self" else side
    elif case == "invalid-index":
        number = True
    folder = _historical_comparison(
        where,
        "commit",
        manifest=not case.endswith("-envelope"),
        base_ref=None,
        merge_base_sha=None,
        commit_sha=commit,
        parent_sha=parent,
        recorded={"parent_number": number},
    )
    _assert_comparison(where, folder, blocked_by=blocked_by)


@pytest.mark.parametrize("resource", ["result", "loose", "packed", "detached", "retry"])
@pytest.mark.parametrize("source", ["alternate", "unreferenced", "ref", "reflog", "linked"])
def test_s5a_s5b_s13a_visible_objects_need_local_history(repo, monkeypatch, resource, source):
    from codexspec import cleanup_runtime as runtime
    from tests.automation_test_support import make_repo

    original = git(repo, "rev-parse", "HEAD").stdout.strip()
    tip = _empty_commit(repo, "unique historical tip")
    folder = review_result(repo) if resource == "result" else legacy_clone(repo, repo)
    if resource == "packed":
        git(folder, "pack-refs", "--all", "--prune")
    if resource == "detached":
        git(folder, "checkout", "--detach", tip)
    monkeypatch.chdir(repo)
    (before,) = runtime.cache_inventory(runtime.Repository(), None)
    assert before["operation"]

    def grant(item):
        return approval(item, delete_result=item["fingerprint"]) if resource == "result" else approval(item)

    if resource == "retry":
        unlink = os.unlink

        def busy(path, *args, **kwargs):
            if Path(path) == folder / ".git/config":
                raise PermissionError("occupied")
            return unlink(path, *args, **kwargs)

        with monkeypatch.context() as hold:
            hold.setattr(os, "unlink", busy)
            with pytest.raises(runtime.BlockedError, match="partial"):
                runtime.apply(runtime.Repository(), grant(before))
        assert (folder / ".git/config").is_file()

    if source in {"linked", "reflog"}:
        if source == "linked":
            git(repo, "worktree", "add", "--detach", str(repo.parent / "viewer"), tip)
        git(repo, "reset", "--hard", original)
        if source == "linked":
            for name in ("HEAD", "main"):
                git(repo, "reflog", "expire", "--expire=all", name)
        assert not git(repo, "for-each-ref", "--contains", tip).stdout
    else:
        monkeypatch.chdir(repo.parent)
        former = repo.rename(repo.parent / "former")
        delivered_repo(make_repo(repo))
        monkeypatch.chdir(repo)
        if source == "unreferenced":
            git(repo, "fetch", "--no-write-fetch-head", "--no-tags", str(former), tip)
        else:
            (repo / ".git/objects/info/alternates").write_bytes((former / ".git/objects").as_posix().encode() + b"\n")
            if source == "ref":
                git(repo, "update-ref", "refs/heads/retained", tip)

    live = source in {"ref", "reflog", "linked"}
    assert git(repo, "cat-file", "-t", tip).stdout.strip() == "commit"
    assert (tip in git(repo, "rev-list", "--all", "--reflog").stdout.splitlines()) == live
    owner = runtime.Repository()
    (fresh,) = runtime.cache_inventory(owner, None)
    if live:
        assert fresh["operation"] == before["operation"]
        assert runtime.apply(owner, grant(fresh))["status"] == "removed"
        assert not folder.exists()
    else:
        assert not fresh["operation"] and not fresh.get("snapshot")
        assert not runtime.cache_inventory(owner, FEATURE)
        with pytest.raises(runtime.BlockedError, match="changed"):
            runtime.apply(owner, grant(before))
        assert folder.is_dir()


def _store_contents(root):
    return {p.relative_to(root): p.read_bytes() if p.is_file() else None for p in root.rglob("*")}


@pytest.mark.parametrize("kind", ["bare", "objects", "separate", "linked", "ordinary", "text", "external"])
def test_s14a_store_must_be_external_to_git_metadata(repo, monkeypatch, kind):
    foreign = repo.parent / "second repository"
    if kind in {"bare", "objects"}:
        git(repo, "init", "--bare", str(foreign))
    elif kind in {"separate", "linked"}:
        other = repo.parent / "other"
        git(repo, "init", "--separate-git-dir=" + str(foreign), str(other))
        if kind == "linked":
            git(other, "config", "user.name", "Independent")
            git(other, "config", "user.email", "test@example.invalid")
            _empty_commit(other, "seed")
            git(other, "worktree", "add", "--detach", str(repo.parent / "linked"))
            foreign = Path(git(repo.parent / "linked", "rev-parse", "--absolute-git-dir").stdout.strip())
    elif kind == "ordinary":
        git(repo, "init", str(foreign))
    else:
        foreign.mkdir()
        if kind == "text":
            (foreign / "HEAD").write_text("notes")
    base = foreign / ("objects" if kind == "objects" else "storage") / "cache"
    if kind in {"bare", "linked"}:
        base = foreign
    for key in ("XDG_CACHE_HOME", "LOCALAPPDATA"):
        monkeypatch.setenv(key, str(base))
    before = _store_contents(foreign)
    if kind in {"external", "text"}:
        assert not inspect(repo)
        assert _store_contents(foreign) == before
        job = invoke(repo, "begin")
        assert invoke(repo, "finish", complete(job))["status"] == "removed"
    else:
        invoke(repo, "inspect", {"scope": "cache"}, error="unsafe cache")
        invoke(repo, "begin", error="unsafe cache")
        assert _store_contents(foreign) == before


@pytest.mark.parametrize("operation", ["hold", "release", "result", "copy"])
def test_s1_s3_s8_renew_external_cache_boundary_before_handoff_or_removal(repo, operation):
    cache = repo.parent / "cache"
    if operation == "result":
        review_result(repo)
        (item,) = inspect(repo)
        data = approval(item, delete_result=item["fingerprint"])
    elif operation == "copy":
        legacy_clone(repo, repo)
        (item,) = inspect(repo)
        data = approval(item)
    else:
        job = invoke(repo, "begin")
        data = complete(job)
        if operation == "hold":
            data = {"round": job["round"], "token": job["token"], "hold": "reproduction"}
    git(repo, "init", "--bare", str(cache))
    saved = _store_contents(cache)
    command = "apply" if operation in {"result", "copy"} else "finish"
    invoke(repo, command, data, error="unsafe cache")
    assert _store_contents(cache) == saved


@pytest.mark.parametrize("action", ["begin", "hold", "release"])
def test_s1_s3_check_for_a_foreign_cache_owner_after_waiting(repo, monkeypatch, action):
    from codexspec import cleanup_runtime as runtime

    monkeypatch.chdir(repo)
    owner = runtime.Repository()
    job = None if action == "begin" else runtime.begin(owner, {})
    before = _store_contents(owner.store() / "rounds")
    acquire = runtime.acquire_lock

    def change_parent(handle, wait):
        assert wait
        git(repo, "init", "--bare", str(repo.parent / "cache"))
        acquire(handle, wait)

    monkeypatch.setattr(runtime, "acquire_lock", change_parent)
    with pytest.raises(runtime.BlockedError, match="unsafe cache"):
        if job is None:
            runtime.begin(owner, {})
        elif action == "hold":
            runtime.finish(owner, {"round": job["round"], "token": job["token"], "hold": "uncertain"})
        else:
            runtime.finish(owner, complete(job))
    assert _store_contents(cache_root(repo) / "rounds") == before


@_comparison_cases(
    [
        ("older-base", None),
        ("older-unrelated", "conflicting comparison history"),
        ("empty-base", "invalid base commit"),
        ("conflicting-base", "conflicting resolver comparison"),
        ("committed-segment", "conflicting comparison segment"),
        ("staged-segment", "conflicting comparison segment"),
        ("uncommitted-segment", "conflicting comparison segment"),
        ("commit-segment", "conflicting comparison segment"),
        ("correct-segments", None),
        ("conflicting-index", "conflicting resolver comparison"),
        ("extra-parent", "unexpected comparison parent"),
        ("extra-base", "unexpected comparison base"),
    ]
)
def test_s5b_historical_selectors_agree_with_recorded_comparisons(history, case, blocked_by):
    repo, initial, head, other = history(_divergent_history)
    if case in {"conflicting-index", "extra-base", "commit-segment"}:
        folder = _historical_comparison(
            repo,
            "commit",
            base_ref=None,
            merge_base_sha=None,
            commit_sha=head,
            parent_sha=initial,
            recorded={
                "parent_number": 1,
                "base_sha": other if case == "extra-base" else None,
                "segments": [{"name": "commit", "from": other if case == "commit-segment" else initial, "to": head}],
            },
        )
    elif case == "uncommitted-segment":
        folder = _historical_comparison(
            repo,
            "uncommitted",
            base_ref=None,
            merge_base_sha=None,
            recorded={"segments": [{"name": "staged", "from": other, "to": "index"}]},
        )
    else:
        merge = other if case == "older-unrelated" else initial
        recorded = {
            "segments": [
                {"name": "committed", "from": head if case == "committed-segment" else merge, "to": head},
                {"name": "staged", "from": other if case == "staged-segment" else head, "to": "index"},
                {"name": "unstaged", "from": "index", "to": "worktree"},
                {"name": "untracked", "from": "none", "to": "worktree"},
            ]
        }
        if not case.startswith("older"):
            recorded["base_sha"] = None if case == "empty-base" else other
        folder = _historical_comparison(
            repo,
            "default",
            merge_base_sha=merge,
            parent_sha=head if case == "extra-parent" else None,
            recorded=recorded,
        )
    if case.startswith("conflicting"):
        report = folder / "envelope.json"
        value = json.loads(report.read_bytes())
        field = {"parent_number": 0} if case == "conflicting-index" else {"base_sha": head}
        value["target"].update(field)
        report.write_text(json.dumps(value))
    _assert_comparison(repo, folder, blocked_by=blocked_by)


def _resolver_inputs(repo, selector, arguments, feature=None, **changes):
    folder = _historical_comparison(repo, selector, **changes)
    record = folder / "manifest.json"
    data = json.loads(record.read_bytes())
    data["arguments"] = arguments
    if feature is not None:
        data["feature"] = feature
    record.write_text(json.dumps(data))
    return folder


def _merge_history(repo):
    root = git(repo, "rev-parse", "HEAD").stdout.strip()
    first = _empty_commit(repo, "first")
    git(repo, "switch", "-c", "second", root)
    second = _empty_commit(repo, "second")
    git(repo, "switch", "main")
    git(repo, "merge", "--no-ff", "--no-edit", "second")
    merge = git(repo, "rev-parse", "HEAD").stdout.strip()
    return root, first, second, merge


@_comparison_cases(
    [
        ("first", None),
        ("second", None),
        ("default", None),
        ("omitted", None),
        ("legacy", None),
        ("no-position", None),
        ("wrong-position", "conflicting parent selection"),
        ("position-omitted", "conflicting parent position"),
        ("null-second", "conflicting default parent"),
        ("null-second-omitted", "conflicting parent position"),
        ("string", "invalid selected parent"),
        ("bool", "invalid selected parent"),
        ("float", "invalid selected parent"),
        ("array", "invalid selected parent"),
        ("zero", "invalid selected parent"),
        ("out-of-range", "conflicting parent selection"),
        ("out-of-range-omitted", "conflicting parent position"),
        ("wrong-commit", "conflicting historical object"),
        ("missing-commit", None),
        ("null-commit", "invalid recorded revision"),
        ("bad-block", "invalid resolver metadata"),
        ("moving", None),
        ("head-then-advanced", None),
        ("wrong-head", "conflicting historical object"),
        ("abbreviated", None),
        ("uppercase", None),
        ("annotated-tag", None),
        ("wrong-tag", "conflicting historical object"),
        ("tree", "conflicting historical object"),
        ("root", None),
        ("root-explicit", "conflicting parent selection"),
        ("root-zero", "invalid selected parent"),
        ("ordinary", None),
        ("ordinary-second", "conflicting parent selection"),
    ]
)
def test_s5b_recorded_resolver_parent_and_concrete_commit(history, case, blocked_by):
    repo, root, first, second, merge = history(_merge_history)
    assert git(repo, "rev-list", "--parents", "-1", merge).stdout.split() == [merge, first, second]
    selected = 2 if case in {"second", "no-position", "omitted", "null-second", "null-second-omitted"} else 1
    commit = merge
    parent = first if selected == 1 else second
    if case.startswith("root"):
        empty = repo.parent / "empty"
        empty.write_bytes(b"")
        commit, parent, selected = root, git(repo, "hash-object", "-t", "tree", str(empty)).stdout.strip(), 0
    if case.startswith("ordinary") or case == "wrong-head":
        commit, parent = first, root
    arguments = {"commit": commit, "parent": selected}
    override = {
        "default": None,
        "wrong-position": 2,
        "position-omitted": 2,
        "null-second": None,
        "null-second-omitted": None,
        "string": "1",
        "bool": True,
        "float": 1.0,
        "array": [1],
        "zero": 0,
        "out-of-range": 3,
        "out-of-range-omitted": 3,
        "root": None,
        "root-explicit": 1,
        "root-zero": 0,
        "ordinary": None,
        "ordinary-second": 2,
    }
    if case in override:
        arguments["parent"] = override[case]
    if case == "omitted":
        arguments.pop("parent")
    if case == "missing-commit":
        arguments.pop("commit")
    if case == "legacy":
        arguments = {}
    if case == "bad-block":
        arguments = None
    if case in {
        "moving",
        "head-then-advanced",
        "wrong-head",
        "wrong-commit",
        "null-commit",
        "abbreviated",
        "uppercase",
        "tree",
    }:
        arguments["commit"] = {
            "moving": "main",
            "head-then-advanced": "HEAD",
            "wrong-head": "HEAD",
            "wrong-commit": first,
            "null-commit": None,
            "abbreviated": merge[:12],
            "uppercase": merge.upper(),
            "tree": git(repo, "rev-parse", "HEAD^{tree}").stdout.strip(),
        }[case]
    if case in {"annotated-tag", "wrong-tag"}:
        git(repo, "tag", "-a", "reviewed", "-m", "comparison", first if case == "wrong-tag" else merge)
        arguments["commit"] = git(repo, "rev-parse", "refs/tags/reviewed").stdout.strip()
    # Without parent_number, the selected edge must still match the real graph.
    omit_position = case in {"legacy", "position-omitted", "no-position", "out-of-range-omitted", "null-second-omitted"}
    folder = _resolver_inputs(
        repo,
        "commit",
        arguments,
        base_ref=None,
        merge_base_sha=None,
        commit_sha=commit,
        parent_sha=parent,
        recorded={} if omit_position else {"parent_number": selected},
    )
    if case in {"moving", "head-then-advanced"}:
        _empty_commit(repo, "advance after review")
    _assert_comparison(repo, folder, blocked_by=blocked_by)


@_comparison_cases(
    [
        ("agree", None),
        ("wrong-base", "conflicting selected base"),
        ("wrong-base-object", "conflicting historical object"),
        ("unexpected-parent", "unexpected selected commit"),
        ("unexpected-commit", "unexpected selected commit"),
        ("bad-override", "conflicting selected base"),
        ("uncommitted-base", "conflicting selected base"),
        ("commit-base", "conflicting selected base"),
        ("matching-base-object", None),
        ("implicit", None),
        ("bad-selector", "invalid resolver metadata"),
        ("rechecked", "unexpected selected commit"),
    ]
)
def test_s5b_other_recorded_arguments_agree_with_selector(repo, case, blocked_by):
    root = git(repo, "rev-parse", "HEAD").stdout.strip()
    head = _empty_commit(repo, "next")
    args = {"parent": None, "commit": None, "base_override": "main"}
    spelled = "main"
    if case == "wrong-base":
        args["base_override"] = "other"
    if case in {"wrong-base-object", "matching-base-object"}:
        args["base_override"] = spelled = root if case == "wrong-base-object" else head
    if case == "implicit":
        args["base_override"] = None
    if case == "bad-override":
        args["base_override"] = []
    if case == "unexpected-parent":
        args["parent"] = 1
    if case in {"unexpected-commit", "commit-base"}:
        args["commit"] = head
    if case == "commit-base":
        folder = _resolver_inputs(
            repo, "commit", args, base_ref=None, merge_base_sha=None, commit_sha=head, parent_sha=root
        )
    elif case == "uncommitted-base":
        folder = _resolver_inputs(repo, "uncommitted", args, base_ref=None, merge_base_sha=None)
    else:
        recorded = {"base_sha": head}
        if case == "bad-selector":
            recorded["selector"] = "commit"
        folder = _resolver_inputs(repo, "committed", args, base_ref=spelled, merge_base_sha=head, recorded=recorded)
    if case == "rechecked":
        (item,) = inspect(repo)
        record = folder / "manifest.json"
        data = json.loads(record.read_bytes())
        data["arguments"]["commit"] = head
        record.write_text(json.dumps(data))
        invoke(repo, "apply", approval(item, delete_result=item["fingerprint"]), error="changed")
    _assert_comparison(repo, folder, blocked_by=blocked_by)


@_comparison_cases(
    [
        ("named", None),
        ("branch", None),
        ("branch-mismatch", "conflicting feature branch"),
        ("branch-other-path", "foreign branch feature"),
        ("branch-no-head", "conflicting feature branch"),
        ("branch-extra", "unexpected explicit feature"),
        ("no-status", None),
        ("path-only", None),
        ("short", None),
        ("relative", None),
        ("wrong-override", "conflicting explicit feature"),
        ("missing-override", "missing path"),
        ("override-null", "missing explicit feature"),
        ("unresolved", "conflicting feature status"),
        ("null-path", "conflicting result feature"),
        ("unresolved-path", "conflicting result feature"),
        ("wrong-source", "conflicting feature source"),
        ("wrong-status", "conflicting feature status"),
        ("no-source", None),
        ("explicit-unresolved", "unexpected explicit feature"),
        ("both-null", None),
        ("unattributed", None),
        ("legacy", None),
        ("wrong-type", TypeError),
        ("bad-status", "conflicting feature status"),
        ("source-without-name", "conflicting feature source"),
        ("missing-flag", None),
        ("linked-other", "conflicting feature checkout"),
        ("linked-override", "conflicting explicit feature"),
        ("rechecked", "conflicting feature status"),
    ]
)
def test_s4a_s5b_explicit_scope_and_resolver_source_agree(repo, case, blocked_by):
    path = repo / ".codexspec/specs" / FEATURE
    folder = review_result(repo)
    manifest = folder / "manifest.json"
    file = folder / "envelope.json"
    envelope = json.loads(file.read_bytes())
    unscoped = case in {"both-null", "unattributed", "source-without-name", "explicit-unresolved", "unresolved-path"}
    if unscoped:
        envelope["requirements_coverage"]["feature"] = None
    elif case == "linked-other":
        envelope["requirements_coverage"]["feature"] = str(path)
    file.write_text(json.dumps(envelope))
    args = {"feature_override": str(path)}
    meta = {"status": "resolved", "source": "explicit", "path": str(path)}
    branch = "main"
    if case in {"branch", "branch-mismatch", "branch-no-head", "branch-extra", "branch-other-path"}:
        meta["source"] = "branch"
        branch = {"branch-mismatch": OTHER, "branch-no-head": None}.get(case, FEATURE)
        if case != "branch-extra":
            args["feature_override"] = None
    if case in {"branch-other-path", "linked-other", "linked-override"}:
        linked, _ = workspace(repo)
        other = linked / ".codexspec/specs" / FEATURE
        meta["path"] = str(other)
        if case == "linked-other":
            args["feature_override"] = str(other)
    if case in {"unresolved", "explicit-unresolved", "both-null"}:
        meta = {"status": "not_resolved", "source": "none", "path": None}
        if case != "explicit-unresolved":
            args["feature_override"] = None
    if case == "unattributed":
        args["feature_override"] = None
    if case == "path-only":
        meta = {"path": str(path)}
        args = {}
    if case == "short":
        meta = {"path": FEATURE}
        args = {}
    if case == "relative":
        args["feature_override"] = "./.codexspec/specs/" + FEATURE
    if case in {"wrong-override", "missing-override"}:
        if case == "wrong-override":
            (path.parent / OTHER).mkdir()
        args["feature_override"] = str(path.parent / OTHER)
    if case == "wrong-type":
        args["feature_override"] = [str(path)]
    if case == "null-path":
        meta["path"] = None
    if case in {"wrong-status", "bad-status"}:
        meta["status"] = "not_resolved" if case == "wrong-status" else "unknown"
    if case == "wrong-source":
        meta["source"] = "none"
    if case in {"no-status", "source-without-name"}:
        meta.pop("status")
    if case == "no-source":
        meta.pop("source")
    if case == "unresolved-path":
        meta.update(status="not_resolved", source="none")
        args["feature_override"] = None
    if case == "override-null":
        args["feature_override"] = None
    if case == "missing-flag":
        args = {}
    head = git(repo, "rev-parse", "HEAD").stdout.strip()
    data = {
        "schema_version": "1",
        "status": "ok",
        "mode": "defect",
        "selector": "default",
        "arguments": args,
        "repository": {"root": str(repo), "head_sha": head, "current_branch": branch},
        "target": {"merge_base_sha": head, "base_ref": "main"},
    }
    if case not in {"unattributed", "legacy"}:
        data["feature"] = meta
    else:
        data.pop("arguments")
    manifest.write_text(json.dumps(data))
    if case == "rechecked":
        (row,) = inspect(repo)
        data["feature"] = {"status": "not_resolved", "source": "none", "path": None}
        args["feature_override"] = None
        manifest.write_text(json.dumps(data))
        invoke(repo, "apply", approval(row, delete_result=row["fingerprint"]), error="changed")
    if unscoped and blocked_by is None:
        (item,) = inspect(repo)
        assert not inspect(repo, feature=FEATURE)
        assert invoke(repo, "apply", approval(item, delete_result=item["fingerprint"]))["status"] == "removed"
    else:
        _assert_comparison(repo, folder, blocked_by=blocked_by)


@pytest.mark.parametrize("kind", ["full", "manifest", "maintenance", "plain", "loose", "packed", "detached", "nested"])
@pytest.mark.parametrize("siblings", [0, 64])
def test_s4a_s5a_one_identity_enumeration_per_parent_and_observation(repo, monkeypatch, kind, siblings):
    from collections import Counter

    from codexspec import cleanup_runtime as runtime

    monkeypatch.chdir(repo)
    owner = runtime.Repository()
    clone = kind in {"loose", "packed", "detached", "nested"}
    if clone:
        folder = legacy_clone(repo, repo)
        where = folder / ".git"
        if kind == "detached":
            git(folder, "switch", "--detach")
        if kind == "packed":
            git(folder, "pack-refs", "--all", "--prune")
        if kind == "nested":
            git(folder, "switch", "-c", "release/test/main")
    else:
        folder = _historical_comparison(repo, "default", manifest=kind in {"manifest", "full"})
        if kind in {"maintenance", "full"}:
            (folder / "maintenance.json").write_text(
                json.dumps(
                    {"schema_version": "1", "target_fingerprint": folder.name.replace("-", ":"), "suggestions": []}
                )
            )
        where = folder
    for i in range(siblings):
        (where / f"extra-{i}").write_bytes(b"unrelated")
    raw = runtime.proof_entries
    original = Path.iterdir
    counts = Counter()
    in_proof = False

    def scan(*args, **kwargs):
        nonlocal in_proof
        in_proof = True
        try:
            return raw(*args, **kwargs)
        finally:
            in_proof = False

    def count(path):
        if in_proof:
            counts[path] += 1
        yield from original(path)

    monkeypatch.setattr(runtime, "proof_entries", scan)
    monkeypatch.setattr(Path, "iterdir", count)
    (row,) = runtime.cache_inventory(owner, None)
    assert row["operation"] == ("remove-copy" if clone else "remove-result")
    assert counts[where] == 1 and set(counts.values()) == {1}
    original_counts = counts.copy()
    counts.clear()
    assert runtime.cache_inventory(owner, None, target=row["id"]) == [row]
    assert counts == original_counts
    counts.clear()
    if clone:
        packet = approval(row)
        marker = where / "config"
    else:
        packet = approval(row, delete_result=row["fingerprint"])
        marker = where / "report.md"
    marker.write_bytes(marker.read_bytes() + b"\n")
    with pytest.raises(runtime.BlockedError, match="changed"):
        runtime.apply(owner, packet)
    assert counts == original_counts and marker.exists()
    (again,) = runtime.cache_inventory(owner, None)
    assert again["operation"] == row["operation"]
    counts.clear()
    extra = {} if clone else {"delete_result": again["fingerprint"]}
    assert runtime.apply(owner, approval(again, **extra))["status"] == "removed"
    assert counts == original_counts + original_counts and not folder.exists()


def _own_rounds(repo, rounds, kind):
    if kind == "checkout":
        git(repo, "init", str(rounds))
    elif kind == "separate":
        rounds.parent.mkdir(parents=True, exist_ok=True)
        git(repo, "init", "--separate-git-dir=" + str(rounds), str(repo.parent / "another checkout"))
    elif kind == "linked":
        rounds.mkdir(parents=True, exist_ok=True)
        (rounds / "HEAD").write_text("ref: refs/heads/main\n")
        (rounds / "commondir").write_text("../..\n")
    else:
        git(repo, "init", "--bare", str(rounds))


@pytest.mark.parametrize("kind", ["bare", "checkout", "linked", "separate", "private", "ordinary"])
@pytest.mark.parametrize("action", ["begin", "finish", "hold", "apply"])
def test_s1_s3_s14a_shared_rounds_owner(repo, monkeypatch, kind, action):
    from codexspec import cleanup_runtime as runtime

    monkeypatch.chdir(repo)
    owner = runtime.Repository()
    root = owner.store()
    rounds = root / "rounds"
    job = None if action == "begin" else runtime.begin(owner, {"feature": FEATURE})
    if kind == "private" and job:
        git(repo, "init", str(Path(job["work"]) / "verification"))
    hold = {k: job[k] for k in ("round", "token")} | {"hold": "requested"} if job else {}
    if action == "apply":
        runtime.finish(owner, hold)
        (item,) = runtime.cache_inventory(owner, FEATURE)
        packet = approval(item, release_hold=job["round"])
    external = kind in {"ordinary", "private"}
    if not external:
        _own_rounds(repo, rounds, kind)
    before = _store_contents(root)

    def act():
        if action == "apply":
            return runtime.apply(owner, packet)
        if action == "begin":
            return runtime.begin(owner, {"feature": FEATURE})
        return runtime.finish(owner, hold if action == "hold" else complete(job))

    if external:
        result = act()
        if action == "begin":
            assert result["status"] == "active"
            assert runtime.finish(owner, complete(result))["status"] == "removed"
        else:
            assert result["status"] == ("retained" if action == "hold" else "removed")
        return
    assert not any(row["operation"] for row in runtime.cache_inventory(owner, FEATURE))
    with pytest.raises(runtime.BlockedError):
        act()
    assert _store_contents(root) == before


@pytest.mark.parametrize("action", ["begin", "finish", "hold", "apply"])
def test_s1_s3_s14a_shared_rounds_owner_after_wait(repo, monkeypatch, action):
    from codexspec import cleanup_runtime as runtime

    monkeypatch.chdir(repo)
    owner = runtime.Repository()
    rounds = owner.store() / "rounds"
    if action != "begin":
        job = runtime.begin(owner, {"feature": FEATURE})
        hold = {k: job[k] for k in ("round", "token")} | {"hold": "uncertain"}
        if action == "apply":
            runtime.finish(owner, hold)
            (item,) = runtime.cache_inventory(owner, FEATURE)
            packet = approval(item, release_hold=job["round"])
    original = runtime.acquire_lock
    seen = []

    def change(handle, wait):
        assert wait == (action != "apply")
        _own_rounds(repo, rounds, "bare")
        seen.append(_store_contents(rounds))
        original(handle, wait)

    monkeypatch.setattr(runtime, "acquire_lock", change)
    with pytest.raises(runtime.BlockedError):
        if action == "begin":
            runtime.begin(owner, {})
        elif action == "apply":
            runtime.apply(owner, packet)
        else:
            runtime.finish(owner, hold if action == "hold" else complete(job))
    assert seen == [_store_contents(rounds)]


@pytest.mark.parametrize(
    "kind",
    [
        "bare",
        "checkout",
        "separate",
        "linked",
        "deeper",
        "source-root",
        "other-mount",
        "closest",
        "visible-peer",
        "other-device",
        "different-root",
        "external",
        "text",
        "shadowed",
    ],
)
def test_s14a_cache_backing_view_with_an_independent_git_owner(repo, monkeypatch, kind):
    from codexspec import cleanup_runtime as runtime

    alias = repo.parent / "visible mount"
    alias.mkdir()
    storage = repo.parent / "storage"
    storage.mkdir()
    other = storage / "other Git repository"
    git(repo, "init", "--bare", str(other))
    source = other / "objects"
    if kind in {"checkout", "separate", "linked"}:
        checkout = storage / "separate checkout"
        admin = storage / "administration"
        git(repo, "init", "--separate-git-dir=" + str(admin), str(checkout))
        if kind == "checkout":
            source = checkout / "objects"
            source.mkdir()
        elif kind == "separate":
            source = admin / "objects"
        else:
            git(checkout, "config", "user.email", "test@example.invalid")
            git(checkout, "config", "user.name", "Example")
            _empty_commit(checkout, "seed")
            linked = storage / "extra checkout"
            git(checkout, "worktree", "add", "--detach", str(linked))
            source = Path(git(linked, "rev-parse", "--absolute-git-dir").stdout.strip()) / "logs"
    if kind == "deeper":
        source /= "info"
    if kind == "source-root":
        source = other
    if kind in {"text", "external"}:
        source = storage / "external" / "objects"
        source.mkdir(parents=True)
        if kind == "text":
            (source.parent / "HEAD").write_text("notes")
    device = b"8:7"
    root = Path(repo.anchor)
    origins = {root: (device, root)}
    if kind in {"other-mount", "visible-peer", "different-root"}:
        origins[storage] = (b"8:9", Path("/share"))
        if kind == "visible-peer":
            # A second spelling must not conceal the first visible owner.
            peer = repo.parent / "peer"
            peer.mkdir()
            origins[peer] = (b"8:9", Path("/share"))
        source = Path("/unrelated" if kind == "different-root" else "/share") / source.relative_to(storage)
        device = b"8:9"
    if kind == "shadowed":
        origins[storage] = (b"8:9", root)
    if kind == "other-device":
        device = b"8:8"
    if kind == "closest":
        origins[alias] = (device, storage)
        alias /= "nested"
        alias.mkdir()
    origins[alias] = (device, source)
    for key in ("XDG_CACHE_HOME", "LOCALAPPDATA"):
        monkeypatch.setenv(key, str(alias / "user/cache"))
    monkeypatch.chdir(repo)
    monkeypatch.setattr(runtime, "mount_origins", lambda: origins)
    owner = runtime.Repository()
    if kind in {"other-device", "different-root", "external", "text", "shadowed"}:
        start = runtime.begin(owner, {})
        assert runtime.finish(owner, complete(start))["status"] == "removed"
    else:
        with pytest.raises(runtime.BlockedError, match="unsafe"):
            runtime.cache_inventory(owner, None)
        with pytest.raises(runtime.BlockedError, match="unsafe"):
            runtime.begin(owner, {})
        assert not (alias / "user").exists()


@pytest.mark.parametrize("action", ["hold", "finish", "apply", "result"])
def test_s14a_late_backing_view_protects_prior_grants(repo, monkeypatch, action):
    from codexspec import cleanup_runtime as runtime

    alias = repo.parent / "mount"
    alias.mkdir()
    foreign = repo.parent / "independent.git"
    git(repo, "init", "--bare", str(foreign))
    for key in ("XDG_CACHE_HOME", "LOCALAPPDATA"):
        monkeypatch.setenv(key, str(alias / "cache"))
    monkeypatch.chdir(repo)
    owner = runtime.Repository()
    if action == "result":
        saved = review_result(repo)
        moved = saved.rename(repo.parent / "saved")
        dest = owner.store() / "results" / saved.name
        dest.parent.mkdir(parents=True)
        moved.rename(dest)
        (item,) = runtime.cache_inventory(owner, None)
        packet = approval(item, delete_result=item["fingerprint"])
    else:
        job = runtime.begin(owner, {"feature": FEATURE})
        hold = {k: job[k] for k in ("round", "token")} | {"hold": "uncertain"}
        if action == "apply":
            runtime.finish(owner, hold)
            (item,) = runtime.cache_inventory(owner, FEATURE)
            packet = approval(item, release_hold=job["round"])
    root = Path(repo.anchor)
    before = _store_contents(alias)
    monkeypatch.setattr(runtime, "mount_origins", lambda: {root: (b"8:7", root), alias: (b"8:7", foreign / "objects")})
    with pytest.raises(runtime.BlockedError, match="unsafe"):
        if action in {"result", "apply"}:
            runtime.apply(owner, packet)
        else:
            runtime.finish(owner, complete(job) if action == "finish" else hold)
    assert _store_contents(alias) == before


def test_s5a_foreign_origin_rejected_before_branch_scan(repo, monkeypatch):
    from codexspec import cleanup_runtime as runtime

    monkeypatch.chdir(repo)
    owner = runtime.Repository()
    folder = legacy_clone(repo, repo)
    git(folder, "config", "remote.origin.url", str(repo.parent / "absent"))
    observed = []
    branch = runtime.clone_branch

    def trace(*args):
        observed.append(args[0])
        return branch(*args)

    monkeypatch.setattr(runtime, "clone_branch", trace)
    (row,) = runtime.cache_inventory(owner, None)
    assert row["operation"] is None and not observed
    git(folder, "config", "remote.origin.url", str(repo))
    (restored,) = runtime.cache_inventory(owner, None)
    assert restored["operation"] == "remove-copy" and observed == [folder]


@pytest.mark.parametrize("kind", ["tracked", "bare", "legacy", "result"])
def test_s5a_s5b_storage_container(repo, kind):
    folder = legacy_clone(repo, repo) if kind == "legacy" else review_result(repo)
    (item,) = inspect(repo)
    grant = approval(item) if kind == "legacy" else approval(item, delete_result=item["fingerprint"])
    if kind == "result":
        git(folder, "init")
        git(folder, "add", "report.md")
    elif kind == "tracked":
        git(folder.parent, "init")
        git(folder.parent, "add", folder.name)
    else:
        git(folder.parent, "init", "--bare")
    assert not any(row["operation"] for row in inspect(repo) if row["path"] == str(folder))
    invoke(repo, "apply", grant, error="changed")
    assert folder.is_dir()
    if kind == "result":
        assert git(folder, "ls-files").stdout.strip() == "report.md"


@pytest.mark.parametrize("status,named", [("not_evaluated", True), ("complete", False), ("partial", False)])
def test_s5b_contradictory_coverage(repo, status, named):
    folder = review_result(repo)
    file = folder / "envelope.json"
    data = json.loads(file.read_bytes())
    data["requirements_coverage"].update(status=status, feature=FEATURE if named else None)
    file.write_text(json.dumps(data))
    _assert_comparison(repo, folder, blocked_by="conflicting requirements coverage")


def test_s5b_branch_checkout_origin(repo):
    linked, _ = workspace(repo)
    feature = linked / ".codexspec/specs" / FEATURE
    assert feature.is_dir() and (repo / ".codexspec/specs" / FEATURE).is_dir()
    folder = _resolver_inputs(repo, "default", {}, feature={"source": "branch", "path": FEATURE})
    path = folder / "envelope.json"
    result = json.loads(path.read_bytes())
    result["requirements_coverage"]["feature"] = str(feature)
    path.write_text(json.dumps(result))
    _assert_comparison(repo, folder, blocked_by="foreign branch feature")


@pytest.mark.parametrize("value,eligible", [("parent^{commit}", False), ("HEAD~1", False), ("tip^0", True)])
def test_s5b_fixed_base_and_commit_inputs(repo, value, eligible):
    parent = git(repo, "rev-parse", "HEAD").stdout.strip()
    tip = _empty_commit(repo, "reviewed")
    selection = value.replace("parent", parent).replace("tip", tip)
    folder = _resolver_inputs(
        repo, "commit", {"commit": selection}, base_ref=None, merge_base_sha=None, commit_sha=tip, parent_sha=parent
    )
    _empty_commit(repo, "advance after review")
    _assert_comparison(repo, folder, blocked_by=None if eligible else "conflicting historical object")


def test_s5b_fixed_base_without_manifest(repo):
    head = git(repo, "rev-parse", "HEAD").stdout.strip()
    git(repo, "switch", "-c", "original")
    base = _empty_commit(repo, "original base")
    git(repo, "switch", "main")
    folder = _historical_comparison(repo, "default", base_ref=base, merge_base_sha=head, manifest=False)
    assert inspect(repo)[0]["operation"] == "remove-result"
    previous = repo.rename(repo.parent / "previous")
    git(previous, "clone", "--no-local", "--single-branch", "-b", "main", str(previous), str(repo))
    assert git(repo, "cat-file", "-e", base, check=False).returncode
    _assert_comparison(repo, folder, blocked_by="historical revision root unavailable")


def test_s5b_mounted_primary_log(repo, monkeypatch):
    from codexspec import cleanup_runtime as runtime

    original = git(repo, "rev-parse", "HEAD").stdout.strip()
    tip = _empty_commit(repo, "reflog only")
    folder = review_result(repo)
    git(repo, "reset", "--hard", original)
    assert tip not in git(repo, "rev-list", "--all").stdout.splitlines()
    monkeypatch.chdir(repo)
    current = runtime.Repository()
    assert runtime.cache_inventory(current, None)[0]["operation"]
    monkeypatch.setattr(runtime, "mounts", lambda: {repo / ".git/logs"})
    assert not runtime.cache_inventory(current, None)[0]["operation"]
    assert folder.exists()


@pytest.mark.parametrize("selector", ["commit", "uncommitted"])
@pytest.mark.parametrize("whole", [True, False])
def test_s5b_limited_selector_coverage(repo, selector, whole):
    comparison = {"base_ref": None, "merge_base_sha": None, "complete_feature": whole}
    if selector == "commit":
        comparison["parent_sha"] = git(repo, "rev-parse", "HEAD").stdout.strip()
        comparison["commit_sha"] = _empty_commit(repo, "reviewed")
    folder = _historical_comparison(repo, selector, manifest=selector == "uncommitted", **comparison)
    path = folder / "envelope.json"
    data = json.loads(path.read_bytes())
    data["requirements_coverage"]["status"] = "complete" if whole else "partial"
    path.write_text(json.dumps(data))
    _assert_comparison(repo, folder, blocked_by="conflicting review scope" if whole else None)
