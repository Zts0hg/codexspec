"""Historical deletions must retain the type from the selected start tree."""

import json
import os
import shutil
import subprocess
from pathlib import Path

import pytest

from tests.automation_test_support import git, make_repo

ROOT = Path(__file__).resolve().parents[1]


@pytest.mark.parametrize("runtime", ["bash", "powershell"])
def test_deleted_historical_types_ignore_later_index(tmp_path, runtime):
    if runtime == "bash" and os.name == "nt":
        pytest.skip("Bash resolver requires POSIX")
    if runtime == "powershell" and not shutil.which("pwsh"):
        pytest.skip("PowerShell runtime is unavailable")
    repo = make_repo(tmp_path / "repo")
    seed = git(repo, "rev-parse", "HEAD").stdout.strip()
    (repo / "binary.bin").write_bytes(b"historical\x00binary")
    try:
        (repo / "link").symlink_to("README.md")
    except OSError:
        pytest.skip("Symlink creation is unavailable")
    git(repo, "add", ".")
    git(repo, "update-index", "--add", "--cacheinfo", "160000," + seed + ",module")
    git(repo, "commit", "-m", "historical types")
    git(repo, "branch", "before-deletion")
    (repo / "binary.bin").unlink()
    (repo / "link").unlink()
    git(repo, "update-index", "--force-remove", "module")
    git(repo, "add", "-u")
    git(repo, "commit", "-m", "delete selected types")
    removed = git(repo, "rev-parse", "HEAD").stdout.strip()
    for name in ("binary.bin", "link", "module"):
        (repo / name).write_text("current regular text\n")
    git(repo, "add", ".")
    command = (
        ["bash", str(ROOT / "scripts/bash/review-context.sh")]
        if runtime == "bash"
        else ["pwsh", "-NoProfile", "-File", str(ROOT / "scripts/powershell/review-context.ps1")]
    )
    for args in (["--commit", removed], ["--committed", "--base", "before-deletion"]):
        result = subprocess.run([*command, *args], cwd=repo, capture_output=True, text=True, timeout=30)
        assert result.returncode == 0, result.stdout + result.stderr
        records = {x["path"]: x for x in json.loads(result.stdout)["inventory"]}
        for path, kind in (("binary.bin", "binary"), ("link", "symlink"), ("module", "submodule")):
            assert records[path]["status"] == "D"
            assert records[path]["kind"] == kind
