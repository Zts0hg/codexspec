"""Evidence shared by local branch and review-directory cleanup."""

import json
from contextlib import chdir
from pathlib import Path
from types import SimpleNamespace

import pytest

from codexspec import cleanup_runtime as runtime
from tests.cleanup_support import FEATURE, OTHER, approval, git, setup_repo, workspace


@pytest.fixture
def repo(short_git_root, monkeypatch):
    project = setup_repo(short_git_root, monkeypatch)
    with chdir(project):
        yield project


def facts():
    return runtime.FeatureIntegration(runtime.HistorySources(runtime.Repository())).facts(FEATURE)


def write_feature(checkout):
    doc = checkout / ".codexspec" / "specs" / FEATURE / "requirements.md"
    doc.parent.mkdir(parents=True)
    doc.write_text("Delivered change\n", encoding="utf-8")
    git(checkout, "add", ".codexspec")
    git(checkout, "commit", "-m", "Record the feature")
    return doc


def test_delivery_requires_integrated_feature_evidence(repo):
    checkout, _ = workspace(repo)
    assert facts()["merged"] is not True  # Starting at the default tip is insufficient.
    write_feature(checkout)
    assert facts()["merged"] is False
    git(repo, "merge", "--ff-only", FEATURE)
    assert facts()["merged"] is True
    git(repo, "worktree", "remove", str(checkout))
    git(repo, "branch", "-d", FEATURE)
    assert facts()["merged"] is True
    other = runtime.FeatureIntegration(runtime.HistorySources(runtime.Repository())).facts(OTHER)
    assert other["merged"] is not True


@pytest.mark.parametrize("state", ["renamed", "detached", "prunable", "unregistered"])
def test_missing_feature_ref_does_not_retire_a_remaining_checkout(repo, state):
    checkout, _ = workspace(repo)
    write_feature(checkout)
    git(repo, "merge", "--ff-only", FEATURE)
    cache = runtime.begin(runtime.Repository(), {"feature": FEATURE, "uses": []})
    notes = checkout / "notes"
    notes.write_text("unfinished\n", encoding="utf-8")
    if state == "detached":
        git(checkout, "switch", "--detach")
        git(repo, "branch", "-d", FEATURE)
    else:
        git(checkout, "branch", "-m", "unfinished")
    if state in {"prunable", "unregistered"}:
        saved = checkout.rename(repo.parent / "saved")
        notes = saved / "notes"
        if state == "unregistered":
            git(repo, "worktree", "remove", str(checkout))
            checkout.mkdir()
            (checkout / "still-here").write_bytes(b"important")
    assert git(repo, "show-ref", "--verify", "--quiet", "refs/heads/" + FEATURE, check=False).returncode == 1
    assert facts()["merged"] is not True
    (folder,) = runtime.inspect(runtime.Repository(), {"scope": "cache", "feature": FEATURE})["cache"]
    assert not folder["operation"] and not folder.get("snapshot")
    assert Path(cache["work"]).exists() and notes.read_text() == "unfinished\n"


@pytest.mark.parametrize("survives", ["administration", "basename", "collision"])
def test_renamed_and_moved_checkout_protects_cache_and_record(repo, survives):
    original, record = workspace(repo)
    write_feature(original)
    git(repo, "merge", "--ff-only", FEATURE)
    cache = runtime.begin(runtime.Repository(), {"feature": FEATURE, "uses": []})
    git(repo, "worktree", "remove", str(original))
    git(repo, "branch", "-d", FEATURE)

    def inspect_both():
        rows = runtime.inspect(runtime.Repository(), {"scope": "all", "feature": FEATURE})
        return rows["cache"][0], rows["branches"][0]

    grants = inspect_both()
    assert [row["operation"] for row in grants] == ["remove-feature-cache", "remove-record"]
    saved = record.read_bytes()
    path = repo.parent / "workspace" if survives == "basename" else original
    first = repo.parent / "other" / FEATURE
    if survives == "collision":
        first.parent.mkdir()
        git(repo, "worktree", "add", "--detach", str(first))
    git(repo, "worktree", "add", "-b", FEATURE, str(path))
    if survives == "collision":
        git(repo, "worktree", "remove", str(first))
    (path / "unfinished").write_bytes(b"not delivered")
    git(path, "add", "unfinished")
    git(path, "commit", "-m", "Continue the feature")
    git(path, "branch", "-m", "unfinished")
    moved = repo.parent / "elsewhere" / (FEATURE if survives == "basename" else "relocated")
    moved.parent.mkdir()
    git(repo, "worktree", "move", str(path), str(moved))
    admin = Path(git(moved, "rev-parse", "--absolute-git-dir").stdout.strip())
    if survives == "collision":
        assert admin.name.startswith(FEATURE) and admin.name.removeprefix(FEATURE).isdecimal()
    else:
        assert admin.name == path.name
    assert not original.exists()
    assert git(moved, "symbolic-ref", "HEAD").stdout.strip() == "refs/heads/unfinished"
    for row in inspect_both():
        assert row["merged"] is not True and not row["operation"] and not row.get("snapshot")
    for row in grants:
        with pytest.raises(runtime.BlockedError, match="changed"):
            runtime.apply(runtime.Repository(), approval(row))
    assert record.read_bytes() == saved and Path(cache["work"]).exists()
    assert (moved / "unfinished").read_bytes() == b"not delivered"
    git(repo, "worktree", "remove", str(moved))
    assert [row["operation"] for row in inspect_both()] == ["remove-feature-cache", "remove-record"]


def local_edits(repo, checkout):
    (repo / ".git/info/exclude").write_text("*.local\n", encoding="utf-8")
    (checkout / "README.md").write_bytes(b"staged")
    git(checkout, "add", "README.md")
    (checkout / "README.md").write_bytes(b"working")
    (checkout / "notes").write_bytes(b"untracked")
    (checkout / "config.local").write_bytes(b"ignored")
    return {
        "staged": ["README.md"],
        "unstaged": ["README.md"],
        "untracked": ["notes"],
        "ignored": ["config.local"],
    }


def protected_checkout(checkout):
    admin = Path(git(checkout, "rev-parse", "--absolute-git-dir").stdout.strip())
    index = (admin / "index").read_bytes()
    (item,) = runtime.inspect(runtime.Repository(), {"scope": "branches", "feature": FEATURE})["branches"]
    assert not item["operation"] and not item.get("snapshot")
    assert (admin / "index").read_bytes() == index and (checkout / "README.md").read_bytes() == b"working"
    return item


def test_gitlink_and_staged_deletion_keep_ordinary_changes_visible(repo, monkeypatch):
    checkout, _ = workspace(repo)
    oid = git(checkout, "rev-parse", "HEAD").stdout.strip()
    git(checkout, "update-index", "--add", "--cacheinfo", f"160000,{oid},module")
    (checkout / "module").mkdir()
    write_feature(checkout)
    git(repo, "merge", "--ff-only", FEATURE)
    expected = local_edits(repo, checkout)
    expected["submodules"] = ["module"]
    present = protected_checkout(checkout)
    git(checkout, "update-index", "--force-remove", "--", "module")
    deleted = protected_checkout(checkout)
    assert "submodule" in present["reason"] and "submodule" in deleted["reason"]
    assert present["changes"] == expected
    assert deleted["changes"] == {**expected, "staged": ["README.md", "module"]}

    git(checkout, "restore", "--staged", "module")
    module = checkout / "module"
    git(checkout, "clone", "--no-hardlinks", str(repo), "module")
    git(module, "switch", "--detach", oid)
    (module / "private").write_bytes(b"separate checkout")
    iterdir = Path.iterdir

    def outside_module(path):
        assert not path.is_relative_to(module)
        return iterdir(path)

    monkeypatch.setattr(Path, "iterdir", outside_module)
    initialized = protected_checkout(checkout)
    assert initialized["changes"] == expected and "submodule" in initialized["reason"]


@pytest.mark.parametrize("operation", ["bisect", "rebase"])
def test_detached_operation_compares_index_with_actual_checkout_tip(repo, operation):
    checkout, _ = workspace(repo)
    write_feature(checkout)
    (checkout / "later").write_bytes(b"present only at feature tip")
    git(checkout, "add", "later")
    git(checkout, "commit", "-m", "Later work")
    git(repo, "merge", "--ff-only", FEATURE)
    if operation == "bisect":
        stopped = git(checkout, "bisect", "start", "HEAD", "HEAD~2")
    else:
        stopped = git(checkout, "rebase", "--exec", "false", "HEAD~2", check=False)
        assert stopped.returncode, stopped.stderr
    assert git(checkout, "symbolic-ref", "--quiet", "HEAD", check=False).returncode == 1, stopped.stderr
    assert not (checkout / "later").exists()
    expected = local_edits(repo, checkout)
    item = protected_checkout(checkout)
    assert item["checkout_tip"] == git(checkout, "rev-parse", "HEAD").stdout.strip() != item["tip"]
    assert "in use by Git" in item["reason"]
    assert item["changes"] == expected


def test_unsafe_index_keeps_file_names_without_guessing_status(repo):
    checkout, _ = workspace(repo)
    local_edits(repo, checkout)
    admin = Path(git(checkout, "rev-parse", "--absolute-git-dir").stdout.strip())
    (admin / "index.lock").touch()
    item = protected_checkout(checkout)
    assert "active Git lock" in item["reason"] and "changes" not in item
    assert item["files"] == ["README.md", "config.local", "notes"]
    (admin / "index.lock").unlink()
    git(checkout, "switch", "--detach")
    # A different checkout's operation cannot establish this checkout's identity.
    (repo / ".git/BISECT_START").write_text(FEATURE + "\n", encoding="utf-8")
    unknown = protected_checkout(checkout)
    assert "unverified detached" in unknown["reason"] and "files" not in unknown and "changes" not in unknown


def test_pending_merge_discloses_readable_files_but_blocks_removal(repo):
    checkout, record = workspace(repo)
    write_feature(checkout)
    git(repo, "merge", "--ff-only", FEATURE)
    (repo / ".git/info/exclude").write_text("*.local\n", encoding="utf-8")
    (repo / "incoming").write_bytes(b"from main")
    git(repo, "add", "incoming")
    git(repo, "commit", "-m", "New material on main")
    git(checkout, "merge", "--no-commit", "--no-ff", "main")
    (checkout / "incoming").write_bytes(b"working version")
    (checkout / "notes").write_bytes(b"untracked")
    (checkout / "config.local").write_bytes(b"ignored")
    admin = Path(git(checkout, "rev-parse", "--absolute-git-dir").stdout.strip())
    assert git(checkout, "ls-files", "--unmerged").stdout == ""
    before = (admin / "index").read_bytes()
    (item,) = runtime.inspect(runtime.Repository(), {"scope": "branches", "feature": FEATURE})["branches"]
    assert item["changes"] == {
        "staged": ["incoming"],
        "unstaged": ["incoming"],
        "untracked": ["notes"],
        "ignored": ["config.local"],
    }
    assert not item["operation"] and not item.get("snapshot") and "pending" in item["reason"]
    assert record.exists() and (admin / "MERGE_HEAD").is_file() and (admin / "index").read_bytes() == before
    assert git(checkout, "show", ":incoming").stdout == "from main"
    assert (checkout / "incoming").read_bytes() == b"working version"
    # Pending workspace preparation and other operation claims also prevent
    # removal without making this registration or its ordinary index unsafe.
    record.write_text(json.dumps({**json.loads(record.read_bytes()), "status": "merge_requires_verification"}))
    (protected,) = runtime.inspect(runtime.Repository(), {"scope": "branches", "feature": FEATURE})["branches"]
    assert protected["changes"] == item["changes"] and not protected["operation"]
    (repo / ".git" / "BISECT_START").write_text(FEATURE + "\n", encoding="utf-8")
    (used,) = runtime.inspect(runtime.Repository(), {"scope": "branches", "feature": FEATURE})["branches"]
    assert used["changes"] == item["changes"] and not used["operation"]


@pytest.mark.parametrize("scope", ["nested", "enclosing"])
def test_other_checkout_cannot_hide_readable_changes(repo, scope):
    checkout, record = workspace(repo)
    edited = checkout / "README.md"
    edited.write_bytes(b"local edits")
    if scope == "nested":
        git(repo, "worktree", "add", "--detach", str(checkout / "other"))
        reason = "nested registration"
    else:
        owner = checkout.parent
        git(owner, "init")
        oid = git(owner, "hash-object", "-w", str(edited)).stdout.strip()
        git(owner, "update-index", "--add", "--cacheinfo", f"100644,{oid},{edited.relative_to(owner).as_posix()}")
        reason = "tracked by enclosing checkout"
    (item,) = runtime.inspect(runtime.Repository(), {"scope": "branches", "feature": FEATURE})["branches"]
    assert not item["operation"] and not item.get("snapshot") and reason in item["reason"]
    assert item["changes"]["unstaged"] == ["README.md"]
    assert record.exists() and edited.read_bytes() == b"local edits"


def test_ignored_bare_repo_is_independent_of_disposable_build_files(repo):
    checkout, record = workspace(repo)
    write_feature(checkout)
    git(repo, "merge", "--ff-only", FEATURE)
    (repo / ".git/info/exclude").write_text("build/\n", encoding="utf-8")
    output = checkout / "build"
    output.mkdir()
    (output / "generated").write_bytes(b"rebuildable")

    def inspect():
        (item,) = runtime.inspect(runtime.Repository(), {"scope": "branches", "feature": FEATURE})["branches"]
        return item

    initial = inspect()
    assert initial["operation"] == "remove-worktree"
    bare = output / "archive"
    git(repo, "init", "--bare", str(bare))
    assert git(bare, "rev-parse", "--is-bare-repository").stdout.strip() == "true"
    row = inspect()
    assert row["repositories"] == ["build/archive"]
    assert row["changes"]["ignored"] == ["build/generated"]
    assert not row["operation"] and not row.get("snapshot") and "independent Git" in row["reason"]
    with pytest.raises(runtime.BlockedError, match="changed"):
        runtime.apply(runtime.Repository(), approval(initial, disposable=row["changes"]["ignored"]))
    assert record.exists() and (bare / "HEAD").is_file()
    saved = bare.rename(repo.parent / "saved")
    fresh = inspect()
    assert fresh["changes"]["ignored"] == ["build/generated"]
    assert runtime.apply(runtime.Repository(), approval(fresh, disposable=["build/generated"]))["status"] == "removed"
    assert (saved / "HEAD").is_file() and not checkout.exists()


def squash(repo):
    checkout, _ = workspace(repo)
    write_feature(checkout)
    git(repo, "merge", "--squash", FEATURE)
    git(repo, "commit", "-m", "Integrate as a single commit")
    evidence = facts()
    assert evidence["merged"] is False
    tips = evidence["merge_evidence"]
    assert git(repo, "diff", "--exit-code", tips["default_tip"], tips["tip"]).returncode == 0
    return checkout, {
        "feature": FEATURE,
        "tip": tips["tip"],
        "default_tip": tips["default_tip"],
        "evidence": "Compared the complete feature change with its squash commit. The two trees match.",
    }


def test_equivalence_follows_the_feature_version_across_default_changes(repo):
    checkout, decision = squash(repo)
    request = {"scope": "branches", "feature": FEATURE, "equivalence": decision}

    def observed():
        return runtime.inspect(runtime.Repository(), request)["branches"][0]

    initial = observed()
    assert initial["merged"] and initial["merge_evidence"]["equivalence"] == decision["evidence"]
    assert initial["operation"] == "remove-worktree"
    tip = decision["tip"]
    git(repo, "commit", "--allow-empty", "-m", "Different default tip")
    assert observed()["snapshot"] == initial["snapshot"]
    git(repo, "reset", "--hard", "HEAD~2")
    assert observed()["snapshot"] == initial["snapshot"]
    (checkout / "new.py").write_text("pending = True\n", encoding="utf-8")
    git(checkout, "add", "new.py")
    git(checkout, "commit", "-m", "Undelivered follow-up")
    assert git(checkout, "rev-parse", "HEAD").stdout.strip() != tip
    assert observed()["operation"] is None
    assert checkout.is_dir()


def test_squash_approval_covers_only_disclosed_components(repo):
    checkout, decision = squash(repo)
    cache = runtime.begin(runtime.Repository(), {"feature": FEATURE, "uses": []})
    request = {"scope": "all", "feature": FEATURE, "equivalence": decision}

    def inventory():
        return runtime.inspect(runtime.Repository(), request)

    rows = inventory()
    (folder,) = rows["cache"]
    (worktree,) = rows["branches"]
    assert folder["operation"] == "remove-feature-cache" and worktree["operation"] == "remove-worktree"
    assert folder["merge_evidence"] == worktree["merge_evidence"]
    with pytest.raises(runtime.BlockedError, match="reinspect"):
        runtime.apply(runtime.Repository(), approval(worktree))
    assert checkout.is_dir() and Path(cache["work"]).is_dir()

    for row in (folder, worktree):
        outcome = runtime.apply(runtime.Repository(), approval(row, equivalence=decision))
        assert outcome["status"] == "removed"
    assert not Path(cache["scope"]).exists() and not checkout.exists()
    (branch,) = inventory()["branches"]
    assert branch["operation"] == "remove-branch"
    runtime.apply(runtime.Repository(), approval(branch, equivalence=decision))
    del request["equivalence"]
    (record,) = inventory()["branches"]
    assert record["operation"] == "remove-record"
    runtime.apply(runtime.Repository(), approval(record))
    final = inventory()
    assert not final["branches"] and not final["cache"]
    assert git(repo, "rev-parse", "main").stdout.strip() == decision["default_tip"]
    assert (repo / ".codexspec" / "specs" / FEATURE / "requirements.md").read_text() == "Delivered change\n"


@pytest.mark.parametrize("selector", ["", "../escape", None, True, "short"])
def test_selection_rejects_invalid_feature(selector):
    with pytest.raises(runtime.BlockedError, match="invalid feature"):
        runtime.inspect(SimpleNamespace(), {"scope": "branches", "feature": selector})


@pytest.mark.parametrize("field,value", [("feature", OTHER), ("tip", "x"), ("default_tip", None), ("evidence", " ")])
def test_equivalence_needs_exact_feature_tips_and_reason(field, value):
    decision = {"feature": FEATURE, "tip": "a" * 40, "default_tip": "b" * 40, "evidence": "Compared all changes"}
    decision[field] = value
    request = {"scope": "cache", "feature": FEATURE, "equivalence": decision}
    with pytest.raises(runtime.BlockedError, match="equivalence"):
        runtime.inspect(SimpleNamespace(), request)


@pytest.mark.parametrize("recovery", [None, [], ["a" * 40, "a" * 40], ["short"], "a" * 40, [{}]])
def test_recovery_requires_distinct_full_commit_ids(recovery):
    decision = {"feature": FEATURE, "tip": "a" * 40, "default_tip": "b" * 40, "evidence": "Reviewed changes"}
    with pytest.raises(runtime.BlockedError, match="recovery"):
        runtime.delivery_assessment({"equivalence": dict(decision, recovery=recovery)}, FEATURE)


def test_delivered_rebase_needs_complete_recovery_evidence_per_component(repo):
    checkout, record = workspace(repo)
    doc = write_feature(checkout)
    doc.write_text("Delivered both changes\n", encoding="utf-8")
    git(checkout, "commit", "-am", "Refine the feature")
    original = git(repo, "rev-list", "main.." + FEATURE).stdout.splitlines()
    assert len(original) == 2
    git(repo, "commit", "--allow-empty", "-m", "Advance main")
    rebased = git(checkout, "rebase", "main", check=False)
    assert rebased.returncode == 0, rebased.stderr
    git(repo, "merge", "--ff-only", FEATURE)
    tip = git(repo, "rev-parse", "main").stdout.strip()
    assert tip not in original
    git(repo, "diff", "--exit-code", original[0], tip)
    decision = dict(
        feature=FEATURE,
        tip=tip,
        default_tip=tip,
        evidence="Verified the two original changes and the identical delivered tree after rebase.",
        recovery=original,
    )

    def observe(**extra):
        request = dict(scope="branches", feature=FEATURE, **extra)
        (row,) = runtime.inspect(runtime.Repository(), request)["branches"]
        return row

    protected = observe()
    assert protected["merged"] and protected["operation"] is None and "unique history" in protected["reason"]
    assert protected["recovery"] == sorted(original)
    for incomplete in (dict(decision, recovery=original[:1]), dict(decision, tip=original[0])):
        assert observe(equivalence=incomplete)["operation"] is None
    approved = observe(equivalence=decision)
    assert approved["operation"] == "remove-worktree" and approved["merge_evidence"]["recovery"] == sorted(original)
    packet = approval(approved, equivalence=decision)
    with pytest.raises(runtime.BlockedError, match="reinspect"):
        runtime.apply(runtime.Repository(), approval(approved))

    # A different commit found only through FETCH_HEAD is outside the comparison.
    side = git(repo, "commit-tree", "HEAD~2^{tree}", "-p", "HEAD", "-m", "Local rollback").stdout.strip()
    admin = Path(git(checkout, "rev-parse", "--absolute-git-dir").stdout.strip())
    pointer = admin / "FETCH_HEAD"
    pointer.write_text(f"{side}\tnot-for-merge\tlocal rollback\n", encoding="utf-8")
    with pytest.raises(runtime.BlockedError, match="reinspect"):
        runtime.apply(runtime.Repository(), packet)
    changed = observe(equivalence=decision)
    assert changed["operation"] is None and changed["recovery"] == sorted([*original, side])
    assert side in pointer.read_text() and checkout.exists()
    git(repo, "branch", "preserved", side)
    updated = observe(equivalence=decision)
    assert updated["operation"] == "remove-worktree"
    runtime.apply(runtime.Repository(), approval(updated, equivalence=decision))
    assert not checkout.exists() and record.exists()

    branch = observe()
    assert branch["operation"] is None and branch["recovery"] == sorted(original)
    git(repo, "branch", "old-history", original[0])
    unneeded = observe(equivalence=decision)
    assert unneeded["recovery"] == [] and unneeded["operation"] is None
    git(repo, "update-ref", "-d", "refs/heads/old-history", original[0])
    reviewed = observe(equivalence=decision)
    assert reviewed["operation"] == "remove-branch"
    runtime.apply(runtime.Repository(), approval(reviewed, equivalence=decision))
    assert observe()["operation"] == "remove-record"
    assert git(repo, "rev-parse", "preserved").stdout.strip() == side
    assert git(repo, "rev-parse", "main").stdout.strip() == tip


def test_dispatch_rejects_remote_and_discard():
    assert "remote" not in runtime.OPERATIONS
    request = {"operation": "remove-branch", "id": FEATURE, "snapshot": "a" * 64, "authorized": True}
    with pytest.raises(runtime.BlockedError, match="invalid request"):
        runtime.apply(SimpleNamespace(), dict(request, discard_tip="b" * 40))
    with pytest.raises(runtime.BlockedError, match="authorization required"):
        runtime.apply(SimpleNamespace(), dict(request, authorized=1))


def test_merged_feature_survives_revert_and_explicit_history_confirmation(repo):
    checkout, _ = workspace(repo)
    write_feature(checkout)
    git(repo, "merge", "--ff-only", FEATURE)
    tip = git(repo, "rev-parse", "HEAD").stdout.strip()
    runtime.begin(runtime.Repository(), {"feature": FEATURE, "uses": []})
    request = dict(scope="all", feature=FEATURE)

    def rows():
        result = runtime.inspect(runtime.Repository(), request)
        return [result["cache"][0], result["branches"][0]]

    before = rows()
    git(repo, "revert", "--no-edit", "HEAD")
    assert [row.get("snapshot") for row in rows()] == [row["snapshot"] for row in before]
    git(repo, "reset", "--hard", "HEAD~2")
    assert all(not row["operation"] for row in rows())
    request["equivalence"] = dict(feature=FEATURE, tip=tip, default_tip=tip, evidence="User confirmed merge of " + tip)
    approved = rows()
    assert [row["operation"] for row in approved] == ["remove-feature-cache", "remove-worktree"]
    (checkout / "pending").touch()
    assert rows()[1]["operation"] is None
    git(checkout, "add", "pending")
    git(checkout, "commit", "-m", "New unmerged change")
    assert all(not row["operation"] for row in rows())
    for row in approved:
        with pytest.raises(runtime.BlockedError):
            runtime.apply(runtime.Repository(), approval(row, equivalence=request["equivalence"]))


def test_confirmed_merge_survives_retirement_after_rollback(repo):
    checkout, decision = squash(repo)
    git(repo, "reset", "--hard", "HEAD~1")
    for operation in ("remove-worktree", "remove-branch", "remove-record"):
        request = dict(feature=FEATURE, scope="branches", equivalence=decision)
        (row,) = runtime.inspect(runtime.Repository(), request)["branches"]
        assert row["operation"] == operation
        assert runtime.apply(runtime.Repository(), approval(row, equivalence=decision))["status"] == "removed"
    assert not checkout.exists()


def test_all_nested_repository_roots_survive_classification(repo):
    checkout, _ = workspace(repo)
    write_feature(checkout)
    git(repo, "merge", "--ff-only", FEATURE)
    for name in ("one", "two"):
        git(checkout, "init", name)
        (checkout / name / "valuable").write_bytes(b"private")
    (checkout / "visible").touch()

    def check_inventory():
        (row,) = runtime.inspect(runtime.Repository(), dict(scope="branches", feature=FEATURE))["branches"]
        assert row["operation"] is None and not row.get("snapshot")
        assert row["repositories"] == ["one", "two"]
        assert row["changes"]["untracked"] == ["visible"]

    check_inventory()
    git(repo, "worktree", "lock", str(checkout))
    check_inventory()
    git(repo, "worktree", "unlock", str(checkout))
    (repo / ".git/BISECT_START").write_text(FEATURE + "\n")
    check_inventory()
    admin = runtime.git_pointer(checkout / ".git", "gitdir: ")
    (admin / "index.lock").touch()
    (row,) = runtime.inspect(runtime.Repository(), dict(scope="branches", feature=FEATURE))["branches"]
    assert row["repositories"] == ["one", "two"]
    assert {"one", "two", "visible"} <= set(row["files"])
    assert all((checkout / name / "valuable").read_bytes() == b"private" for name in row["repositories"])


def test_outer_inventory_does_not_infer_deletions_inside_nested_root(repo):
    checkout, _ = workspace(repo)
    write_feature(checkout)
    nested = checkout / "archive"
    nested.mkdir()
    (nested / "tracked").write_bytes(b"original")
    git(checkout, "add", "archive")
    git(checkout, "commit", "-m", "Add archive")
    git(repo, "merge", "--ff-only", FEATURE)
    git(nested, "init")
    (nested / "tracked").write_bytes(b"private edit")
    (checkout / "README.md").write_bytes(b"outer edit")
    (row,) = runtime.inspect(runtime.Repository(), dict(scope="branches", feature=FEATURE))["branches"]
    assert row["repositories"] == ["archive"] and row["operation"] is None
    assert row["changes"]["unstaged"] == ["README.md"]

    alias = nested.rename(checkout / "Archive")
    (row,) = runtime.inspect(runtime.Repository(), dict(scope="branches", feature=FEATURE))["branches"]
    assert row["repositories"] == ["Archive"] and row["operation"] is None
    expected = ["README.md"]
    if not nested.exists() or not nested.samefile(alias):
        expected.append("archive/tracked")
    assert row["changes"]["unstaged"] == expected


def test_outer_file_replacing_directory_keeps_git_classification(repo):
    checkout, _ = workspace(repo)
    write_feature(checkout)
    docs = checkout / "docs"
    docs.mkdir()
    (docs / "a").touch()
    git(checkout, "add", "docs")
    git(checkout, "commit", "-m", "Add documentation")
    git(repo, "merge", "--ff-only", FEATURE)
    (docs / "a").unlink()
    docs.rmdir()
    docs.write_bytes(b"ordinary replacement")
    (checkout / "README.md").write_bytes(b"outer edit")
    git(checkout, "init", "vendor")
    (row,) = runtime.inspect(runtime.Repository(), dict(scope="branches", feature=FEATURE))["branches"]
    assert row["repositories"] == ["vendor"] and row["operation"] is None
    assert row["changes"]["unstaged"] == ["README.md", "docs/a"]
    assert row["changes"]["untracked"] == ["docs"]


@pytest.mark.parametrize("cache_first", [True, False])
def test_direct_feature_merge_and_confirmation_need_no_workflow_documents(repo, cache_first):
    checkout, record = workspace(repo)
    runtime.begin(runtime.Repository(), {"feature": FEATURE, "uses": []})
    request = dict(scope="all", feature=FEATURE)

    def rows():
        result = runtime.inspect(runtime.Repository(), request)
        return result.get("cache", []) + result.get("branches", [])

    assert all(not row["operation"] for row in rows())
    (checkout / "app.py").write_text("print(42)\n")
    git(checkout, "add", "app.py")
    git(checkout, "commit", "-m", "Deliver the implementation")
    assert all(not row["operation"] for row in rows())
    git(repo, "merge", "--ff-only", FEATURE)
    tip = git(repo, "rev-parse", "HEAD").stdout.strip()
    assert [row["operation"] for row in rows()] == ["remove-feature-cache", "remove-worktree"]
    git(repo, "reset", "--hard", "HEAD~1")
    assert all(not row["operation"] for row in rows())
    decision = dict(feature=FEATURE, tip=tip, default_tip=tip, evidence="Confirmed merge of " + tip)
    request["equivalence"] = decision
    operations = ["remove-worktree", "remove-branch", "remove-record"]
    operations.insert(0 if cache_first else len(operations), "remove-feature-cache")
    for operation in operations:
        request["scope"] = "cache" if operation == "remove-feature-cache" else "branches"
        if not cache_first and request["scope"] == "cache":
            del request["equivalence"]
            assert rows()[0]["operation"] is None
            request["equivalence"] = decision
        row = rows()[0]
        assert row["operation"] == operation
        assert runtime.apply(runtime.Repository(), approval(row, equivalence=decision))["status"] == "removed"
    assert not checkout.exists() and not record.exists()
