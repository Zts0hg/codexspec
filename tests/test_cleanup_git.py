"""Only ordinary, individually verified local components are removable."""

import json
import shutil
from functools import partial
from pathlib import Path

import pytest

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
TRACKING_REF = "refs/remotes/origin/" + FEATURE
DEPENDENCY = {
    "branch": "another name uses this branch",
    "tracking": "dependent tracking ref or checkout",
    "receiving": "receiving default, checkout or symbolic ref depends on branch",
}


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


def _assert_removed_refs(repo, remote, *, server=None, retained=None):
    """Check the feature ref and the local effect of the remote's fetch mapping."""
    if not remote:
        _assert_ref_absent(repo, FEATURE_REF)
        return
    _assert_ref_absent(server or repo.parent / "server.git", FEATURE_REF)
    if retained is None:
        _assert_ref_absent(repo, TRACKING_REF)
    else:
        _assert_tip(repo, TRACKING_REF, retained)


@pytest.fixture(scope="module")
def _initial_states(tmp_path_factory, isolated_git_config):
    def build(root, patch, kind):
        project = setup_repo(root, patch)
        tip = None
        if kind in {"branch", "checkout"}:
            checkout, _ = workspace(project)
            if kind == "branch":
                git(project, "worktree", "remove", str(checkout))
        elif kind in {"merged", "unmerged"}:
            tip = _create_remote(project, merged=kind == "merged")
        else:
            assert kind == "plain"
        return tip

    return seed_factory(tmp_path_factory, isolated_git_config, build)


@pytest.fixture(scope="module")
def _reader_states(tmp_path_factory, isolated_git_config, _initial_states):
    """Only the pristine linked checkout is shared as bytes. No approvals or reader settings."""

    def build(root, patch, kind, owner):
        base, tip = _initial_states(kind)
        base.restore(root)
        project = project_path(root, patch)
        assert owner == "client" or (owner == "server" and kind == "merged")
        add_reader(project if owner == "client" else root / "server.git")
        return tip

    return seed_factory(tmp_path_factory, isolated_git_config, build)


@pytest.fixture
def scenario(_initial_states, _reader_states, tmp_path, monkeypatch):
    project = project_path(tmp_path, monkeypatch)

    def prepare(kind, *, reader=None):
        seed, tip = _initial_states(kind) if reader is None else _reader_states(kind, reader)
        seed.restore(project.parent)
        return project, tip

    return prepare


@pytest.fixture
def repo(scenario):
    return scenario("plain")[0]


@pytest.fixture
def checkout_reader(scenario):
    project, _ = scenario("checkout", reader="client")
    checkout = Path(str(project) + "-codexspec-worktrees") / FEATURE
    return project, checkout, project.parent / "viewer"


@pytest.mark.parametrize(
    "kind,owner", [("checkout", "client"), ("branch", "client"), ("merged", "client"), ("merged", "server")]
)
def test_s7_s12b_reader_checkouts_are_private(tmp_path, tmp_path_factory, _reader_states, kind, owner):
    seed, _ = _reader_states(kind, owner)
    first = tmp_path.resolve()
    second = tmp_path_factory.mktemp("reader-peer-").resolve()
    for root in (first, second):
        seed.restore(root)
        viewer = root / "viewer"
        common = root / ("server.git" if owner == "server" else "project with spaces/.git")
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


@pytest.mark.parametrize("kind", ["plain", "branch", "merged", "unmerged"])
def test_s7_s12b_prepared_git_state_is_private(tmp_path, tmp_path_factory, _initial_states, kind):
    seed, tip = _initial_states(kind)
    first = tmp_path.resolve()
    second = tmp_path_factory.mktemp("peer-").resolve()
    for root in (first, second):
        seed.restore(root)
    a, b = (root / "project with spaces" for root in (first, second))
    for name in (".git/HEAD", ".git/index", ".git/config", "README.md"):
        assert not (a / name).samefile(b / name)
    git(a, "config", "user.name", "local edit")
    (a / "README.md").write_bytes(b"change one checkout\n")
    git(a, "add", "README.md")
    assert git(a, "diff", "--cached", "--name-only").stdout.strip() == "README.md"
    if tip:
        git(first / "server.git", "update-ref", "refs/heads/probe", tip)
        _assert_ref_absent(second / "server.git", "refs/heads/probe")
    assert GitSeed.capture(second) == seed
    assert git(b, "config", "user.name").stdout.strip() == "CodexSpec Tests"
    assert not git(b, "--no-optional-locks", "status", "--porcelain").stdout
    if kind != "plain":
        record = b / ".git/codexspec-workspaces" / (FEATURE + ".json")
        expected = Path(str(b) + "-codexspec-worktrees") / FEATURE
        assert json.loads(record.read_bytes())["workspace"] == str(expected)
        assert expected.exists() == bool(tip)
    if tip:
        assert Path(git(b, "remote", "get-url", "origin").stdout.strip()) == second / "server.git"
        assert git(expected, "rev-parse", "HEAD").stdout.strip() == tip
        common = git(expected, "rev-parse", "--path-format=absolute", "--git-common-dir")
        assert Path(common.stdout.strip()) == b / ".git"
        main = git(b, "rev-parse", "main").stdout.strip()
        assert (main == tip) == (kind == "merged")


def selected(repo, feature=FEATURE):
    (item,) = inspect(repo, "branches", feature)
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
    assert expected in row["missing"] and not row["merged"]
    assert row["changes"]["staged"] == ["test.txt"]
    assert row["changes"]["unstaged"] == ["README.md", "test.txt"]
    assert row["changes"]["ignored"] == ["asset.png"] and row["changes"]["untracked"] == ["notes"]
    assert row["remote"] == {}
    assert (path / "asset.png").read_bytes() == b"unique"


def test_s7_pending_locked_and_unproven_names(repo):
    path, entry = workspace(repo)
    git(repo, "branch", "codexspec/maintenance")
    git(repo, "branch", "codexspec/auto-dev")
    git(repo, "branch", OTHER)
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
    assert row["operation"] == "remove-branch" and not row["merged"]


def test_s8_bound_to_component_and_changed_input(repo):
    path, _ = workspace(repo)
    workspace(repo, OTHER)
    row = selected(repo)
    invoke(repo, "apply", approval(row, operation="remove-branch"), error="observation changed")
    invoke(repo, "apply", approval(row, id=OTHER), error="observation changed")
    (path / "asset").write_text("new")
    invoke(repo, "apply", approval(row), error="observation changed")
    assert (path / "asset").read_text() == "new"


def test_s10_separate_worktree_branch_and_record(repo):
    path, entry = workspace(repo)
    row = selected(repo)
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


def test_s11_squash_preserves_original_until_specific_discard(repo):
    path, _ = workspace(repo)
    tip = commit_change(path)
    git(repo, "merge", "--squash", FEATURE)
    git(repo, "commit", "-m", "test: squash")
    checkout = selected(repo)
    assert not checkout["merged"] and checkout["missing"] == [tip]
    admin = Path(git(path, "rev-parse", "--absolute-git-dir").stdout.strip())
    invoke(repo, "apply", approval(checkout))
    _assert_absent(path, admin)
    branch = selected(repo)
    invoke(repo, "apply", approval(branch), error="discard")
    invoke(repo, "apply", approval(branch, discard_tip="other"), error="discard")
    assert selected(repo)["tip"] == tip
    invoke(repo, "apply", approval(branch, discard_tip=tip))
    _assert_ref_absent(repo, "refs/heads/" + FEATURE)
    assert selected(repo)["operation"] == "remove-record"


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
    assert selected(bare)["operation"] == "remove-worktree"
    pointer = (path / ".git").read_text(encoding="utf-8")
    rewrite_gitfile(path / ".git", f"gitdir: {(repo / '.git').as_posix()}\n")
    _assert_protected(selected(bare), "wrong Git pointer")
    rewrite_gitfile(path / ".git", pointer)
    admin = Path(git(path, "rev-parse", "--absolute-git-dir").stdout.strip())
    assert invoke(bare, "apply", approval(selected(bare)))["status"] == "removed"
    _assert_absent(path, admin)
    assert bare.exists() and (repo / "README.md").exists()


def test_s14b_local_remote_default_has_priority(repo):
    git(repo, "branch", "trunk")
    git(repo, "remote", "add", "origin", str(repo))
    git(repo, "update-ref", "refs/remotes/origin/trunk", "HEAD")
    git(repo, "symbolic-ref", "refs/remotes/origin/HEAD", "refs/remotes/origin/trunk")
    workspace(repo)
    row = selected(repo)
    assert row["default"] == "trunk" and row["merged"] and row["operation"] == "remove-worktree"


def _create_remote(repo, *, merged):
    from tests.automation_test_support import make_bare_remote

    make_bare_remote(repo.parent / "server.git", repo)
    path, _ = workspace(repo)
    tip = commit_change(path, f".codexspec/specs/{FEATURE}/spec.md")
    if merged:
        git(repo, "merge", "--ff-only", FEATURE)
        git(repo, "push", "origin", "main")
    git(repo, "push", "origin", FEATURE)
    return tip


def remote_setup(scenario, *, merged):
    repo, tip = scenario("merged" if merged else "unmerged")
    target = {"remote": "origin", "feature": FEATURE, "requested": True}
    return repo, repo.parent / "server.git", target, tip


def deletion(target, row):
    return {**target, "delete_ref": row["ref"], "snapshot": row["snapshot"], "authorized": True}


def test_s12a_named_leased_remote_deletion_only(scenario):
    repo, bare, target, tip = remote_setup(scenario, merged=True)
    git(repo, "tag", "-a", "never-push", "-m", "local")
    git(repo, "config", "push.followTags", "true")
    git(repo, "config", "remote.origin.push", "refs/heads/main:refs/heads/unrelated")
    row = invoke(repo, "remote", target)
    assert row["tip"] == row["tracking_tip"] == tip and row["merged"] and row["default"] == "main"
    assert str(bare) not in json.dumps(row)
    assert git(bare, "rev-parse", FEATURE).stdout.strip() == tip
    assert invoke(repo, "remote", deletion(target, row))["status"] == "removed"
    _assert_removed_refs(repo, target, server=bare)
    assert git(bare, "show-ref").stdout.splitlines() == [f"{tip} refs/heads/main"]
    assert git(repo, "rev-parse", FEATURE).stdout.strip() == tip


@pytest.mark.parametrize("change", ["address", "remote", "local"])
def test_s12b_reinspect_when_push_result_changes(scenario, monkeypatch, change):
    """Change one fact after a real push to the temporary receiver."""
    from codexspec import cleanup_runtime as runtime

    repo, bare, target, tip = remote_setup(scenario, merged=True)
    packet = deletion(target, invoke(repo, "remote", target))
    other = repo.parent / "other.git"
    if change == "address":
        git(repo, "init", "--bare", str(other))

    original = runtime.git
    pushed = listed = False

    def interfere(cwd, *args, **kwargs):
        nonlocal pushed, listed
        listing = pushed and args[0] == "ls-remote"
        if listing:
            assert change != "address", "do not contact a new receiver with the old authorization"
        result = original(cwd, *args, **kwargs)
        if args[0] == "push":
            assert not pushed
            pushed = True
            _assert_removed_refs(repo, target, server=bare)
            if change == "address":
                git(repo, "remote", "set-url", "origin", str(other))
            elif change == "remote":
                git(bare, "update-ref", FEATURE_REF, tip)
        elif listing:
            if not listed and change == "local":
                # A local observation from before this listing is now stale.
                git(repo, "update-ref", TRACKING_REF, tip)
            listed = True
        return result

    monkeypatch.chdir(repo)
    monkeypatch.setattr(runtime, "git", interfere)
    expected = "endpoint changed after push" if change == "address" else "remote removal unverified"
    with pytest.raises(runtime.BlockedError, match=expected):
        runtime.remote(runtime.Repository(), packet)
    assert pushed and listed == (change != "address")
    for side, root, ref in (("local", repo, TRACKING_REF), ("remote", bare, FEATURE_REF)):
        if change == side:
            _assert_tip(root, ref, tip)
        else:
            _assert_ref_absent(root, ref)
    if change == "address":
        assert Path(git(repo, "remote", "get-url", "origin").stdout.strip()) == other
        assert not git(other, "for-each-ref").stdout


def test_s12b_unrequested_unmerged_or_unknown_remote_tip(scenario):
    repo, bare, target, tip = remote_setup(scenario, merged=False)
    invoke(repo, "remote", target | {"requested": False}, error="request")
    row = invoke(repo, "remote", target)
    assert not row["merged"] and not row.get("snapshot")
    invoke(repo, "remote", deletion(target, row | {"snapshot": "0" * 64}), error="not merged")
    assert git(bare, "rev-parse", FEATURE).stdout.strip() == tip
    git(bare, "symbolic-ref", "HEAD", "refs/heads/" + FEATURE)
    invoke(repo, "remote", target, error="default")
    _assert_tip(repo, TRACKING_REF, tip)


def test_s12b_recheck_remote_and_exact_authority(scenario):
    repo, bare, target, tip = remote_setup(scenario, merged=True)
    row = invoke(repo, "remote", target)
    packet = deletion(target, row)
    invoke(repo, "remote", {**packet, "authorized": 1}, error="authorization")
    invoke(repo, "remote", {**packet, "delete_ref": "refs/heads/main"}, error="authorization")
    git(repo, "remote", "set-url", "--push", "origin", str(repo))
    invoke(repo, "remote", packet, error="endpoint")
    git(repo, "config", "--unset", "remote.origin.pushurl")
    moved = git(bare, "rev-parse", "main^").stdout.strip()
    assert moved != tip
    git(bare, "update-ref", FEATURE_REF, moved)
    invoke(repo, "remote", packet, error="observation changed")
    _assert_tip(bare, FEATURE_REF, moved)
    _assert_tip(repo, TRACKING_REF, tip)
    assert git(bare, "rev-parse", "main").stdout.strip() == tip


def test_s12b_retargeted_same_tips_and_missing_history(scenario):
    repo, bare, target, tip = remote_setup(scenario, merged=True)
    row = invoke(repo, "remote", target)
    other = repo.parent / "new.git"
    git(repo, "clone", "--bare", str(bare), str(other))
    git(repo, "remote", "set-url", "origin", str(other))
    invoke(repo, "remote", deletion(target, row), error="observation changed")
    second = repo.parent / "foreign-clone"
    git(repo, "clone", str(other), str(second))
    git(second, "config", "user.name", "Tests")
    git(second, "config", "user.email", "tests@codexspec.invalid")
    commit_change(second, "extra")
    git(second, "push", "origin", "main")
    invoke(repo, "remote", target, error="history")
    assert git(other, "rev-parse", FEATURE).stdout.strip() == tip
    _assert_tip(repo, TRACKING_REF, tip)


def test_s12b_lease_catches_move_after_recheck(scenario, monkeypatch):
    from codexspec import cleanup_runtime as runtime

    repo, bare, target, tip = remote_setup(scenario, merged=True)
    row = invoke(repo, "remote", target)
    expected = git(bare, "rev-parse", "main^").stdout.strip()
    original = runtime.git

    def concurrent_update(cwd, *args, **kwargs):
        if args[0] == "push":
            git(bare, "update-ref", "refs/heads/" + FEATURE, expected, tip)
        return original(cwd, *args, **kwargs)

    monkeypatch.chdir(repo)
    monkeypatch.setattr(runtime, "git", concurrent_update)
    with pytest.raises(ValueError, match="push failed"):
        runtime.remote(runtime.Repository(), deletion(target, row))
    assert git(bare, "rev-parse", FEATURE).stdout.strip() == expected
    _assert_tip(repo, TRACKING_REF, tip)


def test_s12b_no_incidental_push_or_name_only_ownership(scenario):
    repo, bare, target, _ = remote_setup(scenario, merged=True)
    git(repo, "config", "remote.origin.mirror", "true")
    invoke(repo, "remote", target, error="mirror")
    git(repo, "config", "--unset", "remote.origin.mirror")
    git(bare, "branch", OTHER, "main")
    invoke(repo, "remote", {**target, "feature": OTHER}, error="unverified")
    assert git(bare, "rev-parse", OTHER).stdout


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
    _assert_protected(selected(repo), "unrecognized worktree metadata")


def test_s14b_symbolic_ref_to_a_feature_keeps_its_target(repo):
    path, _ = workspace(repo)
    git(repo, "worktree", "remove", str(path))
    git(repo, "symbolic-ref", "refs/heads/other", f"refs/heads/{FEATURE}")
    _assert_protected(selected(repo), DEPENDENCY["branch"])


def test_s12b_ancestry_must_not_use_local_grafts(scenario):
    repo, bare, target, tip = remote_setup(scenario, merged=False)
    base = git(bare, "rev-parse", "main").stdout.strip()
    grafts = repo / ".git/info/grafts"
    grafts.parent.mkdir(exist_ok=True)
    grafts.write_bytes(f"{tip}\n{base} {tip}\n".encode())
    row = invoke(repo, "remote", target)
    assert not row["merged"] and not row["snapshot"]
    local = selected(repo)
    assert not local["merged"] and local["operation"] == "remove-worktree"
    assert git(bare, "rev-parse", FEATURE).stdout.strip() == tip


@pytest.mark.parametrize(
    "key", ["core.sshCommand", "core.askPass", "core.gitProxy", "credential.https://example.invalid.helper"]
)
def test_s12b_no_project_programs_during_remote_observation(repo, monkeypatch, key):
    from codexspec import cleanup_runtime as runtime

    git(repo, "remote", "add", "origin", "ssh://example.invalid/fixture")
    git(repo, "config", "extensions.worktreeConfig", "true")
    git(repo, "config", "--worktree" if key == "core.askPass" else "--local", key, "fixture-only")
    monkeypatch.chdir(repo)
    original = runtime.git

    def prevent_transport(cwd, *args, **kwargs):
        if kwargs.get("transport"):
            pytest.fail("discovered program reached the transport")
        return original(cwd, *args, **kwargs)

    monkeypatch.setattr(runtime, "git", prevent_transport)
    with pytest.raises(ValueError, match="transport"):
        runtime.remote(runtime.Repository(), {"requested": True, "remote": "origin", "feature": FEATURE})


@pytest.mark.parametrize("option,scope", [("vCs", "local"), ("receivePack", "worktree"), ("uploadPack", "global")])
@pytest.mark.parametrize("value", ["", "fixture-only"])
def test_s12b_endpoint_options_block_even_empty_values(tmp_path, monkeypatch, option, scope, value):
    from codexspec import cleanup_runtime as runtime

    # Exercise real includes, mixed-case keys and exact dotted remote names.
    repo = tmp_path.resolve() / "repo"
    git(tmp_path, "init", str(repo))
    config = repo.parent / "transport.config"
    config.write_text(f'[Remote "Team.One"]\n\t{option} = {value}\n', encoding="utf-8")
    if scope == "global":
        monkeypatch.setenv("GIT_CONFIG_GLOBAL", str(config))
    else:
        if scope == "worktree":
            git(repo, "config", "extensions.worktreeConfig", "true")
        git(repo, "config", "--" + scope, "include.path", config.as_posix())
    monkeypatch.chdir(repo)
    current = runtime.Repository()
    url = "ssh://example.invalid/fixture"
    runtime.check_transport(current, "team.one", url)
    with pytest.raises(runtime.BlockedError, match="custom endpoint transport"):
        runtime.check_transport(current, "Team.One", url)


@pytest.mark.parametrize("output", [b"local\0remote.origin.vcs", b"local\0", b"global\0\0"])
def test_s12b_unknown_transport_configuration_blocks(tmp_path, monkeypatch, output):
    from unittest.mock import Mock

    from codexspec import cleanup_runtime as runtime

    monkeypatch.setattr(runtime, "git", Mock(return_value=Mock(stdout=output)))
    with pytest.raises(runtime.BlockedError, match="unknown transport configuration"):
        runtime.check_transport(Mock(cwd=tmp_path), "origin", "ssh://example.invalid/fixture")


def test_s12b_transport_options_rechecked_after_remote_observation(scenario, monkeypatch):
    from codexspec import cleanup_runtime as runtime

    repo, bare, target, tip = remote_setup(scenario, merged=True)
    packet = deletion(target, invoke(repo, "remote", target))
    original = runtime.git
    checks = []
    blocked = {"remote.origin.vcs", "remote.origin.receivepack", "remote.origin.uploadpack"}

    def change_after_listing(cwd, *args, **kwargs):
        if args[0] == "push":
            pytest.fail("changed transport reached push")
        if args[0] == "config" and ("--name-only" in args or args[-1] in blocked):
            checks.append(args)
        result = original(cwd, *args, **kwargs)
        if args[0] == "ls-remote":
            git(repo, "config", "remote.origin.uploadpack", "")
        return result

    monkeypatch.chdir(repo)
    monkeypatch.setattr(runtime, "git", change_after_listing)
    with pytest.raises(runtime.BlockedError, match="custom endpoint transport"):
        runtime.remote(runtime.Repository(), packet)
    assert len(checks) == 2 and all("--name-only" in args for args in checks)
    assert git(bare, "rev-parse", FEATURE).stdout.strip() == tip
    assert git(repo, "rev-parse", "refs/remotes/origin/" + FEATURE).stdout.strip() == tip


@pytest.mark.parametrize("alias", ["outbound", "incoming", "dangling"])
def test_s12b_tracking_alias_cannot_delete_or_break_other_refs(scenario, alias):
    repo, bare, target, tip = remote_setup(scenario, merged=True)
    row = invoke(repo, "remote", target)
    branch = "refs/heads/keep"
    tracking = "refs/remotes/origin/" + FEATURE
    if alias == "incoming":
        git(repo, "symbolic-ref", branch, tracking)
    else:
        if alias == "outbound":
            git(repo, "branch", "keep", tip)
        git(repo, "symbolic-ref", tracking, branch)
    reason = DEPENDENCY["tracking"] if alias == "incoming" else "symbolic tracking ref"
    before = git(repo, "show-ref").stdout
    invoke(repo, "remote", deletion(target, row), error=reason)
    assert git(repo, "show-ref").stdout == before
    assert git(bare, "rev-parse", FEATURE).stdout.strip() == tip
    invoke(repo, "remote", target, error=reason)


def test_s12b_changed_local_tracking_ref_invalidates_deletion(scenario):
    repo, bare, target, tip = remote_setup(scenario, merged=True)
    row = invoke(repo, "remote", target)
    tracking = "refs/remotes/origin/" + FEATURE
    new = git(repo, "rev-parse", "HEAD^").stdout.strip()
    git(repo, "update-ref", tracking, new, tip)
    invoke(repo, "remote", deletion(target, row), error="observation changed")
    assert git(repo, "rev-parse", tracking).stdout.strip() == new
    assert git(bare, "rev-parse", FEATURE).stdout.strip() == tip


@pytest.mark.parametrize("as_uri", [False, True])
def test_s12b_local_endpoint_follows_only_verified_repository_identity(scenario, as_uri):
    repo, bare, target, tip = remote_setup(scenario, merged=True)
    address = repo.parent / "local endpoint"
    git(repo, "clone", str(bare), str(address))
    assert git(address, "symbolic-ref", "refs/remotes/origin/HEAD").stdout.strip().endswith("/main")
    git(address, "branch", FEATURE, tip)
    git(repo, "remote", "set-url", "origin", address.as_uri() if as_uri else str(address))
    row = invoke(repo, "remote", target)
    initial = address.stat().st_ino
    saved = repo.parent / "old.git"
    (address / ".git").rename(saved)
    replacement = address / ".git"
    git(repo, "clone", "--bare", str(bare), str(replacement))
    assert address.stat().st_ino == initial
    invoke(repo, "remote", deletion(target, row), error="observation changed")
    assert git(replacement, "rev-parse", FEATURE).stdout.strip() == tip
    replacement.rename(repo.parent / "alternate.git")
    link(bare, replacement)
    invoke(repo, "remote", target, error="unsafe")
    assert git(bare, "rev-parse", FEATURE).stdout.strip() == tip
    _assert_tip(repo, TRACKING_REF, tip)


def test_s7_dangling_remote_default_does_not_select_main(repo):
    git(repo, "branch", "trunk")
    path, _ = workspace(repo)
    change = commit_change(path)
    git(repo, "merge", "--ff-only", FEATURE)
    git(repo, "remote", "add", "origin", str(repo.parent / "offline.git"))
    git(repo, "symbolic-ref", "refs/remotes/origin/HEAD", "refs/remotes/origin/trunk")
    observed = selected(repo)
    assert observed["default"] == "trunk" and not observed["merged"]
    assert observed["missing"] == [change]
    git(repo, "worktree", "remove", str(path))
    row = selected(repo)
    invoke(repo, "apply", approval(row), error="discard")
    assert git(repo, "rev-parse", FEATURE).stdout.strip() == change


@pytest.mark.parametrize("missing", [False, True])
def test_s4b_split_index_inspection_does_not_touch_shared_metadata(repo, missing):
    import os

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


def test_s7_locked_checkout_reports_unknown_bytes_but_branch_only_reports_zero(repo):
    path, _ = workspace(repo)
    assert selected(repo)["bytes"] > 0
    git(repo, "worktree", "lock", str(path))
    locked = selected(repo)
    _assert_protected(locked, "locked worktree")
    assert locked["bytes"] is None
    git(repo, "worktree", "unlock", str(path))
    git(repo, "worktree", "remove", str(path))
    assert selected(repo)["bytes"] == 0


def test_s12b_tracking_as_another_worktrees_head_is_protected(scenario):
    repo, bare, target, tip = remote_setup(scenario, merged=True)
    row = invoke(repo, "remote", target)
    tracking = "refs/remotes/origin/" + FEATURE
    path = repo.parent / "dependent"
    git(repo, "worktree", "add", "--detach", str(path), tip)
    git(path, "symbolic-ref", "HEAD", tracking)
    assert git(path, "rev-parse", "HEAD").stdout.strip() == tip
    invoke(repo, "remote", deletion(target, row), error=DEPENDENCY["tracking"])
    assert git(path, "rev-parse", "HEAD").stdout.strip() == tip
    assert git(bare, "rev-parse", FEATURE).stdout.strip() == tip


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
    assert row["default"] == "trunk" and row["missing"] == [tip]
    invoke(repo, "apply", approval(row), error="discard")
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


@pytest.mark.parametrize("side", ["destination", "client", "reflog"])
def test_s12b_remote_deletion_rechecks_both_reference_stores(scenario, side):
    repo, bare, request, tip = remote_setup(scenario, merged=True)
    row = invoke(repo, "remote", request)
    original = {
        "destination": bare / "refs/heads",
        "client": repo / ".git/refs/remotes/origin",
        "reflog": repo / ".git/logs/refs/remotes/origin",
    }[side]
    external = repo.parent / "other repository"
    original.rename(external)
    link(external, original)
    before = (external / FEATURE).read_bytes()
    invoke(repo, "remote", deletion(request, row), error="unsafe")
    assert (external / FEATURE).read_bytes() == before
    assert git(bare, "rev-parse", FEATURE).stdout.strip() == tip
    _assert_tip(repo, TRACKING_REF, tip)


@pytest.mark.parametrize("as_uri", [False, True])
def test_s12b_legacy_protocol_does_not_authorize_receiving_alias(scenario, as_uri):
    repo, bare, request, tip = remote_setup(scenario, merged=True)
    if as_uri:
        git(repo, "remote", "set-url", "origin", bare.as_uri())
    git(repo, "config", "protocol.version", "0")
    git(bare, "branch", "keep", tip)
    direct = invoke(repo, "remote", request)
    git(bare, "symbolic-ref", "refs/heads/" + FEATURE, "refs/heads/keep")
    invoke(repo, "remote", deletion(request, direct), error="symbolic")
    assert git(bare, "rev-parse", "keep").stdout.strip() == tip
    assert git(bare, "symbolic-ref", "refs/heads/" + FEATURE).stdout.strip() == "refs/heads/keep"
    _assert_tip(repo, TRACKING_REF, tip)


@pytest.mark.parametrize("scoped,global_config", [(False, False), (True, False), (True, True)])
def test_s12b_https_inspection_never_persists_cookies(repo, monkeypatch, scoped, global_config):
    from codexspec import cleanup_runtime as runtime

    address = "https://example.invalid"
    git(repo, "remote", "add", "origin", address + "/fixture")
    cookie_file = repo.parent / "private cookie file"
    cookie_file.write_text("original")
    prefix = "http." + (address + "." if scoped else "")
    config = repo.parent / "user.config"
    args = ("--file", str(config)) if global_config else ("--local",)
    git(repo, "config", *args, prefix + "saveCookies", "true")
    git(repo, "config", *args, prefix + "cookieFile", str(cookie_file))
    if global_config:
        monkeypatch.setenv("GIT_CONFIG_GLOBAL", str(config))
    monkeypatch.chdir(repo)
    original = runtime.git

    def offline(cwd, *args, **kwargs):
        if kwargs.get("transport"):
            pytest.fail("Cookie persistence reached the network boundary")
        return original(cwd, *args, **kwargs)

    monkeypatch.setattr(runtime, "git", offline)
    with pytest.raises(ValueError, match="transport"):
        runtime.remote(runtime.Repository(), {"requested": True, "remote": "origin", "feature": FEATURE})
    assert cookie_file.read_text() == "original"


@pytest.mark.parametrize("reported", [False, True])
def test_s12b_network_requires_negotiated_symbolic_ref_reporting(repo, monkeypatch, reported):
    import subprocess

    from codexspec import cleanup_runtime as runtime

    path, _ = workspace(repo)
    tip = git(path, "rev-parse", "HEAD").stdout.strip()
    git(repo, "remote", "add", "origin", "https://example.invalid/project")
    query = {"remote": "origin", "feature": FEATURE, "requested": True}
    monkeypatch.chdir(repo)
    original = runtime.git

    def offline(cwd, *args, **kwargs):
        if not kwargs.get("transport"):
            return original(cwd, *args, **kwargs)
        assert args[0] == "ls-remote"
        reply = f"ref: refs/heads/main\tHEAD\n{tip}\tHEAD\n{tip}\trefs/heads/main\n{tip}\trefs/heads/{FEATURE}\n"
        trace = b""
        if reported:
            trace = (
                b"packet:    ls-remote< version 2\npacket:    ls-remote> command=ls-refs\n"
                b"packet:    ls-remote> symrefs\n"
            )
        return subprocess.CompletedProcess(args, 0, reply.encode(), trace)

    monkeypatch.setattr(runtime, "git", offline)
    if reported:
        row = runtime.remote(runtime.Repository(), query)
        assert row["merged"] and row["snapshot"]
    else:
        with pytest.raises(ValueError, match="symbolic"):
            runtime.remote(runtime.Repository(), query)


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
    _assert_protected(selected(source), DEPENDENCY["branch"])
    assert git(bare, "rev-parse", "HEAD").stdout.strip() == tip


@pytest.mark.parametrize("location", ["branch", "tracking", "receiving"])
@pytest.mark.parametrize("dependency", ["private", "case", "head-case"])
def test_s7_s12b_late_ref_dependencies_in_other_worktrees(scenario, location, dependency):
    repo, source, ref, request = setup_ref_removal(scenario, location)
    tip = _read_tip(source, ref)
    if request:
        row = invoke(repo, "remote", request)
        assert row["tip"] == row["tracking_tip"] == tip
        command, packet, reason = "remote", deletion(request, row), DEPENDENCY[location]
    else:
        original = selected(repo)
        assert original["operation"] == "remove-branch" and original["tip"] == tip
        command, packet, reason = "apply", approval(original), "observation changed"
    target = ref
    if dependency != "private":
        target = ref.removesuffix(FEATURE) + FEATURE.upper()
        common = source if location == "receiving" else source / ".git"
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
    invoke(repo, command, packet, error=reason)
    assert git(other, "rev-parse", alias).stdout.strip() == tip
    if location == "branch":
        _assert_tip(repo, ref, tip)
    else:
        _assert_tip(repo.parent / "server.git", FEATURE_REF, tip)
        _assert_tip(repo, TRACKING_REF, tip)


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
    invoke(repo, "apply", approval(original), error="observation changed")
    _assert_protected(selected(repo), "ambiguous remaining branch storage")
    assert (marker.read_bytes(), loose.read_bytes()) == saved


def setup_ref_removal(scenario, location):
    """Return the caller, the repository holding the selected ref, and the request."""
    if location == "branch":
        repo, _ = scenario("branch")
        return repo, repo, FEATURE_REF, None
    repo, bare, request, _ = remote_setup(scenario, merged=True)
    if location == "tracking":
        return repo, repo, TRACKING_REF, request
    assert location == "receiving"
    return repo, bare, FEATURE_REF, request


@pytest.mark.parametrize("location", ["branch", "tracking", "receiving"])
@pytest.mark.parametrize("user", ["root", "upstream", "independent"])
def test_s7_s12b_additional_ref_users_before_and_after_approval(scenario, user, location):
    repo, source, ref, request = setup_ref_removal(scenario, location)
    other = repo.parent / "user"
    git(source, "worktree", "add", "--no-track", "-b", "independent", str(other), ref)
    tip = git(source, "rev-parse", ref).stdout.strip()

    def grant():
        if request:
            return deletion(request, invoke(repo, "remote", request))
        row = selected(repo)
        assert row["operation"] == "remove-branch"
        return approval(row)

    if user != "independent":
        packet = grant()
    command = "remote" if request else "apply"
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
        assert invoke(repo, command, grant())["status"] == "removed"
        _assert_removed_refs(repo, request)
    else:
        if request:
            invoke(repo, command, request, error=DEPENDENCY[location])
            invoke(repo, command, packet, error=DEPENDENCY[location])
            _assert_tip(repo.parent / "server.git", FEATURE_REF, tip)
            _assert_tip(repo, TRACKING_REF, tip)
        else:
            invoke(repo, command, packet, error="observation changed")
            _assert_protected(selected(repo), DEPENDENCY["branch"])
            _assert_tip(source, ref, tip)
    assert git(other, "rev-parse", alias).stdout.strip() == tip


@pytest.mark.parametrize("user", ["worktree-config", "root-chain", "alternate-root"])
def test_s7_uses_effective_worktree_dependencies(scenario, user):
    repo, source, ref, _ = setup_ref_removal(scenario, "branch")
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
    invoke(repo, "apply", packet, error="observation changed")
    _assert_protected(selected(repo), DEPENDENCY["branch"])
    assert git(other, "rev-parse", "--verify", alias).stdout == previous


def test_s7_keep_private_root_symbolic_reference_on_worktree_removal(repo):
    path, _ = workspace(repo)
    git(path, "symbolic-ref", "ORIG_HEAD", "refs/heads/main")
    original = git(path, "symbolic-ref", "ORIG_HEAD").stdout
    _assert_protected(selected(repo), "private symbolic reference")
    assert git(path, "symbolic-ref", "ORIG_HEAD").stdout == original


@pytest.mark.parametrize("location", ["branch", "tracking", "receiving"])
@pytest.mark.parametrize("same_tip", [True, False])
def test_s7_s12b_packed_ref_and_another_loose_name(scenario, location, same_tip):
    repo, source, ref, request = setup_ref_removal(scenario, location)
    first = git(repo, "rev-parse", "HEAD^" if request else "HEAD").stdout.strip()
    if location == "branch":
        git(repo, "branch", "-f", FEATURE, commit_change(repo))
    tip = git(source, "rev-parse", ref).stdout.strip()
    assert tip != first
    other = ref.removesuffix(FEATURE) + FEATURE.upper()
    git(source, "pack-refs", "--all", "--prune")
    common = source if location == "receiving" else source / ".git"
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
        if request:
            server = repo.parent / "server.git"
            previous = git(server, "rev-parse", "--verify", "refs/heads/" + FEATURE).stdout
            invoke(repo, "remote", request, error=DEPENDENCY[location])
            assert git(server, "rev-parse", "--verify", "refs/heads/" + FEATURE).stdout == previous
        else:
            _assert_protected(selected(repo), "branch lookup conflicts with inventory", DEPENDENCY["branch"])
        assert entries() == before
        assert git(source, "rev-parse", "--verify", ref).stdout == resolved
    else:
        if request:
            packet = deletion(request, invoke(repo, "remote", request))
            assert invoke(repo, "remote", packet)["status"] == "removed"
        else:
            assert invoke(repo, "apply", approval(selected(repo)))["status"] == "removed"
        _assert_removed_refs(repo, request)
        assert entries() == {other: before[other]}


@pytest.mark.parametrize("alias", ["refs/tags/keep", "refs/notes/keep", "refs/heads/keep", "refs/tags/direct"])
def test_s12b_network_observes_all_advertised_symbolic_users(scenario, monkeypatch, alias):
    from codexspec import cleanup_runtime as runtime

    repo, bare, request, tip = remote_setup(scenario, merged=True)
    monkeypatch.setenv("GIT_ALLOW_PROTOCOL", "file")
    monkeypatch.chdir(repo)
    git(repo, "config", "protocol.version", "2")

    def local_transport_only(_repository, url):
        assert Path(url) == bare
        return None

    # Exercise the actual v2 network parsing branch with a local-only transport.
    monkeypatch.setattr(runtime, "local_endpoint", local_transport_only)
    client = runtime.Repository()
    packet = deletion(request, runtime.remote(client, request))
    ref = "refs/heads/" + FEATURE
    if alias.endswith("/direct"):
        git(bare, "update-ref", alias, tip)
        assert runtime.remote(client, packet)["status"] == "removed"
        _assert_removed_refs(repo, request, server=bare)
    else:
        git(bare, "symbolic-ref", alias, ref)
        listing = git(repo, "ls-remote", "--symref", "origin").stdout.splitlines()
        assert f"ref: {ref}\t{alias}" in listing
        with pytest.raises(runtime.BlockedError, match="remote ref"):
            runtime.remote(client, packet)
        assert git(bare, "rev-parse", ref).stdout.strip() == tip
        _assert_tip(repo, TRACKING_REF, tip)
    assert git(bare, "rev-parse", alias).stdout.strip() == tip


@pytest.mark.parametrize("alternate", ["direct", "symbolic", "independent"])
def test_s10_s11_containment_requires_the_effective_default(scenario, alternate):
    repo, _, ref, _ = setup_ref_removal(scenario, "branch")
    old = git(repo, "rev-parse", "HEAD").stdout.strip()
    tip = commit_change(repo)
    git(repo, "branch", "-f", FEATURE, tip)
    git(repo, "pack-refs", "--all", "--prune")
    item = selected(repo)
    assert item["operation"] == "remove-branch" and item["merged"] and item["default_tip"] == tip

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
        invoke(repo, "apply", approval(item), error="observation changed")
        _assert_protected(selected(repo), "branch lookup conflicts with inventory", "unexpected symbolic branch")
        assert git(repo, "rev-parse", ref).stdout.strip() == tip
    else:
        assert effective == tip and tip in listed
        assert invoke(repo, "apply", approval(selected(repo)))["status"] == "removed"
        _assert_ref_absent(repo, ref)
    assert git(repo, "rev-parse", other).stdout.strip() == old


@pytest.mark.parametrize("kind", ["direct", "different-tip", "tag", "notes", "indirect", "independent"])
def test_s12b_ambiguous_remote_spelling_is_not_a_single_branch_grant(scenario, monkeypatch, kind):
    from codexspec import cleanup_runtime as runtime

    repo, bare, request, tip = remote_setup(scenario, merged=True)
    old = git(repo, "rev-parse", "HEAD^").stdout.strip()
    assert old != tip
    monkeypatch.setenv("GIT_ALLOW_PROTOCOL", "file")
    monkeypatch.chdir(repo)
    git(repo, "config", "protocol.version", "2")

    def file_only(_repo, url):
        assert Path(url) == bare
        return None

    monkeypatch.setattr(runtime, "local_endpoint", file_only)
    client = runtime.Repository()
    ref = "refs/heads/" + FEATURE
    other = "refs/heads/" + FEATURE.upper()
    direct = kind in {"direct", "different-tip", "independent"}
    if direct:
        git(bare, "pack-refs", "--all", "--prune")
    packet = deletion(request, runtime.remote(client, request))
    if direct:
        alias = ref + "-independent" if kind == "independent" else other
        git(bare, "update-ref", alias, old if kind == "different-tip" else tip)
    else:
        if not (bare / other).exists():
            pytest.skip("requires two spellings of a loose ref")
        alias = "refs/notes/keep" if kind == "notes" else "refs/tags/keep"
        if kind == "indirect":
            git(bare, "symbolic-ref", "refs/notes/indirect", other)
            git(bare, "symbolic-ref", alias, "refs/notes/indirect")
        else:
            git(bare, "symbolic-ref", alias, other)
    visible = git(repo, "ls-remote", "--symref", "origin").stdout.splitlines()
    assert f"{tip}\t{ref}" in visible
    previous = git(bare, "rev-parse", "--verify", alias).stdout.strip()
    assert f"{previous}\t{alias}" in visible
    if not direct:
        assert previous == tip and any(line.startswith(f"ref: {other}\t") for line in visible)
    if kind == "independent":
        assert runtime.remote(client, packet)["status"] == "removed"
        _assert_removed_refs(repo, request, server=bare)
    else:
        for attempt in (request, packet):
            with pytest.raises(runtime.BlockedError, match="remote ref"):
                runtime.remote(client, attempt)
        assert git(repo, "ls-remote", "--symref", "origin").stdout.splitlines() == visible
        _assert_tip(repo, TRACKING_REF, tip)
    assert git(bare, "rev-parse", "--verify", alias).stdout.strip() == previous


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
        assert invoke(repo, "apply", approval(before))["status"] == "removed"
        _assert_absent(path, admin)
    else:
        invoke(repo, "apply", approval(before), error="observation changed")
        _assert_protected(selected(repo), "another ref uses this registration")
        assert admin.is_dir() and path.exists() != missing
    assert git(viewer, "rev-parse", "--verify", alias).stdout == previous


@pytest.mark.parametrize("location", ["branch", "tracking", "receiving"])
@pytest.mark.parametrize("variant", ["second", "worktree", "independent"])
def test_s7_s12b_preserve_all_configured_merge_sources(scenario, location, variant):
    repo, source, ref, request = setup_ref_removal(scenario, location)
    other = repo.parent / "user"
    git(source, "worktree", "add", "--no-track", "-b", "dependent", str(other), ref)
    remote = "origin" if location == "tracking" else "."
    tip = git(source, "rev-parse", ref).stdout
    if variant == "independent":
        independent = ref.removesuffix(FEATURE) + "keep"
        git(source, "update-ref", independent, tip.strip())
    if request:
        packet = deletion(request, invoke(repo, "remote", request))
    else:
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
        if request:
            packet = deletion(request, invoke(repo, "remote", request))
        assert invoke(repo, "remote" if request else "apply", packet)["status"] == "removed"
        _assert_removed_refs(repo, request)
        assert git(source, "rev-parse", independent).stdout == tip
    elif request:
        invoke(repo, "remote", request, error=DEPENDENCY[location])
        invoke(repo, "remote", packet, error=DEPENDENCY[location])
        _assert_tip(repo, TRACKING_REF, tip.strip())
        _assert_tip(repo.parent / "server.git", FEATURE_REF, tip.strip())
    else:
        invoke(repo, "apply", packet, error="observation changed")
        _assert_protected(selected(repo), "configured merge or fetch source")
        assert git(source, "rev-parse", ref).stdout == tip


@pytest.mark.parametrize("variant", ["short", "exact", "wildcard", "other-mapping", "other-local"])
def test_s7_additional_merge_sources_use_effective_mapping(scenario, variant):
    repo, source, ref, _ = setup_ref_removal(scenario, "branch")
    git(source, "branch", "work.item")
    if not variant.startswith("other"):
        before = selected(repo)
    remote = "."
    second = FEATURE
    if variant in {"exact", "wildcard", "other-mapping"}:
        remote = "source.one"
        second = "refs/heads/src-" + FEATURE
        # An independent fetch mapping also needs an independent pull
        # source. A URL back to this repository still uses its branch.
        server = source
        if variant == "other-mapping":
            server = repo.parent / "independent.git"
            git(source, "clone", "--bare", "--no-local", str(source), str(server))
        git(source, "remote", "add", remote, str(server))
        if variant == "exact":
            git(source, "config", "--replace-all", "remote.source.one.fetch", "+" + second + ":" + ref)
        elif variant == "wildcard":
            git(source, "config", "--replace-all", "remote.source.one.fetch", "+refs/heads/src-*:refs/heads/*")
        else:
            second = ref
            git(source, "update-ref", "refs/remotes/source.one/" + FEATURE, "main")
    if variant == "other-local":
        git(source, "branch", "keep")
        second = "keep"
    key = "branch.work.item.merge"
    git(source, "config", "branch.work.item.remote", remote)
    git(source, "config", key, second)
    resolved = git(source, "rev-parse", "--symbolic-full-name", "work.item@{upstream}").stdout.strip()
    git(source, "config", "--replace-all", key, "refs/heads/main")
    git(source, "config", "--add", key, second)
    if variant.startswith("other"):
        assert resolved != ref
        # A newly visible remote-tracking name is part of the displayed inventory.
        current = selected(repo)
        assert invoke(repo, "apply", approval(current))["status"] == "removed"
        _assert_ref_absent(source, ref)
        _assert_tip(source, resolved, current["tip"])
    else:
        assert resolved == ref
        invoke(repo, "apply", approval(before), error="observation changed")
        _assert_protected(selected(repo), DEPENDENCY["branch"])
        _assert_tip(source, ref, before["tip"])


@pytest.mark.parametrize("fetch", [True, False])
def test_s12b_remote_merge_input_can_survive_without_a_tracking_checkout(scenario, fetch):
    repo, bare, request, tip = remote_setup(scenario, merged=True)
    git(repo, "update-ref", "-d", "refs/remotes/origin/" + FEATURE)
    if not fetch:
        git(repo, "config", "--unset-all", "remote.origin.fetch")
    git(repo, "branch", "dependent")
    packet = deletion(request, invoke(repo, "remote", request))
    git(repo, "config", "branch.dependent.remote", "origin")
    git(repo, "config", "--add", "branch.dependent.merge", "refs/heads/main")
    git(repo, "config", "--add", "branch.dependent.merge", "refs/heads/" + FEATURE)
    invoke(repo, "remote", request, error="configured merge or fetch source")
    invoke(repo, "remote", packet, error="configured merge or fetch source")
    assert git(bare, "rev-parse", "--verify", FEATURE).stdout.strip() == tip
    _assert_ref_absent(repo, TRACKING_REF)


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
    from codexspec import cleanup_runtime as runtime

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
def test_s5a_s14b_legacy_origin_rejects_mounted_git_identity_before_read(repo, monkeypatch, location):
    from codexspec import cleanup_runtime as runtime

    path, _ = workspace(repo)
    admin = Path(git(path, "rev-parse", "--absolute-git-dir").stdout.strip())
    monkeypatch.chdir(repo)
    context = runtime.Repository()
    assert runtime.live_origin(context, path)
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
        runtime.live_origin(context, path)


@pytest.mark.parametrize("location", ["parent", "reader", "unrelated"])
def test_s12b_recheck_sender_mounts_before_remote_deletion(scenario, monkeypatch, location):
    from codexspec import cleanup_runtime as runtime

    repo, bare, request, tip = remote_setup(scenario, merged=True)
    other, record = workspace(repo, OTHER)
    context_path = Path(git(other, "rev-parse", "--absolute-git-dir").stdout.strip())
    monkeypatch.chdir(repo)
    context = runtime.Repository()
    packet = deletion(request, runtime.remote(context, request))
    point = {"parent": record.parent, "reader": context_path / "HEAD", "unrelated": repo / "README.md"}[location]
    assert point.exists()
    monkeypatch.setattr(runtime, "mounts", lambda: {point})
    if location == "unrelated":
        assert runtime.remote(context, packet)["status"] == "removed"
        _assert_removed_refs(repo, request, server=bare)
        return
    with pytest.raises(runtime.BlockedError, match="mount"):
        runtime.remote(context, packet)
    assert git(bare, "rev-parse", "refs/heads/" + FEATURE).stdout.strip() == tip
    _assert_tip(repo, TRACKING_REF, tip)


@pytest.mark.parametrize("state", ["divergent", "later", "duplicate-map", "unmapped", "contained", "absent"])
def test_s12b_approval_never_discards_unmerged_local_tracking_history(scenario, state):
    repo, bare, request, tip = remote_setup(scenario, merged=True)
    tracking = "refs/remotes/origin/" + FEATURE
    side = git(repo, "commit-tree", "HEAD^{tree}", "-p", "HEAD", "-m", "only tracking").stdout.strip()
    assert git(repo, "merge-base", "--is-ancestor", side, "main", check=False).returncode == 1
    before = invoke(repo, "remote", request) if state == "later" else None
    if state == "duplicate-map":
        git(repo, "config", "--add", "remote.origin.fetch", "+refs/heads/*:refs/remotes/origin/*")
    if state == "unmapped":
        git(repo, "config", "--unset-all", "remote.origin.fetch")
    if state == "absent":
        git(repo, "update-ref", "-d", tracking)
    else:
        git(repo, "update-ref", tracking, "HEAD^" if state == "contained" else side)
    if state in {"contained", "unmapped", "absent"}:
        observed = invoke(repo, "remote", request)
        expected = git(repo, "rev-parse", "HEAD^").stdout.strip() if state == "contained" else None
        assert observed["tracking_tip"] == expected
        packet = deletion(request, observed)
        assert invoke(repo, "remote", packet)["status"] == "removed"
        _assert_removed_refs(repo, request, server=bare, retained=side if state == "unmapped" else None)
        return

    def holders():
        return git(repo, "for-each-ref", "--contains=" + side, "--format=%(refname)").stdout.splitlines()

    assert holders() == [tracking]
    log = repo / ".git/logs" / tracking
    original = log.read_bytes()
    if before:
        invoke(repo, "remote", deletion(request, before), error="observation changed")
    invoke(repo, "remote", request, error=f"preserve unmerged local tracking history at {side}")
    assert holders() == [tracking] and log.read_bytes() == original
    assert git(bare, "rev-parse", FEATURE).stdout.strip() == tip


@pytest.mark.parametrize("location", ["branch", "tracking", "receiving"])
@pytest.mark.parametrize("prefix", ["REFS", "ReFs", "independent"])
def test_s7_s12b_storage_alias_in_first_ref_component(scenario, location, prefix):
    repo, source, ref, request = setup_ref_removal(scenario, location)
    tip = git(source, "rev-parse", ref).stdout.strip()
    reference = ref
    if prefix == "independent":
        reference = ref + "-other"
        git(source, "update-ref", reference, tip)
    alias = ("ReFs" if prefix == "independent" else prefix) + reference[4:]
    admin = source if location == "receiving" else source / ".git"
    if not (admin / alias).exists() or not (admin / alias).samefile(admin / reference):
        pytest.skip("requires a case-insensitive loose reference directory")
    if request:
        command, packet = "remote", deletion(request, invoke(repo, "remote", request))
    else:
        command, packet = "apply", approval(selected(repo))
    git(source, "symbolic-ref", "ORIG_HEAD", alias)
    assert git(source, "symbolic-ref", "ORIG_HEAD").stdout.strip() == alias
    assert git(source, "rev-parse", "--verify", "ORIG_HEAD").stdout.strip() == tip
    if prefix == "independent":
        assert invoke(repo, command, packet)["status"] == "removed"
        _assert_removed_refs(repo, request)
    else:
        invoke(repo, command, packet, error=DEPENDENCY[location] if request else "observation changed")
        if request:
            _assert_tip(repo.parent / "server.git", FEATURE_REF, tip)
            _assert_tip(repo, TRACKING_REF, tip)
        else:
            _assert_tip(source, ref, tip)
    assert git(source, "rev-parse", "--verify", "ORIG_HEAD").stdout.strip() == tip


@pytest.mark.parametrize("place", ["bare", "bare-subdir", "absolute", "checkout-subdir"])
def test_s12a_relative_remote_uses_the_invoking_git_context(scenario, place):
    import os

    repo, bare, request, tip = remote_setup(scenario, merged=True)
    if place == "checkout-subdir":
        client = repo
    else:
        client = repo.parent / "local.git"
        git(repo, "clone", "--bare", "--no-local", str(repo), str(client))
        git(client, "config", "remote.origin.fetch", "+refs/heads/*:refs/remotes/origin/*")
    cwd = client / "subdirectory" if place.endswith("subdir") else client
    cwd.mkdir(exist_ok=True)
    base = client if client == repo else cwd
    address = str(bare) if place == "absolute" else Path(os.path.relpath(bare, base)).as_posix()
    git(client, "remote", "set-url", "origin", address)
    assert git(cwd, "ls-remote", "origin", "refs/heads/" + FEATURE).stdout.startswith(tip)
    packet = deletion(request, invoke(cwd, "remote", request))
    assert invoke(cwd, "remote", packet)["status"] == "removed"
    _assert_removed_refs(client, request, server=bare)


@pytest.mark.parametrize("network", [False, True])
@pytest.mark.parametrize("link", ["independent", "dependent", "direct"])
def test_s12b_symbolic_branch_advertisements_are_checked_by_target(scenario, monkeypatch, network, link):
    from codexspec import cleanup_runtime as runtime

    repo, bare, request, tip = remote_setup(scenario, merged=True)
    monkeypatch.setenv("GIT_ALLOW_PROTOCOL", "file")
    monkeypatch.chdir(repo)
    git(repo, "config", "protocol.version", "2")
    if network:

        def file_only(_repo, url):
            assert Path(url) == bare
            return None

        monkeypatch.setattr(runtime, "local_endpoint", file_only)
    context = runtime.Repository()
    target = "refs/heads/" + FEATURE
    packet = deletion(request, runtime.remote(context, request))
    stable = "refs/heads/stable"
    if link == "direct":
        git(bare, "update-ref", stable, tip)
    else:
        other = target if link == "dependent" else "refs/heads/main"
        git(bare, "symbolic-ref", stable, other)
        listing = git(repo, "ls-remote", "--symref", "origin").stdout.splitlines()
        assert f"ref: {other}\t{stable}" in listing
    if link == "dependent":
        with pytest.raises(runtime.BlockedError, match="dependent remote ref|receiving default"):
            runtime.remote(context, packet)
        assert git(bare, "rev-parse", target).stdout.strip() == tip
        _assert_tip(repo, TRACKING_REF, tip)
    else:
        assert runtime.remote(context, packet)["status"] == "removed"
        _assert_removed_refs(repo, request, server=bare)
    assert git(bare, "rev-parse", stable).stdout.strip() == tip


@pytest.mark.parametrize(
    ("location", "hidden"),
    [
        ("branch", "admin"),
        ("branch", "refs"),
        ("branch", "private"),
        ("branch", "rebase"),
        ("worktree", "admin"),
        ("registration", "admin"),
        ("tracking", "refs"),
        ("receiving", "refs"),
        ("branch", "unrelated"),
    ],
)
def test_s7_s12b_s14b_portable_mount_over_surviving_reader(scenario, monkeypatch, location, hidden):
    import os

    from codexspec import cleanup_runtime as runtime

    if location in {"worktree", "registration"}:
        repo, _ = scenario("plain")
        target, _ = workspace(repo)
        key = Path(git(target, "rev-parse", "--absolute-git-dir").stdout.strip()).name
        if location == "registration":
            target.rename(repo.parent / "vacated")
        source, ref, request = repo, f"worktrees/{key}/HEAD", None
    else:
        repo, source, ref, request = setup_ref_removal(scenario, location)
    common = source if location == "receiving" else source / ".git"
    viewer = repo.parent / "viewer"
    git(source, "worktree", "add", "--detach", str(viewer), "main")
    admin = Path(git(viewer, "rev-parse", "--absolute-git-dir").stdout.strip())
    monkeypatch.chdir(repo)
    context = runtime.Repository()
    if request:
        action = runtime.remote
        row = runtime.remote(context, request)
        packet = deletion(request, row)
    else:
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
        _assert_removed_refs(repo, request)
        return
    with pytest.raises(runtime.BlockedError, match="mount"):
        action(context, packet)
    point.rename(visible)
    saved.rename(point)
    watched = ref if hidden == "rebase" else alias
    assert git(viewer, "rev-parse", "--verify", watched).stdout.strip() == row["tip"]
    if location == "tracking":
        _assert_tip(repo.parent / "server.git", FEATURE_REF, row["tip"])
    elif location == "receiving":
        _assert_tip(repo, TRACKING_REF, row["tracking_tip"])


@pytest.mark.parametrize("location", ["branch", "tracking", "receiving"])
@pytest.mark.parametrize(
    "variant",
    ["named", "later", "short", "heads", "uri", "direct", "relative", "rewrite", "additional-url", "independent"],
)
def test_s7_s12b_keep_actual_fetch_sources(scenario, location, variant):
    import os

    repo, source, _, request = setup_ref_removal(scenario, location)
    if location == "tracking":
        server = repo.parent / "server.git"
    else:
        server = source
    if variant == "independent":
        independent = repo.parent / "independent.git"
        git(repo, "clone", "--bare", "--no-local", str(server), str(independent))
        server = independent

    viewer = repo.parent / "viewer"
    git(source, "worktree", "add", "--no-track", "-b", "consumer", str(viewer), "main")
    git(source, "config", "extensions.worktreeConfig", "true")
    # The independent local branch needs a fresh grant after the fetch changes its refs.
    selection = None if variant == "independent" and not request else _selection(repo, request)

    settings = []
    remote, address = "alias", str(server)
    if variant == "relative":
        address = Path(os.path.relpath(server, viewer)).as_posix()
    elif variant == "uri":
        address = server.as_uri()
    elif variant == "rewrite":
        address = "local-alias"
        settings.append(("url", str(server), "insteadof", address))
    if variant == "direct":
        remote = address
    elif location == "tracking" and variant in {"short", "heads"}:
        remote = "origin"
    else:
        settings.append(("remote", "alias", "url", address))
        if variant == "additional-url":
            settings.append(("remote", "alias", "url", str(repo.parent / "unused")))
        settings.append(("remote", "alias", "fetch", "+refs/heads/*:refs/remotes/alias/*"))
    settings.append(("branch", "consumer", "remote", remote))
    if variant == "later":
        settings.append(("branch", "consumer", "merge", "refs/heads/main"))
    merge = {"short": FEATURE, "heads": "heads/" + FEATURE}.get(variant, FEATURE_REF)
    settings.append(("branch", "consumer", "merge", merge))
    _reader_settings(viewer, settings)

    before = _fetch_input(viewer, server, FEATURE_REF)
    command, packet = selection or _selection(repo, request)
    if variant == "independent":
        assert invoke(repo, command, packet)["status"] == "removed"
        _assert_removed_refs(repo, request)
    else:
        _expect_source(repo, request, packet, location=location, reason="configured merge or fetch source")
    assert _fetch_input(viewer, server, FEATURE_REF) == before


@pytest.mark.parametrize("style", ["suffix", "symlink", "network", "network-user", "independent-network"])
def test_s12b_merge_input_endpoints_without_tracking_refs(scenario, monkeypatch, style):
    from codexspec import cleanup_runtime as runtime

    repo, bare, request, tip = remote_setup(scenario, merged=True)
    source = "https://example.invalid/group/test.git"
    if style == "suffix":
        address = str(bare.with_suffix(""))
    elif style == "symlink":
        alias = repo.parent / "alias"
        link(bare, alias)
        address = str(alias)
    else:
        git(repo, "remote", "set-url", "origin", source)
        address = {
            "network": source,
            "network-user": source.replace("https://", "https://reader@"),
            "independent-network": source.replace("test.git", "another.git"),
        }[style]
    git(repo, "remote", "add", "alias", address)
    ref = "refs/heads/" + FEATURE
    if not style.endswith("network") and style != "network-user":
        assert git(repo, "ls-remote", "alias", ref).stdout.startswith(tip)
    git(repo, "branch", "reader")
    git(repo, "config", "branch.reader.remote", "alias")
    git(repo, "config", "branch.reader.merge", ref)
    monkeypatch.chdir(repo)
    command = runtime.git

    def offline(cwd, *args, **options):
        if options.get("transport"):
            assert style == "independent-network" and args[0] == "ls-remote"
            raise runtime.BlockedError("independent advertisement requested")
        assert address not in args
        return command(cwd, *args, **options)

    monkeypatch.setattr(runtime, "git", offline)
    with pytest.raises(runtime.BlockedError, match="independent" if style == "independent-network" else "merge|unsafe"):
        runtime.remote(runtime.Repository(), request)


@pytest.mark.parametrize("mount_table", [False, True])
@pytest.mark.parametrize("storage", ["heads", "other", "private"])
def test_s14b_redirected_tree_preserves_only_protected_inventory(repo, monkeypatch, storage, mount_table):
    from codexspec import cleanup_runtime as runtime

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


@pytest.mark.parametrize("location", ["live", "stale", "orig", "fetch", "branch", "tracking", "receiving"])
@pytest.mark.parametrize("preservation", ["unique", "retained", "lost-after-grant"])
def test_s7_s8_s12b_preserve_history_known_only_to_removed_metadata(scenario, location, preservation):
    if location in {"branch", "tracking", "receiving"}:
        repo, source, ref, request = setup_ref_removal(scenario, location)
        admin = source if location == "receiving" else source / ".git"
        tip = git(source, "rev-parse", ref).stdout.strip()
        side = git(source, "commit-tree", "HEAD^{tree}", "-p", "HEAD", "-m", "only log").stdout.strip()
        git(source, "update-ref", "--create-reflog", ref, side)
        git(source, "update-ref", ref, tip)
        marker = admin / "logs" / ref
    else:
        repo, _ = scenario("plain")
        source, request = repo, None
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
        if request:
            command, packet = "remote", deletion(request, invoke(repo, "remote", request))
        else:
            command, packet = "apply", approval(selected(repo))
        if preservation == "retained":
            assert invoke(repo, command, packet)["status"] == "removed"
            assert git(source, "merge-base", "--is-ancestor", side, "saved").returncode == 0
            if location in {"branch", "tracking", "receiving"}:
                _assert_removed_refs(repo, request)
            else:
                _assert_absent(target, admin)
            assert not marker.exists()
            return
        git(source, "update-ref", "-d", "refs/heads/saved", successor)
        invoke(repo, command, packet, error="history" if request else "observation changed")
    if request:
        error = invoke(repo, "remote", request, error="history")["error"]
        _assert_tip(repo.parent / "server.git", FEATURE_REF, tip)
        _assert_tip(repo, TRACKING_REF, tip)
    else:
        row = selected(repo)
        assert not row["operation"] and not row.get("snapshot")
        error = row["reason"]
    assert side in error and marker.read_bytes() == original


@pytest.mark.parametrize("state", ["unmapped", "malformed", "old-column", "missing-object"])
def test_s7_s12b_recovery_log_validation_and_scope(scenario, state):
    repo, server, request, tip = remote_setup(scenario, merged=True)
    tracking = "refs/remotes/origin/" + FEATURE
    log = repo / ".git/logs" / tracking
    side = git(repo, "commit-tree", "HEAD^{tree}", "-p", "HEAD", "-m", "previous").stdout.strip()
    if state == "unmapped":
        git(repo, "config", "--unset-all", "remote.origin.fetch")
    previous = "f" * len(tip) if state == "missing-object" else side
    line = b"unknown\n" if state == "malformed" else f"{previous} {tip} User <a@a> 1234567890 +0000\treset\n".encode()
    log.write_bytes(line)
    if state == "unmapped":
        approved = deletion(request, invoke(repo, "remote", request))
        assert invoke(repo, "remote", approved)["status"] == "removed"
        _assert_removed_refs(repo, request, server=server, retained=tip)
    else:
        reason = invoke(repo, "remote", request, error="history")["error"]
        if state == "old-column":
            assert side in reason
        assert git(server, "rev-parse", FEATURE).stdout.strip() == tip
        _assert_tip(repo, tracking, tip)
    assert log.read_bytes() == line


def _fresh_fetch(viewer, remote=None):
    """Only the new fetch may supply evidence, even if no refs moved."""
    head = Path(git(viewer, "rev-parse", "--absolute-git-dir").stdout.strip()) / "FETCH_HEAD"
    if head.exists():
        assert head.is_file() and not head.is_symlink() and head.stat().st_nlink == 1
        with head.open("r+b") as previous:
            previous.truncate(0)
    git(viewer, "fetch", "--no-tags", *([remote] if remote else []))
    assert head.is_file() and head.stat().st_size, head
    rows = [line.split("\t", 2) for line in head.read_text(encoding="utf-8").splitlines()]
    assert rows and all(len(row) == 3 and row[0] for row in rows), rows
    return rows


def _fetch_input(viewer, provider, ref, *, remote=None, merge=True):
    """Keep the full Git description so changing a source at the same tip is visible."""
    rows = _fresh_fetch(viewer, remote)
    if ref.startswith("refs/remotes/"):
        label = f"remote-tracking branch '{ref.removeprefix('refs/remotes/')}'"
    else:
        assert ref.startswith("refs/heads/")
        label = f"branch '{ref.removeprefix('refs/heads/')}'"
    entries = [row for row in rows if row[2].startswith(label + " of ")]
    tip = _read_tip(provider, ref)
    assert entries and all(row[0] == tip for row in entries), rows
    if merge:
        assert any(not row[1] for row in entries), entries
    return entries


def _reader_settings(viewer, settings):
    """Append a fixture in one write and have Git verify every key, value and duplicate in order."""
    admin = Path(git(viewer, "rev-parse", "--absolute-git-dir").stdout.strip())
    assert admin.parent.name == "worktrees" and admin.name == viewer.name
    lines = []
    expected = []
    for section, name, key, value in settings:
        # A URL rewrite can use a native path as its subsection. Quote both names and values.
        lines.append(
            f"[{section} {json.dumps(name, ensure_ascii=False)}]\n\t{key} = {json.dumps(value, ensure_ascii=False)}\n"
        )
        expected.append(f"{section}.{name}.{key}\n{value}")
    with (admin / "config.worktree").open("a", encoding="utf-8", newline="\n") as config:
        config.write("".join(lines))
    actual = git(viewer, "config", "--worktree", "--null", "--list").stdout
    # The rewrite fixture can already contain an unrelated url.*.insteadOf rule.
    keys = {row.partition("\n")[0] for row in expected}
    assert [row for row in actual.split("\0") if row.partition("\n")[0] in keys] == expected, actual


def configure_source(viewer, address, merge, *, later=False, fetch="+refs/heads/*:refs/remotes/alias/*"):
    settings = [("remote", "alias", "url", address)]
    if fetch:
        settings.append(("remote", "alias", "fetch", fetch))
    settings.append(("branch", "reader", "remote", "alias"))
    if later:
        settings.append(("branch", "reader", "merge", "refs/heads/main"))
    settings.append(("branch", "reader", "merge", merge))
    _reader_settings(viewer, settings)


def add_reader(source):
    viewer = source.parent / "viewer"
    git(source, "worktree", "add", "--no-track", "-b", "reader", str(viewer), "main")
    git(source, "config", "extensions.worktreeConfig", "true")
    return viewer


@pytest.mark.parametrize("location", ["branch", "tracking", "receiving"])
@pytest.mark.parametrize("endpoint", ["admin", "gitfile", "checkout", "separate"])
def test_s7_s12b_fetch_from_another_checkout_of_supplier(scenario, location, endpoint):
    repo, source, ref, target = setup_ref_removal(scenario, location)
    server = repo.parent / "server.git" if location == "tracking" else source
    if endpoint == "separate":
        other = repo.parent / "neighbor.git"
        git(repo, "clone", "--bare", "--no-local", str(server), str(other))
        server = other
    publisher = repo.parent / "publishing"
    git(server, "worktree", "add", "--detach", str(publisher), "main")
    admin = Path(git(publisher, "rev-parse", "--absolute-git-dir").stdout.strip())
    url = {"checkout": publisher, "gitfile": publisher / ".git"}.get(endpoint, admin)
    viewer = add_reader(source)
    selection = None if endpoint == "separate" else _selection(repo, target)
    configure_source(viewer, str(url), "refs/heads/" + FEATURE)
    before = _fetch_input(viewer, server, FEATURE_REF)
    operation, packet = selection or _selection(repo, target)
    if endpoint == "separate":
        assert invoke(repo, operation, packet)["status"] == "removed"
        _assert_removed_refs(repo, target)
    else:
        _expect_source(repo, target, packet, location=location, reason="configured merge or fetch source")
    assert _fetch_input(viewer, server, FEATURE_REF) == before


@pytest.mark.parametrize("style", ["admin", "missing", "checkout", "gitfile", "relative", "rewrite", "other"])
def test_s7_s8_fetch_uses_worktree_as_address(checkout_reader, style):
    import os

    repo, path, viewer = checkout_reader
    admin = Path(git(path, "rev-parse", "--absolute-git-dir").stdout.strip())
    if style == "missing":
        path.rename(repo.parent / "vacated")
    item = selected(repo)
    assert item["operation"] == ("remove-registration" if style == "missing" else "remove-worktree")
    address = {
        "admin": str(admin),
        "missing": str(admin),
        "checkout": str(path),
        "gitfile": str(path / ".git"),
        "relative": Path(os.path.relpath(path, viewer)).as_posix(),
        "rewrite": "checkout-alias",
        "other": str(repo),
    }[style]
    if style == "rewrite":
        git(viewer, "config", "--worktree", f"url.{path}.insteadOf", address)
    configure_source(viewer, address, "refs/heads/main", fetch="+refs/heads/main:refs/catalog/only")
    before = _fetch_input(viewer, repo, "refs/heads/main")
    if style == "other":
        assert invoke(repo, "apply", approval(item))["status"] == "removed"
        _assert_absent(path, admin)
    else:
        _assert_protected(selected(repo), "another ref uses this registration")
        invoke(repo, "apply", approval(item), error="observation changed")
        assert admin.is_dir()
    assert _fetch_input(viewer, repo, "refs/heads/main") == before


@pytest.mark.parametrize("form", ["full", "partial", "short", "later", "uri", "missing-map", "receiver", "other"])
def test_s12b_local_tracking_is_a_fetch_source(scenario, form):
    repo, _, ref, request, viewer = _git_reader(scenario, "tracking")
    packet = deletion(request, invoke(repo, "remote", request))
    endpoint = repo
    if form in {"receiver", "other"}:
        endpoint = repo.parent / "server.git"
        if form == "other":
            endpoint = repo.parent / "other.git"
            git(repo, "clone", "--bare", "--no-local", str(repo), str(endpoint))
        git(endpoint, "update-ref", ref, "main")
    merge = {"partial": ref.removeprefix("refs/"), "short": ref.removeprefix("refs/remotes/")}.get(form, ref)
    configure_source(
        viewer,
        endpoint.as_uri() if form == "uri" else str(endpoint),
        merge,
        later=form == "later",
        fetch=None if form == "missing-map" else "+refs/remotes/*:refs/catalog/*",
    )
    before = _fetch_input(viewer, endpoint, ref)
    if form in {"receiver", "other"}:
        assert invoke(repo, "remote", packet)["status"] == "removed"
        _assert_removed_refs(repo, request)
    else:
        _expect_source(repo, request, packet, location="tracking", reason="configured merge or fetch source")
    assert _fetch_input(viewer, endpoint, ref) == before


@pytest.mark.parametrize("kind", ["symbol", "root", "upstream", "server", "ordinary"])
def test_s12b_unmapped_tracking_reference_stays_independent(scenario, kind):
    repo, bare, request, tip = remote_setup(scenario, merged=True)
    tracking = "refs/remotes/origin/" + FEATURE
    git(repo, "config", "--unset-all", "remote.origin.fetch")
    viewer = add_reader(repo)
    if kind == "symbol":
        git(repo, "branch", "kept", tip)
        git(repo, "symbolic-ref", tracking, "refs/heads/kept")
    elif kind == "root":
        git(viewer, "symbolic-ref", "ORIG_HEAD", tracking)
    elif kind in {"upstream", "server"}:
        use_server = kind == "server"
        git(viewer, "config", "--worktree", "branch.reader.remote", "origin" if use_server else ".")
        git(viewer, "config", "--worktree", "branch.reader.merge", "refs/heads/" + FEATURE if use_server else tracking)
    path = repo / ".git" / tracking
    original = path.read_bytes()
    if kind == "server":
        invoke(repo, "remote", request, error="configured merge or fetch source")
        assert git(bare, "rev-parse", FEATURE).stdout.strip() == tip
    else:
        packet = deletion(request, invoke(repo, "remote", request))
        assert invoke(repo, "remote", packet)["status"] == "removed"
        _assert_ref_absent(bare, "refs/heads/" + FEATURE)
    assert path.is_file() and not path.is_symlink() and path.read_bytes() == original
    name = {"upstream": "reader@{upstream}", "root": "ORIG_HEAD"}.get(kind, tracking)
    assert git(viewer, "rev-parse", "--verify", name).stdout.strip() == tip


@pytest.mark.parametrize("side", ["remote", "local"])
@pytest.mark.parametrize("style", ["nested", "later", "root", "independent", "no-map"])
def test_s7_s12b_bare_subdirectory_supplier(scenario, side, style):
    import os

    repo, server, request, _ = remote_setup(scenario, merged=True)
    client = repo.parent / "local.git"
    git(repo, "clone", "--bare", "--no-local", str(repo), str(client))
    git(client, "config", "remote.origin.fetch", "+refs/heads/*:refs/remotes/origin/*")
    cwd = client / "subdirectory"
    cwd.mkdir()
    git(client, "remote", "set-url", "origin", Path(os.path.relpath(server, cwd)).as_posix())
    source = server if side == "remote" else client
    if style == "independent":
        source = repo.parent / "independent.git"
        git(repo, "clone", "--bare", "--no-local", str(server), str(source))
    fetch_dir = client if style == "root" else cwd
    git(client, "config", "remote.alias.url", Path(os.path.relpath(source, fetch_dir)).as_posix())
    if style != "no-map":
        git(client, "config", "remote.alias.fetch", "+refs/heads/*:refs/remotes/alias/*")
    git(client, "config", "branch.main.remote", "alias")
    if style == "later":
        git(client, "config", "--add", "branch.main.merge", "refs/heads/main")
    git(client, "config", "--add", "branch.main.merge", "refs/heads/" + FEATURE)
    before = _fetch_input(fetch_dir, source, FEATURE_REF, remote="alias")
    if style == "independent":
        if side == "remote":
            result = invoke(cwd, "remote", deletion(request, invoke(cwd, "remote", request)))
        else:
            result = invoke(cwd, "apply", approval(selected(cwd)))
        assert result["status"] == "removed"
        _assert_removed_refs(client, side == "remote", server=server)
    elif side == "remote":
        invoke(cwd, "remote", request, error="configured merge or fetch source")
    else:
        _assert_protected(selected(cwd), "configured merge or fetch source")
    assert _fetch_input(fetch_dir, source, FEATURE_REF, remote="alias") == before


@pytest.mark.parametrize("place", ["absolute", "checkout", "bare", "bare-subdir", "switch", "redirect"])
def test_s12a_explicitly_resolved_suffix_endpoint(scenario, place):
    import os

    repo, server, request, tip = remote_setup(scenario, merged=True)
    cwd = repo
    if place.startswith("bare"):
        client = repo.parent / "local.git"
        git(repo, "clone", "--bare", "--no-local", str(repo), str(client))
        git(client, "config", "remote.origin.fetch", "+refs/heads/*:refs/remotes/origin/*")
        cwd = client / "inner" if place == "bare-subdir" else client
        cwd.mkdir(exist_ok=True)
    literal = server.with_suffix("")
    address = str(literal) if place == "absolute" else Path(os.path.relpath(literal, cwd)).as_posix()
    git(cwd, "remote", "set-url", "origin", address)
    if place == "redirect":
        redirected = repo.parent / "target"
        server.rename(redirected)
        link(redirected, server)
        invoke(cwd, "remote", request, error="redirect")
        assert git(redirected, "rev-parse", FEATURE).stdout.strip() == tip
        return
    assert git(cwd, "ls-remote", "origin", "refs/heads/" + FEATURE).stdout.startswith(tip)
    packet = deletion(request, invoke(cwd, "remote", request))
    if place == "switch":
        git(repo, "clone", "--bare", "--no-local", str(server), str(literal))
        invoke(cwd, "remote", packet, error="observation changed")
        for path in (server, literal):
            assert git(path, "rev-parse", FEATURE).stdout.strip() == tip
    else:
        assert invoke(cwd, "remote", packet)["status"] == "removed"
        _assert_removed_refs(cwd, request, server=server)


def test_s7_s8_branch_dependency_reads_are_scoped_to_one_inventory(repo, monkeypatch):
    from collections import Counter

    from codexspec import cleanup_runtime as runtime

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


@pytest.mark.parametrize("boundary", ["before", "after", "linked", "retained", "complete", "same"])
def test_s12b_check_the_receivers_own_default_history(scenario, boundary):
    repo, source, request, tip = remote_setup(scenario, merged=True)
    ref = "refs/heads/" + FEATURE
    expected_default = tip
    if boundary != "same":
        expected_default = commit_change(repo, "after-merge.txt")
        assert expected_default != tip
        git(repo, "push", "origin", "main")
    default = git(source, "rev-parse", "main").stdout.strip()
    assert default == expected_default
    receiver = repo.parent / "isolated.git"
    options = () if boundary in {"complete", "after"} else ("--depth", "1", "--no-single-branch")
    git(repo, "clone", "--bare", *options, source.as_uri(), str(receiver))
    git(repo, "remote", "set-url", "origin", str(receiver))
    if boundary == "linked":
        git(receiver, "worktree", "add", "--detach", str(repo.parent / "observer"), "main")
    if boundary == "retained":
        git(receiver, "branch", "other-holder", tip)
    if boundary == "after":
        previous = deletion(request, invoke(repo, "remote", request))
        (receiver / "shallow").write_text(default + "\n")
        invoke(repo, "remote", previous, error="not merged")
    assert git(repo, "merge-base", "--is-ancestor", tip, default).returncode == 0
    ancestry = git(receiver, "merge-base", "--is-ancestor", tip, default, check=False)
    assert ancestry.returncode in (0, 1), ancestry
    contained = ancestry.returncode == 0
    assert contained == (boundary in {"complete", "same"})
    row = invoke(repo, "remote", request)
    assert row["merged"] == contained
    if contained:
        assert invoke(repo, "remote", deletion(request, row))["status"] == "removed"
        _assert_removed_refs(repo, request, server=receiver)
    else:
        assert row["snapshot"] is None
        assert git(receiver, "rev-parse", ref).stdout.strip() == tip
        assert git(repo, "rev-parse", "refs/remotes/origin/" + FEATURE).stdout.strip() == tip


@pytest.mark.parametrize("mapped", [True, False])
@pytest.mark.parametrize("issuer", ["same-path", "different-path", "linked", "original"])
def test_s8_s12b_renew_remote_approval_on_sender_replacement(scenario, mapped, issuer, monkeypatch):
    repo, server, request, tip = remote_setup(scenario, merged=True)
    if not mapped:
        git(repo, "config", "--unset-all", "remote.origin.fetch")
    packet = deletion(request, invoke(repo, "remote", request))
    client = repo
    if issuer == "linked":
        client = Path(str(repo) + "-codexspec-worktrees") / FEATURE
    elif issuer.endswith("-path"):
        monkeypatch.chdir(repo.parent)
        if issuer == "same-path":
            repo.rename(repo.parent / "original")
        else:
            client = repo.parent / "another"
        git(server, "clone", "--no-local", str(server), str(client))
        if not mapped:
            git(client, "config", "--unset-all", "remote.origin.fetch")
        invoke(client, "remote", packet, error="observation changed")
        assert git(server, "rev-parse", FEATURE).stdout.strip() == tip
        fresh = deletion(request, invoke(client, "remote", request))
        assert fresh["snapshot"] != packet["snapshot"]
        packet = fresh
    assert invoke(client, "remote", packet)["status"] == "removed"
    _assert_removed_refs(client, request, server=server, retained=None if mapped else tip)


def _selection(repo, request):
    if request:
        return "remote", deletion(request, invoke(repo, "remote", request))
    return "apply", approval(selected(repo))


def _target_tips(repo, request, *, server=None):
    # The reader can use an independent clone. Check the actual deletion targets.
    if not request:
        return (_read_tip(repo, FEATURE_REF),)
    return _read_tip(server or repo.parent / "server.git", FEATURE_REF), _read_tip(repo, TRACKING_REF)


def _expect_source(repo, request, packet, *, reason, location=None, server=None, before=None):
    # A different reader, or an unresolvable push expression, can also block removal.
    # Check the decision on both a fresh inspection and the previously issued grant.
    if location is not None:
        owner = {
            "branch": "HEAD, symbolic ref, upstream or another name uses this branch",
            "tracking": DEPENDENCY["tracking"],
            "client-reads-receiver": DEPENDENCY["tracking"],
            "receiving": DEPENDENCY["receiving"],
            "receiver-reads-client": "receiving checkout uses client tracking ref",
        }[location]
        reason = f"{owner}: {reason}"
    if before is None:
        before = _target_tips(repo, request, server=server)
    if request:
        for data in (request, packet):
            blocked = invoke(repo, "remote", data, error=reason)
            assert blocked["error"] == reason, blocked
    else:
        item = selected(repo)
        _assert_protected(item, reason)
        assert item["reason"] == reason, item
        invoke(repo, "apply", packet, error="observation changed")
    assert _target_tips(repo, request, server=server) == before


@pytest.mark.parametrize("transport", ["fetch", "push"])
@pytest.mark.parametrize("address", ["worktree", "gitfile", "admin", "missing", "relative", "rewrite", "other"])
def test_s7_s8_configured_remote_keeps_its_address_without_merge(checkout_reader, address, transport):
    import os

    repo, path, viewer = checkout_reader
    admin = Path(git(path, "rev-parse", "--absolute-git-dir").stdout.strip())
    if address == "missing":
        path.rename(repo.parent / "gone")
    item = selected(repo)
    assert item["operation"] == ("remove-registration" if address == "missing" else "remove-worktree")
    url = {
        "gitfile": (path / ".git").as_uri(),
        "admin": str(admin),
        "missing": str(admin),
        "relative": Path(os.path.relpath(path, viewer)).as_posix(),
        "other": str(repo),
    }.get(address, str(path))
    if address == "rewrite":
        rule = "pushInsteadOf" if transport == "push" else "insteadOf"
        git(viewer, "config", "--worktree", f"url.{url}.{rule}", "available-tree")
        url = "available-tree"
    if transport == "push" and address != "rewrite":
        git(viewer, "config", "--worktree", "remote.exchange.url", str(repo))
        if address == "admin":
            git(viewer, "config", "--worktree", "--add", "remote.exchange.pushurl", str(repo))
        git(viewer, "config", "--worktree", "--add", "remote.exchange.pushurl", url)
    else:
        git(viewer, "config", "--worktree", "remote.exchange.url", url)
    if transport == "fetch" and address != "relative":
        git(viewer, "config", "--worktree", "remote.exchange.fetch", "+refs/heads/*:refs/catalog/*")

    def try_address():
        if transport == "fetch":
            _fresh_fetch(viewer, "exchange")
        else:
            git(viewer, "push", "--dry-run", "exchange", "refs/heads/main:refs/heads/dry-run-target")
            _assert_ref_absent(repo, "refs/heads/dry-run-target")

    try_address()
    if address == "other":
        assert invoke(repo, "apply", approval(item))["status"] == "removed"
        _assert_absent(path, admin)
    else:
        _assert_protected(selected(repo), "another ref uses this registration")
        invoke(repo, "apply", approval(item), error="observation changed")
        assert admin.is_dir()
    try_address()


def _git_reader(scenario, location):
    side = {"client-reads-receiver": "receiving", "receiver-reads-client": "tracking"}.get(location, location)
    owner = "server" if location in {"receiving", "receiver-reads-client"} else "client"
    repo, source, ref, request = setup_ref_removal(partial(scenario, reader=owner), side)
    return repo, source, ref, request, repo.parent / "viewer"


def _other_source(repo, source, ref):
    other = repo.parent / "independent.git"
    git(repo, "clone", "--bare", "--no-local", str(source), str(other))
    git(other, "update-ref", ref, "main")
    return other


def _check_reader_cleanup(repo, request, selection, *, location, removable, reason):
    operation, packet = selection
    before = _target_tips(repo, request)
    assert len(set(before)) == 1, before
    if removable:
        assert invoke(repo, operation, packet)["status"] == "removed"
        _assert_removed_refs(repo, request)
    else:
        _expect_source(repo, request, packet, reason=reason, location=location, before=before)


def _push_preview(viewer, remote, expression, case=None):
    """Compare the source, destination and commit without updating the receiver."""
    with pytest.MonkeyPatch.context() as patch:
        patch.setenv("LC_ALL", "C")
        patch.setenv("LANGUAGE", "C")
        result = git(viewer, "push", "--dry-run", "--porcelain", remote, check=False)
    if case in {"detached", "disabled"}:
        reason = {
            "detached": "HEAD does not point to a branch",
            "disabled": "push.default is 'nothing'",
        }[case]
        assert result.returncode == 128 and reason in result.stderr, result
        return None
    if case == "volume" and result.returncode:
        assert result.returncode == 1 and f"src refspec {expression} does not match any" in result.stderr, result
        return None
    assert result.returncode == 0, result
    refs = [line.split("\t")[1] for line in result.stdout.splitlines() if line.count("\t") >= 2]
    assert len(refs) == 1, result
    tip = git(viewer, "rev-parse", "--verify", "--end-of-options", expression).stdout.strip()
    return refs[0], tip


@pytest.mark.parametrize(
    "location", ["branch", "tracking", "receiving", "client-reads-receiver", "receiver-reads-client"]
)
@pytest.mark.parametrize("variant", ["exact", "short", "extra", "no-destination", "wildcard", "other"])
def test_s7_s12b_positive_fetch_requires_its_exact_source(scenario, location, variant):
    repo, source, ref, request, viewer = _git_reader(scenario, location)
    if variant == "other":
        source = _other_source(repo, source, ref)
    selection = _selection(repo, request)
    if variant in {"extra", "no-destination"}:
        configure_source(viewer, str(source), "refs/heads/main", fetch="+refs/heads/main:refs/catalog/main")
    else:
        git(viewer, "config", "--worktree", "remote.alias.url", str(source))
    name = ref.removeprefix("refs/heads/").removeprefix("refs/remotes/") if variant == "short" else ref
    mapping = {"wildcard": "+refs/*:refs/catalog/*", "no-destination": name}.get(
        variant, "+" + name + ":refs/catalog/input"
    )
    git(viewer, "config", "--worktree", "--add", "remote.alias.fetch", mapping)
    # A wildcard need not keep the feature alive. Its main entry must survive.
    observed = "refs/heads/main" if variant == "wildcard" else ref
    before = _fetch_input(viewer, source, observed, remote="alias", merge=False)
    _check_reader_cleanup(
        repo,
        request,
        selection,
        location=location,
        removable=variant in {"wildcard", "other"},
        reason="configured merge or fetch source",
    )
    assert _fetch_input(viewer, source, observed, remote="alias", merge=False) == before


@pytest.mark.parametrize("location", ["branch", "tracking", "receiving"])
@pytest.mark.parametrize("variant", ["exact", "short", "same", "typed", "ancestor", "wildcard", "oid", "other"])
def test_s7_s12b_configured_push_reads_its_local_source(scenario, location, variant):
    repo, _, ref, request, viewer = _git_reader(scenario, location)
    target = repo.parent / "publish.git"
    git(repo, "init", "--bare", str(target))
    selection = _selection(repo, request)
    git(viewer, "config", "--worktree", "remote.export.url", str(target))
    short = ref.removeprefix("refs/heads/").removeprefix("refs/remotes/")
    if variant == "other":
        git(viewer, "branch", short + "-independent", "main")
    name = {
        "short": short,
        "typed": short + "^{commit}",
        "ancestor": ref + "~0",
        "other": short + "-independent",
    }.get(variant, ref)
    if variant == "oid":
        name = _read_tip(viewer, ref)
    rule = {"same": ref, "wildcard": "refs/heads/*:refs/heads/*"}.get(variant, "+" + name + ":refs/heads/export")
    git(viewer, "config", "--worktree", "remote.export.push", rule)

    def preview():
        if variant == "wildcard":
            result = git(viewer, "push", "--dry-run", "--porcelain", "export")
            assert "\trefs/heads/main:refs/heads/main\t" in result.stdout
            return None
        preview = _push_preview(viewer, "export", name)
        source = {"short": ref, "other": "refs/heads/" + name}.get(variant, name)
        destination = ref if variant == "same" else "refs/heads/export"
        assert preview[0] == f"{source}:{destination}", preview
        return preview

    before = preview()
    _check_reader_cleanup(
        repo,
        request,
        selection,
        location=location,
        removable=variant in {"other", "oid", "wildcard"},
        reason="configured push source",
    )
    assert preview() == before
    assert not git(target, "for-each-ref").stdout


@pytest.mark.parametrize(
    "location", ["branch", "tracking", "receiving", "client-reads-receiver", "receiver-reads-client"]
)
@pytest.mark.parametrize("style", ["initial", "later", "other"])
def test_s7_s12b_configured_source_of_an_unborn_reader(scenario, location, style):
    repo, source, ref, request, viewer = _git_reader(scenario, location)
    if style == "other":
        source = _other_source(repo, source, ref)
    selection = _selection(repo, request)
    git(viewer, "symbolic-ref", "HEAD", "refs/heads/pending")
    assert git(viewer, "rev-parse", "--verify", "--quiet", "HEAD", check=False).returncode == 1
    settings = [
        ("remote", "seed", "url", str(source)),
        ("remote", "seed", "fetch", "+refs/*:refs/catalog/*"),
        ("branch", "pending", "remote", "seed"),
    ]
    if style == "later":
        settings.append(("branch", "pending", "merge", "refs/heads/main"))
    settings.append(("branch", "pending", "merge", ref))
    _reader_settings(viewer, settings)
    before = _fetch_input(viewer, source, ref)
    _check_reader_cleanup(
        repo,
        request,
        selection,
        location=location,
        removable=style == "other",
        reason="configured merge or fetch source",
    )
    assert _fetch_input(viewer, source, ref) == before


@pytest.mark.parametrize("kind", ["alias", "uri", "short", "later", "unmapped", "unrelated", "independent"])
def test_s12b_receiver_depends_on_the_client_tracking_source(scenario, kind):
    repo, source, ref, request, viewer = _git_reader(scenario, "receiver-reads-client")
    retained = None
    if kind == "unmapped":
        retained = _read_tip(repo, ref)
        git(repo, "config", "--unset-all", "remote.origin.fetch")
    if kind == "independent":
        source = _other_source(repo, source, ref)
    packet = deletion(request, invoke(repo, "remote", request))
    if kind == "unrelated":
        ref = "refs/heads/main"
    name = ref.removeprefix("refs/remotes/") if kind == "short" else ref
    configure_source(
        viewer,
        source.as_uri() if kind == "uri" else str(source),
        name,
        fetch="+refs/*:refs/catalog/*",
        later=kind == "later",
    )
    before = _fetch_input(viewer, source, ref)
    if kind in {"unmapped", "unrelated", "independent"}:
        assert invoke(repo, "remote", packet)["status"] == "removed"
        _assert_removed_refs(repo, request, retained=retained)
    else:
        _expect_source(
            repo, request, packet, location="receiver-reads-client", reason="configured merge or fetch source"
        )
    assert _fetch_input(viewer, source, ref) == before


@pytest.mark.parametrize("position", ["client", "receiver"])
@pytest.mark.parametrize("style", ["head", "uri", "partial", "empty", "literal", "link"])
def test_s12b_verify_actual_supplier_when_a_nonrepository_has_head(scenario, position, style):
    repo, server, ref, request = setup_ref_removal(scenario, "receiving")
    viewer = add_reader(server if position == "receiver" else repo)
    literal = server.with_suffix("")
    if style == "literal":
        git(repo, "clone", "--bare", "--no-local", str(server), str(literal))
    elif style == "link":
        link(server, literal)
    else:
        literal.mkdir()
        if style != "empty":
            (literal / "HEAD").write_text("ref: refs/heads/main\n" if style == "partial" else "ordinary file\n")
    packet = deletion(request, invoke(repo, "remote", request))
    configure_source(
        viewer, literal.as_uri() if style == "uri" else str(literal), ref, fetch="+refs/heads/*:refs/catalog/*"
    )
    provider = literal if style == "literal" else server
    before = _fetch_input(viewer, provider, ref)
    if style == "literal":
        assert invoke(repo, "remote", packet)["status"] == "removed"
        _assert_removed_refs(repo, request, server=server)
    else:
        error = "redirect" if style == "link" else "configured merge or fetch source"
        tips = _target_tips(repo, request)
        invoke(repo, "remote", packet, error=error)
        assert _target_tips(repo, request) == tips
    assert _fetch_input(viewer, provider, ref) == before


@pytest.mark.parametrize(
    "place", ["relative", "absolute", "bare", "bare-subdir", "uri", "partial", "marker", "changed", "link"]
)
def test_s12a_resolve_suffix_past_a_nonrepository_directory(scenario, place):
    import os

    repo, server, request, tip = remote_setup(scenario, merged=True)
    cwd = repo
    if place.startswith("bare"):
        client = repo.parent / "caller.git"
        git(repo, "clone", "--bare", "--no-local", str(repo), str(client))
        git(client, "config", "remote.origin.fetch", "+refs/heads/*:refs/remotes/origin/*")
        cwd = client / "inner" if place == "bare-subdir" else client
        cwd.mkdir(exist_ok=True)
    literal = server.with_suffix("")
    literal.mkdir()
    if place == "partial":
        (literal / "HEAD").write_text("unrelated\n")
    elif place == "marker":
        (literal / ".git").mkdir()
    elif place == "link":
        moved = repo.parent / "actual.git"
        server.rename(moved)
        link(moved, server)
    url = {"absolute": str(literal), "uri": literal.as_uri()}.get(place, Path(os.path.relpath(literal, cwd)).as_posix())
    git(cwd, "remote", "set-url", "origin", url)
    assert git(cwd, "ls-remote", "origin", "refs/heads/" + FEATURE).stdout.startswith(tip)
    if place == "link":
        invoke(cwd, "remote", request, error="redirect")
        assert git(moved, "rev-parse", FEATURE).stdout.strip() == tip
        return
    packet = deletion(request, invoke(cwd, "remote", request))
    if place == "changed":
        git(repo, "clone", "--bare", "--no-local", str(server), str(literal))
        invoke(cwd, "remote", packet, error="observation changed")
        assert all(git(p, "rev-parse", FEATURE).stdout.strip() == tip for p in (server, literal))
    else:
        assert invoke(cwd, "remote", packet)["status"] == "removed"
        _assert_removed_refs(cwd, request, server=server)


@pytest.mark.parametrize("count", [1, 4, 8])
@pytest.mark.parametrize("blocked", ["observer", "additional", "origin", "unrelated"])
def test_s7_s8_failed_dependency_reads_are_scoped_to_one_inventory(repo, monkeypatch, count, blocked):
    import os
    from collections import Counter

    from codexspec import cleanup_runtime as runtime

    names = [FEATURE + "-" + str(i) for i in range(count)]
    inactive_workspaces(repo, names, retired=names[1::2])
    viewer = add_reader(repo)
    admin = Path(git(viewer, "rev-parse", "--absolute-git-dir").stdout.strip())
    monkeypatch.chdir(repo)
    owner = runtime.Repository()
    original = runtime.ref_rows
    observe = runtime.mapped_merge
    origin = runtime.fetch_origin
    counts = Counter()
    obstructed = True

    def rows(*args, **kw):
        if kw.get("git_dir"):
            counts["queries"] += 1
        return original(*args, **kw)

    def additional(*args, **kw):
        counts["additional"] += 1
        if obstructed and blocked == "additional":
            raise runtime.BlockedError("unresolved additional input")
        return observe(*args, **kw)

    def resolve(*args, **kw):
        counts["origin"] += 1
        if obstructed:
            raise OSError("inaccessible supplier")
        return origin(*args, **kw)

    monkeypatch.setattr(runtime, "ref_rows", rows)
    monkeypatch.setattr(runtime, "mapped_merge", additional)
    monkeypatch.setattr(runtime, "fetch_origin", resolve)
    if blocked == "additional":
        git(repo, "config", "branch.reader.remote", ".")
        git(repo, "config", "--add", "branch.reader.merge", "refs/heads/main")
        git(repo, "config", "--add", "branch.reader.merge", "refs/heads/reader")
    if blocked == "origin":
        git(viewer, "config", "--worktree", "remote.upstream.url", "https://example.invalid/upstream")
        for i, name in enumerate(names):
            branch = "observer-" + str(i)
            git(viewer, "branch", "--no-track", branch, "main")
            git(viewer, "config", "--worktree", f"branch.{branch}.remote", "upstream")
            git(viewer, "config", "--worktree", f"branch.{branch}.merge", "refs/heads/" + name)
    history = admin / "ORIG_HEAD"
    history.unlink(missing_ok=True)
    source = repo.parent / "regular"
    tip = git(repo, "rev-parse", "HEAD").stdout.strip()
    source.write_text(tip + "\n")
    if blocked == "observer":
        os.link(source, history)
    initial = runtime.branch_inventory(owner, None)
    assert len(initial) == count
    assert all(bool(item["operation"]) == (blocked == "unrelated") for item in initial)
    assert len({item["reason"] for item in initial}) == 1 or blocked == "unrelated"
    first = counts.copy()
    history.unlink(missing_ok=True)
    obstructed = False
    counts.clear()
    fresh = runtime.branch_inventory(owner, None)
    assert len(fresh) == count and all(item["operation"] for item in fresh)
    assert counts["queries"] == 2 and counts["origin"] == int(blocked == "origin")
    packet = approval(next(item for item in fresh if item["id"] == names[0]))
    if blocked != "unrelated":
        os.link(source, history)
        with pytest.raises(runtime.BlockedError, match="changed"):
            runtime.apply(owner, packet)
        _assert_tip(repo, "refs/heads/" + names[0], tip)
    else:
        assert runtime.apply(owner, packet)["status"] == "removed"
        _assert_ref_absent(repo, "refs/heads/" + names[0])
    assert first["queries"] == (1 if blocked == "observer" else 2)
    assert first["additional"] == int(blocked == "additional")
    assert first["origin"] == int(blocked == "origin")


@pytest.mark.parametrize("directive", ["branch.reader.remote", "branch.reader.pushRemote", "remote.pushDefault"])
@pytest.mark.parametrize("kind", ["checkout", "gitfile", "admin", "missing", "rewrite", "distinct", "other"])
def test_s7_s8_direct_worktree_transport_settings(checkout_reader, directive, kind):
    import os

    repo, target, viewer = checkout_reader
    admin = Path(git(target, "rev-parse", "--absolute-git-dir").stdout.strip())
    if kind == "missing":
        target.rename(repo.parent / "gone")
    row = selected(repo)
    assert row["operation"] == ("remove-registration" if kind == "missing" else "remove-worktree")
    push = directive != "branch.reader.remote"
    relative = Path(os.path.relpath(target, viewer)).as_posix()
    value = {"gitfile": (target / ".git").as_uri(), "admin": str(admin), "missing": str(admin), "other": str(repo)}.get(
        kind, relative
    )
    if kind in ("rewrite", "distinct"):
        value = "place/seed"
        rule = "pushInsteadOf" if push else "insteadOf"
        git(viewer, "config", "--worktree", "url." + str(repo.parent) + "/." + rule, "place/")
        git(viewer, "config", "--worktree", "url." + str(target) + "." + rule, value)
        if push:
            git(viewer, "config", "--worktree", "url." + str(repo) + ".insteadOf", value)
        if kind == "distinct":
            git(viewer, "config", "--worktree", "remote." + value + ".url", str(repo))
    git(viewer, "config", "--worktree", directive, value)

    def check():
        if push:
            result = git(viewer, "-c", "push.default=current", "push", "--dry-run", "--porcelain")
            assert "\trefs/heads/reader:refs/heads/reader\t" in result.stdout, result
        else:
            _fresh_fetch(viewer)

    check()
    if kind in ("distinct", "other"):
        assert invoke(repo, "apply", approval(row))["status"] == "removed"
        _assert_absent(target, admin)
    else:
        _assert_protected(selected(repo), "another ref uses this registration")
        invoke(repo, "apply", approval(row), error="observation changed")
        assert admin.is_dir()
    check()


@pytest.mark.parametrize("use", ["fetch", "push", "tagOpt", "http", "https", "ssh"])
def test_s7_s8_named_remote_without_a_url_and_unrelated_hosts(checkout_reader, use):
    import os

    repo, target, viewer = checkout_reader
    row = selected(repo)
    name = Path(os.path.relpath(target, viewer)).as_posix()
    if use in ("http", "https", "ssh"):
        admin = Path(git(target, "rev-parse", "--absolute-git-dir").stdout.strip())
        git(viewer, "config", "--worktree", "remote.outside.url", use + "://example.invalid/project")
        assert invoke(repo, "apply", approval(row))["status"] == "removed"
        _assert_absent(target, admin)
        return
    value = {
        "fetch": "+refs/heads/*:refs/catalog/*",
        "push": "refs/heads/main:refs/heads/dry-run-only",
        "tagOpt": "--tags",
    }[use]
    git(viewer, "config", "--worktree", f"remote.{name}.{use}", value)

    def check():
        if use == "push":
            git(viewer, "push", "--dry-run", name)
            _assert_ref_absent(repo, "refs/heads/dry-run-only")
        else:
            _fresh_fetch(viewer, name)

    check()
    _assert_protected(selected(repo), "another ref uses this registration")
    invoke(repo, "apply", approval(row), error="observation changed")
    check()


@pytest.mark.parametrize("kind", ["checkout", "missing", "expression", "primary"])
def test_s7_s8_registration_is_a_push_revision_source(checkout_reader, kind):
    repo, target, viewer = checkout_reader
    admin = Path(git(target, "rev-parse", "--absolute-git-dir").stdout.strip())
    if kind == "missing":
        target.rename(repo.parent / "missing")
    row = selected(repo)
    server = repo.parent / "independent.git"
    git(repo, "init", "--bare", str(server))
    git(viewer, "config", "--worktree", "remote.publish.url", str(server))
    source = "main-worktree/HEAD" if kind == "primary" else f"worktrees/{admin.name}/HEAD"
    if kind == "expression":
        source += "~0"
    git(viewer, "config", "--worktree", "remote.publish.push", source + ":refs/heads/demo")
    git(viewer, "push", "--dry-run", "publish")
    if kind == "primary":
        assert invoke(repo, "apply", approval(row))["status"] == "removed"
        _assert_absent(target, admin)
    else:
        _assert_protected(selected(repo), "another ref uses this registration")
        invoke(repo, "apply", approval(row), error="observation changed")
        assert admin.is_dir()
    git(viewer, "push", "--dry-run", "publish")
    assert not git(server, "for-each-ref").stdout


@pytest.mark.parametrize("location", ["branch", "tracking", "receiving"])
@pytest.mark.parametrize("kind", ["short", "full", "first", "revision", "packed"])
def test_s7_s12b_check_the_resolved_push_source_on_this_volume(scenario, location, kind):
    repo, source, ref, request, viewer = _git_reader(scenario, location)
    server = repo.parent / "target.git"
    git(repo, "init", "--bare", str(server))
    if kind == "packed":
        git(source, "pack-refs", "--all")
    operation, packet = _selection(repo, request)
    short = ref.removeprefix("refs/heads/").removeprefix("refs/remotes/")
    name = {"short": short.swapcase(), "revision": short.swapcase() + "~0", "first": "REFS" + ref[4:]}.get(
        kind, ref.swapcase()
    )
    git(viewer, "config", "--worktree", "remote.publish.url", str(server))
    git(viewer, "config", "--worktree", "remote.publish.push", name + ":refs/heads/demo")

    def dry_run():
        return _push_preview(viewer, "publish", name, "volume")

    before = dry_run()
    if before:
        _expect_source(repo, request, packet, location=location, reason="configured push source")
        _assert_tip(source, ref, before[1])
    else:
        assert invoke(repo, operation, packet)["status"] == "removed"
        _assert_removed_refs(repo, request)
    assert dry_run() == before
    assert not git(server, "for-each-ref").stdout


@pytest.mark.parametrize("count", [1, 4, 8])
@pytest.mark.parametrize("kind", ["checkout", "branch", "record"])
def test_s7_s8_in_progress_readers_are_shared_and_renewed(repo, monkeypatch, count, kind):
    import os

    from codexspec import cleanup_runtime as runtime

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


@pytest.mark.parametrize("location", ["branch", "tracking", "receiving"])
@pytest.mark.parametrize("reader", ["pending", "existing", "second", "independent"])
def test_s7_s12b_unborn_reader_keeps_its_mapped_upstream(scenario, location, reader):
    repo, source, ref, request, viewer = _git_reader(scenario, location)
    other = _other_source(repo, source, ref)
    prefix = ref.removesuffix(FEATURE)
    requested = "control" if reader == "independent" else FEATURE
    alias = "refs/heads/src-" + requested
    git(other, "update-ref", alias, "main")
    branch = "reader" if reader == "existing" else "pending"
    if reader != "existing":
        git(viewer, "symbolic-ref", "HEAD", "refs/heads/pending")
        assert git(viewer, "rev-parse", "--verify", "--quiet", "HEAD", check=False).returncode == 1
    if reader in {"independent", "second"}:
        git(source, "update-ref", prefix + "control", ref)
    if reader == "second":
        git(other, "update-ref", "refs/heads/src-control", "main")
    operation, packet = _selection(repo, request)
    settings = [
        ("remote", "seed", "url", str(other)),
        ("remote", "seed", "fetch", "+refs/heads/src-*:" + prefix + "*"),
        ("branch", branch, "remote", "seed"),
    ]
    if reader == "second":
        settings.append(("branch", branch, "merge", "refs/heads/src-control"))
    settings.append(("branch", branch, "merge", alias))
    _reader_settings(viewer, settings)
    expected = prefix + ("control" if reader == "second" else requested)

    def check_upstreams():
        expressions = [branch + "@{upstream}"]
        if reader == "pending":
            expressions.append("@{upstream}")
        for expression in expressions:
            found = git(viewer, "rev-parse", "--verify", "--symbolic-full-name", expression)
            assert found.stdout.strip() == expected, expression

    check_upstreams()
    if reader == "independent":
        assert invoke(repo, operation, packet)["status"] == "removed"
        _assert_removed_refs(repo, request)
    else:
        before = _target_tips(repo, request)
        if request:
            invoke(repo, "remote", request, error=DEPENDENCY[location])
            invoke(repo, operation, packet, error=DEPENDENCY[location])
        else:
            _assert_protected(selected(repo), DEPENDENCY["branch"])
            invoke(repo, operation, packet, error="observation changed")
        assert _target_tips(repo, request) == before
    check_upstreams()


@pytest.mark.parametrize("form", ["checkout", "absolute", "relative", "suffix", "linked"])
def test_s12b_second_view_of_sender_must_not_be_contacted(scenario, monkeypatch, form):
    import os

    from codexspec import cleanup_runtime as runtime

    repo, server, request, tip = remote_setup(scenario, merged=True)
    caller = workspace(repo, OTHER)[0] if form == "linked" else repo
    parent = repo.parent / "alternate view"
    parent.mkdir()
    path = parent / "second.git"
    if form == "checkout":
        git(repo, "clone", "--no-local", str(server), str(path))
        git(path, "branch", FEATURE, tip)
        admin = path / ".git"
    else:
        server.rename(path)
        admin = path
    url = {"relative": os.path.relpath(path, caller), "suffix": str(path.with_suffix(""))}.get(form, str(path))
    git(repo, "remote", "set-url", "origin", url)
    monkeypatch.chdir(caller)
    owner = runtime.Repository()
    packet = deletion(request, runtime.remote(owner, request))
    alias = {admin: owner.common}
    if form == "checkout":
        alias[path] = repo

    def other_view(original):
        def lookup(p, *args, **kwargs):
            if not isinstance(p, int) and not kwargs.get("dir_fd"):
                p = alias.get(Path(os.fsdecode(p)), p)
            return original(p, *args, **kwargs)

        return lookup

    # Model a directory alias under a mounted parent, without mounting anything.
    monkeypatch.setattr(runtime, "mounts", lambda: {parent})
    monkeypatch.setattr(os, "stat", other_view(os.stat))
    monkeypatch.setattr(os, "lstat", other_view(os.lstat))
    assert runtime.directory_id(admin) == owner.common_id
    original = runtime.git

    def forbid_transport(*args, **kwargs):
        assert not kwargs.get("transport"), "a local self-target was contacted"
        return original(*args, **kwargs)

    monkeypatch.setattr(runtime, "git", forbid_transport)
    for message in (request, packet):
        with pytest.raises(runtime.BlockedError, match="local endpoint"):
            runtime.remote(owner, message)
    assert git(path, "rev-parse", "refs/heads/" + FEATURE).stdout.strip() == tip


@pytest.mark.parametrize("kind", ["empty", "relative", "file", "partial", "shallow", "late", "independent"])
def test_s12b_actual_bare_receiver_before_suffix_with_invalid_inner_marker(scenario, kind):
    import os

    repo, server, request, tip = remote_setup(scenario, merged=True)
    literal = server.with_suffix("")
    ref = "refs/heads/" + FEATURE
    if kind == "shallow":
        git(repo, "commit", "--allow-empty", "-m", "later default")
        git(repo, "push", "origin", "main")
    address = {"relative": os.path.relpath(literal, repo), "file": literal.as_uri()}.get(kind, str(literal))
    git(repo, "remote", "set-url", "origin", address)
    original = deletion(request, invoke(repo, "remote", request))
    git(repo, "clone", "--bare", "--no-local", str(server), str(literal))
    git(literal, "update-ref", "refs/heads/only-here", tip)
    if kind == "shallow":
        (literal / "shallow").write_text(git(literal, "rev-parse", "main").stdout)
    elif kind not in {"independent", "late"}:
        git(literal, "symbolic-ref", "ORIG_HEAD", ref)
    marker = literal / ".git"
    marker.mkdir()
    if kind == "partial":
        (marker / "HEAD").write_text("ref: refs/heads/main\n")
    assert git(repo, "ls-remote", "origin", "refs/heads/only-here").stdout.startswith(tip)
    if kind in {"late", "independent"}:
        invoke(repo, "remote", original, error="observation changed")
        current = deletion(request, invoke(repo, "remote", request))
        assert current["snapshot"] != original["snapshot"]
        if kind == "independent":
            assert invoke(repo, "remote", current)["status"] == "removed"
            _assert_ref_absent(repo, ref, "--git-dir=" + str(literal))
            _assert_ref_absent(repo, "refs/remotes/origin/" + FEATURE)
    elif kind == "shallow":
        current = invoke(repo, "remote", request)
        assert current["merged"] is False and current["snapshot"] is None
        invoke(repo, "remote", original, error="not merged")
    else:
        for payload in (request, original):
            invoke(repo, "remote", payload, error=DEPENDENCY["receiving"])
    if kind != "independent":
        assert git(repo, "--git-dir=" + str(literal), "rev-parse", ref).stdout.strip() == tip
    assert git(server, "rev-parse", ref).stdout.strip() == tip


@pytest.mark.parametrize(
    "location", ["branch", "tracking", "receiving", "client-reads-receiver", "receiver-reads-client"]
)
@pytest.mark.parametrize("kind", ["first", "second", "exact", "independent"])
def test_s7_s12b_admin_reader_with_unusable_inner_marker(scenario, location, kind):
    repo, source, ref, request, viewer = _git_reader(scenario, location)
    admin = Path(git(source, "rev-parse", "--absolute-git-dir").stdout.strip())
    if admin.name != ".git":
        # The transport names the outer checkout. The observer names its Git directory.
        outer = repo.parent / "receiver"
        outer.mkdir()
        admin = admin.rename(outer / ".git")
        if location == "receiving":
            rewrite_gitfile(viewer / ".git", f"gitdir: {(admin / 'worktrees' / viewer.name).as_posix()}\n")
        git(repo, "remote", "set-url", "origin", str(outer))
    operation, packet = _selection(repo, request)
    (admin / ".git").mkdir()
    address = _other_source(repo, admin, ref) if kind == "independent" else admin
    if kind == "exact":
        git(viewer, "config", "--worktree", "remote.alias.url", str(address))
        git(viewer, "config", "--worktree", "remote.alias.fetch", ref + ":refs/catalog/required")
    else:
        configure_source(viewer, str(address), ref, later=kind == "second", fetch="+refs/*:refs/catalog/*")
    fetch = ("fetch", "--dry-run", "--no-tags", "--no-write-fetch-head", "alias", ref)
    git(viewer, *fetch)
    if kind == "independent":
        assert invoke(repo, operation, packet)["status"] == "removed"
        _assert_removed_refs(repo, request, server=admin if source != repo else None)
    else:
        _expect_source(
            repo,
            request,
            packet,
            location=location,
            server=admin if source != repo else None,
            reason="configured merge or fetch source",
        )
    git(viewer, *fetch)


@pytest.mark.parametrize("location", ["branch", "linked", "receiving"])
@pytest.mark.parametrize("kind", ["prior", "earlier", "typed", "zero-padded", "independent", "detached", "reflog"])
def test_s7_s12b_push_from_a_previous_checkout(scenario, location, kind):
    if location == "branch":
        repo, source, ref, request = setup_ref_removal(scenario, location)
        viewer = repo
    else:
        repo, source, ref, request, viewer = _git_reader(scenario, "branch" if location == "linked" else location)
    default = "main" if viewer == repo else "reader"
    git(viewer, "config", "core.logAllRefUpdates", "true")
    if location == "receiving":
        git(viewer, "config", "--worktree", "core.bare", "false")
        git(viewer, "config", "user.name", "Observer")
        git(viewer, "config", "user.email", "observer@example.invalid")
    if kind == "independent":
        git(viewer, "switch", "-c", "other", default)
    elif kind == "detached":
        git(viewer, "switch", "--detach", ref)
    else:
        git(viewer, "switch", FEATURE)
    git(viewer, "switch", default)
    if kind == "earlier":
        git(viewer, "switch", "-c", "later")
    operation, packet = _selection(repo, request)
    destination = repo.parent / "empty.git"
    git(repo, "init", "--bare", str(destination))
    flags = ["--worktree"] if viewer != repo else []
    expression = {"earlier": "@{-2}", "typed": "@{-1}~0", "zero-padded": "@{-01}", "reflog": "HEAD@{0}"}.get(
        kind, "@{-1}"
    )
    git(viewer, "config", *flags, "remote.export.url", str(destination))
    git(viewer, "config", *flags, "remote.export.push", expression + ":refs/heads/export")
    preview = _push_preview(viewer, "export", expression)
    assert preview is not None
    if kind in {"independent", "detached", "reflog"}:
        assert invoke(repo, operation, packet)["status"] == "removed"
        _assert_removed_refs(repo, request)
    else:
        _expect_source(
            repo, request, packet, location="receiving" if request else "branch", reason="configured push source"
        )
        _assert_tip(source, ref, preview[1])
    assert _push_preview(viewer, "export", expression) == preview
    assert not git(destination, "for-each-ref").stdout


def _remote_file(repo, kind, name, address, ref, *, push=False):
    definition = repo / kind / name
    definition.parent.mkdir(exist_ok=True)
    if kind == "remotes":
        rule = "Push: " + ref + ":refs/heads/sent" if push else "Pull: " + ref + ":refs/catalog/read"
        definition.write_text(f"URL: {address}\n{rule}\n")
    else:
        definition.write_text(f"{address}#{ref.removeprefix('refs/heads/')}\n")


def _prove_unsupported(viewer, providers):
    # Check ordinary configuration and legacy discovery independently.
    import tempfile

    with tempfile.TemporaryDirectory(prefix="legacy-check-", dir=viewer.parent) as d:
        control = Path(d)
        git(viewer, "init", str(control))
        git(control, "remote", "add", "ordinary", str(viewer))
        assert git(control, "remote", "get-url", "ordinary").stdout.strip() == str(viewer)
        assert git(control, "ls-remote", "ordinary", "HEAD").stdout.strip()
        for provider in providers:
            marker = control / ".git" / provider / "isolated"
            marker.parent.mkdir(exist_ok=True)
            marker.write_text(f"URL: {viewer}\n" if provider == "remotes" else f"{viewer}#main\n", encoding="utf-8")
            assert git(control, "remote", "get-url", "isolated", check=False).returncode
            assert git(control, "ls-remote", "isolated", check=False).returncode
            marker.unlink()


def _remote_file_command(viewer, name, push, *, common, providers, empty=False):
    for directory in providers:
        file = common / directory / name
        assert file.is_file(), file
        if not (directory == "remotes" and empty):
            assert file.read_bytes().strip(), file
    command = (
        ("push", "--dry-run", name) if push else ("fetch", "--dry-run", "--no-tags", "--no-write-fetch-head", name)
    )
    active = git(viewer, "remote", "get-url", "--", name, check=False)
    if active.returncode:
        # Git builds that have retired these definitions must not create a reader.
        _prove_unsupported(viewer, providers)
        assert git(viewer, *command, check=False).returncode
        return None
    return command


@pytest.mark.parametrize("provider", ["remotes", "branches"])
@pytest.mark.parametrize(
    "case", ["primary", "linked", "admin", "push", "rewrite", "push-only", "override", "independent"]
)
def test_s7_s8_file_based_remote_still_uses_the_checkout(repo, provider, case):
    checkout, _ = workspace(repo)
    viewer = repo if case == "primary" else add_reader(repo)
    admin = Path(git(checkout, "rev-parse", "--absolute-git-dir").stdout.strip())
    peer = repo.parent / "other.git"
    git(repo, "clone", "--bare", "--no-local", str(repo), str(peer))
    packet = approval(selected(repo))
    name = "exchange"
    address = {"admin": admin, "independent": peer}.get(case, checkout)
    if case == "rewrite":
        git(repo, "config", f"url.{checkout}.insteadOf", "fixture:")
        address = "fixture:"
    if case in {"push-only", "override"}:
        option = "pushurl" if case == "push-only" else "url"
        git(repo, "config", f"remote.{name}.{option}", str(peer))
    _remote_file(repo / ".git", provider, name, address, "refs/heads/main", push=case == "push")
    command = _remote_file_command(viewer, name, case == "push", common=repo / ".git", providers=[provider])
    if command:
        git(viewer, *command)
    if command is None or case in {"independent", "override"}:
        assert invoke(repo, "apply", packet)["status"] == "removed"
        _assert_absent(checkout, admin)
    else:
        _assert_protected(selected(repo), "another ref uses this registration")
        invoke(repo, "apply", packet, error="observation changed")
        assert checkout.is_dir() and admin.is_dir()
    if command:
        git(viewer, *command)
    _assert_ref_absent(repo, "refs/heads/sent")


@pytest.mark.parametrize(
    "location,provider,push",
    [
        ("branch", "remotes", False),
        ("branch", "remotes", True),
        ("branch", "branches", False),
        ("tracking", "remotes", False),
        ("tracking", "remotes", True),
        ("receiving", "remotes", False),
        ("receiving", "remotes", True),
        ("receiving", "branches", False),
        ("client-reads-receiver", "remotes", False),
        ("client-reads-receiver", "branches", False),
        ("receiver-reads-client", "remotes", False),
    ],
)
def test_s7_s12b_file_based_remote_exact_inputs(scenario, location, provider, push):
    repo, source, ref, request, viewer = _git_reader(scenario, location)
    operation, packet = _selection(repo, request)
    address = repo.parent / "other.git" if push else source
    if push:
        git(repo, "init", "--bare", str(address))
    common = Path(git(viewer, "rev-parse", "--path-format=absolute", "--git-common-dir").stdout.strip())
    _remote_file(common, provider, "exchange", address, ref, push=push)
    command = _remote_file_command(viewer, "exchange", push, common=common, providers=[provider])
    if command:
        git(viewer, *command)
        _expect_source(
            repo,
            request,
            packet,
            location=location,
            reason="configured push source" if push else "configured merge or fetch source",
        )
        git(viewer, *command)
    else:
        assert invoke(repo, operation, packet)["status"] == "removed"
        _assert_removed_refs(repo, request)
    if push:
        assert not git(address, "for-each-ref").stdout


@pytest.mark.parametrize(
    "mode",
    ["default", "empty-first", "other-first", "config", "url-only", "unused", "primary-only", "viewer-only", "both"],
)
def test_s7_file_based_remote_precedence_and_implicit_head(scenario, mode):
    repo, source, ref, _ = setup_ref_removal(scenario, "branch")
    viewer = add_reader(source)
    peer = _other_source(repo, source, ref)
    item = selected(repo)
    admin = source / ".git"
    name = "exchange"
    git(viewer, "config", "--worktree", "init.defaultBranch", FEATURE)
    _remote_file(admin, "branches", name, source, ref)
    if mode == "default":
        (admin / "branches" / name).write_text(str(source) + "\n")
    if mode in {"other-first", "empty-first", "url-only", "unused"}:
        _remote_file(admin, "remotes", name, peer, ref)
        if mode == "empty-first":
            (admin / "remotes" / name).write_text("")
        if mode == "url-only":
            (admin / "remotes" / name).write_text("URL: " + str(peer) + "\n")
        if mode == "unused":
            (admin / "remotes" / name).write_text("URL: " + str(peer) + "\nPull: refs/heads/main\n")
    if mode == "config":
        git(repo, "config", "remote.exchange.url", str(peer))
    if mode in {"viewer-only", "both"}:
        git(viewer, "config", "--worktree", "remote.exchange.url", str(peer))
    if mode in {"primary-only", "both"}:
        git(repo, "config", "--worktree", "remote.exchange.url", str(peer))
    providers = (
        ["branches", "remotes"] if mode in {"other-first", "empty-first", "url-only", "unused"} else ["branches"]
    )
    command = _remote_file_command(viewer, name, False, common=admin, providers=providers, empty=mode == "empty-first")
    primary = (
        _remote_file_command(repo, name, False, common=admin, providers=providers)
        if mode in {"config", "viewer-only", "primary-only", "both"}
        else None
    )
    if command:
        git(viewer, *command)
    if primary:
        git(repo, *primary)
    if (command and mode in {"default", "empty-first", "primary-only"}) or (primary and mode == "viewer-only"):
        _assert_protected(selected(repo), "configured merge or fetch source")
        invoke(repo, "apply", approval(item), error="observation changed")
        _assert_tip(repo, ref, item["tip"])
    else:
        assert invoke(repo, "apply", approval(item))["status"] == "removed"
        _assert_ref_absent(repo, ref)
    if command:
        git(viewer, *command)
    if primary:
        git(repo, *primary)


@pytest.mark.parametrize("provider", ["remotes", "branches"])
@pytest.mark.parametrize("replacement", ["hardlink", "symlink", "mount", "directory"])
def test_s7_s8_protect_unverifiable_file_remote_inputs(scenario, monkeypatch, provider, replacement):
    import os

    from codexspec import cleanup_runtime as runtime

    repo, source, ref, _ = setup_ref_removal(scenario, "branch")
    item = selected(repo)
    assert item["operation"] == "remove-branch" and item["snapshot"]
    _remote_file(repo / ".git", provider, "exchange", _other_source(repo, source, ref), ref)
    record = repo / ".git" / provider / "exchange"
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
    _assert_tip(source, ref, item["tip"])


def _file_endpoint(repo, bare, *, destination="origin", option="pushurl", retain_url=False, retain_fetch=False):
    git(repo, "config", "remote.origin." + option, str(bare) if option == "pushurl" else "--no-tags")
    if not retain_url:
        git(repo, "config", "--unset-all", "remote.origin.url")
    if not retain_fetch:
        git(repo, "config", "--unset-all", "remote.origin.fetch")
    record = repo / ".git/remotes/origin"
    record.parent.mkdir(exist_ok=True)
    record.write_text(f"URL: {bare}\n")
    if destination:
        record.write_text(record.read_text() + f"Pull: +refs/heads/*:refs/remotes/{destination}/*\n")
    actual = git(repo, "remote", "get-url", "--", "origin", check=False)
    if actual.returncode or actual.stdout.strip() != str(bare):
        # Broken setup must not look like a Git build that ignores .git/remotes.
        git(repo, "config", "--list", "--null")
        assert not retain_url and (actual.returncode or actual.stdout.strip() == "origin"), actual
        assert git(repo, "ls-remote", "origin", check=False).returncode
        probe = repo.parent / "probe"
        git(repo, "init", str(probe))
        git(probe, "remote", "add", "control", str(bare))
        assert git(probe, "remote", "get-url", "control").stdout.strip() == str(bare)
        assert git(probe, "ls-remote", "control", "HEAD").stdout.strip()
        remotes = probe / ".git/remotes"
        remotes.mkdir(exist_ok=True)
        (remotes / "legacy").write_text(f"URL: {bare}\n", encoding="utf-8")
        assert git(probe, "remote", "get-url", "legacy", check=False).returncode, actual
        assert git(probe, "ls-remote", "legacy", check=False).returncode, actual
        pytest.skip("Git ignores legacy .git/remotes files in a clean repository")
    assert git(repo, "remote", "get-url", "--push", "--", "origin").stdout.strip() == str(bare)
    return record


@pytest.mark.parametrize(
    "case",
    [
        "default",
        "tagopt",
        "linked",
        "custom",
        "unique",
        "late",
        "late-custom",
        "override",
        "none",
        "combined",
        "same-url",
        "removed",
        "same-default",
        "crlf",
        "with-push",
    ],
)
def test_s12b_file_endpoint_pruning_disclosed_before_approval(scenario, case):
    repo, bare, request, tip = remote_setup(scenario, merged=True)
    custom = case in {"custom", "late-custom", "override", "combined", "same-url"}
    destination = "catalog" if custom else "origin"
    initial = "" if case in {"late", "late-custom", "none"} else destination
    file = _file_endpoint(
        repo,
        bare,
        destination=initial,
        option="tagOpt" if case == "tagopt" else "pushurl",
        retain_url=case in {"override", "same-url"},
        retain_fetch=case in {"combined", "same-default"},
    )
    if case == "crlf":
        file.write_text(file.read_text(), newline="\r\n")
        assert b"\r\r\n" not in file.read_bytes()
    if case == "with-push":
        file.write_text(file.read_text() + "Push: refs/heads/main:refs/heads/main\n")
    ref = f"refs/remotes/{destination}/{FEATURE}"
    original = tip
    if case in {"unique", "custom", "late-custom", "late", "none", "override", "same-url"}:
        tree = git(repo, "rev-parse", "HEAD^{tree}").stdout.strip()
        original = git(repo, "commit-tree", "-m", "tracking only", tree).stdout.strip()
    git(repo, "update-ref", "--create-reflog", ref, original)
    log = repo / ".git/logs" / ref
    saved = log.read_bytes()
    caller = add_reader(repo) if case == "linked" else repo
    if case in {"custom", "combined", "unique"}:
        reason = (
            f"preserve unmerged local tracking history at {original}"
            if case == "unique"
            else "ambiguous endpoint tracking"
        )
        invoke(caller, "remote", request, error=reason)
    else:
        row = invoke(caller, "remote", request)
        unmapped = case in {"override", "none", "late", "late-custom", "same-url"}
        assert row["tracking_tip"] == (None if unmapped else tip)
        packet = deletion(request, row)
        if case in {"late", "late-custom", "same-url", "removed"}:
            if case == "same-url":
                git(repo, "config", "--unset-all", "remote.origin.url")
            elif case == "removed":
                file.write_text(f"URL: {bare}\n")
            else:
                file.write_text(file.read_text() + f"Pull: +refs/heads/*:refs/remotes/{destination}/*\n")
            invoke(caller, "remote", packet, error="ambiguous endpoint tracking" if custom else "observation changed")
        else:
            assert invoke(caller, "remote", packet)["status"] == "removed"
            _assert_ref_absent(bare, "refs/heads/" + FEATURE)
            if case == "override":
                _assert_tip(repo, "refs/remotes/origin/" + FEATURE, tip)
            if not unmapped:
                _assert_ref_absent(repo, ref)
                assert not log.exists()
                return
    if case not in {"none", "override"}:
        assert git(bare, "rev-parse", "--verify", "refs/heads/" + FEATURE).stdout.strip() == tip
    _assert_tip(repo, ref, original)
    assert log.read_bytes() == saved


@pytest.mark.parametrize("server", [False, True])
@pytest.mark.parametrize("case", ["first", "later", "unborn", "fetch", "independent", "unmapped"])
def test_s12b_file_endpoint_readers_on_both_sides(scenario, server, case):
    repo, bare, request, tip = remote_setup(scenario, merged=True)
    ref = "refs/remotes/origin/" + FEATURE
    _file_endpoint(repo, bare, destination="" if case == "unmapped" else "origin")
    viewer = add_reader(bare if server else repo)
    owner = repo if case != "independent" else _other_source(repo, repo, ref)
    packet = deletion(request, invoke(repo, "remote", request))
    if case == "fetch":
        git(viewer, "config", "--worktree", "remote.alias.url", str(owner))
        git(viewer, "config", "--worktree", "remote.alias.fetch", "+" + ref + ":refs/catalog/selected")
    else:
        configure_source(viewer, str(owner), ref, later=case == "later", fetch="+refs/remotes/*:refs/catalog/*")
        if case == "unborn":
            git(viewer, "symbolic-ref", "HEAD", "refs/heads/new-entry")
            git(viewer, "config", "--worktree", "branch.new-entry.remote", "alias")
            git(viewer, "config", "--worktree", "branch.new-entry.merge", ref)
            git(viewer, "config", "--worktree", "--unset-all", "branch.reader.merge")
            assert git(viewer, "rev-parse", "--verify", "--quiet", "HEAD", check=False).returncode == 1
    args = ["fetch", "--dry-run", "--no-tags", "--no-write-fetch-head", "alias"]
    if case != "fetch":
        args.append(ref)
    git(viewer, *args)
    if case in {"independent", "unmapped"}:
        assert invoke(repo, "remote", packet)["status"] == "removed"
        _assert_removed_refs(repo, request, server=bare, retained=tip if case == "unmapped" else None)
    else:
        _expect_source(
            repo,
            request,
            packet,
            location="receiver-reads-client" if server else "tracking",
            reason="configured merge or fetch source",
        )
        assert git(repo, "rev-parse", ref).stdout.strip() == tip
        assert git(bare, "rev-parse", "refs/heads/" + FEATURE).stdout.strip() == tip
    git(viewer, *args)


@pytest.mark.parametrize("case", ["first", "later", "established", "late", "unmapped", "independent"])
def test_s12b_file_endpoint_first_upstream_of_unborn_checkout(scenario, case):
    repo, bare, request, tip = remote_setup(scenario, merged=True)
    base = "refs/remotes/origin/"
    file = _file_endpoint(repo, bare, destination="" if case in {"unmapped", "late"} else "origin")
    viewer = add_reader(repo)
    other = repo.parent / "provider.git"
    git(repo, "clone", "--bare", "--no-local", str(repo), str(other))
    name = "safe" if case == "independent" else FEATURE
    src = "refs/heads/src-" + name
    git(other, "update-ref", src, "main")
    git(repo, "update-ref", base + name, "main")
    branch = "reader" if case == "established" else "new-entry"
    if branch != "reader":
        git(viewer, "symbolic-ref", "HEAD", "refs/heads/" + branch)
    packet = deletion(request, invoke(repo, "remote", request))
    if case == "late":
        file.write_text(file.read_text() + "Pull: +refs/heads/*:refs/remotes/origin/*\n")
    git(viewer, "config", "--worktree", "remote.provider.url", str(other))
    git(viewer, "config", "--worktree", "remote.provider.fetch", "+refs/heads/src-*:" + base + "*")
    git(viewer, "config", "--worktree", "branch." + branch + ".remote", "provider")
    if case == "later":
        git(other, "update-ref", "refs/heads/src-first", "main")
        git(repo, "update-ref", base + "first", "main")
        git(viewer, "config", "--worktree", "--add", "branch." + branch + ".merge", "refs/heads/src-first")
    git(viewer, "config", "--worktree", "--add", "branch." + branch + ".merge", src)
    args = ("rev-parse", "--symbolic-full-name", "--verify", "@{upstream}")
    upstream = base + ("first" if case == "later" else name)
    assert git(viewer, *args).stdout.strip() == upstream
    if case in {"unmapped", "independent"}:
        assert invoke(repo, "remote", packet)["status"] == "removed"
        _assert_removed_refs(repo, request, server=bare, retained=tip if case == "unmapped" else None)
    else:
        invoke(repo, "remote", request, error=DEPENDENCY["tracking"])
        invoke(repo, "remote", packet, error=DEPENDENCY["tracking"])
        assert git(repo, "rev-parse", base + FEATURE).stdout.strip() == tip
        assert git(bare, "rev-parse", "refs/heads/" + FEATURE).stdout.strip() == tip
    assert git(viewer, *args).stdout.strip() == upstream


@pytest.mark.parametrize(
    "case",
    [
        "late",
        "main",
        "file",
        "file-shared",
        "forced",
        "implicit",
        "shorthand",
        "head",
        "suffix",
        "typed",
        "upper",
        "earlier",
        "earlier-typed",
        "independent",
        "missing-branch",
        "continued",
        "upstream",
        "u",
        "independent-previous",
        "log",
    ],
)
def test_s12b_configured_push_requires_effective_symbolic_input(scenario, case):
    repo, source, ref, request, viewer = _git_reader(scenario, "tracking")
    here = repo if case == "main" else viewer
    branch = "main" if case == "main" else "reader"
    if case in {"missing-branch", "upstream", "u"}:
        branch = "absent"
    target = "main" if case in {"independent", "independent-previous"} else FEATURE
    endpoint = repo.parent / "export.git"
    git(repo, "init", "--bare", str(endpoint))
    packet = deletion(request, invoke(repo, "remote", request))
    if case in {"upstream", "u"}:
        git(here, "config", "--worktree", "branch." + branch + ".remote", "origin")
        git(here, "config", "--worktree", "branch." + branch + ".merge", "refs/heads/" + target)
    else:
        scope = "--local" if case == "file-shared" else "--worktree"
        git(here, "config", scope, "branch." + branch + ".pushRemote", "origin")
        git(here, "config", scope, "remote.origin.push", "refs/heads/" + branch + ":refs/heads/" + target)
    prefix = {"implicit": "", "head": "HEAD", "shorthand": "@"}.get(case, branch)
    if case in {"earlier", "earlier-typed", "independent-previous"}:
        git(here, "switch", "-c", "change")
        prefix = "@{-1}"
    operator = {"upper": "PUSH", "upstream": "upstream", "u": "u"}.get(case, "push")
    selected_ref = prefix + "@{" + operator + "}"
    expr = selected_ref + {
        "suffix": "~0",
        "typed": "^{commit}",
        "earlier-typed": "^0",
        "continued": "^0~0",
        "log": "@{0}",
    }.get(case, "")
    value = ("+" if case == "forced" else "") + expr + ":refs/heads/export"
    if case in {"file", "file-shared"}:
        _remote_file(repo / ".git", "remotes", "export", endpoint, expr, push=True)
        if not _remote_file_command(here, "export", True, common=repo / ".git", providers=["remotes"]):
            pytest.skip("Git ignores legacy .git/remotes files in an independent repository")
    else:
        git(here, "config", "--worktree", "remote.export.url", str(endpoint))
        git(here, "config", "--worktree", "remote.export.push", value)
    expected = "refs/remotes/origin/" + target
    args = ("rev-parse", "--verify", "--quiet", "--symbolic-full-name", "--end-of-options", selected_ref)
    assert git(here, *args).stdout.strip() == expected
    reason = "dependent tracking ref or checkout: configured push source"
    if case in {"file", "file-shared"}:
        # A shared file remote is also considered in the primary checkout.
        with pytest.MonkeyPatch.context() as git_env:
            git_env.setenv("LC_ALL", "C")
            git_env.setenv("LANGUAGE", "C")
            resolved = git(repo, *args, check=False)
            if case == "file" and resolved.returncode == 1:
                # Newer Git honors --quiet for a missing upstream. Verify why
                # lookup failed before expecting the linked checkout to block.
                assert not resolved.stdout and not resolved.stderr, resolved
                resolved = git(repo, *(arg for arg in args if arg != "--quiet"), check=False)
            elif case == "file":
                # Older Git reports a fatal error before the linked checkout is read.
                reason = "unverified configured push source"
        if case == "file":
            assert resolved.returncode == 128 and not resolved.stdout, resolved
            assert f"no upstream configured for branch '{branch}'" in resolved.stderr, resolved
        else:
            assert resolved.returncode == 0 and resolved.stdout.strip() == expected
    preview = _push_preview(here, "export", expr)
    assert preview is not None
    if expected == ref:
        _expect_source(repo, request, packet, reason=reason)
        _assert_tip(source, ref, preview[1])
    else:
        assert invoke(repo, "remote", packet)["status"] == "removed"
        _assert_removed_refs(repo, request)
    assert git(here, *args).stdout.strip() == expected
    assert _push_preview(here, "export", expr) == preview
    assert not git(endpoint, "for-each-ref").stdout


@pytest.mark.parametrize("case", ["current", "named", "upper", "suffix", "head", "detached", "independent", "disabled"])
def test_s12b_push_default_current_input_in_feature_checkout(scenario, case):
    repo, _, request, _ = remote_setup(scenario, merged=True)
    viewer = Path(str(repo) + "-codexspec-worktrees") / FEATURE
    git(repo, "config", "extensions.worktreeConfig", "true")
    dest = repo.parent / "saved.git"
    git(repo, "init", "--bare", str(dest))
    packet = deletion(request, invoke(repo, "remote", request))
    git(viewer, "config", "--worktree", "branch." + FEATURE + ".pushRemote", "origin")
    git(viewer, "config", "--worktree", "push.default", "nothing" if case == "disabled" else "current")
    git(viewer, "config", "--worktree", "remote.saved.url", str(dest))
    if case == "detached":
        git(viewer, "switch", "--detach")
    if case == "independent":
        git(viewer, "config", "--worktree", "remote.origin.push", "refs/heads/" + FEATURE + ":refs/heads/main")
    head = FEATURE if case in {"named", "suffix"} else "HEAD" if case == "head" else ""
    name = head + ("@{PUSH}" if case == "upper" else "@{push}")
    expr = name + ("~0" if case == "suffix" else "")
    git(viewer, "config", "--worktree", "remote.saved.push", expr + ":refs/heads/saved")

    def dry_run():
        return _push_preview(viewer, "saved", expr, case)

    active = dry_run()
    assert (active is not None) == (case not in {"detached", "disabled"})
    if active and case != "independent":
        _expect_source(repo, request, packet, location="tracking", reason="configured push source")
        _assert_tip(repo, TRACKING_REF, active[1])
    else:
        assert invoke(repo, "remote", packet)["status"] == "removed"
        _assert_removed_refs(repo, request)
    assert dry_run() == active
    assert not git(dest, "for-each-ref").stdout


@pytest.mark.parametrize(
    "layout,count",
    [
        # A single mixed item has no odd index to remove and is identical to ordinary.
        (layout, count)
        for layout in ("ordinary", "mixed", "missing")
        for count in (8, 4, 1)
        if (layout, count) != ("mixed", 1)
    ],
)
def test_s7_s8_registration_lookup_cost_and_renewal(repo, monkeypatch, count, layout):
    from collections import Counter

    from codexspec import cleanup_runtime as runtime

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
    from codexspec import cleanup_runtime as runtime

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
        assert invoke(repo, "apply", grant)["status"] == "removed"
        _assert_absent(target, admin)
    else:
        _assert_protected(selected(repo), "tracked by enclosing checkout")
        invoke(repo, "apply", grant, error="observation changed")
    assert index.read_bytes() == before and file.exists()


@pytest.mark.parametrize("inside", [True, False])
def test_s7_gitfile_address(repo, inside):
    target, _ = workspace(repo)
    viewer = add_reader(repo)
    commit_change(target, "publisher.git", f"gitdir: {repo / '.git'}\n")
    address = target / "publisher.git"
    if not inside:
        address = viewer / "other.git"
        address.write_bytes((target / "publisher.git").read_bytes())
    grant = approval(selected(repo))
    git(viewer, "config", "--worktree", "remote.alias.url", str(address))
    before = git(viewer, "ls-remote", "alias", "refs/heads/main").stdout
    if inside:
        _assert_protected(selected(repo), "another checkout uses this Git address")
        invoke(repo, "apply", grant, error="observation changed")
    else:
        admin = Path(git(target, "rev-parse", "--absolute-git-dir").stdout.strip())
        assert invoke(repo, "apply", grant)["status"] == "removed"
        _assert_absent(target, admin)
    assert git(viewer, "ls-remote", "alias", "refs/heads/main").stdout == before


def test_s7_mixed_inventory_shares_admin_observations(repo, monkeypatch):
    from unittest.mock import patch

    from codexspec import cleanup_runtime as runtime

    target, _ = workspace(repo)
    workspace(repo, OTHER)
    name = "2026-1214-0053cd-branch"
    git(repo, "switch", "-c", name)
    commit_change(repo, f".codexspec/specs/{name}/requirements.md")
    git(repo, "switch", "main")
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
