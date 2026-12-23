"""Pytest configuration and fixtures for CodexSpec tests."""

import os
import tempfile
from pathlib import Path
from typing import Generator

import pytest


@pytest.fixture
def short_git_root(tmp_path: Path) -> Generator[Path, None, None]:
    """Leave room for Git metadata below nested worktrees and review caches."""
    if os.name != "nt":
        yield tmp_path
        return
    with tempfile.TemporaryDirectory(dir=os.getenv("RUNNER_TEMP"), prefix="") as root:
        yield Path(root).resolve()


@pytest.fixture(scope="session")
def command_installation(tmp_path_factory: pytest.TempPathFactory) -> Path:
    """Use a fresh product installation during split commits, real copies everywhere else."""
    root = Path(__file__).resolve().parents[1]
    if os.environ.get("CODEXSPEC_TEST_COMMAND_INSTALL") != "fresh":
        return root

    from codexspec.integrations.claude import ClaudeIntegration
    from codexspec.integrations.codex import CodexIntegration
    from internal.command_template_fragments import _interaction_language

    target = tmp_path_factory.mktemp("commands").resolve()
    templates = root / "templates/commands"
    language = _interaction_language(root)
    ClaudeIntegration().install(target, templates, force=True, language=language)
    CodexIntegration().install_skills(target, templates, force=True, language=language)
    return target


@pytest.fixture(scope="session")
def isolated_git_config(tmp_path_factory: pytest.TempPathFactory) -> Path:
    """Require fixtures to supply identity instead of borrowing it from the host."""
    config = tmp_path_factory.mktemp("git-config") / "config"
    config.write_text("[user]\n\tuseConfigOnly = true\n", encoding="utf-8")
    return config


@pytest.fixture(scope="session")
def restore_git_layout(tmp_path_factory, isolated_git_config):
    """Opt in to a private copy of a known layout. Never reuse live Git state."""
    from tests.cleanup_git_seed import seed_factory

    def build(root, _patch, prepare, *args):
        return prepare(root, *args)

    initial = seed_factory(tmp_path_factory, isolated_git_config, build)

    def restore(tmp_path, prepare, *args):
        seed, details = initial(prepare, *args)
        seed.restore(tmp_path.resolve())
        return details

    return restore


@pytest.fixture(autouse=True)
def isolate_git_identity(isolated_git_config: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    """Apply the same Git identity boundary to direct pytest, hooks and CI."""
    monkeypatch.setenv("GIT_CONFIG_GLOBAL", str(isolated_git_config))
    monkeypatch.setenv("GIT_CONFIG_NOSYSTEM", "1")
    for name in ("GIT_AUTHOR_NAME", "GIT_AUTHOR_EMAIL", "GIT_COMMITTER_NAME", "GIT_COMMITTER_EMAIL", "EMAIL"):
        monkeypatch.delenv(name, raising=False)


@pytest.fixture
def temp_project_dir(tmp_path: Path) -> Generator[Path, None, None]:
    """Create a temporary directory for testing project initialization."""
    project_dir = tmp_path / "test_project"
    project_dir.mkdir()
    yield project_dir


@pytest.fixture
def clean_env() -> Generator[None, None, None]:
    """Clean environment variables that might affect tests."""
    env_vars_to_clean = [
        "CODEXSPEC_LANG",
        "LANG",
    ]
    original_values = {}

    for var in env_vars_to_clean:
        if var in os.environ:
            original_values[var] = os.environ[var]
            del os.environ[var]

    yield

    # Restore original values
    for var in env_vars_to_clean:
        if var in original_values:
            os.environ[var] = original_values[var]
        elif var in os.environ:
            del os.environ[var]
