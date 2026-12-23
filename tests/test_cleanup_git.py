"""Only ordinary, individually verified local components are removable."""

import json
import os
import shutil
import tempfile
from contextlib import chdir
from pathlib import Path
from unittest.mock import patch

import pytest

from codexspec import cleanup_runtime as runtime
from tests.cleanup_git_seed import GitSeed, seed_factory
from tests.cleanup_support import (
    FEATURE,
    OTHER,
    approval,
    git,
    inactive_workspaces,
    inspect,
    invoke,
    link,
    project_path,
    rewrite_gitfile,
    setup_repo,
    workspace,
)

FEATURE_REF = "refs/heads/" + FEATURE
DEPENDENCY = "another name uses this branch"


def _assert_protected(row, *reasons):
    assert row["operation"] is None and not row.get("snapshot"), row
    assert any(reason in row["reason"] for reason in reasons), row


def _assert_absent(*paths):
    for path in paths:
        try:
            info = path.lstat()
        except FileNotFoundError:
            continue
        raise AssertionError(f"{path} still exists with mode {info.st_mode:o}")


def _assert_ref_absent(repo, ref, *options):
    # A packed ref may have no loose file. A dangling symref may have no object ID.
    lookup = git(repo, *options, "show-ref", "--verify", "--quiet", ref, check=False)
    assert lookup.returncode == 1, (repo, ref, lookup)
    path = Path(git(repo, *options, "rev-parse", "--path-format=absolute", "--git-path", ref).stdout.strip())
    assert path.is_absolute(), path
    _assert_absent(path)


def _read_tip(repo, ref):
    result = git(repo, "show-ref", "--verify", "--hash", ref, check=False)
    assert result.returncode == 0 and result.stdout.strip(), (repo, ref, result)
    return result.stdout.strip()


def _assert_tip(repo, ref, tip):
    assert _read_tip(repo, ref) == tip, (repo, ref)


@pytest.fixture(scope="module")
def cases(tmp_path_factory):
    # Leave room for full feature names in nested worktrees on Windows.
    if os.name == "nt":
        with tempfile.TemporaryDirectory(dir=os.getenv("RUNNER_TEMP"), prefix="cs-") as root:
            yield Path(root).resolve()
    else:
        yield tmp_path_factory.getbasetemp()


@pytest.fixture(scope="module")
def _initial_states(tmp_path_factory, isolated_git_config, cases):
    def build(root, patch, kind):
        project = setup_repo(root, patch)
        names = [FEATURE, OTHER, OTHER + "-old", *(f"{FEATURE}-{i}" for i in range(4))]
        for name in names:
            doc = project / ".codexspec" / "specs" / name / "requirements.md"
            doc.parent.mkdir(parents=True)
            # Keep synthetic delivery evidence independent of the CRLF policy under test.
            doc.write_text(f"# {name}", encoding="utf-8")
        git(project, "add", ".codexspec/specs")
        git(project, "commit", "-m", "docs: integrate delivered features")
        if kind in {"branch", "checkout"}:
            checkout, _ = workspace(project)
            if kind == "branch":
                git(project, "worktree", "remove", str(checkout))
        else:
            assert kind == "plain"

    return seed_factory(tmp_path_factory, isolated_git_config, build, parent=cases)


@pytest.fixture(scope="module")
def _reader_states(tmp_path_factory, isolated_git_config, _initial_states, cases):
    """Only the pristine linked checkout is shared as bytes. No approvals or reader settings."""

    def build(root, patch, kind):
        base, _ = _initial_states(kind)
        base.restore(root)
        add_reader(project_path(root, patch))

    return seed_factory(tmp_path_factory, isolated_git_config, build, parent=cases)


@pytest.fixture
def scenario(_initial_states, _reader_states, cases, tmp_path, monkeypatch):
    root = Path(tempfile.mkdtemp(dir=cases, prefix="git-")) if os.name == "nt" else tmp_path
    project = project_path(root, monkeypatch)

    def prepare(kind, *, reader=False):
        seed, _ = (_reader_states if reader else _initial_states)(kind)
        seed.restore(project.parent)
        return project

    return prepare


@pytest.fixture
def repo(scenario):
    return scenario("plain")


@pytest.fixture
def checkout_reader(scenario):
    project = scenario("checkout", reader=True)
    checkout = Path(str(project) + "-codexspec-worktrees") / FEATURE
    return project, checkout, project.parent / "viewer"


@pytest.mark.parametrize("kind", ["checkout", "branch"])
def test_reader_checkouts_are_private(cases, _reader_states, kind):
    seed, _ = _reader_states(kind)
    first, second = (Path(tempfile.mkdtemp(dir=cases, prefix="viewer-")) for _ in range(2))
    for root in (first, second):
        seed.restore(root)
        viewer = root / "viewer"
        common = root / "project with spaces/.git"
        result = git(viewer, "rev-parse", "--path-format=absolute", "--git-common-dir", "--absolute-git-dir")
        origin, admin = map(Path, result.stdout.splitlines())
        assert origin == common and admin.parent == common / "worktrees"
        assert Path((admin / "gitdir").read_text(encoding="utf-8").strip()) == viewer / ".git"
        assert (admin / "HEAD").read_bytes().strip() == b"ref: refs/heads/reader"
    git(first / "viewer", "config", "--worktree", "branch.reader.remote", "private")
    git(first / "viewer", "symbolic-ref", "HEAD", "refs/heads/changed")
    assert git(first / "viewer", "symbolic-ref", "HEAD").stdout.strip() == "refs/heads/changed"
    assert git(first / "viewer", "config", "--worktree", "branch.reader.remote").stdout.strip() == "private"
    assert GitSeed.capture(second) == seed
    assert git(second / "viewer", "symbolic-ref", "HEAD").stdout.strip() == "refs/heads/reader"


@pytest.mark.parametrize("kind", ["plain", "branch", "checkout"])
def test_s7_prepared_git_state_is_private(cases, _initial_states, kind):
    seed, _ = _initial_states(kind)
    first, second = (Path(tempfile.mkdtemp(dir=cases, prefix="repo-")) for _ in range(2))
    for root in (first, second):
        seed.restore(root)
    a, b = (root / "project with spaces" for root in (first, second))
    for name in (".git/HEAD", ".git/index", ".git/config", "README.md"):
        assert not (a / name).samefile(b / name)
    git(a, "config", "user.name", "local edit")
    (a / "README.md").write_bytes(b"change one checkout\n")
    git(a, "add", "README.md")
    assert git(a, "diff", "--cached", "--name-only").stdout.strip() == "README.md"
    assert GitSeed.capture(second) == seed
    assert git(b, "config", "user.name").stdout.strip() == "CodexSpec Tests"
    assert not git(b, "--no-optional-locks", "status", "--porcelain").stdout
    if kind != "plain":
        record = b / ".git/codexspec-workspaces" / (FEATURE + ".json")
        expected = Path(str(b) + "-codexspec-worktrees") / FEATURE
        assert json.loads(record.read_bytes())["workspace"] == str(expected)
        assert expected.exists() == (kind == "checkout")


def selected(repo, feature=FEATURE):
    with chdir(repo):
        (item,) = runtime.branch_inventory(runtime.Repository(), feature)
    assert item["id"] == feature
    return item


def commit_change(repo, name="test.txt", content="new test"):
    target = repo / name
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(content)
    git(repo, "add", name)
    git(repo, "commit", "-m", "test: add coverage")
    return git(repo, "rev-parse", "HEAD").stdout.strip()


def test_s4b_selected_inventory_no_refresh(repo):
    path, _ = workspace(repo)
    workspace(repo, OTHER)
    (repo / "README.md").write_text("selected staging")
    git(repo, "add", "README.md")
    candidate_index = repo / ".git/worktrees" / path.name / "index"
    source_index = repo / ".git/index"
    before = {i: (i.read_bytes(), i.stat().st_mtime_ns) for i in (source_index, candidate_index)}
    refs = git(repo, "show-ref").stdout
    all_scopes = inspect(repo, "all", FEATURE)
    assert all_scopes["cache"] == []
    (item,) = all_scopes["branches"]
    assert item["id"] == FEATURE and item["merged"] and item["default"] == "main"
    assert item["operation"] == "remove-worktree" and item["bytes"] > 0
    assert before == {i: (i.read_bytes(), i.stat().st_mtime_ns) for i in before}
    assert refs == git(repo, "show-ref").stdout
    assert not (repo / ".git/codexspec-workspaces/create.lock").exists()


def test_s6_hidden_changes_ignored_assets_and_history(repo):
    path, _ = workspace(repo)
    commit_change(path, ".gitignore", "*.png\n")
    expected = commit_change(path)
    (path / "asset.png").write_bytes(b"unique")
    (path / "notes").write_text("private")
    git(path, "update-index", "--assume-unchanged", "README.md")
    (path / "README.md").write_text("hidden\n")
    (path / "test.txt").write_text("first")
    git(path, "add", "test.txt")
    (path / "test.txt").write_text("second")
    row = selected(repo)
    _assert_protected(row, "resolve working files or index changes")
    assert row["merge_evidence"]["tip"] == expected and not row["merged"]
    assert row["changes"]["staged"] == ["test.txt"]
    assert row["changes"]["unstaged"] == ["README.md", "test.txt"]
    assert row["changes"]["ignored"] == ["asset.png"] and row["changes"]["untracked"] == ["notes"]
    assert (path / "asset.png").read_bytes() == b"unique"


def test_s7_pending_locked_and_unproven_names(repo):
    path, entry = workspace(repo)
    git(repo, "branch", "codexspec/maintenance")
    git(repo, "branch", "codexspec/auto-dev")
    git(repo, "branch", OTHER, "HEAD^")
    entries = {row["id"]: row for row in inspect(repo, "branches")}
    _assert_protected(entries[OTHER], "no verified CodexSpec identity")
    assert set(entries) == {FEATURE, OTHER}
    git(repo, "worktree", "lock", str(path))
    assert "locked" in selected(repo)["reason"]
    git(repo, "worktree", "unlock", str(path))
    entry.write_text(json.dumps(json.loads(entry.read_text()) | {"status": "creating"}))
    _assert_protected(selected(repo), "unfinished workspace preparation")
    assert path.is_dir()


def test_s7_missing_directory_only_unregisters_target(repo):
    path, entry = workspace(repo)
    other, _ = workspace(repo, OTHER)
    admin = Path(git(path, "rev-parse", "--absolute-git-dir").stdout.strip())
    shutil.rmtree(path)
    shutil.rmtree(other)
    item = selected(repo)
    assert item["operation"] == "remove-registration"
    assert invoke(repo, "apply", approval(item))["status"] == "removed"
    _assert_absent(path, admin)
    assert selected(repo)["operation"] == "remove-branch"
    assert selected(repo, OTHER)["operation"] == "remove-registration"
    assert entry.exists()


def test_s7_branch_only_from_feature_evidence(repo):
    git(repo, "switch", "-c", FEATURE)
    commit_change(repo, f".codexspec/specs/{FEATURE}/requirements.md", "# Requirements\n")
    current = selected(repo)
    _assert_protected(current, "protected or conflicting checkout")
    git(repo, "switch", "main")
    row = selected(repo)
    _assert_protected(row, "delivery")
    assert row["merged"] is False
    git(repo, "merge", "--ff-only", FEATURE)
    assert selected(repo)["operation"] == "remove-branch"


def test_s8_bound_to_component_and_changed_input(repo):
    path, _ = workspace(repo)
    workspace(repo, OTHER)
    row = selected(repo)
    invoke(repo, "apply", approval(row, operation="remove-branch"), error="observation changed")
    invoke(repo, "apply", approval(row, id=OTHER), error="observation changed")
    (path / "asset").write_text("new")
    invoke(repo, "apply", approval(row), error="observation changed")
    assert (path / "asset").read_text() == "new"


def test_c1_c4_separate_worktree_branch_and_record(repo):
    path, entry = workspace(repo)
    other, kept = workspace(repo, OTHER)
    fixed = [repo.parent / name for name in ("maintenance", "auto-dev")]
    for location in fixed:
        git(repo, "worktree", "add", "-b", f"codexspec/{location.name}", str(location))
    for checkout in [repo, other, *fixed]:
        (checkout / "local").write_bytes(b"personal notes")
    tracked = repo / "README.md"
    tracked.write_bytes(b"unrelated edits")
    git(repo, "add", "README.md")
    before = {p: p.read_bytes() for p in (kept, tracked, repo / ".git/index")}
    (row,) = inspect(repo, "branches", FEATURE)
    admin = Path(git(path, "rev-parse", "--absolute-git-dir").stdout.strip())
    result = invoke(repo, "apply", approval(row))
    _assert_absent(path, admin)
    assert result["bytes_before"] == row["bytes"] and result["bytes_after"] == 0
    branch = selected(repo)
    assert branch["operation"] == "remove-branch"
    assert git(repo, "rev-parse", f"refs/heads/{FEATURE}").stdout.strip() == branch["tip"]
    invoke(repo, "apply", approval(branch))
    _assert_ref_absent(repo, "refs/heads/" + FEATURE)
    record = selected(repo)
    assert record["operation"] == "remove-record" and entry.exists()
    invoke(repo, "apply", approval(record))
    assert not entry.exists()
    assert not inspect(repo, "branches", FEATURE)
    assert before == {p: p.read_bytes() for p in before}
    for checkout in [repo, other, *fixed]:
        assert (checkout / "local").read_bytes() == b"personal notes"
    for location in fixed:
        assert git(location, "symbolic-ref", "HEAD").stdout.strip() == "refs/heads/codexspec/" + location.name
    _assert_tip(repo, "refs/heads/" + OTHER, row["tip"])


@pytest.mark.parametrize(
    "submitted",
    [
        None,
        True,
        "build/a",
        ["build/a"],
        ["build/b", "build/a", "build/a"],
        ["build/a", "build/b", "extra"],
        [False],
        ["build/a", {}],
        ["build/A", "build/b"],
    ],
)
def test_disposable_approval_requires_all_and_only_the_exact_ignored_paths(submitted):
    with pytest.raises(runtime.BlockedError, match="disposable"):
        runtime.check_disposable(["build/a", "build/b"], submitted)


def test_disposable_approval_allows_empty_and_reordered_paths():
    runtime.check_disposable([], [])
    runtime.check_disposable(["build/a", "build/b"], ["build/b", "build/a"])
    with pytest.raises(runtime.BlockedError, match="disposable"):
        runtime.check_disposable([], ["extra"])


def test_c2_ignored_material_needs_exact_accounting(repo):
    commit_change(repo, ".gitignore", "build/\n*.local\n")
    path, record = workspace(repo)
    output = path / "build/compiled"
    output.parent.mkdir()
    output.write_bytes(b"regenerable output")
    personal = path / "settings.local"
    personal.write_bytes(b"irreplaceable settings")
    row = selected(repo)
    assert row["changes"]["ignored"] == ["build/compiled", "settings.local"]
    assert row["operation"] == "remove-worktree"
    invoke(repo, "apply", approval(row), error="disposable")
    invoke(repo, "apply", approval(row, disposable=["build/compiled"]), error="disposable")
    assert output.is_file() and personal.read_bytes() == b"irreplaceable settings"
    assert record.is_file()
    saved = repo / personal.name
    personal.rename(saved)
    git(repo, "check-ignore", "--", saved.name)
    assert saved.read_bytes() == b"irreplaceable settings"
    invoke(repo, "apply", approval(row, disposable=row["changes"]["ignored"]), error="observation changed")
    fresh = selected(repo)
    assert fresh["changes"]["ignored"] == ["build/compiled"]
    metadata = output.stat()
    output.write_bytes(b"x" * metadata.st_size)
    os.utime(output, ns=(metadata.st_atime_ns, metadata.st_mtime_ns))
    invoke(repo, "apply", approval(fresh, disposable=["build/compiled"]), error="observation changed")
    assert output.read_bytes() == b"x" * metadata.st_size
    fresh = selected(repo)
    assert invoke(repo, "apply", approval(fresh, disposable=["build/compiled"]))["status"] == "removed"
    _assert_absent(path)
    _assert_tip(repo, FEATURE_REF, fresh["tip"])
    assert saved.read_bytes() == b"irreplaceable settings"


@pytest.mark.parametrize(
    "late",
    [
        "rewrite",
        "same-size",
        "addition",
        "index",
        "admin",
        "registration",
        "returned",
        "default",
        "user",
        "in-progress",
    ],
)
def test_check_worktree_again_at_native_removal(scenario, monkeypatch, late):
    repo = scenario("checkout")
    path = Path(str(repo) + "-codexspec-worktrees") / FEATURE
    admin = runtime.git_pointer(path / ".git", "gitdir: ")
    if late == "same-size":
        # Windows ctime can describe creation even after an in-place edit.
        metadata = runtime.metadata
        monkeypatch.setattr(runtime, "metadata", lambda info: (*metadata(info)[:-1], 0))
    missing = late in {"registration", "returned"}
    if missing:
        shutil.rmtree(path)
    else:
        (repo / ".git/info/exclude").write_text("*.local\n", encoding="utf-8")
        (path / "build.local").write_bytes(b"approved")
    row = selected(repo)
    assert row["operation"] == ("remove-registration" if missing else "remove-worktree")
    packet = approval(row) if missing else approval(row, disposable=["build.local"])
    select = runtime.verify_selection
    run = runtime.git
    changes = []

    def write_after_observation(items, request):
        picked = select(items, request)
        if late == "returned":
            path.mkdir()
            (path / "notes").write_bytes(b"new checkout")
        elif late in {"rewrite", "same-size"}:
            target = path / "build.local"
            before = target.stat()
            target.write_bytes(b"personal")
            if late == "same-size":
                os.utime(target, ns=(before.st_atime_ns, before.st_mtime_ns))
                assert runtime.metadata(target.stat()) == runtime.metadata(before)
        elif late == "addition":
            (path / "extra.local").write_bytes(b"personal")
        elif late == "index":
            (path / "README.md").write_bytes(b"new staged contents")
            git(path, "add", "README.md")
            (path / "README.md").write_bytes(b"initial\n")
        elif late in {"admin", "registration"}:
            (admin / "only-copy").write_bytes(b"unexpected metadata")
        elif late == "user":
            git(repo, "remote", "add", "dependent", str(path))
        elif late == "in-progress":
            (repo / ".git/BISECT_START").write_text(FEATURE + "\n", encoding="utf-8")
        else:
            git(repo, "commit", "--allow-empty", "-m", "New default")
        changes.append(late)
        return picked

    def no_mutation(cwd, *args, **kwargs):
        assert args[:2] != ("worktree", "remove"), late
        return run(cwd, *args, **kwargs)

    monkeypatch.setattr(runtime, "verify_selection", write_after_observation)
    if late == "default":
        assert apply_local(repo, packet)["status"] == "removed"
        assert changes == [late]
        _assert_absent(path, admin)
        _assert_tip(repo, FEATURE_REF, row["tip"])
        assert git(repo, "log", "-1", "--format=%s", "main").stdout.strip() == "New default"
        return
    monkeypatch.setattr(runtime, "git", no_mutation)
    with pytest.raises(runtime.BlockedError, match="changed|in use|uses"):
        apply_local(repo, packet)
    assert changes == [late] and admin.is_dir()
    assert path.is_dir() == (late != "registration")
    _assert_tip(repo, FEATURE_REF, row["tip"])


def test_c3_changed_tracked_or_untracked_files_block_even_with_ignore_approval(repo):
    commit_change(repo, ".gitignore", "*.pyc\n")
    path, entry = workspace(repo)
    (path / "out.pyc").write_bytes(b"output")
    initial = selected(repo)
    readme = path / "README.md"
    readme.write_bytes(b"version in index")
    git(path, "add", "README.md")
    readme.write_bytes(b"version on disk")
    (path / "new.txt").write_bytes(b"local material")
    item = selected(repo)
    assert item["merged"] and item["changes"] == {
        "staged": ["README.md"],
        "unstaged": ["README.md"],
        "untracked": ["new.txt"],
        "ignored": ["out.pyc"],
    }
    _assert_protected(item, "working files or index changes")
    invoke(repo, "apply", approval(initial, disposable=["out.pyc"]), error="observation changed")
    assert git(path, "show", ":README.md").stdout == "version in index"
    assert readme.read_bytes() == b"version on disk" and (path / "new.txt").is_file()
    assert entry.is_file()


def test_c5_remote_and_discard_requests_are_rejected_before_mutation(scenario):
    repo = scenario("branch")
    row = selected(repo)
    assert row["operation"] == "remove-branch"
    invoke(repo, "remote", {"feature": FEATURE}, error="invalid operation")
    invoke(repo, "apply", approval(row, discard_tip=row["tip"]), error="invalid request")
    _assert_tip(repo, FEATURE_REF, row["tip"])


def test_c5_undelivered_work_disallows_retiring_any_component(repo):
    path, record = workspace(repo)
    tip = commit_change(path)
    row = selected(repo)
    assert row["merged"] is False and row["merge_evidence"]["tip"] == tip
    _assert_protected(row, "delivery")
    assert path.exists() and record.exists()
    git(repo, "worktree", "remove", str(path))
    row = selected(repo)
    _assert_protected(row, "delivery")
    _assert_tip(repo, FEATURE_REF, tip)
    assert record.is_file()


def test_s14b_in_use_redirected_or_occupied(repo):
    path, entry = workspace(repo)
    _assert_protected(selected(path), "leave the invoking worktree")
    row = selected(repo)
    invoke(repo, "apply", approval(row, dependencies_clear=False), error="dependenc")
    invoke(path, "apply", approval(row), error="observation changed")
    git(repo, "worktree", "remove", str(path))
    link(repo, path)
    _assert_protected(selected(repo), "unsafe redirected path")
    path.unlink()
    path.mkdir()
    _assert_protected(selected(repo), "occupied worktree path")
    path.rmdir()
    entry.unlink()
    link(repo / "README.md", entry)
    _assert_protected(selected(repo), "unsafe redirected path")
    assert (repo / "README.md").read_text() == "initial\n"


def test_s7_do_not_remove_stale_index_or_rebase_target(repo):
    path, _ = workspace(repo)
    (path / "README.md").write_text("only in index\n")
    git(path, "add", "README.md")
    shutil.rmtree(path)
    row = selected(repo)
    _assert_protected(row, "resolve working files or index changes")
    assert row["changes"]["staged"] == ["README.md"]
    git(repo, "worktree", "remove", str(path))
    rebase = repo / ".git/rebase-merge"
    rebase.mkdir()
    (rebase / "head-name").write_text(f"refs/heads/{FEATURE}\n")
    _assert_protected(selected(repo), "branch in use by Git")


def assert_hidden_edit(repo, filename):
    row = selected(repo)
    assert row["changes"]["unstaged"] == [filename]
    _assert_protected(row, "working files or index changes")


def test_s6_crlf_policy_and_hidden_newline_edit(repo):
    git(repo, "config", "core.autocrlf", "false")
    (repo / "README.md").write_bytes(b"initial LF\n")
    git(repo, "add", "README.md")
    git(repo, "commit", "-m", "test: seed LF blob")
    committed = git(repo, "rev-parse", "HEAD:README.md").stdout
    assert committed == git(repo, "hash-object", "--no-filters", "README.md").stdout
    git(repo, "config", "core.autocrlf", "true")
    path, _ = workspace(repo)
    readme = path / "README.md"
    assert readme.read_bytes() == b"initial LF\r\n"
    assert selected(repo)["operation"] == "remove-worktree"
    git(repo, "config", "core.autocrlf", "false")
    git(path, "update-index", "--skip-worktree", "README.md")
    assert_hidden_edit(repo, "README.md")


def test_s14b_bare_primary_and_displaced_git_metadata(repo):
    from tests.automation_test_support import make_bare_remote

    bare = make_bare_remote(repo.parent / "bare.git", repo)
    path = bare.with_name(bare.name + "-codexspec-worktrees") / FEATURE
    git(bare, "worktree", "add", "-b", FEATURE, str(path), "main")
    commit_change(path, f".codexspec/specs/{FEATURE}/requirements.md", "# Test\n")
    git(bare, "update-ref", "refs/heads/main", FEATURE_REF)
    assert selected(bare)["operation"] == "remove-worktree"
    pointer = (path / ".git").read_text(encoding="utf-8")
    rewrite_gitfile(path / ".git", f"gitdir: {(repo / '.git').as_posix()}\n")
    _assert_protected(selected(bare), "wrong Git pointer")
    rewrite_gitfile(path / ".git", pointer)
    admin = Path(git(path, "rev-parse", "--absolute-git-dir").stdout.strip())
    item = selected(bare)
    assert Path(git(bare, "remote", "get-url", "origin").stdout.strip()).resolve() == repo.resolve()
    evidence = _assess(item, "Local origin points to the separate source checkout.")
    assert invoke(bare, "apply", approval(item, dependency_evidence=evidence))["status"] == "removed"
    _assert_absent(path, admin)
    assert bare.exists() and (repo / "README.md").exists()


@pytest.mark.parametrize("kind", ["worktree", "registration", "branch"])
def test_local_tracking_evidence_is_disclosed_and_bound_without_contacting_a_remote(scenario, kind):
    repo = scenario("branch" if kind == "branch" else "checkout")
    if kind == "registration":
        shutil.rmtree(Path(str(repo) + "-codexspec-worktrees") / FEATURE)
    git(repo, "remote", "add", "origin", "https://example.invalid/offline.git")
    original = selected(repo)
    assert original["operation"] == "remove-" + kind
    assert original["tracking"] == {}
    local = original["tip"]
    older = git(repo, "rev-parse", "HEAD^").stdout.strip()
    origin, backup = (f"refs/remotes/{name}/{FEATURE}" for name in ("origin", "backup"))
    git(repo, "update-ref", origin, older)
    git(repo, "update-ref", backup, local)
    git(repo, "update-ref", origin + "-other", local)
    current = rejected(repo, approval(original))
    assert current["tracking"] == {origin: older, backup: local}
    assert current["merged"] and current["operation"] == original["operation"]
    assert current["snapshot"] != original["snapshot"]
    assert apply_local(repo, approval(current))["status"] == "removed"
    _assert_tip(repo, origin, older)
    _assert_tip(repo, backup, local)


def test_s14b_local_remote_default_has_priority(repo):
    git(repo, "branch", "trunk")
    git(repo, "remote", "add", "origin", str(repo))
    git(repo, "update-ref", "refs/remotes/origin/trunk", "HEAD")
    git(repo, "symbolic-ref", "refs/remotes/origin/HEAD", "refs/remotes/origin/trunk")
    workspace(repo)
    row = selected(repo)
    assert row["default"] == "trunk" and row["merged"] and row["operation"] == "remove-worktree"


@pytest.mark.parametrize("missing", [False, True])
def test_s7_worktree_private_material_is_protected(repo, missing):
    path, _ = workspace(repo)
    admin = repo / ".git/worktrees" / path.name
    private = admin / "unpublished-notes"
    private.write_bytes(b"only copy")
    if missing:
        shutil.rmtree(path)
    row = selected(repo)
    _assert_protected(row, "unrecognized worktree metadata")
    assert private.read_bytes() == b"only copy"
    assert row["changes"]["staged"] == []
    assert ("ignored" in row["changes"]) != missing


def test_s7_unknown_workspace_metadata_is_not_obsolete(repo):
    path, entry = workspace(repo)
    git(repo, "worktree", "remove", str(path))
    git(repo, "branch", "-d", FEATURE)
    row = selected(repo)
    assert row["operation"] == "remove-record"
    entry.write_text(json.dumps(json.loads(entry.read_text()) | {"user_notes": "only copy"}))
    _assert_protected(selected(repo), "unrecognized workspace metadata")
    assert entry.is_file()


def test_s8_worktree_private_branch_reference_is_protected(repo):
    path, _ = workspace(repo)
    git(path, "update-ref", "refs/worktree/saved", "HEAD")
    (repo / ".git/info/exclude").write_text("*.local\n", encoding="utf-8")
    (path / "README.md").write_bytes(b"index only")
    git(path, "add", "README.md")
    (path / "README.md").write_bytes(b"worktree only")
    (path / "notes").write_bytes(b"untracked")
    (path / "config.local").write_bytes(b"ignored")
    row = selected(repo)
    _assert_protected(row, "unrecognized worktree metadata")
    assert row["changes"] == {
        "staged": ["README.md"],
        "unstaged": ["README.md"],
        "untracked": ["notes"],
        "ignored": ["config.local"],
    }
    assert git(path, "show", ":README.md").stdout == "index only"


def test_s14b_symbolic_ref_to_a_feature_keeps_its_target(repo):
    path, _ = workspace(repo)
    git(repo, "worktree", "remove", str(path))
    git(repo, "symbolic-ref", "refs/heads/other", f"refs/heads/{FEATURE}")
    _assert_protected(selected(repo), DEPENDENCY)


def test_local_ancestry_does_not_use_grafts(repo):
    path, _ = workspace(repo)
    tip = commit_change(path)
    base = git(repo, "rev-parse", "main").stdout.strip()
    grafts = repo / ".git/info/grafts"
    grafts.parent.mkdir(exist_ok=True)
    grafts.write_bytes(f"{tip}\n{base} {tip}\n".encode())
    row = selected(repo)
    assert row["merged"] is False
    _assert_protected(row, "delivery")
    _assert_tip(repo, FEATURE_REF, tip)


def test_s7_dangling_remote_default_does_not_select_main(repo):
    git(repo, "branch", "trunk")
    path, _ = workspace(repo)
    change = commit_change(path)
    git(repo, "merge", "--ff-only", FEATURE)
    git(repo, "remote", "add", "origin", str(repo.parent / "offline.git"))
    git(repo, "symbolic-ref", "refs/remotes/origin/HEAD", "refs/remotes/origin/trunk")
    observed = selected(repo)
    assert observed["default"] == "trunk" and not observed["merged"]
    assert observed["merge_evidence"]["tip"] == change
    git(repo, "worktree", "remove", str(path))
    row = selected(repo)
    _assert_protected(row, "delivery")
    assert git(repo, "rev-parse", FEATURE).stdout.strip() == change


@pytest.mark.parametrize("missing", [False, True])
def test_s4b_split_index_inspection_does_not_touch_shared_metadata(repo, missing):
    path, _ = workspace(repo)
    git(path, "update-index", "--split-index")
    if missing:
        shutil.rmtree(path)
    admin = repo / ".git/worktrees" / FEATURE
    shared = list(admin.glob("sharedindex.*"))
    assert shared
    for p in shared:
        os.utime(p, (946684800, 946684800))

    def metadata():
        return [
            (p.name, p.stat().st_mtime_ns, p.stat().st_ctime_ns, p.read_bytes()) for p in [admin / "index", *shared]
        ]

    before = metadata()
    first = selected(repo)
    second = selected(repo)
    assert before == metadata()
    assert not first["operation"] and "split" in first["reason"]
    assert second == first


def test_index_replaced_during_file_walk_is_not_opened(scenario, monkeypatch):
    repo = scenario("checkout")
    checkout = Path(str(repo) + "-codexspec-worktrees") / FEATURE
    admin = runtime.git_pointer(checkout / ".git", "gitdir: ")
    walk = runtime.tree

    def replace_after_walk(path, **options):
        result = walk(path, **options)
        if path == checkout:
            os.link(admin / "index", repo.parent / "shared-index")
        return result

    def unsafe_read(*args):
        pytest.fail("must reject the shared index before reading it")

    monkeypatch.setattr(runtime, "tree", replace_after_walk)
    monkeypatch.setattr(runtime, "index_entries", unsafe_read)
    _assert_protected(selected(repo), "unsafe control file")


@pytest.mark.parametrize("attribute", ["text", "text=auto"])
def test_s6_explicit_text_honors_core_eol_but_never_masks_hidden_edits(repo, attribute):
    git(repo, "config", "core.autocrlf", "false")
    git(repo, "config", "core.eol", "crlf")
    commit_change(repo, ".gitattributes", f"*.txt {attribute}\n")
    commit_change(repo, "line.txt", "a\nb\n")
    path, _ = workspace(repo)
    text = path / "line.txt"
    assert text.read_bytes() == b"a\r\nb\r\n"
    assert git(path, "status", "--porcelain").stdout == ""
    assert selected(repo)["operation"] == "remove-worktree"
    git(path, "update-index", "--assume-unchanged", "line.txt")
    text.write_bytes(b"changed\r\nb\r\n")
    assert_hidden_edit(repo, "line.txt")
    text.write_bytes(b"a\r\nb\r\n")
    git(repo, "config", "core.eol", "lf")
    assert_hidden_edit(repo, "line.txt")


def test_s6_core_symlinks_false_compares_raw_link_text_even_with_hidden_edits(repo):
    git(repo, "config", "core.symlinks", "true")
    target = repo / "link"
    link(repo / "README.md", target)
    git(repo, "add", "link")
    git(repo, "commit", "-m", "test: track symlink")
    git(repo, "config", "core.symlinks", "false")
    path, _ = workspace(repo)
    plain = path / "link"
    assert plain.is_file() and not plain.is_symlink()
    assert git(path, "status", "--porcelain").stdout == ""
    assert selected(repo)["operation"] == "remove-worktree"
    git(path, "update-index", "--skip-worktree", "link")
    plain.write_bytes(b"other target")
    assert_hidden_edit(repo, "link")


def test_locked_checkout_discloses_only_safe_file_inventory(repo):
    path, record = workspace(repo)
    initial = selected(repo)
    (repo / ".git/info/exclude").write_text("*.local\n", encoding="utf-8")
    (path / "README.md").write_bytes(b"staged copy")
    git(path, "add", "README.md")
    (path / "README.md").write_bytes(b"working copy")
    (path / "notes").write_bytes(b"untracked")
    (path / "config.local").write_bytes(b"ignored")
    git(repo, "worktree", "lock", "--reason", "In use", str(path))
    item = rejected(repo, approval(initial))
    _assert_protected(item, "locked worktree")
    assert item["bytes"] is None
    assert item["changes"] == {
        "staged": ["README.md"],
        "unstaged": ["README.md"],
        "untracked": ["notes"],
        "ignored": ["config.local"],
    }
    assert git(path, "show", ":README.md").stdout == "staged copy"
    assert (path / "README.md").read_bytes() == b"working copy" and record.is_file()
    assert (repo / ".git/worktrees" / FEATURE / "locked").is_file()


def test_s7_locked_checkout_reports_unknown_bytes_but_branch_only_reports_zero(repo):
    path, _ = workspace(repo)
    assert selected(repo)["bytes"] > 0
    git(repo, "worktree", "lock", str(path))
    locked = selected(repo)
    _assert_protected(locked, "locked worktree")
    assert locked["bytes"] is None
    assert locked["changes"] == {"staged": [], "unstaged": [], "untracked": [], "ignored": []}
    git(repo, "worktree", "unlock", str(path))
    git(repo, "worktree", "remove", str(path))
    assert selected(repo)["bytes"] == 0


@pytest.mark.parametrize("pruned", [False, True])
def test_s7_multihop_remote_default_requires_the_terminal_branch(repo, pruned):
    git(repo, "branch", "trunk")
    path, _ = workspace(repo)
    tip = commit_change(path)
    git(repo, "branch", "alias", tip)
    git(repo, "worktree", "remove", str(path))
    git(repo, "remote", "add", "origin", str(repo.parent / "offline.git"))
    if not pruned:
        git(repo, "update-ref", "refs/remotes/origin/trunk", "trunk")
    git(repo, "symbolic-ref", "refs/remotes/origin/alias", "refs/remotes/origin/trunk")
    git(repo, "symbolic-ref", "refs/remotes/origin/HEAD", "refs/remotes/origin/alias")
    row = selected(repo)
    assert row["default"] == "trunk" and row["merge_evidence"]["tip"] == tip
    _assert_protected(row, "delivery")
    assert git(repo, "rev-parse", FEATURE).stdout.strip() == tip


@pytest.mark.parametrize("storage", ["refs/heads", "logs/refs/heads", "packed-refs"])
def test_s14b_recheck_local_reference_storage_before_deletion(repo, storage):
    path, _ = workspace(repo)
    git(repo, "worktree", "remove", str(path))
    if storage == "packed-refs":
        git(repo, "pack-refs", "--all")
    item = selected(repo)
    assert item["operation"] == "remove-branch" and item["merged"]
    original = repo / ".git" / storage
    unrelated = repo.parent / "other storage"
    original.rename(unrelated)
    link(unrelated, original)
    saved = unrelated if unrelated.is_file() else unrelated / FEATURE
    before = saved.read_bytes()
    _assert_protected(selected(repo), "redirect")
    invoke(repo, "apply", approval(item), error="redirected tree" if storage == "refs/heads" else "observation changed")
    assert saved.read_bytes() == before and original.is_symlink()


def test_s14b_reference_directory_replacement_invalidates_grant(repo):
    path, _ = workspace(repo)
    git(repo, "worktree", "remove", str(path))
    item = selected(repo)
    original = repo / ".git/refs/heads"
    old = repo.parent / "previous"
    original.rename(old)
    shutil.copytree(old, original)
    invoke(repo, "apply", approval(item), error="observation changed")
    assert git(repo, "rev-parse", FEATURE).stdout.strip() == item["tip"]


@pytest.mark.parametrize("linked", [False, True])
def test_s7_bare_primary_head_is_a_branch_dependency(repo, linked):
    tip = commit_change(repo, f".codexspec/specs/{FEATURE}/spec.md")
    git(repo, "branch", FEATURE)
    bare = repo.parent / "source.git"
    git(repo, "clone", "--bare", "--no-local", str(repo), str(bare))
    source = bare
    if linked:
        source = repo.parent / "invoking checkout"
        git(bare, "worktree", "add", "--detach", str(source), tip)
    original = selected(source)
    assert original["operation"] == "remove-branch"
    git(bare, "symbolic-ref", "HEAD", "refs/heads/" + FEATURE)
    invoke(source, "apply", approval(original), error="observation changed")
    _assert_protected(selected(source), DEPENDENCY)
    assert git(bare, "rev-parse", "HEAD").stdout.strip() == tip


def apply_local(repo, data):
    """Exercise the locked local action without spawning a Python helper per reader case."""
    with chdir(repo):
        return runtime.apply(runtime.Repository(), data)


def rejected(repo, data):
    """Inspect the actual fresh observation that invalidated a grant under the lock."""
    with (
        patch.object(runtime, "verify_selection", wraps=runtime.verify_selection) as verify,
        pytest.raises(runtime.BlockedError, match="observation changed"),
    ):
        apply_local(repo, data)
    (row,), request = verify.call_args.args
    assert request == data and row["id"] == data["id"]
    return row


@pytest.mark.parametrize("dependency", ["private", "case", "head-case"])
def test_s7_late_ref_dependencies_in_other_worktrees(scenario, dependency):
    repo = scenario("branch")
    source, ref = repo, FEATURE_REF
    tip = _read_tip(source, ref)
    original = selected(repo)
    assert original["operation"] == "remove-branch" and original["tip"] == tip
    packet = approval(original)
    target = ref
    if dependency != "private":
        target = ref.removesuffix(FEATURE) + FEATURE.upper()
        common = source / ".git"
        if not (common / target).exists() or not (common / target).samefile(common / ref):
            pytest.skip("requires equivalent loose ref spellings")
    other = repo.parent / "dependent"
    git(source, "worktree", "add", "--detach", str(other), tip)
    alias = {"private": "refs/worktree/keep", "case": "refs/heads/keep", "head-case": "HEAD"}[dependency]
    git(other, "symbolic-ref", alias, target)
    assert git(other, "rev-parse", alias).stdout.strip() == tip
    if dependency == "private":
        assert alias not in git(source, "for-each-ref", "--format=%(refname)").stdout.splitlines()
        assert alias in git(other, "for-each-ref", "--format=%(refname)").stdout.splitlines()
    rejected(repo, packet)
    assert git(other, "rev-parse", alias).stdout.strip() == tip
    _assert_tip(repo, ref, tip)


@pytest.mark.parametrize("kind", ["dangling", "alternate"])
def test_s7_stale_record_requires_absent_branch_storage(repo, kind):
    path, marker = workspace(repo)
    git(repo, "worktree", "remove", str(path))
    git(repo, "branch", "-d", FEATURE)
    original = selected(repo)
    assert original["operation"] == "remove-record"
    ref = "refs/heads/" + FEATURE
    loose = repo / ".git" / ref
    if kind == "dangling":
        git(repo, "symbolic-ref", ref, "refs/heads/unborn")
    else:
        git(repo, "branch", FEATURE.upper())
        if not loose.exists() or not loose.samefile(loose.with_name(FEATURE.upper())):
            pytest.skip("requires equivalent loose ref spellings")
    assert ref not in git(repo, "for-each-ref", "--format=%(refname)").stdout.splitlines()
    saved = (marker.read_bytes(), loose.read_bytes())
    _assert_protected(rejected(repo, approval(original)), "ambiguous remaining branch storage")
    assert (marker.read_bytes(), loose.read_bytes()) == saved


@pytest.mark.parametrize("user", ["root", "upstream", "independent"])
def test_s7_additional_ref_users_before_and_after_approval(scenario, user):
    repo = scenario("branch")
    source, ref = repo, FEATURE_REF
    other = repo.parent / "user"
    git(source, "worktree", "add", "--no-track", "-b", "independent", str(other), ref)
    tip = git(source, "rev-parse", ref).stdout.strip()

    def grant():
        row = selected(repo)
        assert row["operation"] == "remove-branch"
        return approval(row)

    if user != "independent":
        packet = grant()
    if user == "root":
        alias = "ORIG_HEAD"
        git(other, "symbolic-ref", alias, ref)
        assert git(other, "symbolic-ref", alias).stdout.strip() == ref
        assert alias not in git(other, "for-each-ref", "--format=%(refname)").stdout.splitlines()
    else:
        alias = "@{upstream}"
        upstream = "refs/heads/main" if user == "independent" else ref
        git(other, "branch", "--set-upstream-to=" + upstream, "independent")
        assert git(other, "rev-parse", "--symbolic-full-name", alias).stdout.strip() == upstream
    assert git(other, "rev-parse", alias).stdout.strip() == tip
    if user == "independent":
        assert apply_local(repo, grant())["status"] == "removed"
        _assert_ref_absent(repo, FEATURE_REF)
    else:
        _assert_protected(rejected(repo, packet), DEPENDENCY)
        _assert_tip(source, ref, tip)
    assert git(other, "rev-parse", alias).stdout.strip() == tip


@pytest.mark.parametrize("user", ["worktree-config", "root-chain", "alternate-root"])
def test_s7_uses_effective_worktree_dependencies(scenario, user):
    repo = scenario("branch")
    source, ref = repo, FEATURE_REF
    other = repo.parent / "user"
    git(source, "worktree", "add", "--no-track", "-b", "independent", str(other), ref)
    packet = approval(selected(repo))
    if user == "worktree-config":
        git(repo, "config", "extensions.worktreeConfig", "true")
        git(other, "config", "--worktree", "branch.independent.remote", ".")
        git(other, "config", "--worktree", "branch.independent.merge", ref)
        alias = "@{upstream}"
    else:
        alias = "ORIG_HEAD"
        if user == "alternate-root":
            alternate = ref.removesuffix(FEATURE) + FEATURE.upper()
            if not (repo / ".git" / alternate).exists():
                pytest.skip("requires equivalent loose ref spellings")
            git(other, "symbolic-ref", alias, alternate)
        else:
            git(other, "symbolic-ref", "SAVED_HEAD", ref)
            git(other, "symbolic-ref", alias, "SAVED_HEAD")
    previous = git(other, "rev-parse", "--verify", alias).stdout
    _assert_protected(rejected(repo, packet), DEPENDENCY)
    assert git(other, "rev-parse", "--verify", alias).stdout == previous


def test_s7_keep_private_root_symbolic_reference_on_worktree_removal(repo):
    path, _ = workspace(repo)
    git(path, "symbolic-ref", "ORIG_HEAD", "refs/heads/main")
    original = git(path, "symbolic-ref", "ORIG_HEAD").stdout
    _assert_protected(selected(repo), "private symbolic reference")
    assert git(path, "symbolic-ref", "ORIG_HEAD").stdout == original


@pytest.mark.parametrize("same_tip", [True, False])
def test_s7_packed_ref_and_another_loose_name(scenario, same_tip):
    repo = scenario("branch")
    source, ref = repo, FEATURE_REF
    first = git(repo, "rev-parse", "HEAD").stdout.strip()
    git(repo, "branch", "-f", FEATURE, commit_change(repo))
    tip = git(source, "rev-parse", ref).stdout.strip()
    assert tip != first
    other = ref.removesuffix(FEATURE) + FEATURE.upper()
    git(source, "pack-refs", "--all", "--prune")
    common = source / ".git"
    if not (common / "packed-refs").is_file():
        pytest.skip("requires files reference storage")
    git(source, "update-ref", other, tip if same_tip else first)

    def entries():
        rows = git(source, "for-each-ref", "--format=%(refname) %(objectname)").stdout.splitlines()
        return {name: oid for name, oid in (row.split() for row in rows) if name in (ref, other)}

    before = entries()
    if len(before) != 2:
        pytest.skip("requires separately enumerable packed and loose names")
    assert before == {ref: tip, other: tip if same_tip else first}
    if (common / ref).exists() and (common / ref).samefile(common / other):
        # Git enumerates the packed value but resolves the colliding loose file first.
        resolved = git(source, "rev-parse", "--verify", ref).stdout
        row = selected(repo)
        _assert_protected(row, "feature delivery not established")
        assert row["merge_evidence"] == "ambiguous branch spelling"
        assert entries() == before
        assert git(source, "rev-parse", "--verify", ref).stdout == resolved
    else:
        assert apply_local(repo, approval(selected(repo)))["status"] == "removed"
        _assert_ref_absent(repo, FEATURE_REF)
        assert entries() == {other: before[other]}


@pytest.mark.parametrize("alternate", ["direct", "symbolic", "independent"])
def test_s10_s11_containment_requires_the_effective_default(scenario, alternate):
    repo = scenario("branch")
    ref = FEATURE_REF
    old = git(repo, "rev-parse", "HEAD").stdout.strip()
    tip = commit_change(repo)
    git(repo, "branch", "-f", FEATURE, tip)
    git(repo, "pack-refs", "--all", "--prune")
    item = selected(repo)
    assert item["operation"] == "remove-branch" and item["merged"] and item["merge_evidence"]["default_tip"] == tip

    default = "refs/heads/main"
    other = "refs/heads/independent" if alternate == "independent" else "refs/heads/MAIN"
    if alternate == "symbolic":
        git(repo, "branch", "before", old)
        git(repo, "symbolic-ref", other, "refs/heads/before")
    else:
        git(repo, "update-ref", other, old)
    effective = git(repo, "rev-parse", "--verify", default).stdout.strip()
    listed = git(repo, "for-each-ref", "--format=%(objectname)", default).stdout.splitlines()
    if effective == old:
        assert git(repo, "merge-base", "--is-ancestor", tip, default, check=False).returncode == 1
        blocked = rejected(repo, approval(item))
        _assert_protected(blocked, "delivery")
        assert blocked["merged"] is None
        assert blocked["merge_evidence"] in (
            "ambiguous branch spelling",
            "branch lookup conflicts with inventory",
            "unexpected symbolic branch",
        )
        assert git(repo, "rev-parse", ref).stdout.strip() == tip
    else:
        assert effective == tip and tip in listed
        assert apply_local(repo, approval(selected(repo)))["status"] == "removed"
        _assert_ref_absent(repo, ref)
    assert git(repo, "rev-parse", other).stdout.strip() == old


@pytest.mark.parametrize("missing", [False, True])
@pytest.mark.parametrize(
    "reader",
    ["root", "branch", "chain", "private", "other-root", "alternate", "merge", "independent", "retained-branch"],
)
def test_s7_s8_keep_registration_used_from_another_checkout(repo, missing, reader):
    path, _ = workspace(repo)
    admin = Path(git(path, "rev-parse", "--absolute-git-dir").stdout.strip())
    if reader == "other-root":
        git(path, "update-ref", "ORIG_HEAD", "HEAD")
    viewer = repo
    if reader != "root":
        viewer = repo.parent / "viewer"
        git(repo, "worktree", "add", "-b", "viewer", "--no-track", str(viewer), "main")
    if missing:
        shutil.rmtree(path)
    before = selected(repo)
    assert before["operation"] == ("remove-registration" if missing else "remove-worktree")

    identifier = admin.name
    if reader == "alternate":
        identifier = identifier.upper()
        if not admin.with_name(identifier).exists():
            pytest.skip("requires equivalent administration directory spellings")
    if reader == "independent":
        identifier = Path(git(viewer, "rev-parse", "--absolute-git-dir").stdout.strip()).name
    target = f"worktrees/{identifier}/" + ("ORIG_HEAD" if reader == "other-root" else "HEAD")
    if reader == "retained-branch":
        target = "refs/heads/" + FEATURE
    if reader == "merge":
        git(viewer, "config", "branch.viewer.remote", ".")
        git(viewer, "config", "branch.viewer.merge", target)
        alias = target
    else:
        alias = "ORIG_HEAD" if reader == "root" else "refs/heads/current-feature"
        if reader == "private":
            alias = "refs/worktree/user"
        if reader == "chain":
            git(viewer, "symbolic-ref", "ORIG_HEAD", target)
            target = "ORIG_HEAD"
        git(viewer, "symbolic-ref", alias, target)
        assert git(viewer, "symbolic-ref", "--no-recurse", alias).stdout.strip() == target
    previous = git(viewer, "rev-parse", "--verify", alias).stdout
    if reader in {"independent", "retained-branch"}:
        assert apply_local(repo, approval(before))["status"] == "removed"
        _assert_absent(path, admin)
    else:
        _assert_protected(rejected(repo, approval(before)), "another ref uses this registration")
        assert admin.is_dir() and path.exists() != missing
    assert git(viewer, "rev-parse", "--verify", alias).stdout == previous


@pytest.mark.parametrize("variant", ["second", "worktree", "independent"])
def test_s7_preserve_all_configured_merge_sources(scenario, variant):
    repo = scenario("branch")
    source, ref = repo, FEATURE_REF
    other = repo.parent / "user"
    git(source, "worktree", "add", "--no-track", "-b", "dependent", str(other), ref)
    remote = "."
    tip = git(source, "rev-parse", ref).stdout
    if variant == "independent":
        independent = ref.removesuffix(FEATURE) + "keep"
        git(source, "update-ref", independent, tip.strip())
    packet = approval(selected(repo))
    if variant == "worktree":
        git(source, "config", "extensions.worktreeConfig", "true")
    options = ["--worktree"] if variant == "worktree" else []
    git(other, "config", *options, "branch.dependent.remote", remote)
    key = "branch.dependent.merge"
    second = "refs/heads/" + ("keep" if variant == "independent" else FEATURE)
    git(other, "config", *options, "--add", key, "refs/heads/main")
    git(other, "config", *options, "--add", key, second)
    assert git(other, "config", "--get-all", key).stdout.splitlines() == ["refs/heads/main", second]
    assert git(other, "for-each-ref", "--format=%(upstream)", "refs/heads/dependent").stdout.strip().endswith("/main")
    if variant == "independent":
        assert apply_local(repo, packet)["status"] == "removed"
        _assert_ref_absent(repo, FEATURE_REF)
        assert git(source, "rev-parse", independent).stdout == tip
    else:
        _assert_protected(rejected(repo, packet), "configured source")
        assert git(source, "rev-parse", ref).stdout == tip


@pytest.mark.parametrize(
    "location",
    [
        "records",
        "record",
        "lock",
        "checkout-parent",
        "git-worktrees",
        "default",
        "reader",
        "checkout",
        "marker",
        "independent",
    ],
)
def test_s14b_guard_workspace_metadata_and_lock_across_mounts(repo, monkeypatch, location):
    path, record = workspace(repo)
    lock = record.parent / "create.lock"
    admin = Path(git(path, "rev-parse", "--absolute-git-dir").stdout.strip())
    if location in {"records", "record", "lock", "independent"}:
        git(repo, "worktree", "remove", str(path))
        git(repo, "branch", "-d", FEATURE)
    if location == "lock":
        lock.touch()
    if location == "reader":
        other, _ = workspace(repo, OTHER)
        reader = Path(git(other, "rev-parse", "--absolute-git-dir").stdout.strip()) / "HEAD"
    else:
        reader = repo / ".git/HEAD"
    point = {
        "records": record.parent,
        "record": record,
        "lock": lock,
        "checkout-parent": path.parent,
        "git-worktrees": admin.parent,
        "default": repo / ".git/refs/heads/main",
        "reader": reader,
        "checkout": path,
        "marker": path / ".git",
        "independent": repo / "README.md",
    }[location]
    assert point.exists()
    monkeypatch.chdir(repo)
    context = runtime.Repository()
    (row,) = runtime.branch_inventory(context, FEATURE)
    assert row["operation"] == ("remove-worktree" if path.exists() else "remove-record")
    snapshot = record.read_bytes()
    monkeypatch.setattr(runtime, "mounts", lambda: {point})
    if location == "independent":
        assert runtime.apply(context, approval(row))["status"] == "removed"
        assert not record.exists()
        return
    read = runtime.read_control

    def guarded(file):
        assert not file.is_relative_to(point)
        return read(file)

    monkeypatch.setattr(runtime, "read_control", guarded)
    with pytest.raises(runtime.BlockedError, match="mount|observation changed"):
        runtime.apply(context, approval(row))
    assert record.read_bytes() == snapshot
    if location == "records":
        assert not lock.exists()
    if row["operation"] == "remove-worktree":
        assert admin.exists() and path.exists()


@pytest.mark.parametrize("location", ["checkout-parent", "marker", "git-worktrees", "admin", "gitdir", "commondir"])
def test_live_origin_rejects_mounted_git_identity_before_read(scenario, monkeypatch, location):
    repo = scenario("checkout")
    monkeypatch.chdir(repo)
    owner = runtime.Repository()
    path = owner.parent / FEATURE
    admin = runtime.git_pointer(path / ".git", "gitdir: ")
    assert runtime.live_origin(owner, path)
    point = {
        "checkout-parent": path.parent,
        "marker": path / ".git",
        "git-worktrees": admin.parent,
        "admin": admin,
        "gitdir": admin / "gitdir",
        "commondir": admin / "commondir",
    }[location]
    monkeypatch.setattr(runtime, "mounts", lambda: {point})
    read = runtime.read_control

    def guarded(file):
        assert not file.is_relative_to(point)
        return read(file)

    monkeypatch.setattr(runtime, "read_control", guarded)
    with pytest.raises(runtime.BlockedError, match="mount"):
        runtime.live_origin(owner, path)


@pytest.mark.parametrize("prefix", ["REFS", "ReFs", "independent"])
def test_s7_storage_alias_in_first_ref_component(scenario, prefix):
    repo = scenario("branch")
    source, ref = repo, FEATURE_REF
    tip = git(source, "rev-parse", ref).stdout.strip()
    reference = ref
    if prefix == "independent":
        reference = ref + "-other"
        git(source, "update-ref", reference, tip)
    alias = ("ReFs" if prefix == "independent" else prefix) + reference[4:]
    admin = source / ".git"
    if not (admin / alias).exists() or not (admin / alias).samefile(admin / reference):
        pytest.skip("requires a case-insensitive loose reference directory")
    packet = approval(selected(repo))
    git(source, "symbolic-ref", "ORIG_HEAD", alias)
    assert git(source, "symbolic-ref", "ORIG_HEAD").stdout.strip() == alias
    assert git(source, "rev-parse", "--verify", "ORIG_HEAD").stdout.strip() == tip
    if prefix == "independent":
        assert apply_local(repo, packet)["status"] == "removed"
        _assert_ref_absent(repo, FEATURE_REF)
    else:
        rejected(repo, packet)
        _assert_tip(source, ref, tip)
    assert git(source, "rev-parse", "--verify", "ORIG_HEAD").stdout.strip() == tip


@pytest.mark.parametrize(
    ("location", "hidden"),
    [
        ("branch", "admin"),
        ("branch", "refs"),
        ("branch", "private"),
        ("branch", "rebase"),
        ("worktree", "admin"),
        ("registration", "admin"),
        ("branch", "unrelated"),
    ],
)
def test_s7_s14b_portable_mount_over_surviving_reader(scenario, monkeypatch, location, hidden):
    if location in {"worktree", "registration"}:
        repo = scenario("plain")
        target, _ = workspace(repo)
        key = Path(git(target, "rev-parse", "--absolute-git-dir").stdout.strip()).name
        if location == "registration":
            target.rename(repo.parent / "vacated")
        source, ref = repo, f"worktrees/{key}/HEAD"
    else:
        repo = scenario("branch")
        source, ref = repo, FEATURE_REF
    common = source / ".git"
    viewer = repo.parent / "viewer"
    git(source, "worktree", "add", "--detach", str(viewer), "main")
    admin = Path(git(viewer, "rev-parse", "--absolute-git-dir").stdout.strip())
    monkeypatch.chdir(repo)
    context = runtime.Repository()
    action = runtime.apply
    (row,) = runtime.branch_inventory(context, FEATURE)
    packet = approval(row)

    # Hide the reader behind an intact replacement, leaving the target unchanged.
    saved = repo.parent / "original"
    visible = repo.parent / "visible"
    alias = {"refs": "refs/staging/keep", "private": "refs/worktree/keep"}.get(hidden, "ORIG_HEAD")
    point = {
        "admin": admin,
        "refs": common / "refs/staging",
        "private": admin / "refs/worktree",
        "rebase": admin / "rebase-merge",
        "unrelated": repo.parent / "other-volume",
    }[hidden]
    if hidden == "admin":
        shutil.copytree(admin, visible)
    else:
        visible.mkdir()
    if hidden == "rebase":
        point.mkdir()
        (point / "head-name").write_text(ref + "\n")
    elif hidden != "unrelated":
        git(viewer, "symbolic-ref", alias, ref)
        assert git(viewer, "rev-parse", "--verify", alias).stdout.strip() == row["tip"]
    if hidden != "unrelated":
        point.rename(saved)
    visible.rename(point)
    ismount = os.path.ismount
    monkeypatch.setattr(runtime, "mounts", set)
    monkeypatch.setattr(os.path, "ismount", lambda path: Path(path) == point or ismount(path))
    if hidden == "unrelated":
        assert action(context, packet)["status"] == "removed"
        _assert_ref_absent(repo, FEATURE_REF)
        return
    with pytest.raises(runtime.BlockedError, match="mount"):
        action(context, packet)
    point.rename(visible)
    saved.rename(point)
    watched = ref if hidden == "rebase" else alias
    assert git(viewer, "rev-parse", "--verify", watched).stdout.strip() == row["tip"]


@pytest.mark.parametrize("mount_table", [False, True])
@pytest.mark.parametrize("storage", ["heads", "other", "private"])
def test_s14b_redirected_tree_preserves_only_protected_inventory(repo, monkeypatch, storage, mount_table):
    checkout, record = workspace(repo)
    git(repo, "worktree", "remove", str(checkout))
    other, _ = workspace(repo, OTHER)
    monkeypatch.chdir(repo)
    context = runtime.Repository()
    (approved,) = runtime.branch_inventory(context, FEATURE)
    assert approved["operation"] == "remove-branch"
    admin = Path(git(other, "rev-parse", "--absolute-git-dir").stdout.strip())
    original = {
        "heads": context.common / "refs/heads",
        "other": context.common / "refs/auxiliary",
        "private": admin / "refs/worktree",
    }[storage]
    original.mkdir(exist_ok=True, parents=True)
    moved = repo.parent / "external"
    original.rename(moved)
    link(moved, original)
    tip = (context.common / "refs/heads" / FEATURE).read_bytes()
    saved = record.read_bytes()

    def reject(*args, **kwargs):
        pytest.fail("attempt to enumerate or use redirected references")

    monkeypatch.setattr(runtime, "mounts", (lambda: {repo.parent / "independent"}) if mount_table else set)
    monkeypatch.setattr(runtime, "references", reject)
    monkeypatch.setattr(runtime, "branch_facts", reject)
    response = runtime.inspect(context, {"scope": "all", "feature": FEATURE})
    assert response["cache"] == []
    (selected_row,) = response["branches"]
    assert selected_row["id"] == FEATURE
    rows = runtime.branch_inventory(context, None)
    assert {row["id"] for row in rows} == {FEATURE, OTHER}
    assert selected_row in rows
    for row in rows:
        assert row["operation"] is None and "snapshot" not in row and row["bytes"] is None
        assert "redirect" in row["reason"] and "incomplete" in row["reason"]
    with pytest.raises(runtime.BlockedError, match="changed"):
        runtime.apply(context, approval(approved))
    assert original.is_symlink() and record.read_bytes() == saved
    assert (context.common / "refs/heads" / FEATURE).read_bytes() == tip
    record.unlink()
    with pytest.raises(runtime.BlockedError, match="incomplete"):
        runtime.branch_inventory(context, FEATURE)


@pytest.mark.parametrize("location", ["live", "stale", "orig", "fetch", "branch"])
@pytest.mark.parametrize("preservation", ["unique", "retained", "lost-after-grant"])
def test_s7_s8_preserve_history_known_only_to_removed_metadata(scenario, location, preservation):
    if location == "branch":
        repo = scenario("branch")
        source, ref = repo, FEATURE_REF
        admin = source / ".git"
        tip = git(source, "rev-parse", ref).stdout.strip()
        side = git(source, "commit-tree", "HEAD^{tree}", "-p", "HEAD", "-m", "only log").stdout.strip()
        git(source, "update-ref", "--create-reflog", ref, side)
        git(source, "update-ref", ref, tip)
        marker = admin / "logs" / ref
    else:
        repo = scenario("plain")
        source = repo
        target, _ = workspace(repo)
        admin = Path(git(target, "rev-parse", "--absolute-git-dir").stdout.strip())
        if location in {"live", "stale"}:
            git(target, "checkout", "--detach")
            side = commit_change(target, "detached.txt")
            git(target, "checkout", FEATURE)
            marker = admin / "logs/HEAD"
            if location == "stale":
                shutil.rmtree(target)
        else:
            side = git(repo, "commit-tree", "HEAD^{tree}", "-p", "HEAD", "-m", "only pointer").stdout.strip()
            if location == "orig":
                marker = admin / "ORIG_HEAD"
                git(target, "update-ref", "ORIG_HEAD", side)
            else:
                marker = admin / "FETCH_HEAD"
                primary = git(repo, "rev-parse", "HEAD").stdout.strip()
                marker.write_text(f"{primary}\t\tmain\n{side}\tnot-for-merge\tprevious\n")
    original = marker.read_bytes()
    assert side.encode() in original
    assert not git(source, "for-each-ref", "--contains=" + side, "--format=%(refname)").stdout.strip()
    if preservation != "unique":
        # A surviving branch need only contain this commit, not point to it.
        successor = git(source, "commit-tree", "HEAD^{tree}", "-p", side, "-m", "retained").stdout.strip()
        git(source, "branch", "saved", successor)
        packet = approval(selected(repo))
        if preservation == "retained":
            assert apply_local(repo, packet)["status"] == "removed"
            assert git(source, "merge-base", "--is-ancestor", side, "saved").returncode == 0
            if location == "branch":
                _assert_ref_absent(repo, FEATURE_REF)
            else:
                _assert_absent(target, admin)
            assert not marker.exists()
            return
        git(source, "update-ref", "-d", "refs/heads/saved", successor)
        row = rejected(repo, packet)
    else:
        row = selected(repo)
    assert not row["operation"] and not row.get("snapshot")
    error = row["reason"]
    assert side in error and marker.read_bytes() == original


@pytest.mark.parametrize("state", ["malformed", "old-column", "missing-object"])
def test_recovery_log_validation_and_scope(scenario, state):
    repo = scenario("branch")
    tip = _read_tip(repo, FEATURE_REF)
    log = repo / ".git/logs" / FEATURE_REF
    side = git(repo, "commit-tree", "HEAD^{tree}", "-p", "HEAD", "-m", "previous").stdout.strip()
    previous = "f" * len(tip) if state == "missing-object" else side
    line = b"unknown\n" if state == "malformed" else f"{previous} {tip} User <a@a> 1234567890 +0000\treset\n".encode()
    log.write_bytes(line)
    row = selected(repo)
    _assert_protected(row, "history")
    if state == "old-column":
        assert side in row["reason"] and row["recovery"] == [side]
    _assert_tip(repo, FEATURE_REF, tip)
    assert log.read_bytes() == line


def test_auto_merge_must_match_the_delivered_worktree_tree(scenario):
    repo = scenario("checkout")
    path = Path(str(repo) + "-codexspec-worktrees") / FEATURE
    marker = runtime.git_pointer(path / ".git", "gitdir: ") / "AUTO_MERGE"
    current, older = git(repo, "rev-parse", "HEAD^{tree}", "HEAD~1^{tree}").stdout.splitlines()
    marker.write_bytes((current + "\n").encode("ascii"))
    original = selected(repo)
    assert original["operation"] == "remove-worktree"
    marker.write_bytes((older + "\n").encode("ascii"))
    _assert_protected(rejected(repo, approval(original)), "merge tree")
    assert marker.read_text().strip() == older and path.exists()


def test_stale_grant_from_replaced_repository(scenario):
    repo = scenario("branch")
    original = selected(repo)
    saved = repo.rename(repo.parent / "original")
    shutil.copytree(saved, repo)
    assert rejected(repo, approval(original))["snapshot"] != original["snapshot"]
    for location in (saved, repo):
        _assert_tip(location, FEATURE_REF, original["tip"])


def add_reader(source):
    viewer = source.parent / "viewer"
    git(source, "worktree", "add", "--no-track", "-b", "reader", str(viewer), "main")
    git(source, "config", "extensions.worktreeConfig", "true")
    return viewer


def test_s7_s8_branch_dependency_reads_are_scoped_to_one_inventory(repo, monkeypatch):
    from collections import Counter

    inactive_workspaces(repo, [FEATURE, OTHER, OTHER + "-old"], retired=[OTHER + "-old"])
    reader = add_reader(repo)
    admin = Path(git(reader, "rev-parse", "--absolute-git-dir").stdout.strip())
    monkeypatch.chdir(repo)
    current = runtime.Repository()
    run = runtime.git
    listings = Counter()

    def count(cwd, *args, **options):
        if args[:2] == ("--git-dir=.", "for-each-ref"):
            listings[cwd] += 1
        return run(cwd, *args, **options)

    monkeypatch.setattr(runtime, "git", count)
    rows = runtime.branch_inventory(current, None)
    assert [row["operation"] for row in rows] == ["remove-branch", "remove-branch", "remove-record"]
    assert listings == {current.common: 1, admin: 1}
    listings.clear()
    (candidate,) = runtime.branch_inventory(current, FEATURE)
    assert candidate == rows[0] and listings == {current.common: 1, admin: 1}
    git(reader, "symbolic-ref", "ORIG_HEAD", "refs/heads/" + FEATURE)
    with pytest.raises(runtime.BlockedError, match="changed"):
        runtime.apply(current, approval(candidate))
    assert listings == {current.common: 2, admin: 2}
    assert git(reader, "rev-parse", "--verify", "ORIG_HEAD").stdout.strip() == candidate["tip"]


@pytest.mark.parametrize("count", [1, 4, 8])
@pytest.mark.parametrize("failure", [None, PermissionError, runtime.BlockedError])
def test_reader_results_and_failures_are_shared_for_one_inventory(count, failure):
    calls = []

    def observe():
        calls.append(True)
        if failure:
            raise failure("unavailable")
        return "observed"

    read = runtime.dependency_reader(observe)
    for i in range(count):
        if failure:
            with pytest.raises(failure if i == 0 else runtime.BlockedError):
                read()
        else:
            assert read() == "observed"
    assert len(calls) == 1
    failure = None
    assert runtime.dependency_reader(observe)() == "observed"
    assert len(calls) == 2


@pytest.mark.parametrize("count", [1, 4, 8])
def test_bisect_and_rebase_claims_are_scoped_to_one_inventory(tmp_path, count):
    common = tmp_path.resolve()
    names = [f"{FEATURE}-{i}" for i in range(count)]
    marker = common / "BISECT_START"
    marker.write_text(names[0] + "\n", encoding="utf-8")
    readers = runtime.GitReaders(common, common)
    for index, name in enumerate(names):
        ref = "refs/heads/" + name
        if index == 0:
            with pytest.raises(runtime.BlockedError, match="in use by Git"):
                runtime.check_in_progress(common, ref, readers)
        else:
            runtime.check_in_progress(common, ref, readers)
    marker.unlink()
    claim = common / "rebase-merge/update-refs"
    claim.parent.mkdir()
    claim.write_text("refs/heads/" + names[-1] + "\n", encoding="utf-8")
    fresh = runtime.GitReaders(common, common)
    with pytest.raises(runtime.BlockedError, match="in use by rebase"):
        runtime.check_in_progress(common, "refs/heads/" + names[-1], fresh)
    with pytest.raises(runtime.BlockedError, match="in use by Git"):
        runtime.check_in_progress(common, "refs/heads/" + names[0], readers)


@pytest.mark.parametrize("kind", ["checkout", "branch", "record"])
def test_s7_s8_in_progress_readers_are_shared_and_renewed(repo, monkeypatch, kind):
    count = 4

    names = [FEATURE + "-" + str(i) for i in range(count)]
    if kind == "checkout":
        for name in names:
            workspace(repo, name)
    else:
        inactive_workspaces(repo, names, retired=names if kind == "record" else [])
    viewer = add_reader(repo)
    admin = Path(git(viewer, "rev-parse", "--absolute-git-dir").stdout.strip())
    monkeypatch.chdir(repo)
    current = runtime.Repository()
    original = runtime.git_admins
    calls = []

    def observe(common):
        calls.append(common)
        yield from original(common)

    monkeypatch.setattr(runtime, "git_admins", observe)
    unknown = repo.parent / "unverified"
    os.link(admin / "commondir", unknown)
    marker = current.common / "BISECT_START"
    marker.write_text(names[0] + "\n")
    blocked = runtime.branch_inventory(current, None)
    assert len(blocked) == count and not any(row["operation"] for row in blocked)
    assert blocked[0]["reason"] == "branch in use by Git"
    assert all(row["reason"] == "unsafe control file" for row in blocked[1:])
    failed_reads = len(calls)
    unknown.unlink()
    marker.unlink()
    calls.clear()
    fresh = runtime.branch_inventory(current, None)
    assert len(fresh) == count and all(row["operation"] for row in fresh)
    ordinary_reads = len(calls)
    claim = admin / "rebase-merge/update-refs"
    claim.parent.mkdir()
    claim.write_text("refs/heads/" + names[0] + "\n")
    item = fresh[0]
    assert item["id"] == names[0]
    record = current.common / "codexspec-workspaces" / (names[0] + ".json")
    saved = record.read_bytes()
    with pytest.raises(runtime.BlockedError, match="changed"):
        runtime.apply(current, approval(item))
    assert record.read_bytes() == saved
    if kind != "record":
        _assert_tip(repo, "refs/heads/" + names[0], item["tip"])
    if kind == "checkout":
        assert (Path(item["path"]) / ".git").is_file()
    assert len(calls) > ordinary_reads
    assert claim.read_text() == "refs/heads/" + names[0] + "\n"
    assert failed_reads == 1 and ordinary_reads == 2


@pytest.mark.parametrize("provider", ["remotes", "branches"])
@pytest.mark.parametrize("replacement", ["hardlink", "symlink", "mount", "directory"])
def test_s7_s8_protect_unverifiable_file_remote_inputs(scenario, monkeypatch, provider, replacement):
    repo = scenario("branch")
    ref = FEATURE_REF
    item = selected(repo)
    assert item["operation"] == "remove-branch" and item["snapshot"]
    record = repo / ".git" / provider / "exchange"
    record.parent.mkdir(exist_ok=True)
    record.write_bytes(b"URL: https://example.invalid/remote\n")
    saved = record.read_bytes()
    other = repo.parent / "elsewhere"
    if replacement == "hardlink":
        os.link(record, other)
    elif replacement == "symlink":
        record.rename(other)
        link(other, record)
    else:
        point = record if replacement == "mount" else record.parent
        monkeypatch.setattr(runtime, "mounts", lambda: {point})
    monkeypatch.chdir(repo)
    owner = runtime.Repository()
    expected = {
        "hardlink": "observation changed",
        "symlink": "redirected tree",
        "mount": "mount",
        "directory": "mount",
    }[replacement]
    with pytest.raises(runtime.BlockedError, match=expected):
        runtime.apply(owner, approval(item))
    assert record.read_bytes() == saved
    _assert_tip(repo, ref, item["tip"])


@pytest.mark.parametrize("count", [1, 4, 8])
@pytest.mark.parametrize("layout", ["ordinary", "missing", "mixed"])
def test_registration_pointer_index_preserves_each_match(tmp_path, count, layout):
    common = tmp_path.resolve() / "metadata"
    expected = {}
    for i in range(count):
        admin = common / "worktrees" / str(i)
        admin.mkdir(parents=True)
        checkout = tmp_path.resolve() / str(i)
        marker = checkout / ".git"
        if layout == "ordinary" or layout == "mixed" and i % 2 == 0:
            checkout.mkdir()
            marker.write_text(f"gitdir: {admin}\n", encoding="utf-8")
        (admin / "gitdir").write_text(f"{marker}\n", encoding="utf-8")
        expected[marker] = [admin]
    readers = runtime.GitReaders(common, tmp_path)
    observed = readers.registrations()
    assert observed == expected
    duplicate = common / "worktrees/duplicate"
    duplicate.mkdir()
    (duplicate / "gitdir").write_text(f"{marker}\n", encoding="utf-8")
    assert readers.registrations() is observed
    fresh = runtime.GitReaders(common, tmp_path).registrations()
    assert len(fresh) == count and set(fresh[marker]) == {admin, duplicate}


@pytest.mark.parametrize("layout,count", [("ordinary", 1), ("mixed", 4), ("missing", 2)])
def test_s7_s8_registration_lookup_cost_and_renewal(repo, monkeypatch, count, layout):
    from collections import Counter

    names = [f"{FEATURE}-{i}" for i in range(count)]
    paths = [workspace(repo, name)[0] for name in names]
    root = repo / ".git/worktrees"
    pointers = [Path(git(path, "rev-parse", "--absolute-git-dir").stdout.strip()) / "gitdir" for path in paths]
    for i, path in enumerate(paths):
        if layout == "missing" or layout == "mixed" and i % 2:
            shutil.rmtree(path)
    monkeypatch.chdir(repo)
    owner = runtime.Repository()
    observed = Counter()
    resolves = Counter()
    original = runtime.git_pointer
    resolve = Path.resolve
    uses = runtime.registrations_using
    reading = False
    fail = False

    def pointer(path, *args, **kwargs):
        if path.name == "gitdir" and path.parent.parent == root:
            observed[path] += 1
            if fail and path == pointers[0]:
                raise PermissionError("unavailable pointer")
        return original(path, *args, **kwargs)

    def identify(path, *args, **kwargs):
        if reading:
            resolves[path] += 1
        return resolve(path, *args, **kwargs)

    def check(*args, **kwargs):
        nonlocal reading
        reading = True
        try:
            return uses(*args, **kwargs)
        finally:
            reading = False

    monkeypatch.setattr(runtime, "git_pointer", pointer)
    monkeypatch.setattr(Path, "resolve", identify)
    monkeypatch.setattr(runtime, "registrations_using", check)

    def read(name=None):
        observed.clear()
        resolves.clear()
        rows = runtime.branch_inventory(owner, name)
        return rows, observed.copy(), resolves.copy()

    expected = {
        name: "remove-worktree" if path.is_dir() else "remove-registration"
        for name, path in zip(names, paths, strict=True)
    }
    first, checks, locations = read()
    assert len(first) == count
    assert {row["id"]: row["operation"] for row in first} == expected
    assert checks == Counter(pointers)
    assert locations and max(locations.values()) == 1
    assert read() == (first, checks, locations)
    scoped, individual, targets = read(names[0])
    assert individual == checks and max(targets.values()) == 1
    original_row = next(row for row in first if row["id"] == names[0])
    assert scoped == [original_row]

    marker = pointers[0]
    duplicate = root / "additional"
    # A marker alone is an incomplete registration. Keep the rest of the admin
    # directory valid so the ambiguity, and unaffected siblings, are observable.
    shutil.copytree(marker.parent, duplicate)
    assert (duplicate / "gitdir").read_bytes() == marker.read_bytes()
    assert runtime.git_pointer(duplicate / "commondir") == owner.common
    duplicates, _, _ = read()
    rows = {row["id"]: row for row in duplicates}
    assert len(duplicates) == count and set(rows) == set(expected)
    assert rows[names[0]]["operation"] is None and rows[names[0]]["reason"] == "ambiguous Git registration"
    assert all(rows[name]["operation"] == expected[name] for name in names[1:])
    shutil.rmtree(duplicate)

    # After removing the duplicate, a fresh read must reach the pointer.
    # A separate access failure blocks every target for exactly one inventory.
    fail = True
    blocked, failed, _ = read()
    assert len(blocked) == count and {row["id"] for row in blocked} == set(names)
    assert all(row["operation"] is None and row["reason"] == "unsafe or unreadable state" for row in blocked)
    assert failed[pointers[0]] == 1
    fail = False
    assert read() == (first, checks, locations)

    marker.write_text(str(repo.parent / "different" / ".git") + "\n")
    with pytest.raises(runtime.BlockedError, match="changed"):
        runtime.apply(owner, approval(scoped[0]))
    assert marker.exists()


def test_s7_s8_incomplete_registration_blocks_the_inventory(repo, monkeypatch):
    path, _ = workspace(repo)
    peer, _ = workspace(repo, OTHER)
    monkeypatch.chdir(repo)
    owner = runtime.Repository()
    duplicate = owner.common / "worktrees" / "additional"
    duplicate.mkdir()
    (duplicate / "gitdir").write_text(str(path / ".git") + "\n")
    assert not (duplicate / "commondir").exists()
    with pytest.raises(runtime.BlockedError, match="missing path"):
        list(runtime.git_admins(owner.common))
    (untouched,) = runtime.branch_inventory(owner, OTHER)
    assert untouched["operation"] is None and untouched["reason"] == "missing path"
    assert peer.is_dir() and path.is_dir()


@pytest.mark.parametrize("state", ["staged", "committed", "sibling"])
def test_s7_enclosing_worktree_index(repo, state):
    target, _ = workspace(repo)
    grant = approval(selected(repo))
    owner = target.parent
    git(owner, "init")
    file = target / "README.md"
    if state == "sibling":
        file = owner / "unrelated"
        file.write_bytes(b"other")
    oid = git(owner, "hash-object", "-w", str(file)).stdout.strip()
    git(owner, "update-index", "--add", "--cacheinfo", f"100644,{oid},{file.relative_to(owner).as_posix()}")
    if state == "committed":
        git(owner, "-c", "user.name=Test", "-c", "user.email=test@example.invalid", "commit", "-m", "outer")
        git(owner, "rm", "--cached", "--", file.relative_to(owner).as_posix())
    index = owner / ".git/index"
    before = index.read_bytes()
    if state == "sibling":
        admin = Path(git(target, "rev-parse", "--absolute-git-dir").stdout.strip())
        assert apply_local(repo, grant)["status"] == "removed"
        _assert_absent(target, admin)
    else:
        _assert_protected(rejected(repo, grant), "tracked by enclosing checkout")
    assert index.read_bytes() == before and file.exists()


@pytest.mark.parametrize("inside", [True, False])
def test_s7_gitfile_address(repo, inside):
    target, _ = workspace(repo)
    viewer = add_reader(repo)
    commit_change(target, "publisher.git", f"gitdir: {repo / '.git'}\n")
    git(repo, "merge", "--ff-only", FEATURE)
    address = target / "publisher.git"
    if not inside:
        address = viewer / "other.git"
        address.write_bytes((target / "publisher.git").read_bytes())
    grant = approval(selected(repo))
    git(viewer, "config", "--worktree", "remote.alias.url", str(address))
    before = git(repo, f"--git-dir={address}", "rev-parse", "main").stdout
    if inside:
        _assert_protected(rejected(repo, grant), "another checkout uses this Git address")
    else:
        admin = Path(git(target, "rev-parse", "--absolute-git-dir").stdout.strip())
        fresh = rejected(repo, grant)
        assert any("address" in check["reason"] for check in fresh["dependency_checks"])
        packet = approval(fresh, dependency_evidence=_assess(fresh, "The gitfile addresses the main checkout."))
        assert apply_local(repo, packet)["status"] == "removed"
        _assert_absent(target, admin)
    assert git(repo, f"--git-dir={address}", "rev-parse", "main").stdout == before


def test_s7_mixed_inventory_shares_admin_observations(repo, monkeypatch):
    target, _ = workspace(repo)
    workspace(repo, OTHER)
    name = "2026-1214-0053cd-branch"
    git(repo, "switch", "-c", name)
    commit_change(repo, f".codexspec/specs/{name}/requirements.md")
    git(repo, "switch", "main")
    git(repo, "merge", "--ff-only", name)
    monkeypatch.chdir(repo)
    with (
        patch.object(runtime, "ref_rows", wraps=runtime.ref_rows) as rows,
        patch.object(runtime, "configured_inputs", wraps=runtime.configured_inputs) as config,
    ):
        items = runtime.branch_inventory(runtime.Repository(), None)
        assert len(items) == 3 and all(item["operation"] for item in items)
        assert len([call for call in rows.call_args_list if call.kwargs.get("git_dir")]) == config.call_count == 3
    git(repo, "remote", "add", "feature", str(target))
    _assert_protected(selected(repo), "another ref uses this registration")


@pytest.mark.parametrize(
    "expression",
    [
        "@{-1}",
        "@{-2}",
        "@{-01}",
        "@{-1}~0",
        "@{-1}@{push}~0",
        "HEAD@{0}",
        "pending@{u}",
        "@{PUSH}",
        "reader@{push}",
        "pending@{upstream}",
        "worktrees/viewer/HEAD~0",
        FEATURE_REF + "^",
        FEATURE + "~1",
        "refs/heads/*",
        "refs/tags/v1^{commit}",
    ],
)
def test_g2_push_expressions_require_a_checkout_decision(expression):
    inputs = runtime.GitInputs()
    inputs.mapping("push", "+" + expression + ":refs/heads/export")
    assert any("push" in reason for reason in inputs.questions)


@pytest.mark.parametrize("source", [FEATURE_REF, FEATURE, "heads/" + FEATURE, "worktrees/viewer/HEAD"])
@pytest.mark.parametrize("kind", ["push", "fetch"])
def test_g1_exact_sources_are_direct_without_interpreting_the_destination(source, kind):
    inputs = runtime.GitInputs()
    inputs.mapping(kind, "+" + source + ":refs/remotes/alias/target")
    assert inputs.direct == {source}
    assert not inputs.questions


@pytest.mark.parametrize(
    "mapping",
    ["+refs/heads/src-*:refs/heads/*", "src:refs/heads/one", "refs/tags/*:refs/tags/*", "^refs/heads/topic"],
)
def test_g2_nonstandard_fetch_mappings_are_visible(mapping):
    inputs = runtime.GitInputs()
    inputs.mapping("fetch", mapping)
    assert any("fetch" in reason for reason in inputs.questions)


@pytest.mark.parametrize(
    "url", ["https://example.invalid/team/repo", "ssh://host/path", "git@host:path", "git://host/path"]
)
def test_g1_unrelated_hosts_need_no_resolution(url):
    assert runtime.transport_path(url) is None


@pytest.mark.parametrize("kind", ["remotes", "branches"])
def test_g2_file_definition_flags_checkout_without_parsing(tmp_path, kind):
    admin = tmp_path.resolve()
    definition = admin / kind / "exchange"
    definition.parent.mkdir()
    definition.write_bytes(b"first")
    first = runtime.remote_files(admin)
    assert first[0][0] == f"{kind}/exchange"
    definition.write_bytes(b"other")
    assert first and first != runtime.remote_files(admin)


@pytest.mark.parametrize("directive", ["branch.reader.remote", "branch.reader.pushremote", "remote.pushdefault"])
@pytest.mark.parametrize("address", ["checkout", "gitfile", "admin", "relative", "rewrite", "other"])
def test_g2_direct_address_and_rewrite_detection(tmp_path, directive, address):
    base = tmp_path.resolve()
    target = base / "checkout"
    path = {"gitfile": target / ".git", "admin": base / "admin", "other": base / "other"}.get(address, target)
    value = {"relative": "../checkout", "rewrite": "alias"}.get(address, str(path))
    inputs = runtime.GitInputs()
    inputs.configure(base / "reader", {directive: [value]}, {}, {target, base / "admin", target / ".git"})
    if address in {"other", "rewrite"}:
        assert inputs.questions
    else:
        assert path in inputs.addresses


@pytest.mark.parametrize("directive", ["branch.reader.remote", "branch.reader.pushremote", "remote.pushdefault"])
@pytest.mark.parametrize("rule", ["insteadof", "pushinsteadof"])
def test_g2_only_applicable_rewrites_defer_anonymous_addresses(tmp_path, directive, rule):
    target = tmp_path.resolve() / "checkout"
    config = {directive: ["../checkout"], f"url.primary.{rule}": ["alias", "../check"]}
    inputs = runtime.GitInputs()
    inputs.configure(target.parent / "viewer", config, {}, {target})
    direct_fetch = directive == "branch.reader.remote" and rule == "pushinsteadof"
    assert (target in inputs.addresses) == direct_fetch
    assert inputs.questions


def test_g2_unreadable_reader_is_protected_and_retried_in_next_inventory(scenario, monkeypatch):
    repo = scenario("branch", reader=True)
    git(repo, "branch", OTHER)
    monkeypatch.chdir(repo)
    original = runtime.configured_inputs
    calls = []
    viewer = repo.parent / "viewer"
    admin = runtime.git_pointer(viewer / ".git", "gitdir: ")

    def unknown(*args, **kwargs):
        if admin in args:
            calls.append(True)
            raise OSError("unreadable")
        return original(*args, **kwargs)

    with monkeypatch.context() as patcher:
        patcher.setattr(runtime, "configured_inputs", unknown)
        rows = runtime.branch_inventory(runtime.Repository(), None)
    assert len(calls) == 1 and len(rows) == 2
    for row in rows:
        _assert_protected(row, "unreadable", "unverified")
    assert all(row["operation"] for row in runtime.branch_inventory(runtime.Repository(), None))


def _assess(row, note="Verified the offline Git inputs in each named checkout are unrelated."):
    return {entry["id"]: note for entry in row["dependency_checks"]}


def test_g1_ordinary_origin_needs_no_extra_assessment(checkout_reader, monkeypatch):
    repo, checkout, viewer = checkout_reader
    git(repo, "remote", "add", "origin", "https://example.invalid/secret-url")
    git(repo, "config", "branch.main.remote", "origin")
    git(repo, "config", "branch.main.merge", "refs/heads/main")
    run = runtime.git

    def offline(cwd, *args, **kwargs):
        assert not {"fetch", "pull", "push", "ls-remote"}.intersection(args)
        assert "secret-url" not in str(args)
        return run(cwd, *args, **kwargs)

    monkeypatch.setattr(runtime, "git", offline)
    monkeypatch.chdir(repo)
    row = runtime.branch_inventory(runtime.Repository(), FEATURE)[0]
    assert row["operation"] == "remove-worktree" and "dependency_checks" not in row
    assert "secret-url" not in json.dumps(row)
    assert runtime.apply(runtime.Repository(), approval(row))["status"] == "removed"
    _assert_absent(checkout)
    assert viewer.is_dir()


@pytest.mark.parametrize("kind", ["fetch", "push", "merge", "second-merge"])
def test_g1_direct_source_survives_late_configuration(scenario, kind):
    repo = scenario("branch", reader=True)
    viewer = repo.parent / "viewer"
    grant = approval(selected(repo))
    if kind in {"fetch", "push"}:
        git(viewer, "config", "--worktree", "remote.local.url", str(repo))
        git(viewer, "config", "--worktree", f"remote.local.{kind}", "+" + FEATURE_REF + ":refs/archive/input")
    else:
        git(viewer, "config", "--worktree", "branch.reader.remote", str(repo))
        if kind == "second-merge":
            git(viewer, "config", "--worktree", "branch.reader.merge", "refs/heads/main")
        git(viewer, "config", "--worktree", "--add", "branch.reader.merge", FEATURE)
    grant["dependency_evidence"] = {"0" * 64: "No dependencies."}
    _assert_protected(rejected(repo, grant), "configured", DEPENDENCY)
    _assert_tip(repo, FEATURE_REF, _read_tip(repo, "refs/heads/main"))


@pytest.mark.parametrize("address", ["checkout", "gitfile", "admin", "missing", "rewrite", "push", "registration"])
def test_g1_native_git_reader_locations(checkout_reader, address):
    repo, checkout, viewer = checkout_reader
    admin = runtime.git_pointer(checkout / ".git", "gitdir: ")
    if address == "missing":
        checkout.rename(repo.parent / "moved")
    initial = selected(repo)
    assert initial["operation"] == ("remove-registration" if address == "missing" else "remove-worktree")
    endpoint = {
        "gitfile": (checkout / ".git").as_uri(),
        "admin": str(admin),
        "missing": str(admin),
        "registration": "ssh://example.invalid/project",
    }.get(address, str(checkout))
    if address == "rewrite":
        git(viewer, "config", "--worktree", f"url.{endpoint}.insteadOf", "project-alias")
        endpoint = "project-alias"
    if address == "push":
        git(viewer, "config", "--worktree", "remote.export.url", "https://example.invalid/source")
        git(viewer, "config", "--worktree", "--add", "remote.export.pushurl", "https://example.invalid/first")
        git(viewer, "config", "--worktree", "--add", "remote.export.pushurl", endpoint)
    else:
        git(viewer, "config", "--worktree", "remote.export.url", endpoint)
    if address == "registration":
        git(viewer, "config", "--worktree", "remote.export.push", f"worktrees/{admin.name}/HEAD:refs/heads/target")
    row = rejected(repo, approval(initial))
    _assert_protected(row, "uses this registration", "uses this Git address")
    assert admin.is_dir()


def test_g2_g3_anonymous_address_rewritten_to_primary(checkout_reader):
    repo, checkout, viewer = checkout_reader
    address = checkout.as_posix()
    git(viewer, "config", "--worktree", "branch.reader.remote", address)
    git(viewer, "config", "--worktree", f"url.{repo.as_posix()}.insteadOf", "unrelated")
    _assert_protected(selected(repo), "uses this registration")

    git(viewer, "config", "--worktree", f"url.{repo.as_posix()}.insteadOf", address)
    assert Path(git(viewer, "ls-remote", "--get-url", "--", address).stdout.strip()) == repo
    row = selected(repo)
    assert row["operation"] == "remove-worktree"
    (check,) = row["dependency_checks"]
    assert Path(check["checkout"]) == viewer and "address" in check["reason"]
    with pytest.raises(runtime.BlockedError, match="dependency"):
        apply_local(repo, approval(row))
    evidence = _assess(row, "Offline Git resolution in the reader checkout identifies the surviving primary.")
    assert apply_local(repo, approval(row, dependency_evidence=evidence))["status"] == "removed"
    _assert_absent(checkout)
    assert repo.is_dir() and viewer.is_dir()


@pytest.mark.parametrize("action", ["worktree", "registration", "branch", "record"])
def test_g2_g3_file_based_readers_require_exact_evidence(scenario, action):
    repo = scenario("checkout" if action in {"worktree", "registration"} else "branch", reader=True)
    checkout = Path(str(repo) + "-codexspec-worktrees") / FEATURE
    if action == "registration":
        shutil.rmtree(checkout)
    if action == "record":
        git(repo, "branch", "-d", FEATURE)
    definition = repo / ".git/remotes/exchange"
    definition.parent.mkdir(exist_ok=True)
    definition.write_bytes(b"URL: https://example.invalid/first\nPull: refs/heads/main:refs/archive/main\n")
    row = selected(repo)
    assert row["operation"] == "remove-" + action
    viewer = repo.parent / "viewer"
    checks = row["dependency_checks"]
    assert {Path(check["checkout"]) for check in checks} == {repo, viewer}
    assert all("file" in check["reason"] for check in checks)
    assert len(_assess(row)) == len(checks) == 2
    assert "example.invalid" not in json.dumps(row)
    with pytest.raises(runtime.BlockedError, match="dependency"):
        apply_local(repo, approval(row))
    definition.write_bytes(b"URL: https://example.invalid/second\nPull: refs/heads/main:refs/archive/main\n")
    fresh = rejected(repo, approval(row, dependency_evidence=_assess(row)))
    assert not _assess(fresh).keys() & _assess(row).keys()
    with pytest.raises(runtime.BlockedError, match="dependency"):
        apply_local(repo, approval(fresh, dependency_evidence=_assess(row)))
    assert apply_local(repo, approval(fresh, dependency_evidence=_assess(fresh)))["status"] == "removed"
    assert definition.is_file() and viewer.is_dir()


def test_g2_g3_checkout_history_changes_without_changed_configuration(scenario):
    repo = scenario("branch", reader=True)
    viewer = repo.parent / "viewer"
    admin = runtime.git_pointer(viewer / ".git", "gitdir: ")
    git(viewer, "config", "--worktree", "remote.export.url", "https://example.invalid/repo")
    git(viewer, "config", "--worktree", "remote.export.push", "@{-1}~0:refs/heads/export")
    git(viewer, "switch", "main", "--ignore-other-worktrees")
    git(viewer, "switch", "reader")
    before = selected(repo)
    (check,) = before["dependency_checks"]
    assert "push" in check["reason"] and Path(check["checkout"]) == viewer and Path(check["git_dir"]) == admin
    assert git(viewer, "rev-parse", "--symbolic-full-name", "@{-1}").stdout.strip() == "refs/heads/main"
    git(viewer, "switch", FEATURE)
    git(viewer, "switch", "reader")
    assert git(viewer, "rev-parse", "--symbolic-full-name", "@{-1}").stdout.strip() == FEATURE_REF
    latest = rejected(repo, approval(before, dependency_evidence=_assess(before)))
    assert latest["dependency_checks"] != before["dependency_checks"]
    _assert_tip(repo, FEATURE_REF, latest["tip"])


def test_g3_evidence_cannot_cross_features_or_warn_for_independent_remote(scenario):
    repo = scenario("branch", reader=True)
    viewer = repo.parent / "viewer"
    git(repo, "branch", OTHER)
    git(viewer, "config", "--worktree", "remote.export.url", "git@example.invalid:company/project")
    assert "dependency_checks" not in selected(repo)
    git(viewer, "config", "--worktree", "remote.export.fetch", "+refs/heads/source-*:refs/heads/*")
    rows = inspect(repo, scope="branches")
    first, second = (next(row for row in rows if row["id"] == name) for name in (FEATURE, OTHER))
    assert all("fetch" in check["reason"] for check in first["dependency_checks"])
    assert not _assess(first).keys() & _assess(second).keys()
    with pytest.raises(runtime.BlockedError, match="dependency"):
        apply_local(repo, approval(first, dependency_evidence=_assess(second)))
    _assert_tip(repo, FEATURE_REF, first["tip"])


@pytest.mark.parametrize(
    "invalid",
    [
        None,
        False,
        [],
        {},
        {"one": "ok"},
        {"one": "ok", "two": True},
        {"one": "ok", "two": "  "},
        {"one": "ok", "two": "ok", "more": "ok"},
    ],
)
def test_g3_partial_or_extra_evidence_is_not_independence(invalid):
    item = {"dependency_checks": [{"id": "one"}, {"id": "two"}]}
    with pytest.raises(runtime.BlockedError, match="dependency"):
        runtime.check_dependencies(item, {"dependency_evidence": invalid})
    runtime.check_dependencies(item, {"dependency_evidence": {"one": "ok", "two": "ok"}})
    with pytest.raises(runtime.BlockedError, match="dependency"):
        runtime.check_dependencies({}, {"dependency_evidence": invalid})


@pytest.mark.parametrize("source", ["named", "rewrite", "push", "file", "suffix"])
def test_g3_changed_local_gitfile_needs_fresh_checkout_evidence(checkout_reader, source):
    repo, checkout, viewer = checkout_reader
    pointer = viewer / "publisher.git"
    pointer.write_bytes(f"gitdir: {repo / '.git'}\n".encode())
    if source in {"named", "suffix"}:
        url = pointer.with_suffix("") if source == "suffix" else pointer
        git(viewer, "config", "--worktree", "remote.from-viewer.url", str(url))
    elif source in {"rewrite", "push"}:
        rule, key = ("pushInsteadOf", "pushRemote") if source == "push" else ("insteadOf", "remote")
        git(viewer, "config", "--worktree", f"url.{pointer}.{rule}", "publisher")
        git(viewer, "config", "--worktree", f"branch.reader.{key}", "publisher")
    else:
        definition = repo / ".git/remotes/exchange"
        definition.parent.mkdir(exist_ok=True)
        definition.write_text(f"URL: {pointer}\n")
    original = selected(repo)
    assert _assess(original)
    assert Path(git(viewer, "rev-parse", "--resolve-git-dir", str(pointer)).stdout.strip()) == repo / ".git"
    admin = runtime.git_pointer(checkout / ".git", "gitdir: ")
    pointer.write_bytes(f"gitdir: {admin}\n".encode())
    assert Path(git(viewer, "rev-parse", "--resolve-git-dir", str(pointer)).stdout.strip()) == admin
    fresh = selected(repo)
    assert fresh.get("snapshot") != original["snapshot"]
    assert all(check["id"] not in _assess(original) for check in fresh.get("dependency_checks", []))
    rejected(repo, approval(original, dependency_evidence=_assess(original)))
    assert admin.is_dir() and checkout.is_dir()


@pytest.mark.parametrize("failure", ["read", "pipe", "directory", "mount"])
def test_inventory_survives_unreadable_entry(checkout_reader, monkeypatch, failure):
    repo, checkout, _ = checkout_reader
    for name in ("a.txt", "z.txt"):
        (checkout / name).touch()
    problem = checkout / "middle"
    if failure == "mount":
        problem.mkdir()
        (problem / "private").touch()
        mounts = runtime.mounts()
        monkeypatch.setattr(runtime, "mounts", lambda: mounts | {problem})
    elif failure == "directory":
        problem.mkdir()
        list_dir = Path.iterdir

        def deny_directory(path):
            if path == problem:
                raise PermissionError
            return list_dir(path)

        monkeypatch.setattr(Path, "iterdir", deny_directory)
    elif failure == "pipe":
        if not hasattr(os, "mkfifo"):
            pytest.skip("requires FIFO")
        os.mkfifo(problem)
    else:
        problem.touch()
        original = runtime.content_digest

        def deny(path, info):
            if path == problem:
                raise PermissionError
            return original(path, info)

        monkeypatch.setattr(runtime, "content_digest", deny)
    row = selected(repo)
    assert row["operation"] is None
    names = set(row.get("files", row.get("changes", {}).get("untracked", [])))
    assert {"a.txt", "middle", "z.txt"} <= names
    assert "middle/private" not in names


@pytest.mark.parametrize("action", ["branch", "record"])
def test_renew_after_dependency_check(scenario, monkeypatch, action):
    repo = scenario("branch", reader=True)
    if action == "record":
        git(repo, "branch", "-d", FEATURE)
    row = selected(repo)
    assert row["operation"] == "remove-" + action
    original = runtime.check_dependencies

    def change(item, request):
        original(item, request)
        git(repo, "branch", "new-reader", "HEAD")

    monkeypatch.setattr(runtime, "check_dependencies", change)
    with pytest.raises(runtime.BlockedError):
        apply_local(repo, approval(row))
    assert selected(repo)["operation"] == row["operation"]
