"""Native discovery cache must preserve caller-owned Git/environment isolation."""

import os
import shutil
import subprocess
from pathlib import Path

import pytest

from tests import automation_test_support as support


@pytest.fixture(autouse=True)
def fresh_cache():
    support._GIT_LOCAL_ENV_CACHE.clear()
    yield
    support._GIT_LOCAL_ENV_CACHE.clear()


def spy_discovery(monkeypatch):
    calls = []
    real = subprocess.run

    def run(args, **kwargs):
        if "--local-env-vars" in args:
            calls.append(args)
        return real(args, **kwargs)

    monkeypatch.setattr(support.subprocess, "run", run)
    return calls


def test_native_catalogue_cached_but_environment_values_are_fresh(monkeypatch):
    calls = spy_discovery(monkeypatch)
    support.sanitized_git_env()
    monkeypatch.setenv("CODEXSPEC_FIXTURE_VALUE", "new")
    monkeypatch.setenv("GIT_INDEX_FILE", "hostile")
    result = support.sanitized_git_env()
    assert result["CODEXSPEC_FIXTURE_VALUE"] == "new"
    assert "GIT_INDEX_FILE" not in result
    assert len(calls) == 1


def test_hostile_index_and_config_do_not_touch_caller(tmp_path, monkeypatch):
    caller = support.make_repo(tmp_path / "caller")
    index = caller / ".git/index"
    before_index = index.read_bytes()
    config = caller / ".git/config"
    before_config = config.read_bytes()
    monkeypatch.setenv("GIT_INDEX_FILE", str(index))
    monkeypatch.setenv("GIT_DIR", str(caller / ".git"))
    monkeypatch.setenv("GIT_WORK_TREE", str(caller))
    monkeypatch.setenv("GIT_CONFIG_COUNT", "1")
    monkeypatch.setenv("GIT_CONFIG_KEY_0", "core.bare")
    monkeypatch.setenv("GIT_CONFIG_VALUE_0", "true")
    nested = support.make_repo(tmp_path / "nested")
    assert support.git(nested, "config", "--get", "core.bare").stdout.strip() == "false"
    assert support.git(nested, "log", "-1", "--format=%s").stdout.strip() == "chore: initial"
    assert index.read_bytes() == before_index
    assert config.read_bytes() == before_config


@pytest.mark.parametrize("selector", ["PATH", "GIT_EXEC_PATH", "DEVELOPER_DIR"])
def test_selector_changes_invalidate_catalogue(monkeypatch, selector):
    calls = spy_discovery(monkeypatch)
    support.sanitized_git_env()
    before = support._git_catalogue_key()
    value = os.environ.get(selector, "") + (os.pathsep if selector == "PATH" else "/changed")
    monkeypatch.setenv(selector, value)
    assert support._git_catalogue_key() != before
    support.sanitized_git_env()
    assert len(calls) == 2


def test_binary_identity_changes_invalidate_key(tmp_path, monkeypatch):
    source = Path(shutil.which("git")).resolve()
    clone = tmp_path / source.name
    shutil.copyfile(source, clone)
    clone.chmod(0o755)
    monkeypatch.setenv("PATH", str(tmp_path) + os.pathsep + os.environ["PATH"])
    key = support._git_catalogue_key()
    assert key is not None
    os.utime(clone, ns=(clone.stat().st_atime_ns, clone.stat().st_mtime_ns + 1_000_000_000))
    assert support._git_catalogue_key() != key


def test_script_launcher_and_failed_discovery_are_not_cached(monkeypatch):
    monkeypatch.setattr(support, "_git_catalogue_key", lambda: None)
    calls = spy_discovery(monkeypatch)
    support.sanitized_git_env()
    support.sanitized_git_env()
    assert len(calls) == 2
    monkeypatch.undo()
    support._GIT_LOCAL_ENV_CACHE.clear()
    calls = []

    def failed(args, **kwargs):
        calls.append(args)
        return subprocess.CompletedProcess(args, 1, "", "failure")

    monkeypatch.setattr(support.subprocess, "run", failed)
    monkeypatch.setenv("GIT_INDEX_FILE", "hostile")
    assert "GIT_INDEX_FILE" not in support.sanitized_git_env()
    support.sanitized_git_env()
    assert len(calls) == 2


def test_script_and_missing_executables_have_no_cache_identity(tmp_path, monkeypatch):
    launcher = tmp_path / "git"
    launcher.write_bytes(b"#!/bin/sh\nexit 0\n")
    monkeypatch.setattr(support.shutil, "which", lambda _: str(launcher))
    assert support._git_catalogue_key() is None
    monkeypatch.setattr(support.shutil, "which", lambda _: None)
    assert support._git_catalogue_key() is None
