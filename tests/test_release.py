"""Offline release invariants and publisher orchestration."""

from __future__ import annotations

import io
import json
import os
import shutil
import subprocess
import sys
import tarfile
import urllib.error
import zipfile
from pathlib import Path

import pytest

from internal import release
from tests.automation_test_support import git, make_bare_remote, make_repo, sanitized_git_env
from tests.release_support import install_release_plugin

ROOT = Path(__file__).resolve().parents[1]


@pytest.mark.parametrize("mode", ["--check", pytest.param("--check-distribution", marks=pytest.mark.self_bootstrap)])
def test_distribution_script_loads_internal_checks_without_pythonpath(mode):
    env = os.environ.copy()
    env.pop("PYTHONPATH", None)
    result = subprocess.run(
        [sys.executable, str(ROOT / "internal/command_template_fragments.py"), mode],
        cwd=ROOT,
        env=env,
        text=True,
        capture_output=True,
    )
    assert result.returncode == 0, result.stderr


def metadata(root, version="1.2.3"):
    (root / "pyproject.toml").write_text(f'[project]\nname = "codexspec"\nversion = "{version}"\n')
    (root / "uv.lock").write_text(
        f'[[package]]\nname = "codexspec"\nversion = "{version}"\nsource = {{ editable = "." }}\n'
    )
    (root / "src/codexspec").mkdir(parents=True, exist_ok=True)
    (root / "src/codexspec/__init__.py").write_text(f'__version__ = "{version}"\n')
    (root / ".codexspec").mkdir(exist_ok=True)
    (root / ".codexspec/installation.json").write_text(json.dumps({"installed_version": version}))


@pytest.fixture
def repo(tmp_path, monkeypatch):
    for name in subprocess.check_output(["git", "rev-parse", "--local-env-vars"], text=True).split():
        monkeypatch.delenv(name, raising=False)
    root = make_repo((tmp_path / "repo").resolve())
    metadata(root)
    git(root, "add", ".")
    git(root, "commit", "-m", "chore: metadata")
    make_bare_remote(tmp_path / "remote.git", root)
    return root


@pytest.mark.parametrize(
    "current, explicit, expected",
    [
        ("0.7.30", None, "0.7.31"),
        ("1.2.3", None, "1.2.4"),
        ("9.8.99", None, "9.8.100"),
        ("1.2.3", "2.0.0", "2.0.0"),
    ],
)
def test_s01_next_version(current, explicit, expected):
    assert release.next_version(current, explicit) == expected


@pytest.mark.parametrize("bad", ["1.2", "v1.2.3", "01.2.3", "1.2.-1", "1.2.3rc1", "1.2.3\nx"])
def test_s01_invalid_version(bad):
    with pytest.raises(release.ReleaseError):
        release.next_version(bad)


def test_s02_metadata_agreement(repo):
    assert release.versions(repo) == "1.2.3"
    for relative in ["uv.lock", "src/codexspec/__init__.py", ".codexspec/installation.json"]:
        path = repo / relative
        old = path.read_bytes()
        path.write_bytes(old.replace(b"1.2.3", b"1.2.4"))
        with pytest.raises(release.ReleaseError, match="version"):
            release.versions(repo)
        path.write_bytes(old)
    (repo / ".codexspec/installation.json").unlink()
    with pytest.raises(release.ReleaseError):
        release.versions(repo)


def test_s03_clean_preflight_is_read_only(repo):
    before = git(repo, "rev-parse", "HEAD").stdout
    assert release.preflight(repo)["version"] == "1.2.3"
    assert git(repo, "status", "--porcelain").stdout == ""
    assert git(repo, "rev-parse", "HEAD").stdout == before


@pytest.mark.parametrize("state", ["tracked", "untracked", "local_tag", "remote_tag", "unmerged", "remote_failure"])
def test_s03_preflight_refuses_unsafe_state(repo, state):
    if state == "tracked":
        (repo / "README.md").write_text("dirty")
    elif state == "untracked":
        (repo / "extra.txt").write_text("untracked")
    elif state in ("local_tag", "remote_tag"):
        git(repo, "tag", "v1.2.3")
        if state == "remote_tag":
            git(repo, "push", "origin", "v1.2.3")
            git(repo, "tag", "-d", "v1.2.3")
    elif state == "unmerged":
        git(repo, "commit", "--allow-empty", "-m", "chore: not pushed")
    else:
        git(repo, "remote", "set-url", "origin", str(repo / "absent"))
    before = git(repo, "rev-parse", "HEAD").stdout
    with pytest.raises(release.ReleaseError):
        release.preflight(repo)
    assert git(repo, "rev-parse", "HEAD").stdout == before


def test_s03_foreign_git_environment_rejected(repo, monkeypatch):
    monkeypatch.setenv("GIT_INDEX_FILE", str(repo / "foreign-index"))
    with pytest.raises(release.ReleaseError, match="GIT_INDEX_FILE"):
        release.preflight(repo)
    assert not (repo / "foreign-index").exists()


def archives(root, version="1.2.3", leaked=False):
    root.mkdir(parents=True, exist_ok=True)
    data = f"Metadata-Version: 2.1\nName: codexspec\nVersion: {version}\n\n".encode()
    with zipfile.ZipFile(root / f"codexspec-{version}-py3-none-any.whl", "w") as wheel:
        wheel.writestr(f"codexspec-{version}.dist-info/METADATA", data)
        if leaked:
            wheel.writestr("codexspec/internal/release.py", b"leaked")
    with tarfile.open(root / f"codexspec-{version}.tar.gz", "w:gz") as sdist:
        info = tarfile.TarInfo(f"codexspec-{version}/PKG-INFO")
        info.size = len(data)
        sdist.addfile(info, io.BytesIO(data))
    return root


def test_s04_artifact_manifest(repo, tmp_path):
    dist = archives(tmp_path / "dist")
    (dist / ".gitignore").write_text("*")  # uv build creates this output marker.
    files = release.artifacts(repo, dist)
    assert len(files) == 2
    assert all(len(item["sha256"]) == 64 for item in files)
    with pytest.raises(release.ReleaseError):
        release.artifacts(repo, archives(tmp_path / "wrong", "1.2.4"))
    with pytest.raises(release.ReleaseError):
        release.artifacts(repo, archives(tmp_path / "leaked", leaked=True))
    (dist / "extra.whl").write_bytes(b"bad")
    with pytest.raises(release.ReleaseError):
        release.artifacts(repo, dist)


def response(files):
    return {"urls": [{"filename": x["filename"], "digests": {"sha256": x["sha256"]}, "yanked": False} for x in files]}


def test_s05_upload_inventory(repo, tmp_path, monkeypatch):
    dist = archives(tmp_path / "dist")
    files = release.artifacts(repo, dist)
    monkeypatch.setattr(release, "index_metadata", lambda *_: response(files))
    assert release.verify_upload(repo, dist)["complete"] is True
    monkeypatch.setattr(release, "index_metadata", lambda *_: response(files[:1]))
    result = release.verify_upload(repo, dist)
    assert result["complete"] is False and len(result["missing"]) == 1
    monkeypatch.setattr(release, "index_metadata", lambda *_: {"urls": []})
    assert len(release.verify_upload(repo, dist)["missing"]) == 2


@pytest.mark.parametrize("bad", ["hash", "yanked", "extra", "schema"])
def test_s05_reject_conflicting_remote(repo, tmp_path, monkeypatch, bad):
    dist = archives(tmp_path / "dist")
    data = response(release.artifacts(repo, dist))
    if bad == "hash":
        data["urls"][0]["digests"]["sha256"] = "0" * 64
    elif bad == "yanked":
        data["urls"][0]["yanked"] = True
    elif bad == "extra":
        data["urls"].append({"filename": "other.whl", "digests": {"sha256": "0" * 64}, "yanked": False})
    else:
        data = {}
    monkeypatch.setattr(release, "index_metadata", lambda *_: data)
    with pytest.raises(release.ReleaseError):
        release.verify_upload(repo, dist)


@pytest.mark.parametrize("defect", ["missing", "name", "filename"])
def test_s04_rejects_invalid_archive_pair(repo, tmp_path, defect):
    dist = archives(tmp_path / "dist")
    wheel = next(dist.glob("*.whl"))
    if defect == "missing":
        wheel.unlink()
    elif defect == "filename":
        wheel.rename(dist / "codexspec-1.2.30-py3-none-any.whl")
    else:
        with zipfile.ZipFile(wheel, "w") as archive:
            archive.writestr("codexspec-1.2.3.dist-info/METADATA", "Name: another-package\nVersion: 1.2.3\n\n")
    with pytest.raises(release.ReleaseError):
        release.artifacts(repo, dist)


def test_s05_index_failure_is_not_absence(monkeypatch):
    def fail404(*args, **kwargs):
        raise urllib.error.HTTPError(args[0], 404, "missing", {}, None)

    monkeypatch.setattr(release.urllib.request, "urlopen", fail404)
    assert release.index_metadata("1.2.3", False) == {"urls": []}

    def fail500(*args, **kwargs):
        raise urllib.error.HTTPError(args[0], 500, "server error", {}, None)

    monkeypatch.setattr(release.urllib.request, "urlopen", fail500)
    with pytest.raises(release.ReleaseError):
        release.index_metadata("1.2.3", False)


@pytest.fixture
def publisher(tmp_path):
    if os.name == "nt" or not shutil.which("bash"):
        pytest.skip("publisher requires a POSIX shell")
    root = tmp_path / "publisher"
    root.mkdir()
    shutil.copy2(ROOT / "publish.sh", root / "publish.sh")
    bin_dir = tmp_path / "bin"
    bin_dir.mkdir()
    fake = bin_dir / "fake"
    fake.write_text(
        "#!"
        + sys.executable
        + "\n"
        + r"""
import json, os, pathlib, sys
name = pathlib.Path(sys.argv[0]).name
args = sys.argv[1:]
line = name + " " + " ".join(args)
log = pathlib.Path(os.environ["RELEASE_TEST_LOG"])
with log.open("a") as stream: stream.write(line + "\n")
fail = os.environ.get("RELEASE_TEST_FAIL", "")
if fail and fail in line: sys.exit(17)
if "preflight" in args:
    changed = os.environ.get("RELEASE_TEST_CHANGE") == "1" and "uv build" in log.read_text()
    print(json.dumps({"version":"1.2.3","head":("b" if changed else "a")*40}))
elif "artifacts" in args: print("[]")
elif "verify-upload" in args:
    uploaded = "twine upload" in log.read_text()
    existing = os.environ.get("RELEASE_TEST_EXISTING") == "1"
    complete = uploaded and os.environ.get("RELEASE_TEST_DELAY") != "1"
    print(json.dumps({"complete":complete,"present":["one"] if uploaded or existing else [],
                      "missing":[] if uploaded else ["one","two"]}))
elif name == "uv" and "build" in args:
    out = pathlib.Path(args[args.index("--out-dir")+1])
    out.mkdir(parents=True, exist_ok=True)
    (out/"codexspec-1.2.3-py3-none-any.whl").write_bytes(b"wheel")
    (out/"codexspec-1.2.3.tar.gz").write_bytes(b"sdist")
"""
    )
    fake.chmod(0o755)
    for name in ("uv", "uvx", "git"):
        (bin_dir / name).symlink_to(fake)
    env = sanitized_git_env()
    env.update(PATH=str(bin_dir) + os.pathsep + os.environ["PATH"], RELEASE_TEST_LOG=str(tmp_path / "calls"))

    def run(*args, fail="", existing=False, delayed=False, changed=False):
        env["RELEASE_TEST_FAIL"] = fail
        env["RELEASE_TEST_EXISTING"] = "1" if existing else "0"
        env["RELEASE_TEST_DELAY"] = "1" if delayed else "0"
        env["RELEASE_TEST_CHANGE"] = "1" if changed else "0"
        result = subprocess.run(
            ["bash", str(root / "publish.sh"), *args], cwd=root, env=env, capture_output=True, text=True
        )
        log = Path(env["RELEASE_TEST_LOG"])
        return result, log.read_text() if log.exists() else "", root

    return run


def test_s06_publish_order_and_no_commits(publisher):
    result, calls, _ = publisher()
    assert result.returncode == 0, result.stderr
    assert calls.index("preflight") < calls.index("--check-distribution") < calls.index("uv build")
    assert calls.index("twine check") < calls.index("twine upload") < calls.index("git tag")
    assert calls.rindex("verify-upload") < calls.index("git tag") < calls.index("git push")
    assert "git commit" not in calls and "git add" not in calls


@pytest.mark.parametrize("flag", ["--test", "--skip-tag"])
def test_s07_non_tag_mode(publisher, flag):
    result, calls, _ = publisher(flag)
    assert result.returncode == 0, result.stderr
    assert "git tag" not in calls and "git push" not in calls
    assert ("--repository testpypi" in calls) == (flag == "--test")


@pytest.mark.parametrize("flag", ["--auto-bump", "--skip-marketplace", "--unknown"])
def test_s07_removed_flags_fail_early(publisher, flag):
    result, calls, _ = publisher(flag)
    assert result.returncode != 0 and not calls


@pytest.mark.parametrize(
    "failure",
    ["preflight", "--check-distribution", "uv build", " artifacts ", "twine check", "twine upload", "verify-upload"],
)
def test_s08_failed_phase_prevents_tag(publisher, failure):
    result, calls, root = publisher(fail=failure)
    assert result.returncode != 0
    assert "git tag" not in calls and "git push" not in calls
    if failure == "twine upload":
        assert list((root / "dist").rglob("*.whl"))


def test_s08_existing_upload_requires_recovery(publisher):
    result, calls, _ = publisher(existing=True)
    assert result.returncode != 0
    assert "twine upload" not in calls and "git tag" not in calls


@pytest.mark.parametrize("change", ["none", "directory", "internal", "missing"])
def test_s10_marketplace_exposes_exact_public_files(tmp_path, change):
    root = tmp_path / "repo"
    (root / "templates/commands").mkdir(parents=True)
    (root / ".claude/commands/codexspec").mkdir(parents=True)
    for name in ("specify", "review-python-code", "review-react-code"):
        (root / f".claude/commands/codexspec/{name}.md").write_text("command")
    (root / "templates/commands/specify.md").write_text("template")
    paths = [
        f"./.claude/commands/codexspec/{name}.md" for name in ("review-python-code", "review-react-code", "specify")
    ]
    if change == "directory":
        paths = ["./.claude/commands/codexspec/"]
    elif change == "internal":
        paths.append("./.claude/commands/codexspec/release.md")
    elif change == "missing":
        paths.pop()
    (root / ".claude-plugin").mkdir()
    (root / ".claude-plugin/marketplace.json").write_text(
        json.dumps(
            {
                "plugins": [
                    {
                        "name": "codexspec",
                        "commands": paths,
                        "version": "1.2.3",
                        "source": {"source": "github", "repo": "Zts0hg/codexspec", "ref": "v1.2.3"},
                    }
                ]
            }
        )
    )
    if change == "none":
        release.check_marketplace(root)
    else:
        with pytest.raises(release.ReleaseError):
            release.check_marketplace(root)


def test_s08_post_upload_visibility_delay_retains_artifacts(publisher):
    result, calls, root = publisher(delayed=True)
    assert result.returncode != 0 and "twine upload" in calls
    assert "git tag" not in calls and list((root / "dist").rglob("*.whl"))


def test_s08_source_change_during_build_blocks_upload(publisher):
    result, calls, _ = publisher(changed=True)
    assert result.returncode != 0 and "uv build" in calls
    assert "twine upload" not in calls and "git tag" not in calls


def test_s08_tag_push_failure_retains_uploaded_artifacts(publisher):
    result, calls, root = publisher(fail="git push")
    assert result.returncode != 0 and calls.count("twine upload") == 1
    assert "git tag" in calls and list((root / "dist").rglob("*.tar.gz"))


def test_s16a_exact_published_menu_without_local_history(tmp_path):
    repo = tmp_path.resolve() / "offline"
    for directory in ("templates/commands", ".claude-plugin"):
        shutil.copytree(ROOT / directory, repo / directory)
    for source in ("cleanup_runtime.py", "commit_runtime.py"):
        path = repo / "src/codexspec" / source
        path.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(ROOT / "src/codexspec" / source, path)
    install_release_plugin(ROOT, repo)
    menu = repo / ".claude-plugin/marketplace.json"
    data = json.loads(menu.read_bytes())
    entry = data["plugins"][0]
    entry["version"] = "0.7.33"
    entry["source"]["ref"] = "v0.7.33"
    directory = "./.claude/commands/codexspec/"
    entry["commands"] = sorted(
        {directory + path.name for path in (repo / "templates/commands").glob("*.md") if path.name != "cleanup.md"}
        | {directory + name for name in ("review-python-code.md", "review-react-code.md")}
    )
    menu.write_text(json.dumps(data))
    release.check_marketplace(repo)
    for extra in ("cleanup.md", "release.md"):
        entry["commands"].append(directory + extra)
        menu.write_text(json.dumps(data))
        with pytest.raises(release.ReleaseError):
            release.check_marketplace(repo)
        entry["commands"].pop()
    previous = entry["commands"]
    entry["commands"] = ["\n".join(previous[:2]), *previous[2:]]
    menu.write_text(json.dumps(data))
    with pytest.raises(release.ReleaseError):
        release.check_marketplace(repo)
