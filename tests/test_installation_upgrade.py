import os
import subprocess

import pytest

from codexspec.installations.metadata import METADATA, inspect_installation, publish_metadata
from codexspec.installations.upgrade import apply_plan, preflight, prepare_plan, project_options
from tests.automation_test_support import sanitized_git_env


def git(root, *args):
    return subprocess.run(
        ["git", "-C", str(root), *args], check=True, capture_output=True, env=sanitized_git_env()
    ).stdout


def _build_installed(tmp_path):
    root = tmp_path / "repo"
    root.mkdir()
    git(root, "init")
    # Preserve full .git snapshots while allowing real maintenance to finish.
    git(root, "config", "maintenance.autoDetach", "false")
    git(root, "config", "gc.autoDetach", "false")
    file = root / ".codexspec/scripts/common.sh"
    file.parent.mkdir(parents=True)
    file.write_bytes(b"old\n")
    publish_metadata(root, "1.0", "claude", "en", {".codexspec/scripts/common.sh": b"old\n"})
    git(root, "add", ".")
    git(root, "-c", "user.name=Test", "-c", "user.email=test@example.invalid", "commit", "-m", "initial")


@pytest.fixture
def repo(tmp_path, restore_git_layout):
    restore_git_layout(tmp_path, _build_installed)
    return tmp_path / "repo"


def plan(root):
    return prepare_plan(root, "1.2.3", "claude", "en", {".codexspec/scripts/common.sh": b"new\n"})


def snapshot(root):
    return {
        str(p.relative_to(root)): (p.lstat().st_mode, p.read_bytes() if p.is_file() else None) for p in root.rglob("*")
    }


def test_t04_s01_s08_recorded_installation_and_unrelated_changes(repo):
    (repo / "business.py").write_text("uncommitted business\n")
    p = plan(repo)
    preflight(p)
    assert inspect_installation(repo).version == "1.0"


@pytest.mark.parametrize("change", ["unstaged", "staged", "deleted", "untracked", "ignored", "assume", "skip"])
def test_t04_s02_s03_s04_modified_paths_are_unchanged(repo, change):
    file = repo / ".codexspec/scripts/common.sh"
    if change in {"untracked", "ignored"}:
        git(repo, "rm", "--cached", str(file))
        git(repo, "-c", "user.name=Test", "-c", "user.email=test@example.invalid", "commit", "-m", "untrack")
    if change == "ignored":
        (repo / ".gitignore").write_text(".codexspec/scripts/\n")
    if change in {"assume", "skip"}:
        git(repo, "update-index", "--assume-unchanged" if change == "assume" else "--skip-worktree", str(file))
    if change == "deleted":
        file.unlink()
    else:
        file.write_text("user work\n")
    if change == "staged":
        git(repo, "add", str(file))
    before = snapshot(repo)
    expected = {
        "deleted": "locally deleted affected file",
        "staged": "staged local modification",
        "untracked": "untracked or ignored affected file",
        "ignored": "untracked or ignored affected file",
    }.get(change, "unstaged local modification")
    with pytest.raises(ValueError) as blocked:
        preflight(plan(repo))
    assert str(blocked.value) == f"{expected}: .codexspec/scripts/common.sh"
    assert snapshot(repo) == before


def test_t04_s03_missing_inventory_is_not_permission(tmp_path):
    (tmp_path / ".codexspec").mkdir()
    with pytest.raises(ValueError, match="no managed-file inventory"):
        plan(tmp_path)
    assert not (tmp_path / METADATA).exists()


def test_t04_s03_missing_git_is_not_permission(tmp_path, monkeypatch):
    name = ".codexspec/scripts/common.sh"
    (tmp_path / name).parent.mkdir(parents=True)
    (tmp_path / name).write_bytes(b"old\n")
    publish_metadata(tmp_path, "1.0", "claude", "en", {name: b"old\n"})
    monkeypatch.setenv("GIT_CEILING_DIRECTORIES", str(tmp_path.parent))
    monkeypatch.setenv("LC_ALL", "C")
    monkeypatch.setenv("LANGUAGE", "C")
    prepared = plan(tmp_path)
    before = snapshot(tmp_path)
    with pytest.raises(ValueError, match="not a git repository"):
        preflight(prepared)
    assert snapshot(tmp_path) == before


def test_t04_s05_inherited_git_environment_is_ignored(repo, tmp_path, monkeypatch):
    foreign = tmp_path / "foreign"
    foreign.mkdir()
    git(foreign, "init")
    monkeypatch.setenv("GIT_DIR", str(foreign / ".git"))
    monkeypatch.setenv("GIT_WORK_TREE", str(foreign))
    monkeypatch.setenv("GIT_INDEX_FILE", str(foreign / ".git/index"))
    preflight(plan(repo))


def test_t04_s06_options_preserved_and_unknown_rejected(repo):
    config = repo / ".codexspec/config.yml"
    config.write_text("project:\n  ai: both\nlanguage:\n  interaction: zh-CN\n")
    assert project_options(repo) == ("both", "zh-CN")
    config.write_text("project:\n  ai: invalid\n")
    with pytest.raises(ValueError, match="cannot determine existing Claude/Codex installation choice"):
        project_options(repo)


@pytest.mark.parametrize("kind", ["symlink", "hardlink", "directory"])
def test_t04_s07_invalid_destination(repo, tmp_path, kind):
    path = repo / ".codexspec/scripts/common.sh"
    data = path.read_bytes()
    path.unlink()
    if kind == "directory":
        path.mkdir()
    elif kind == "hardlink":
        external = tmp_path / "external"
        external.write_bytes(data)
        path.hardlink_to(external)
    else:
        try:
            path.symlink_to(tmp_path / "missing")
        except OSError:
            pytest.skip("symlinks unavailable")
    reason = {
        "symlink": "symbolic link|reparse point",
        "hardlink": "shared hard link",
        "directory": "not a regular file",
    }[kind]
    with pytest.raises(ValueError, match=reason) as blocked:
        preflight(plan(repo))
    assert str(path) in str(blocked.value)


def test_t04_s09_no_downgrade(repo):
    files = {".codexspec/scripts/common.sh": b"old\n"}
    publish_metadata(repo, "9.0.0", "claude", "en", files)
    with pytest.raises(ValueError, match="newer"):
        plan(repo)


def test_t05_s01_success_publishes_metadata_last(repo, monkeypatch):
    from codexspec.installations import upgrade

    events = []
    original = upgrade.atomic_write

    def write(path, data, mode=None, **kwargs):
        events.append(path.relative_to(repo).as_posix())
        original(path, data, mode, **kwargs)

    monkeypatch.setattr(upgrade, "atomic_write", write)
    apply_plan(plan(repo))
    assert events[-1] == METADATA
    assert inspect_installation(repo).state == "consistent"


def test_t05_s02_s04_stale_plan_is_no_write(repo):
    p = plan(repo)
    (repo / ".codexspec/scripts/common.sh").write_text("changed after preparation\n")
    before = snapshot(repo)
    with pytest.raises(ValueError, match="file changed after preparation: .codexspec/scripts/common.sh"):
        apply_plan(p)
    assert snapshot(repo) == before


def test_t05_s03_failure_does_not_publish_metadata(repo, monkeypatch):
    from codexspec.installations import upgrade

    original = upgrade.atomic_write

    def write(path, data, mode=None, **kwargs):
        if path.name == "extra.sh":
            raise OSError("disk full")
        return original(path, data, mode, **kwargs)

    monkeypatch.setattr(upgrade, "atomic_write", write)
    p = prepare_plan(
        repo,
        "1.2.3",
        "claude",
        "en",
        {
            ".codexspec/scripts/common.sh": b"new\n",
            ".codexspec/scripts/extra.sh": b"another\n",
        },
    )
    with pytest.raises(RuntimeError, match="partial"):
        apply_plan(p)
    assert inspect_installation(repo).version == "1.0"


def test_t05_s05_retirement_preserves_extensions(repo):
    files = {".codexspec/scripts/common.sh": b"old\n"}
    publish_metadata(repo, "1.0", "claude", "en", files)
    extension = repo / ".codexspec/scripts/custom.sh"
    extension.write_text("custom\n")
    git(repo, "add", ".")
    git(repo, "-c", "user.name=Test", "-c", "user.email=test@example.invalid", "commit", "-m", "metadata")
    p = prepare_plan(repo, "1.2.3", "claude", "en", {".codexspec/scripts/replacement.sh": b"new\n"})
    apply_plan(p)
    assert not (repo / ".codexspec/scripts/common.sh").exists()
    assert extension.read_text() == "custom\n"


def test_t04_s02_unmerged_index_refused(repo):
    name = ".codexspec/scripts/common.sh"
    oid = git(repo, "rev-parse", "HEAD:" + name).decode().strip()
    git(repo, "update-index", "--force-remove", name)
    subprocess.run(
        ["git", "-C", str(repo), "update-index", "--index-info"],
        input=f"100644 {oid} 1\t{name}\n100644 {oid} 2\t{name}\n".encode(),
        env=sanitized_git_env(),
        check=True,
    )
    before = snapshot(repo)
    with pytest.raises(ValueError, match="unmerged"):
        apply_plan(plan(repo))
    assert snapshot(repo) == before


def test_t04_s05_nested_and_worktree_scope(repo, tmp_path, monkeypatch):
    linked = tmp_path / "linked"
    git(repo, "worktree", "add", "-b", "linked", str(linked))
    monkeypatch.setenv("GIT_DIR", str(repo / ".git"))
    apply_plan(plan(linked))
    assert (repo / ".codexspec/scripts/common.sh").read_bytes() == b"old\n"
    nested = repo / "nested"
    path = nested / ".codexspec/scripts/common.sh"
    path.parent.mkdir(parents=True)
    path.write_bytes(b"old\n")
    publish_metadata(nested, "1.0", "claude", "en", {".codexspec/scripts/common.sh": b"old\n"})
    git(repo, "add", "nested")
    git(repo, "-c", "user.name=Test", "-c", "user.email=test@example.invalid", "commit", "-m", "nested")
    apply_plan(plan(nested))
    assert path.read_bytes() == b"new\n"
    assert (repo / ".codexspec/scripts/common.sh").read_bytes() == b"old\n"


def test_t04_s08_same_version_discard_is_repairable(repo):
    p = plan(repo)
    apply_plan(p)
    git(repo, "add", ".")
    git(repo, "-c", "user.name=Test", "-c", "user.email=test@example.invalid", "commit", "-m", "upgrade")
    command = repo / ".codexspec/scripts/common.sh"
    command.write_bytes(b"old\n")
    assert inspect_installation(repo).state == "inconsistent"
    with pytest.raises(ValueError, match="unstaged"):
        apply_plan(plan(repo))
    git(repo, "add", ".")
    git(repo, "-c", "user.name=Test", "-c", "user.email=test@example.invalid", "commit", "-m", "partial discard")
    apply_plan(plan(repo))
    assert inspect_installation(repo).state == "consistent"


@pytest.mark.parametrize("change", ["config", "index"])
def test_t05_s02_stale_input_or_index(repo, change):
    p = plan(repo)
    if change == "config":
        (repo / ".codexspec/config.yml").write_text("project: {ai: codex}\n")
    else:
        command = repo / ".codexspec/scripts/common.sh"
        command.write_bytes(b"staged\n")
        git(repo, "add", ".")
        command.write_bytes(b"old\n")
    before = snapshot(repo)
    index = (repo / ".git/index").read_bytes()
    expected = (
        "file changed after preparation: .codexspec/config.yml"
        if change == "config"
        else "staged local modification: .codexspec/scripts/common.sh"
    )
    with pytest.raises(ValueError) as blocked:
        apply_plan(p)
    assert str(blocked.value) == expected
    assert snapshot(repo) == before
    assert (repo / ".git/index").read_bytes() == index


def test_t04_s06_context_body_cannot_be_replaced(repo):
    (repo / "AGENTS.md").write_text("User rules\n")
    with pytest.raises(ValueError, match="project-owned"):
        prepare_plan(repo, "1.2.3", "codex", "en", {"AGENTS.md": b"Replaced\n"})


def test_t05_s05_recorded_retired_planning_command(repo):
    retired = repo / ".claude/commands/codexspec/spec-to-plan.md"
    retired.parent.mkdir(parents=True)
    retired.write_bytes(b"old planning command\n")
    publish_metadata(
        repo,
        "1.0",
        "claude",
        "en",
        {
            ".codexspec/scripts/common.sh": b"old\n",
            retired.relative_to(repo).as_posix(): retired.read_bytes(),
        },
    )
    git(repo, "add", ".")
    git(repo, "-c", "user.name=Test", "-c", "user.email=test@example.invalid", "commit", "-m", "legacy")
    p = prepare_plan(repo, "1.2.3", "claude", "en", {".claude/commands/codexspec/design-to-plan.md": b"new planning\n"})
    apply_plan(p)
    assert not retired.exists()


@pytest.mark.parametrize("choice", ["[codex]", "{bad: codex}", "42", "null"])
def test_t04_s06_malformed_integration_choice_is_reportable(repo, choice):
    (repo / ".codexspec/config.yml").write_text(f"project:\n  ai: {choice}\n")
    with pytest.raises(ValueError, match="cannot determine existing Claude/Codex installation choice"):
        project_options(repo)


@pytest.mark.parametrize(
    ("autocrlf", "attributes", "clean"),
    [
        ("false", "!text !eol", False),
        ("false", "-text", False),
        ("true", "-text", False),
        ("true", "!text !eol", True),
        ("input", "!text !eol", True),
        ("false", "text", True),
        ("false", "text=auto", True),
        ("false", "eol=crlf", True),
        ("false", "eol=lf", True),
    ],
)
@pytest.mark.parametrize("binary", [False, True])
def test_t04_s02_s04_crlf_protection_follows_git_policy(repo, autocrlf, attributes, clean, binary):
    name = ".codexspec/scripts/common.sh"
    git(repo, "config", "core.autocrlf", autocrlf)
    git(repo, "config", "core.attributesfile", os.devnull)
    (repo / ".gitattributes").write_text(f"{name} {attributes}\n")
    original = b"old\x00\n" if binary else b"old\n"
    (repo / name).write_bytes(original)
    clean = clean and (not binary or attributes in {"text", "eol=crlf", "eol=lf"})
    git(repo, "add", ".")
    git(repo, "-c", "user.name=Test", "-c", "user.email=test@example.invalid", "commit", "-m", "policy")
    (repo / name).write_bytes(original.replace(b"\n", b"\r\n"))
    assert bool(git(repo, "diff", "--name-only", "--", name)) is not clean
    before = snapshot(repo)
    if clean:
        apply_plan(plan(repo))
        assert (repo / name).read_bytes() == b"new\n"
    else:
        with pytest.raises(ValueError, match="unstaged"):
            apply_plan(plan(repo))
        assert snapshot(repo) == before


def test_automatic_git_maintenance_completes_before_snapshot(repo, tmp_path, monkeypatch):
    import json

    # Force real automatic GC rather than relying on the host's object threshold.
    objects = tmp_path / "loose-inputs"
    objects.mkdir()
    paths = []
    for number in range(1200):
        path = objects / str(number)
        path.write_text(str(number))
        paths.append(str(path))
    subprocess.run(
        ["git", "-C", str(repo), "hash-object", "-w", "--stdin-paths"],
        input=("\n".join(paths) + "\n").encode(),
        env=sanitized_git_env(),
        check=True,
        capture_output=True,
    )
    trace = tmp_path / "maintenance-trace.json"
    monkeypatch.setenv("GIT_TRACE2_EVENT", str(trace))
    git(
        repo,
        "-c",
        "gc.auto=1",
        "-c",
        "maintenance.gc.enabled=true",
        "-c",
        "user.name=Test",
        "-c",
        "user.email=test@example.invalid",
        "commit",
        "--allow-empty",
        "-m",
        "maintenance",
    )
    events = [json.loads(line) for line in trace.read_text().splitlines()]
    names = {event["name"] for event in events if event["event"] == "cmd_name"}
    assert {"maintenance", "gc"} <= names
    started = {event["sid"] for event in events if event["event"] == "start"}
    finished = {event["sid"] for event in events if event["event"] == "exit"}
    assert started <= finished
    assert not (repo / ".git/gc.pid").exists()
    assert not (repo / ".git/objects/maintenance.lock").exists()
    (repo / ".codexspec/scripts/common.sh").unlink()
    before = snapshot(repo)
    with pytest.raises(ValueError, match="locally deleted affected file: .codexspec/scripts/common.sh"):
        preflight(plan(repo))
    assert snapshot(repo) == before


@pytest.mark.parametrize("width", [40, 64])
def test_preflight_checks_every_batch_record(tmp_path, width):
    from unittest.mock import Mock

    from codexspec.installations.upgrade import _committed_blobs

    one, two = "a" * width, "b" * width
    payload = b"\0not a header\n\xff\n"
    first = one.encode() + b" blob " + str(len(payload)).encode() + b"\n" + payload + b"\n"
    second = two.encode() + b" blob 0\n\n"
    ids = [one, two, one]
    git_reader = Mock()
    git_reader.run.side_effect = ValueError("unavailable installation blob")

    def read(response):
        def batch(root, requested, output):
            assert root == tmp_path and requested == ids
            output.write(response)
            return True

        git_reader.try_local_blobs.side_effect = batch
        return list(_committed_blobs(git_reader, tmp_path, ids))

    complete = first + second + first
    assert read(complete) == [payload, b"", payload]
    for damaged in [
        second + first + first,
        first + two.encode() + b" missing\n",
        complete.replace(b" blob ", b" tree ", 1),
        complete.replace(b" blob 0", b" blob -1"),
        complete.replace(b" blob 0", b" blob 999999999999999999"),
        complete.replace(payload + b"\n", payload + b"x", 1),
        complete[:-2],
        first + second,
        complete + b"x",
    ]:
        with pytest.raises(ValueError, match="installation blob"):
            read(damaged)
    git_reader.run.assert_called_once_with(tmp_path, "cat-file", "blob", two)
    for invalid in [[one, two + "\nHEAD"], ["HEAD"]]:
        with pytest.raises(ValueError, match="invalid installation blob ID"):
            list(_committed_blobs(git_reader, tmp_path, invalid))


def test_preflight_reads_identical_blobs_under_their_own_conversion_policy(repo):
    from codexspec.installations import upgrade

    names = [".codexspec/scripts/common.sh", ".codexspec/scripts/review-context.sh"]
    (repo / ".gitattributes").write_bytes(f"{names[0]} text eol=lf\n{names[1]} -text\n".encode())
    for name in names:
        (repo / name).write_bytes(b"same\n")
    git(repo, "add", ".")
    git(repo, "-c", "user.name=Test", "-c", "user.email=test@example.invalid", "commit", "-m", "two policies")
    assert git(repo, "rev-parse", "HEAD:" + names[0]) == git(repo, "rev-parse", "HEAD:" + names[1])

    def check():
        upgrade._verify_destinations(repo, {name: upgrade.state(repo, name) for name in names})

    (repo / names[0]).write_bytes(b"same\r\n")
    check()
    (repo / names[1]).write_bytes(b"same\r\n")
    before = snapshot(repo)
    with pytest.raises(ValueError) as blocked:
        check()
    assert str(blocked.value) == "unstaged local modification: " + names[1]
    assert snapshot(repo) == before


def test_preflight_keeps_first_affected_path_when_the_index_also_changed(repo):
    from codexspec.installations import upgrade

    name = ".codexspec/scripts/common.sh"
    (repo / name).write_bytes(b"working change\n")
    (repo / METADATA).write_bytes(b"staged change\n")
    git(repo, "add", "--", METADATA)
    saved = {key: upgrade.state(repo, key) for key in [name, METADATA]}
    before = snapshot(repo)
    with pytest.raises(ValueError) as blocked:
        upgrade._verify_destinations(repo, saved)
    assert str(blocked.value) == "unstaged local modification: " + name
    assert snapshot(repo) == before


@pytest.mark.parametrize("batch_error", [False, True])
def test_preflight_only_requests_a_missing_blob_when_its_turn_arrives(repo, monkeypatch, batch_error):
    from codexspec.installations import upgrade

    name = ".codexspec/scripts/common.sh"
    ids = [git(repo, "rev-parse", "HEAD:" + path).decode().strip() for path in (name, METADATA)]
    original = upgrade.ReadOnlyGit.run
    requests = []

    def local_only(reader, root, requested, output):
        assert requested == ids
        output.write(ids[0].encode() + b" blob 4\nold\n\n")
        output.write(ids[1].encode() + b" missing\n")
        return not batch_error

    def observe(reader, root, *args, **kwargs):
        if args[0] == "cat-file":
            assert args[1] == "blob"
            requests.append(args[2])
        return original(reader, root, *args, **kwargs)

    monkeypatch.setattr(upgrade.ReadOnlyGit, "try_local_blobs", local_only)
    monkeypatch.setattr(upgrade.ReadOnlyGit, "run", observe)

    def check():
        upgrade._verify_destinations(repo, {path: upgrade.state(repo, path) for path in (name, METADATA)})

    (repo / name).write_bytes(b"edited\n")
    with pytest.raises(ValueError, match="unstaged local modification"):
        check()
    assert requests == (ids[:1] if batch_error else [])

    requests.clear()
    (repo / name).write_bytes(b"old\n")
    check()
    assert requests == (ids if batch_error else ids[1:])


def test_preflight_does_not_fetch_beyond_an_earlier_rejection(repo, tmp_path, monkeypatch):
    from codexspec.installations import upgrade

    # Keep the provider and every possible fetch on this machine.
    monkeypatch.setenv("GIT_ALLOW_PROTOCOL", "file")
    monkeypatch.delenv("GIT_NO_LAZY_FETCH", raising=False)
    git(repo, "config", "uploadpack.allowFilter", "true")
    git(tmp_path, "clone", "--filter=blob:none", "--no-checkout", repo.as_uri(), "partial")
    child = tmp_path / "partial"
    git(child, "read-tree", "HEAD")
    first = ".codexspec/scripts/common.sh"
    for path in [first, METADATA]:
        (child / path).parent.mkdir(parents=True, exist_ok=True)
        (child / path).write_bytes((repo / path).read_bytes())
    git(child, "hash-object", "-w", "--", first)
    missing = b"?" + git(repo, "rev-parse", "HEAD:" + METADATA).strip()

    def absent():
        return missing in git(child, "rev-list", "--objects", "--missing=print", "HEAD").splitlines()

    def check():
        upgrade._verify_destinations(child, {path: upgrade.state(child, path) for path in [first, METADATA]})

    assert absent()
    (child / first).write_bytes(b"edited\n")
    before = snapshot(child)
    with pytest.raises(ValueError) as blocked:
        check()
    assert str(blocked.value) == "unstaged local modification: " + first
    assert snapshot(child) == before and absent()

    (child / first).write_bytes((repo / first).read_bytes())
    check()
    assert not absent()
