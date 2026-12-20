"""Automatic capture owns only its current profile delta, never caller staging."""

import hashlib
import json
import os
import subprocess
import sys
import tempfile
from contextlib import contextmanager
from pathlib import Path

import pytest
from typer.testing import CliRunner

from codexspec import app
from codexspec.commit_runtime import AutomationError, GitRunner, dispatch
from tests.automation_test_support import git, make_repo

RECORD = ".codexspec/profile/pitfalls/P-2026-1128-1127lt-1-example.md"
OTHER = ".codexspec/profile/conventions/Con-2026-1128-1127lt-1-other.md"


def _empty_project(root):
    make_repo(root / "repo")


@pytest.fixture
def repo(tmp_path, monkeypatch, restore_git_layout):
    restore_git_layout(tmp_path, _empty_project)
    # Parent and isolated CLI checkpoints share pytest's cleanup/retention lifecycle.
    capture_root = (tmp_path / "captures").resolve()
    capture_root.mkdir()
    monkeypatch.setattr(tempfile, "tempdir", str(capture_root))
    for variable in ("TMPDIR", "TEMP", "TMP"):
        monkeypatch.setenv(variable, str(capture_root))
    path = tmp_path / "repo"
    monkeypatch.chdir(path)
    return path


def write(repo, path=RECORD, content="knowledge\n"):
    file = repo / path
    file.parent.mkdir(parents=True, exist_ok=True)
    file.write_text(content, encoding="utf-8", newline="\n")
    return file


def expected(repo, paths):
    return {
        name: hashlib.sha256((repo / name).read_bytes()).hexdigest() if (repo / name).exists() else None
        for name in paths
    }


def prepare(repo, transaction, paths=(RECORD,)):
    return dispatch("distill-prepare", {"transaction": transaction, "files": expected(repo, paths)})


def commit(transaction, prepared, message="docs(profile): retain captured knowledge"):
    return dispatch(
        "distill-commit", {"transaction": transaction, "analysis": prepared["analysis"], "message": message}
    )


def start():
    return dispatch("distill-start")["transaction"]


def test_owned_new_record_commit_and_partial_unrelated_staging(repo):
    """S001, S005, S008, S009: commit only the capture; retain staged vs worktree content."""
    (repo / "README.md").write_text("staged\n")
    git(repo, "add", "README.md")
    (repo / "README.md").write_text("unstaged\n")
    transaction = start()
    write(repo)
    p = prepare(repo, transaction)
    assert p["state"] == "prepared" and p["paths"] == [RECORD]
    assert git(repo, "diff", "--cached", "--name-only").stdout.splitlines() == ["README.md"]
    assert GitRunner().run(
        repo, "diff", "--cached", "--name-only", index_file=Path(p["analysis"]["index_file"])
    ).stdout.splitlines() == [RECORD]
    result = commit(transaction, p)
    assert result["state"] == "committed"
    assert git(repo, "rev-parse", "HEAD^{tree}").stdout.strip() == p["analysis"]["tree"]
    assert git(repo, "diff-tree", "--no-commit-id", "--name-only", "-r", "HEAD").stdout.splitlines() == [RECORD]
    assert git(repo, "show", ":README.md").stdout == "staged\n"
    assert (repo / "README.md").read_text() == "unstaged\n"
    assert git(repo, "show", "HEAD:README.md").stdout == "initial\n"


def test_update_and_deletion(repo):
    """S002: replacements and removals are one independent capture commit."""
    write(repo)
    write(repo, OTHER)
    git(repo, "add", ".codexspec/profile")
    git(repo, "commit", "-m", "docs: initial records")
    transaction = start()
    write(repo, content="new knowledge\n")
    (repo / OTHER).unlink()
    p = prepare(repo, transaction, (RECORD, OTHER))
    commit(transaction, p)
    assert git(repo, "show", f"HEAD:{RECORD}").stdout == "new knowledge\n"
    assert not git(repo, "ls-tree", "HEAD", OTHER).stdout
    assert git(repo, "status", "--porcelain").stdout == ""


def test_no_change_and_cleanup(repo):
    """S003, S014: no empty commit; cleanup never deletes knowledge files."""
    transaction = start()
    before = git(repo, "rev-parse", "HEAD").stdout
    assert prepare(repo, transaction, ())["state"] == "unchanged"
    write(repo)
    dispatch("distill-close", {"transaction": transaction})
    assert not Path(transaction).exists()
    assert (repo / RECORD).read_text() == "knowledge\n"
    assert git(repo, "rev-parse", "HEAD").stdout == before


@pytest.mark.parametrize("kind", ["untracked", "unstaged", "staged", "hidden"])
def test_preexisting_manual_changes_are_not_adopted(repo, kind):
    """S004: preserve pre-existing manual work, including hidden index flags."""
    write(repo)
    if kind != "untracked":
        git(repo, "add", RECORD)
        git(repo, "commit", "-m", "docs: original record")
        if kind == "hidden":
            git(repo, "update-index", "--assume-unchanged", RECORD)
        write(repo, content="manual\n")
        if kind == "staged":
            git(repo, "add", RECORD)
    transaction = start()
    write(repo, content="manual plus capture\n")
    head = git(repo, "rev-parse", "HEAD").stdout
    with pytest.raises(AutomationError, match="preexisting_profile_changes"):
        prepare(repo, transaction)
    assert git(repo, "rev-parse", "HEAD").stdout == head
    assert (repo / RECORD).read_text() == "manual plus capture\n"


@pytest.mark.parametrize("change", ["head", "branch", "staging", "expected"])
def test_stale_capture_rejected_without_losing_content(repo, change):
    """S006: the checkpoint is bound to source identity, staging and expected bytes."""
    transaction = start()
    write(repo)
    files = expected(repo, [RECORD])
    if change == "head":
        git(repo, "commit", "--allow-empty", "-m", "chore: advance")
    elif change == "branch":
        git(repo, "switch", "-c", "other")
    elif change == "staging":
        (repo / "README.md").write_text("external staging\n")
        git(repo, "add", "README.md")
    else:
        write(repo, content="concurrent edit\n")
    with pytest.raises(AutomationError, match="stale|changed"):
        dispatch("distill-prepare", {"transaction": transaction, "files": files})
    assert (repo / RECORD).is_file()


@pytest.mark.parametrize(
    "path",
    ["../outside.md", "README.md", ".codexspec/profile/pitfalls/../../outside.md", ".codexspec/profile/index.md"],
)
def test_invalid_capture_paths(repo, path):
    """S007: caller-provided paths cannot expand submission scope."""
    transaction = start()
    with pytest.raises(AutomationError, match="invalid_distill_path"):
        dispatch("distill-prepare", {"transaction": transaction, "files": {path: None}})


@pytest.mark.parametrize("linked", ["symlink", "hardlink"])
def test_linked_owned_files_are_rejected(repo, tmp_path, linked):
    transaction = start()
    outside = tmp_path / "outside.md"
    outside.write_text("outside\n")
    file = repo / RECORD
    file.parent.mkdir(parents=True)
    try:
        file.symlink_to(outside) if linked == "symlink" else os.link(outside, file)
    except OSError:
        pytest.skip("link creation unavailable")
    with pytest.raises(AutomationError, match="linked|shared"):
        prepare(repo, transaction)
    assert outside.read_text() == "outside\n"


def test_pending_merge_rejected(repo):
    git_dir = Path(git(repo, "rev-parse", "--absolute-git-dir").stdout.strip())
    (git_dir / "MERGE_HEAD").write_text(git(repo, "rev-parse", "HEAD").stdout)
    with pytest.raises(AutomationError, match="integration_in_progress"):
        start()


def test_formatting_hook_recovery_requires_fresh_analysis(repo):
    """S010, S012: first hook correction fails, new input/message then succeeds."""
    hooks = repo / ".git/hooks"
    hook = hooks / "pre-commit"
    hook.write_text(
        "#!/bin/sh\nif ! test -f .hook-fixed; then\n"
        f' printf "formatted\\n" > "{RECORD}"\n'
        " touch .hook-fixed\n exit 1\nfi\n"
    )
    hook.chmod(0o755)
    transaction = start()
    write(repo)
    p = prepare(repo, transaction)
    with pytest.raises(AutomationError):
        commit(transaction, p)
    assert (repo / RECORD).read_text() == "formatted\n"
    with pytest.raises(AutomationError, match="stale|changed"):
        commit(transaction, p)
    fresh = prepare(repo, transaction)
    assert fresh["analysis"]["tree"] != p["analysis"]["tree"]
    commit(transaction, fresh, "docs(profile): retain formatted knowledge")
    assert git(repo, "show", f"HEAD:{RECORD}").stdout == "formatted\n"


def test_permanent_hook_failure_preserves_records_and_staging(repo):
    """S011: failure is accurate, recoverable by caller, and never loses records."""
    transaction = start()
    write(repo)
    (repo / "README.md").write_text("staged\n")
    # This unrelated edit must be staged before the checkpoint used for submission.
    dispatch("distill-close", {"transaction": transaction})
    git(repo, "add", "README.md")
    (repo / RECORD).unlink()
    transaction = start()
    write(repo)
    hook = repo / ".git/hooks/pre-commit"
    hook.write_text("#!/bin/sh\nexit 1\n")
    hook.chmod(0o755)
    before = git(repo, "rev-parse", "HEAD").stdout
    with pytest.raises(AutomationError, match="git_command_failed"):
        commit(transaction, prepare(repo, transaction))
    assert git(repo, "rev-parse", "HEAD").stdout == before
    assert git(repo, "show", ":README.md").stdout == "staged\n"
    assert (repo / RECORD).read_text() == "knowledge\n"
    hook.unlink()
    assert commit(transaction, prepare(repo, transaction))["state"] == "committed"


@pytest.mark.parametrize("tamper", ["file", "index", "analysis"])
def test_prepared_input_tampering_is_rejected(repo, tamper):
    transaction = start()
    write(repo)
    p = prepare(repo, transaction)
    if tamper == "file":
        write(repo, content="external\n")
    elif tamper == "index":
        GitRunner().run(repo, "read-tree", "HEAD", index_file=Path(p["analysis"]["index_file"]))
    else:
        p["analysis"]["tree"] = "a" * 40
    with pytest.raises(AutomationError, match="stale|changed"):
        commit(transaction, p)


def test_completed_request_is_idempotent(repo):
    """S013: retain the completed identity rather than submitting twice."""
    transaction = start()
    write(repo)
    p = prepare(repo, transaction)
    result = commit(transaction, p)
    assert commit(transaction, p)["commit"] == result["commit"]
    assert git(repo, "rev-list", "--count", "HEAD").stdout.strip() == "2"


def test_retry_limit_preserves_records_and_original_commit(repo):
    transaction = start()
    write(repo)
    hook = repo / ".git/hooks/pre-commit"
    hook.write_text("#!/bin/sh\nexit 1\n")
    hook.chmod(0o755)
    head = git(repo, "rev-parse", "HEAD").stdout
    for _ in range(3):
        with pytest.raises(AutomationError, match="git_command_failed"):
            commit(transaction, prepare(repo, transaction))
    with pytest.raises(AutomationError, match="distill_retry_limit"):
        commit(transaction, prepare(repo, transaction))
    assert (repo / RECORD).read_text() == "knowledge\n"
    assert git(repo, "rev-parse", "HEAD").stdout == head


def test_untouched_manual_record_is_excluded_from_automatic_commit(repo):
    write(repo, OTHER, "manual\n")
    transaction = start()
    write(repo)
    commit(transaction, prepare(repo, transaction))
    assert git(repo, "ls-tree", "HEAD", OTHER).stdout == ""
    assert (repo / OTHER).read_text() == "manual\n"


def test_transaction_rejects_foreign_workspace_and_linked_metadata(repo, tmp_path, monkeypatch):
    transaction = start()
    foreign = make_repo(tmp_path / "foreign")
    monkeypatch.chdir(foreign)
    with pytest.raises(AutomationError, match="invalid_distill_transaction"):
        dispatch("distill-close", {"transaction": transaction})
    monkeypatch.chdir(repo)
    original = Path(transaction)
    data = original.read_bytes()
    external = tmp_path / "state.json"
    external.write_bytes(data)
    original.unlink()
    try:
        original.symlink_to(external)
    except OSError:
        pytest.skip("symlink creation unavailable")
    with pytest.raises(AutomationError, match="linked_distill_path"):
        dispatch("distill-close", {"transaction": transaction})
    assert external.read_bytes() == data


@pytest.mark.skipif(os.name == "nt", reason="executable file modes are not portable on Windows")
def test_preexisting_mode_change_is_not_adopted(repo):
    write(repo)
    git(repo, "add", RECORD)
    git(repo, "commit", "-m", "docs: original record")
    git(repo, "config", "core.filemode", "true")
    (repo / RECORD).chmod(0o755)
    transaction = start()
    write(repo, content="new knowledge\n")
    with pytest.raises(AutomationError, match="preexisting_profile_changes"):
        prepare(repo, transaction)
    assert (repo / RECORD).stat().st_mode & 0o111


def test_case_alias_cannot_stage_manual_content(repo):
    write(repo)
    git(repo, "add", RECORD)
    git(repo, "commit", "-m", "docs: original")
    alias = RECORD.replace("example.md", "EXAMPLE.md")
    if not (repo / alias).exists():
        pytest.skip("requires a case-insensitive filesystem")
    write(repo, content="manual edits\n")
    transaction = start()
    write(repo, alias, "manual plus automatic\n")
    index = git(repo, "ls-files", "--stage").stdout
    with pytest.raises(AutomationError, match="invalid_distill_path|preexisting_profile_changes"):
        prepare(repo, transaction, [alias])
    assert git(repo, "ls-files", "--stage").stdout == index


def test_delegated_knowledge_uses_existing_owner_finalization(repo, monkeypatch):
    """S020: actual owner preparation/commit preserves a separate knowledge delta."""
    from codexspec.automation import AutoDevGit, AutoDevOwnership, ensure_dedicated_workspace, locate_repository

    workspace = ensure_dedicated_workspace(locate_repository(repo))
    owner = AutoDevOwnership(workspace.repository)
    token = owner.acquire()
    service = AutoDevGit(workspace, owner)
    monkeypatch.chdir(workspace.path)
    transaction = start()
    try:
        write(workspace.path)
        owned = prepare(workspace.path, transaction)
        p = service.prepare_feature(
            token,
            "2026-1128-1127lt",
            owned["paths"],
            distill={"transaction": transaction, "analysis": owned["analysis"]},
        )
        result = service.commit_feature(
            token, p["preparation_id"], p["tree"], "docs(2026-1128-1127lt): capture knowledge"
        )
        assert result["state"] == "committed"
        assert git(workspace.path, "diff-tree", "--no-commit-id", "--name-only", "-r", "HEAD").stdout.splitlines() == [
            RECORD
        ]
        assert git(repo, "ls-tree", "HEAD", RECORD).stdout == ""
    finally:
        dispatch("distill-close", {"transaction": transaction})
        owner.release(token)


@pytest.mark.parametrize("entry", ["standalone", "cli"])
def test_distill_actions_share_standalone_and_cli_protocol(repo, entry):
    """S015/S022: no site imports or persistent CLI needed for the bundled runtime."""
    helper = Path(__file__).resolve().parents[1] / ".codexspec/scripts/commit-staged-helper.py"

    def run(action, body=None):
        if entry == "standalone":
            result = subprocess.run(
                [sys.executable, "-I", "-S", str(helper), action],
                cwd=repo,
                env=GitRunner().environment(),
                input=json.dumps(body) if body else None,
                text=True,
                capture_output=True,
            )
            assert result.returncode == 0, result.stderr
            return json.loads(result.stdout)
        result = CliRunner().invoke(app, ["_commit-staged-helper", action], input=json.dumps(body) if body else None)
        assert result.exit_code == 0, result.output
        return json.loads(result.stdout)

    transaction = run("distill-start")["transaction"]
    write(repo)
    p = run("distill-prepare", {"transaction": transaction, "files": expected(repo, [RECORD])})
    result = run(
        "distill-commit", {"transaction": transaction, "analysis": p["analysis"], "message": "docs(profile): capture"}
    )
    assert result["state"] == "committed"
    run("distill-close", {"transaction": transaction})
    assert (repo / RECORD).read_text() == "knowledge\n"


@pytest.mark.parametrize("kind", ["addition", "rename"])
def test_staged_record_missing_from_worktree_is_caller_owned(repo, kind):
    """S004: an index-only addition/rename is pre-existing manual knowledge."""
    if kind == "rename":
        write(repo, OTHER, "manual staged knowledge\n")
        git(repo, "add", OTHER)
        git(repo, "commit", "-m", "docs: original")
        (repo / RECORD).parent.mkdir(parents=True, exist_ok=True)
        git(repo, "mv", OTHER, RECORD)
    else:
        write(repo, content="manual staged knowledge\n")
        git(repo, "add", RECORD)
    (repo / RECORD).unlink()
    index = git(repo, "ls-files", "--stage", "-v").stdout
    head = git(repo, "rev-parse", "HEAD").stdout
    transaction = start()
    write(repo, content="automatic knowledge\n")
    with pytest.raises(AutomationError, match="preexisting_profile_changes"):
        prepare(repo, transaction)
    assert git(repo, "ls-files", "--stage", "-v").stdout == index
    assert git(repo, "show", f":{RECORD}").stdout == "manual staged knowledge\n"
    assert git(repo, "rev-parse", "HEAD").stdout == head


def test_distill_holds_native_index_lock_through_finalization(repo, monkeypatch):
    """S006: a competing Git writer cannot enter the check-to-commit interval."""
    import codexspec.commit_runtime as runtime

    transaction = start()
    write(repo)
    p = prepare(repo, transaction)
    check_state = runtime._distill_check_state
    attempts = []

    def compete(*args, **kwargs):
        check_state(*args, **kwargs)
        write(repo, content="caller-selected staged bytes\n")
        result = git(repo, "add", RECORD, check=False)
        write(repo)
        attempts.append(result.returncode)

    monkeypatch.setattr(runtime, "_distill_check_state", compete)
    assert commit(transaction, p)["state"] == "committed"
    assert attempts and all(code != 0 for code in attempts)
    assert git(repo, "status", "--porcelain").stdout == ""
    assert not (repo / ".git/index.lock").exists()


def test_busy_native_index_lock_is_retained_without_mutation(repo):
    transaction = start()
    write(repo)
    p = prepare(repo, transaction)
    index = (repo / ".git/index").read_bytes()
    lock = repo / ".git/index.lock"
    lock.write_text("another Git writer\n")
    with pytest.raises(AutomationError, match="index.*busy|git_command_failed"):
        commit(transaction, p)
    assert lock.read_text() == "another Git writer\n"
    assert (repo / ".git/index").read_bytes() == index


def test_replaced_index_lock_preserves_foreign_bytes_and_recovers(repo, monkeypatch):
    """S006, S013: a lost writer lock must never become the caller's index."""
    import codexspec.commit_runtime as runtime

    (repo / "README.md").write_text("staged\n")
    git(repo, "add", "README.md")
    (repo / "README.md").write_text("unstaged\n")
    transaction = start()
    write(repo)
    p = prepare(repo, transaction)
    original_index = (repo / ".git/index").read_bytes()
    lock = repo / ".git/index.lock"
    foreign = b"another writer owns this lock\n"
    fdopen = runtime.os.fdopen
    owned_stream = None

    @contextmanager
    def replace_after_close(*args, **kwargs):
        nonlocal owned_stream
        with fdopen(*args, **kwargs) as stream:
            is_lock = owned_stream is None
            if is_lock:
                owned_stream = stream
            yield stream
        if is_lock:
            # Closed handles permit the same fault injection on Windows and POSIX.
            assert stream.closed
            lock.unlink()
            lock.write_bytes(foreign)

    monkeypatch.setattr(runtime.os, "fdopen", replace_after_close)
    with pytest.raises(AutomationError, match="lost_distill_index_lock"):
        commit(transaction, p)
    assert (repo / ".git/index").read_bytes() == original_index
    assert lock.read_bytes() == foreign
    assert (repo / RECORD).read_text() == "knowledge\n"
    assert git(repo, "rev-list", "--count", "HEAD").stdout.strip() == "2"

    # Only the simulated other writer releases its own lock before recovery.
    monkeypatch.setattr(runtime.os, "fdopen", fdopen)
    lock.unlink()
    assert commit(transaction, p)["state"] == "committed"
    assert git(repo, "rev-list", "--count", "HEAD").stdout.strip() == "2"
    assert git(repo, "diff", "--cached", "--name-only").stdout.splitlines() == ["README.md"]
    assert git(repo, "show", ":README.md").stdout == "staged\n"
    assert (repo / "README.md").read_text() == "unstaged\n"
    assert not lock.exists()


def test_completed_commit_repairs_interrupted_index_publication(repo, monkeypatch):
    """S013: reporting interruption never duplicates a commit or loses staging."""
    import codexspec.commit_runtime as runtime

    transaction = start()
    write(repo)
    p = prepare(repo, transaction)
    save = runtime._distill_save

    def interrupt(path, record):
        if record["committed"]:
            raise OSError("interrupted after commit before publication")
        save(path, record)

    monkeypatch.setattr(runtime, "_distill_save", interrupt)
    with pytest.raises(OSError, match="interrupted"):
        commit(transaction, p)
    monkeypatch.setattr(runtime, "_distill_save", save)
    assert commit(transaction, p)["state"] == "committed"
    assert git(repo, "rev-list", "--count", "HEAD").stdout.strip() == "2"
    assert git(repo, "status", "--porcelain").stdout == ""
    assert not (repo / ".git/index.lock").exists()


@pytest.mark.parametrize("phase", ["prepare", "commit"])
@pytest.mark.parametrize("change", ["content", "staging"])
def test_delegated_capture_retains_original_binding(repo, monkeypatch, phase, change):
    """S020: later manual content/index bytes are never adopted at handoff."""
    from codexspec.automation import AutoDevGit, AutoDevOwnership, ensure_dedicated_workspace, locate_repository

    workspace = ensure_dedicated_workspace(locate_repository(repo))
    owner = AutoDevOwnership(workspace.repository)
    token = owner.acquire()
    service = AutoDevGit(workspace, owner)
    monkeypatch.chdir(workspace.path)
    transaction = start()
    try:
        write(workspace.path)
        owned = prepare(workspace.path, transaction)
        binding = {"transaction": transaction, "analysis": owned["analysis"]}
        if phase == "commit":
            p = service.prepare_feature(token, "2026-1128-1127lt", owned["paths"], distill=binding)
        write(workspace.path, content="later manual bytes\n")
        if change == "staging":
            git(workspace.path, "add", RECORD)
            write(workspace.path)
        index = git(workspace.path, "ls-files", "--stage", "-v").stdout
        head = git(workspace.path, "rev-parse", "HEAD").stdout
        with pytest.raises(RuntimeError, match="stale|changed"):
            if phase == "prepare":
                service.prepare_feature(token, "2026-1128-1127lt", owned["paths"], distill=binding)
            else:
                service.commit_feature(token, p["preparation_id"], p["tree"], "docs(2026-1128-1127lt): capture")
        assert git(workspace.path, "ls-files", "--stage", "-v").stdout == index
        assert git(workspace.path, "rev-parse", "HEAD").stdout == head
        if change == "staging":
            assert git(workspace.path, "show", f":{RECORD}").stdout == "later manual bytes\n"
        else:
            assert (workspace.path / RECORD).read_text() == "later manual bytes\n"
    finally:
        dispatch("distill-close", {"transaction": transaction})
        owner.release(token)


def test_resolved_profile_boundary_rejects_directory_redirect(repo, tmp_path, monkeypatch):
    """S007: model a junction's non-symlink classification; real resolved IO."""
    import codexspec.commit_runtime as runtime

    external = tmp_path / "external-profile"
    external.mkdir()
    record = external / Path(RECORD).name
    record.write_text("external content\n")
    category = (repo / RECORD).parent
    category.parent.mkdir(parents=True)
    try:
        category.symlink_to(external, target_is_directory=True)
    except OSError:
        pytest.skip("directory redirection unavailable")
    is_symlink = Path.is_symlink
    monkeypatch.setattr(Path, "is_symlink", lambda self: False if self == category else is_symlink(self))
    with pytest.raises(AutomationError, match="invalid_distill_path|linked_distill_path"):
        runtime._distill_path(repo, RECORD)
    assert record.read_text() == "external content\n"


def test_delegated_capture_recovers_commit_before_index_publication(repo, monkeypatch):
    """S013/S020: owner replay can finish publication after HEAD advanced."""
    import codexspec.commit_runtime as runtime
    from codexspec.automation import AutoDevGit, AutoDevOwnership, ensure_dedicated_workspace, locate_repository

    workspace = ensure_dedicated_workspace(locate_repository(repo))
    owner = AutoDevOwnership(workspace.repository)
    token = owner.acquire()
    service = AutoDevGit(workspace, owner)
    monkeypatch.chdir(workspace.path)
    transaction = start()
    save = runtime._distill_save
    try:
        write(workspace.path)
        owned = prepare(workspace.path, transaction)
        p = service.prepare_feature(
            token,
            "2026-1128-1127lt",
            owned["paths"],
            distill={"transaction": transaction, "analysis": owned["analysis"]},
        )

        def interrupt(path, record):
            if record["committed"]:
                raise OSError("interrupted after commit")
            save(path, record)

        monkeypatch.setattr(runtime, "_distill_save", interrupt)
        with pytest.raises(OSError, match="interrupted"):
            service.commit_feature(token, p["preparation_id"], p["tree"], "docs(2026-1128-1127lt): capture")
        head = git(workspace.path, "rev-parse", "HEAD").stdout.strip()
        monkeypatch.setattr(runtime, "_distill_save", save)
        result = service.commit_feature(token, p["preparation_id"], p["tree"], "docs(2026-1128-1127lt): capture")
        assert result["commit"] == head
        assert git(workspace.path, "status", "--porcelain").stdout == ""
    finally:
        dispatch("distill-close", {"transaction": transaction})
        owner.release(token)


@pytest.mark.parametrize("phase", ["before_prepare", "after_prepare"])
@pytest.mark.parametrize("change", ["update", "delete"])
def test_caller_staged_deletion_is_never_an_absent_preparation_default(repo, phase, change):
    """S006: missing index entries are state, not missing comparison operands."""
    write(repo, content="initial\n")
    git(repo, "add", RECORD)
    git(repo, "commit", "-m", "docs: initial")
    transaction = start()
    if change == "update":
        write(repo)
    else:
        (repo / RECORD).unlink()
    if phase == "after_prepare":
        p = prepare(repo, transaction)
    git(repo, "rm", "--cached", "-f", RECORD)
    index = (repo / ".git/index").read_bytes()
    head = git(repo, "rev-parse", "HEAD").stdout
    with pytest.raises(AutomationError, match="stale_distill_staging"):
        if phase == "before_prepare":
            prepare(repo, transaction)
        else:
            commit(transaction, p)
    assert (repo / ".git/index").read_bytes() == index
    assert git(repo, "rev-parse", "HEAD").stdout == head
    assert git(repo, "ls-files", "--stage", RECORD).stdout == ""


@pytest.mark.parametrize("change", ["update", "delete"])
def test_delegated_capture_rejects_later_staged_deletion(repo, monkeypatch, change):
    from codexspec.automation import AutoDevGit, AutoDevOwnership, ensure_dedicated_workspace, locate_repository

    workspace = ensure_dedicated_workspace(locate_repository(repo))
    write(workspace.path, content="initial\n")
    git(workspace.path, "add", RECORD)
    git(workspace.path, "commit", "-m", "docs: initial")
    owner = AutoDevOwnership(workspace.repository)
    token = owner.acquire()
    service = AutoDevGit(workspace, owner)
    monkeypatch.chdir(workspace.path)
    transaction = start()
    try:
        if change == "update":
            write(workspace.path)
        else:
            (workspace.path / RECORD).unlink()
        owned = prepare(workspace.path, transaction)
        git(workspace.path, "rm", "--cached", "-f", RECORD)
        index = git(workspace.path, "ls-files", "--stage").stdout
        with pytest.raises(AutomationError, match="stale_distill_staging"):
            service.prepare_feature(
                token,
                "2026-1128-1127lt",
                owned["paths"],
                distill={"transaction": transaction, "analysis": owned["analysis"]},
            )
        assert git(workspace.path, "ls-files", "--stage").stdout == index
    finally:
        dispatch("distill-close", {"transaction": transaction})
        owner.release(token)


@pytest.mark.parametrize("change", ["add", "update", "delete"])
def test_completed_replay_preserves_later_caller_staging(repo, change):
    """S013: a completed request never owns later caller operations."""
    if change != "add":
        write(repo, content="initial\n")
        git(repo, "add", RECORD)
        git(repo, "commit", "-m", "docs: initial")
    transaction = start()
    if change == "delete":
        (repo / RECORD).unlink()
    else:
        write(repo)
    p = prepare(repo, transaction)
    result = commit(transaction, p)
    if change == "add":
        git(repo, "rm", "--cached", "-f", RECORD)
    else:
        write(repo, content="initial\n")
        git(repo, "add", RECORD)
    index = (repo / ".git/index").read_bytes()
    worktree = (repo / RECORD).read_bytes()
    assert commit(transaction, p)["commit"] == result["commit"]
    assert (repo / ".git/index").read_bytes() == index
    assert (repo / RECORD).read_bytes() == worktree


def test_unreported_publication_preserves_later_staged_revert(repo, monkeypatch):
    """S013: response loss cannot turn a later staged revert into recovery work."""
    import codexspec.commit_runtime as runtime

    write(repo, content="initial\n")
    git(repo, "add", RECORD)
    git(repo, "commit", "-m", "docs: initial")
    transaction = start()
    write(repo)
    p = prepare(repo, transaction)
    save = runtime._distill_save

    def interrupt(path, record):
        if record["committed"]:
            raise OSError("response lost after commit")
        save(path, record)

    monkeypatch.setattr(runtime, "_distill_save", interrupt)
    with pytest.raises(OSError, match="response lost"):
        commit(transaction, p)
    monkeypatch.setattr(runtime, "_distill_save", save)
    write(repo, content="initial\n")
    git(repo, "add", RECORD)
    index = (repo / ".git/index").read_bytes()
    head = git(repo, "rev-parse", "HEAD").stdout.strip()
    assert commit(transaction, p)["commit"] == head
    assert (repo / ".git/index").read_bytes() == index
    assert (repo / RECORD).read_text() == "initial\n"


def test_index_publication_recovery_requires_unchanged_original_file(repo, monkeypatch):
    """S013: actual pre-publication interruption is still recoverable."""
    import codexspec.commit_runtime as runtime

    (repo / "README.md").write_text("caller staged\n")
    git(repo, "add", "README.md")
    (repo / "README.md").write_text("caller unstaged\n")
    transaction = start()
    write(repo)
    p = prepare(repo, transaction)
    replace = runtime.os.replace

    def interrupt(source, destination):
        if Path(destination) == repo / ".git/index":
            raise OSError("interrupted before index publication")
        replace(source, destination)

    monkeypatch.setattr(runtime.os, "replace", interrupt)
    with pytest.raises(OSError, match="before index publication"):
        commit(transaction, p)
    monkeypatch.setattr(runtime.os, "replace", replace)
    head = git(repo, "rev-parse", "HEAD").stdout.strip()
    assert commit(transaction, p)["commit"] == head
    assert git(repo, "show", f":{RECORD}").stdout == "knowledge\n"
    assert git(repo, "show", ":README.md").stdout == "caller staged\n"
    assert (repo / "README.md").read_text() == "caller unstaged\n"


def test_delegated_report_recovery_preserves_later_staged_revert(repo, monkeypatch):
    """S013/S020: owner retry after its discard fails cannot restage caller data."""
    from codexspec.automation import AutoDevGit, AutoDevOwnership, ensure_dedicated_workspace, locate_repository
    from codexspec.staged_commits import PreparedCommits

    workspace = ensure_dedicated_workspace(locate_repository(repo))
    write(workspace.path, content="initial\n")
    git(workspace.path, "add", RECORD)
    git(workspace.path, "commit", "-m", "docs: initial")
    owner = AutoDevOwnership(workspace.repository)
    token = owner.acquire()
    service = AutoDevGit(workspace, owner)
    monkeypatch.chdir(workspace.path)
    transaction = start()
    try:
        write(workspace.path)
        owned = prepare(workspace.path, transaction)
        p = service.prepare_feature(
            token,
            "2026-1128-1127lt",
            owned["paths"],
            distill={"transaction": transaction, "analysis": owned["analysis"]},
        )
        discard = PreparedCommits.discard

        def interrupt(*args, **kwargs):
            raise OSError("owner report interrupted")

        monkeypatch.setattr(PreparedCommits, "discard", interrupt)
        with pytest.raises(OSError, match="owner report interrupted"):
            service.commit_feature(token, p["preparation_id"], p["tree"], "docs(2026-1128-1127lt): capture")
        monkeypatch.setattr(PreparedCommits, "discard", discard)
        write(workspace.path, content="initial\n")
        git(workspace.path, "add", RECORD)
        index = Path(git(workspace.path, "rev-parse", "--git-path", "index").stdout.strip()).read_bytes()
        head = git(workspace.path, "rev-parse", "HEAD").stdout.strip()
        result = service.commit_feature(token, p["preparation_id"], p["tree"], "docs(2026-1128-1127lt): capture")
        assert result["commit"] == head
        assert Path(git(workspace.path, "rev-parse", "--git-path", "index").stdout.strip()).read_bytes() == index
        assert (workspace.path / RECORD).read_text() == "initial\n"
    finally:
        dispatch("distill-close", {"transaction": transaction})
        owner.release(token)


@pytest.mark.parametrize("action", ["prepare", "save", "close"])
def test_redirected_transaction_cannot_modify_another_capture(repo, monkeypatch, action):
    """S007/S014: modeled non-symlink directory redirects retain other captures."""
    import shutil

    import codexspec.commit_runtime as runtime

    first = Path(start())
    second = Path(start())
    write(repo, OTHER, "second capture\n")
    prepare(repo, str(second), [OTHER])
    prior = {name: (second.parent / name).read_bytes() for name in ("state.json", "analysis.index", "before.index")}
    shutil.rmtree(first.parent)
    try:
        first.parent.symlink_to(second.parent, target_is_directory=True)
    except OSError:
        dispatch("distill-close", {"transaction": str(second)})
        pytest.skip("directory redirection unavailable")
    is_symlink = Path.is_symlink
    monkeypatch.setattr(Path, "is_symlink", lambda self: False if self == first.parent else is_symlink(self))
    write(repo)
    try:
        with pytest.raises(AutomationError, match="linked_distill_path|invalid_distill_transaction"):
            if action == "prepare":
                prepare(repo, str(first))
            elif action == "save":
                record = json.loads(prior["state.json"])
                record["attempts"] += 1
                runtime._distill_save(first, record)
            else:
                dispatch("distill-close", {"transaction": str(first)})
        assert {name: (second.parent / name).read_bytes() for name in prior} == prior
        assert (repo / OTHER).read_text() == "second capture\n"
    finally:
        first.parent.unlink()
        dispatch("distill-close", {"transaction": str(second)})


def message_hook(repo, phase):
    hooks = Path(git(repo, "rev-parse", "--path-format=absolute", "--git-path", "hooks").stdout.strip())
    hook = hooks / phase
    hook.write_text(
        '#!/bin/sh\nprintf "\\nHook-Note: preserved\\n" >> "$1"\nprintf "ran\\n" >> .message-hook-runs\n',
        encoding="utf-8",
        newline="\n",
    )
    hook.chmod(0o755)


@pytest.mark.parametrize("phase", ["prepare-commit-msg", "commit-msg"])
@pytest.mark.parametrize("interruption", ["none", "before_publication", "after_publication"])
def test_message_hook_edits_preserve_capture_recovery(repo, monkeypatch, phase, interruption):
    """S008/S013: native message edits preserve input identity and publication recovery."""
    import codexspec.commit_runtime as runtime

    (repo / "README.md").write_text("caller staged\n")
    git(repo, "add", "README.md")
    (repo / "README.md").write_text("caller unstaged\n")
    transaction = start()
    write(repo)
    message_hook(repo, phase)
    p = prepare(repo, transaction)
    replace, save = runtime.os.replace, runtime._distill_save
    try:
        if interruption == "before_publication":

            def fail_replace(source, destination):
                if Path(destination) == repo / ".git/index":
                    raise OSError("before publication")
                replace(source, destination)

            monkeypatch.setattr(runtime.os, "replace", fail_replace)
        elif interruption == "after_publication":

            def fail_save(path, record):
                if record["committed"]:
                    raise OSError("after publication")
                save(path, record)

            monkeypatch.setattr(runtime, "_distill_save", fail_save)
        if interruption == "none":
            assert commit(transaction, p)["state"] == "committed"
        else:
            with pytest.raises(OSError, match="publication"):
                commit(transaction, p)
        monkeypatch.setattr(runtime.os, "replace", replace)
        monkeypatch.setattr(runtime, "_distill_save", save)
        head = git(repo, "rev-parse", "HEAD").stdout.strip()
        actual_message = git(repo, "show", "-s", "--format=%B", "HEAD").stdout
        assert "Hook-Note: preserved" in actual_message
        assert commit(transaction, p)["commit"] == head
        assert git(repo, "rev-list", "--count", "HEAD").stdout.strip() == "2"
        assert git(repo, "show", f":{RECORD}").stdout == "knowledge\n"
        assert git(repo, "show", ":README.md").stdout == "caller staged\n"
        assert (repo / "README.md").read_text() == "caller unstaged\n"
        assert git(repo, "diff", "--cached", "--name-only").stdout.splitlines() == ["README.md"]
        assert (repo / ".message-hook-runs").read_text() == "ran\n"
    finally:
        monkeypatch.setattr(runtime.os, "replace", replace)
        monkeypatch.setattr(runtime, "_distill_save", save)
        dispatch("distill-close", {"transaction": transaction})


@pytest.mark.parametrize("phase", ["prepare-commit-msg", "commit-msg"])
def test_delegated_message_hook_recovers_unpublished_index(repo, monkeypatch, phase):
    """S020: the owner finalizer reuses hook-edited commits after interruption."""
    import codexspec.commit_runtime as runtime
    from codexspec.automation import AutoDevGit, AutoDevOwnership, ensure_dedicated_workspace, locate_repository

    workspace = ensure_dedicated_workspace(locate_repository(repo))
    owner = AutoDevOwnership(workspace.repository)
    token = owner.acquire()
    service = AutoDevGit(workspace, owner)
    monkeypatch.chdir(workspace.path)
    transaction = start()
    replace = runtime.os.replace
    try:
        write(workspace.path)
        message_hook(workspace.path, phase)
        owned = prepare(workspace.path, transaction)
        p = service.prepare_feature(
            token,
            "2026-1128-1127lt",
            owned["paths"],
            distill={"transaction": transaction, "analysis": owned["analysis"]},
        )
        index = Path(git(workspace.path, "rev-parse", "--path-format=absolute", "--git-path", "index").stdout.strip())

        def interrupt(source, destination):
            if Path(destination) == index:
                raise OSError("owner publication interrupted")
            replace(source, destination)

        monkeypatch.setattr(runtime.os, "replace", interrupt)
        message = "docs(2026-1128-1127lt): capture hook-adjusted knowledge"
        with pytest.raises(OSError, match="publication interrupted"):
            service.commit_feature(token, p["preparation_id"], p["tree"], message)
        monkeypatch.setattr(runtime.os, "replace", replace)
        head = git(workspace.path, "rev-parse", "HEAD").stdout.strip()
        result = service.commit_feature(token, p["preparation_id"], p["tree"], message)
        assert result["commit"] == head
        assert git(workspace.path, "show", f":{RECORD}").stdout == "knowledge\n"
        assert git(workspace.path, "diff", "--cached", "--name-only").stdout == ""
        assert "Hook-Note: preserved" in git(workspace.path, "show", "-s", "--format=%B", "HEAD").stdout
        assert (workspace.path / ".message-hook-runs").read_text() == "ran\n"
    finally:
        monkeypatch.setattr(runtime.os, "replace", replace)
        dispatch("distill-close", {"transaction": transaction})
        owner.release(token)


def test_hook_adjusted_replay_rejects_different_submitted_message(repo):
    transaction = start()
    write(repo)
    message_hook(repo, "commit-msg")
    p = prepare(repo, transaction)
    commit(transaction, p)
    index = (repo / ".git/index").read_bytes()
    head = git(repo, "rev-parse", "HEAD").stdout
    try:
        with pytest.raises(AutomationError, match="stale"):
            commit(transaction, p, "docs(profile): different submitted request")
        assert git(repo, "rev-parse", "HEAD").stdout == head
        assert (repo / ".git/index").read_bytes() == index
        assert (repo / ".message-hook-runs").read_text() == "ran\n"
    finally:
        dispatch("distill-close", {"transaction": transaction})


def test_prepared_tree_rejects_hidden_unowned_gitlink(repo, monkeypatch):
    """T04-S6: the prepared-tree ownership guard must see gitlinks too."""
    head = git(repo, "rev-parse", "HEAD").stdout.strip()
    git(repo, "config", "diff.ignoreSubmodules", "all")
    transaction = start()
    write(repo)
    original = GitRunner.run

    def introduce_unowned_path(self, repository, *args, **kwargs):
        result = original(self, repository, *args, **kwargs)
        if args[:3] == ("--literal-pathspecs", "add", "-A"):
            original(
                self,
                repository,
                "update-index",
                "--add",
                "--cacheinfo",
                "160000," + head + ",unowned-module",
                index_file=kwargs["index_file"],
            )
        return result

    monkeypatch.setattr(GitRunner, "run", introduce_unowned_path)
    with pytest.raises(AutomationError, match="prepared tree changes unowned paths"):
        prepare(repo, transaction)


def test_recycled_index_lock_preserves_foreign_bytes_and_recovers(repo, monkeypatch):
    """Model native Linux inode reuse while retaining every real-Git assertion."""
    import codexspec.commit_runtime as runtime

    lock = repo / ".git/index.lock"
    fstat = runtime.os.fstat
    lstat = Path.lstat
    owner = {}
    observations = []

    def remember_owner(descriptor):
        info = fstat(descriptor)
        try:
            actual = lstat(lock)
        except FileNotFoundError:
            return info
        if (info.st_dev, info.st_ino) == (actual.st_dev, actual.st_ino):
            owner["identity"] = (info.st_dev, info.st_ino)
        return info

    def recycled_identity(path, *args, **kwargs):
        info = lstat(path, *args, **kwargs)
        if path == lock and "identity" in owner:
            values = list(info)
            values[2], values[1] = owner["identity"]
            observations.append(True)
            return os.stat_result(values)
        return info

    monkeypatch.setattr(runtime.os, "fstat", remember_owner)
    monkeypatch.setattr(Path, "lstat", recycled_identity)
    # Only the observed identity is controlled; Git, files, lock replacement,
    # partial staging, commit creation and recovery all use the original case.
    test_replaced_index_lock_preserves_foreign_bytes_and_recovers(repo, monkeypatch)
    assert observations


def test_removed_index_lock_preserves_original_index_and_recovers(repo, monkeypatch):
    """A vanished reservation blocks publication and retains commit recovery."""
    import codexspec.commit_runtime as runtime

    transaction = start()
    write(repo)
    prepared = prepare(repo, transaction)
    original_index = (repo / ".git/index").read_bytes()
    lock = repo / ".git/index.lock"
    fdopen = runtime.os.fdopen
    first = True

    @contextmanager
    def remove_after_close(*args, **kwargs):
        nonlocal first
        with fdopen(*args, **kwargs) as stream:
            is_lock = first
            first = False
            yield stream
        if is_lock:
            assert stream.closed
            lock.unlink()

    monkeypatch.setattr(runtime.os, "fdopen", remove_after_close)
    with pytest.raises(AutomationError, match="lost_distill_index_lock"):
        commit(transaction, prepared)
    assert (repo / ".git/index").read_bytes() == original_index
    assert not lock.exists()
    assert git(repo, "rev-list", "--count", "HEAD").stdout.strip() == "2"
    assert (repo / RECORD).read_text() == "knowledge\n"

    monkeypatch.setattr(runtime.os, "fdopen", fdopen)
    assert commit(transaction, prepared)["state"] == "committed"
    assert git(repo, "rev-list", "--count", "HEAD").stdout.strip() == "2"
    assert git(repo, "status", "--porcelain").stdout == ""
    assert not lock.exists()


def _prepare_reservation_fault(repo):
    (repo / "README.md").write_text("staged\n")
    git(repo, "add", "README.md")
    (repo / "README.md").write_text("unstaged\n")
    transaction = start()
    write(repo)
    prepared = prepare(repo, transaction)
    return transaction, prepared, (repo / ".git/index").read_bytes(), git(repo, "rev-parse", "HEAD").stdout


def _assert_reservation_recovery(repo, transaction, prepared):
    assert commit(transaction, prepared)["state"] == "committed"
    assert commit(transaction, prepared)["state"] == "committed"
    assert git(repo, "rev-list", "--count", "HEAD").stdout.strip() == "2"
    assert git(repo, "diff", "--cached", "--name-only").stdout.splitlines() == ["README.md"]
    assert git(repo, "show", ":README.md").stdout == "staged\n"
    assert (repo / "README.md").read_text() == "unstaged\n"
    assert not (repo / ".git/index.lock").exists()


@pytest.mark.parametrize("prefix_bytes", [0, 8])
def test_marker_write_failure_releases_reservation_and_recovers(repo, monkeypatch, prefix_bytes):
    import errno
    import io
    import stat

    transaction, prepared, original_index, head = _prepare_reservation_fault(repo)
    lock = repo / ".git/index.lock"
    opened = io.open
    failed = False

    class FailedWriter:
        def __init__(self, stream):
            self.stream = stream

        def __enter__(self):
            self.stream.__enter__()
            return self

        def __exit__(self, *args):
            return self.stream.__exit__(*args)

        def __getattr__(self, name):
            return getattr(self.stream, name)

        def write(self, data):
            if prefix_bytes:
                self.stream.write(data[:prefix_bytes])
            raise OSError(errno.ENOSPC, "controlled reservation initialization failure")

    def fail_first_owned_writer(file, mode="r", *args, **kwargs):
        nonlocal failed
        stream = opened(file, mode, *args, **kwargs)
        owned = False
        if any(flag in mode for flag in ("w", "x")):
            if isinstance(file, int):
                info = os.fstat(file)
                owned = stat.S_ISREG(info.st_mode) and lock.exists() and os.path.samestat(info, lock.stat())
            else:
                owned = Path(file).is_relative_to(repo / ".git")
        if owned and not failed:
            failed = True
            return FailedWriter(stream)
        return stream

    monkeypatch.setattr(io, "open", fail_first_owned_writer)
    with pytest.raises(OSError) as error:
        commit(transaction, prepared)
    assert error.value.errno == errno.ENOSPC and failed
    assert (repo / ".git/index").read_bytes() == original_index
    assert git(repo, "rev-parse", "HEAD").stdout == head
    assert (repo / RECORD).read_text() == "knowledge\n"
    assert not lock.exists()
    monkeypatch.setattr(io, "open", opened)
    _assert_reservation_recovery(repo, transaction, prepared)


def test_writer_initialization_failure_closes_descriptor_and_recovers(repo, monkeypatch):
    import errno

    import codexspec.commit_runtime as runtime

    transaction, prepared, original_index, head = _prepare_reservation_fault(repo)
    fdopen = runtime.os.fdopen
    descriptors = []

    def reject_writer(descriptor, *args, **kwargs):
        descriptors.append(descriptor)
        raise OSError(errno.EIO, "controlled writer construction failure")

    monkeypatch.setattr(runtime.os, "fdopen", reject_writer)
    with pytest.raises(OSError) as error:
        commit(transaction, prepared)
    assert error.value.errno == errno.EIO and len(descriptors) == 1
    try:
        assert (repo / ".git/index").read_bytes() == original_index
        assert git(repo, "rev-parse", "HEAD").stdout == head
        assert not (repo / ".git/index.lock").exists()
        with pytest.raises(OSError) as closed:
            os.fstat(descriptors[0])
        assert closed.value.errno == errno.EBADF
    finally:
        try:
            os.fstat(descriptors[0])
        except OSError:
            pass
        else:
            os.close(descriptors[0])
    monkeypatch.setattr(runtime.os, "fdopen", fdopen)
    _assert_reservation_recovery(repo, transaction, prepared)


@pytest.mark.parametrize("phase", ["before", "after"])
@pytest.mark.parametrize("payload", ["text", "empty", "index"])
def test_foreign_writer_wins_atomic_reservation_without_mutation(repo, monkeypatch, payload, phase):
    import codexspec.commit_runtime as runtime

    transaction, prepared, original_index, head = _prepare_reservation_fault(repo)
    lock = repo / ".git/index.lock"
    foreign = {"text": b"another Git writer\n", "empty": b"", "index": original_index}[payload]
    name = "rename" if os.name == "nt" else "link"
    acquire = getattr(runtime.os, name)
    attempted = False

    def other_writer_first(source, destination, *args, **kwargs):
        nonlocal attempted
        if Path(destination) != lock:
            return acquire(source, destination, *args, **kwargs)
        attempted = True
        if phase == "before":
            lock.write_bytes(foreign)
            return acquire(source, destination, *args, **kwargs)
        result = acquire(source, destination, *args, **kwargs)
        lock.unlink()
        lock.write_bytes(foreign)
        return result

    monkeypatch.setattr(runtime.os, name, other_writer_first)
    expected_error = "distill_index_busy" if phase == "before" else "lost_distill_index_lock"
    with pytest.raises(AutomationError, match=expected_error):
        commit(transaction, prepared)
    assert attempted and lock.read_bytes() == foreign
    assert (repo / ".git/index").read_bytes() == original_index
    assert git(repo, "rev-parse", "HEAD").stdout == head
    monkeypatch.setattr(runtime.os, name, acquire)
    lock.unlink()  # Only the simulated foreign writer releases its reservation.
    _assert_reservation_recovery(repo, transaction, prepared)
