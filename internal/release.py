"""Read-only release checks for CodexSpec maintainers; never installed into user projects."""

from __future__ import annotations

import argparse
import ast
import hashlib
import json
import os
import re
import subprocess
import sys
import tarfile
import tomllib
import urllib.error
import urllib.request
import zipfile
from email import message_from_bytes
from pathlib import Path

VERSION = re.compile(r"(0|[1-9][0-9]*)\.(0|[1-9][0-9]*)\.(0|[1-9][0-9]*)")
ROOT = Path(__file__).resolve().parents[1]


class ReleaseError(ValueError):
    """A release prerequisite or immutable published value could not be verified."""


def checked_version(value: object) -> str:
    if not isinstance(value, str) or not VERSION.fullmatch(value):
        raise ReleaseError(f"Expected a canonical X.Y.Z version, got {value!r}")
    return value


def next_version(current: str, explicit: str | None = None) -> str:
    if explicit is not None:
        return checked_version(explicit)
    major, minor, patch = checked_version(current).split(".")
    return f"{major}.{minor}.{int(patch) + 1}"


def versions(root: Path) -> str:
    """Check all four release version records without importing the application."""
    try:
        project = tomllib.loads((root / "pyproject.toml").read_text(encoding="utf-8"))["project"]
        if project["name"] != "codexspec":
            raise ReleaseError("Release checks require the CodexSpec repository")
        version = checked_version(project["version"])
        module = ast.parse((root / "src/codexspec/__init__.py").read_text(encoding="utf-8"))
        cli = [
            ast.literal_eval(node.value)
            for node in module.body
            if isinstance(node, ast.Assign)
            and any(isinstance(target, ast.Name) and target.id == "__version__" for target in node.targets)
        ]
        lock = tomllib.loads((root / "uv.lock").read_text(encoding="utf-8"))
        locked = [
            item["version"]
            for item in lock["package"]
            if item["name"] == "codexspec" and item.get("source") == {"editable": "."}
        ]
        installed = json.loads((root / ".codexspec/installation.json").read_text(encoding="utf-8"))
        if cli != [version] or locked != [version] or installed["installed_version"] != version:
            raise ReleaseError("Release version mismatch: synchronize pyproject, CLI, uv.lock and installation.json")
        return version
    except (OSError, KeyError, TypeError, SyntaxError, ValueError) as exc:
        raise ReleaseError(f"Cannot verify release versions: {exc}") from exc


def git(root: Path, *args: str) -> str:
    result = subprocess.run(["git", "-C", str(root), *args], capture_output=True, text=True, check=False)
    if result.returncode:
        raise ReleaseError(f"git {' '.join(args)} failed: {result.stderr.strip()}")
    return result.stdout.strip()


def preflight(root: Path, test: bool = False) -> dict[str, str]:
    """Prove clean source identity and version consistency before building or uploading."""
    overrides = git(root, "rev-parse", "--local-env-vars").split()
    active = sorted(name for name in overrides if name in os.environ)
    if active:
        raise ReleaseError(f"Remove caller Git overrides before publishing: {', '.join(active)}")
    if Path(git(root, "rev-parse", "--show-toplevel")).resolve() != root.resolve():
        raise ReleaseError("Run publishing from the selected repository root")
    if git(root, "status", "--porcelain", "--untracked-files=all"):
        raise ReleaseError("Release workspace has uncommitted or untracked changes")
    version = versions(root)
    head = git(root, "rev-parse", "HEAD")
    if not test:
        remote = git(root, "ls-remote", "--heads", "origin", "refs/heads/main").split()
        if remote != [head, "refs/heads/main"]:
            raise ReleaseError("Production release HEAD must equal origin main; fetch and inspect concurrent changes")
        tag = f"v{version}"
        if git(root, "tag", "--list", tag) or git(root, "ls-remote", "--tags", "origin", f"refs/tags/{tag}"):
            raise ReleaseError(f"Tag {tag} already exists; inspect the release and follow the recovery procedure")
    return {"version": version, "head": head}


def _metadata(data: bytes, version: str) -> None:
    fields = message_from_bytes(data)
    if fields.get_all("Name") != ["codexspec"] or fields.get_all("Version") != [version]:
        raise ReleaseError("Archive package name/version differs from the release source")


def artifacts(root: Path, directory: Path) -> list[dict[str, str]]:
    """Inspect archives without extraction and return the bytes' publication identity."""
    version = versions(root)
    try:
        paths = sorted(path for path in directory.iterdir() if path.name != ".gitignore")
        wheels = [p for p in paths if p.name.endswith(".whl")]
        sdists = [p for p in paths if p.name.endswith(".tar.gz")]
        if len(paths) != 2 or len(wheels) != 1 or len(sdists) != 1:
            raise ReleaseError("Release output must contain exactly one wheel and one sdist")
        output = []
        for path in paths:
            if path.is_symlink() or not path.is_file() or path.stat().st_nlink != 1:
                raise ReleaseError(f"Archive must be an unlinked regular file: {path.name}")
            if (path in wheels and not path.name.startswith(f"codexspec-{version}-")) or (
                path in sdists and path.name != f"codexspec-{version}.tar.gz"
            ):
                raise ReleaseError(f"Unexpected release filename: {path.name}")
            if path in wheels:
                with zipfile.ZipFile(path) as archive:
                    names = archive.namelist()
                    metadata_names = [n for n in names if n.endswith(".dist-info/METADATA")]
                    if len(metadata_names) != 1:
                        raise ReleaseError("Wheel must have exactly one package metadata entry")
                    _metadata(archive.read(metadata_names[0]), version)
            else:
                with tarfile.open(path, "r:gz") as archive:
                    names = archive.getnames()
                    metadata_names = [n for n in names if n.count("/") == 1 and n.endswith("/PKG-INFO")]
                    if len(metadata_names) != 1:
                        raise ReleaseError("Sdist must have exactly one root package metadata entry")
                    stream = archive.extractfile(metadata_names[0])
                    if stream is None:
                        raise ReleaseError("Sdist metadata is not a file")
                    _metadata(stream.read(), version)
            for name in names:
                parts = Path(name).parts
                if any(part in {"internal", ".agents", ".claude", ".codexspec"} for part in parts) or name.endswith(
                    ("/templates/commands/release.md", "/publish.sh")
                ):
                    raise ReleaseError(f"Maintainer resource leaked into archive: {name}")
            output.append({"filename": path.name, "sha256": hashlib.sha256(path.read_bytes()).hexdigest()})
        return output
    except (OSError, ValueError, KeyError, tarfile.TarError, zipfile.BadZipFile) as exc:
        raise ReleaseError(f"Cannot verify release archives: {exc}") from exc


def index_metadata(version: str, test: bool) -> dict:
    host = "test.pypi.org" if test else "pypi.org"
    url = f"https://{host}/pypi/codexspec/{checked_version(version)}/json"
    try:
        with urllib.request.urlopen(url, timeout=30) as response:
            return json.load(response)
    except urllib.error.HTTPError as exc:
        if exc.code == 404:
            return {"urls": []}
        raise ReleaseError(f"Cannot inspect {host}: HTTP {exc.code}") from exc
    except (OSError, ValueError) as exc:
        raise ReleaseError(f"Cannot inspect {host}: {exc}") from exc


def verify_upload(root: Path, directory: Path, test: bool = False) -> dict:
    expected = {item["filename"]: item["sha256"] for item in artifacts(root, directory)}
    data = index_metadata(versions(root), test)
    try:
        urls = data["urls"]
        if not isinstance(urls, list):
            raise ReleaseError("Index file inventory must be a list")
        present = []
        for item in urls:
            name, digest = item["filename"], item["digests"]["sha256"]
            if name not in expected or name in present:
                raise ReleaseError(f"Unexpected or duplicate published file: {name}")
            if item["yanked"] is not False or digest != expected[name]:
                raise ReleaseError(f"Published artifact differs or is yanked: {name}")
            present.append(name)
        missing = sorted(set(expected) - set(present))
        return {"complete": not missing, "present": sorted(present), "missing": missing}
    except (KeyError, TypeError) as exc:
        raise ReleaseError("Cannot verify package-index metadata") from exc


# Shallow CI checkouts may lack the currently published tag. This is the
# SHA-256 of its sorted explicit paths joined by LF (including compatibility
# commands). Pin the published selection before changing the next menu.
OFFLINE_MENUS = {"0.7.33": "5210cd34b115134b836abdc098e0e19241ac7d92de58069548ad0a3f073252ab"}


def check_marketplace(root: Path) -> None:
    """Check the upcoming bundle independently of the currently published selection."""
    from internal import ci_policy

    try:
        _, entry = ci_policy.entry_from((root / ci_policy.MARKETPLACE).read_bytes())
        version = checked_version(entry["version"])
        tag = "v" + version
        if entry["source"] != {"source": "github", "repo": "Zts0hg/codexspec", "ref": tag}:
            raise ReleaseError("Marketplace selection must name the published tag")
        actual = entry["commands"]
        if (
            not isinstance(actual, list)
            or not all(isinstance(p, str) and "\n" not in p and "\r" not in p for p in actual)
            or len(set(actual)) != len(actual)
        ):
            raise ReleaseError("Expected an explicit, unique command list")

        names = {p.name for p in (root / "templates/commands").glob("*.md")}
        upcoming = ci_policy.plugin_commands(names)
        for name in upcoming:
            path = root / name
            if not path.is_file() or path.is_symlink():
                raise ReleaseError(f"Missing upcoming plugin command: {name}")
        for command, kind in (("commit-staged", "commit"), ("cleanup", "cleanup")):
            source = root / f"src/codexspec/{kind}_runtime.py"
            if command + ".md" in names or source.exists():
                helper = root / f".claude/commands/codexspec/{command}-helper.py"
                if command + ".md" not in names or helper.is_symlink() or source.is_symlink():
                    raise ReleaseError(f"Invalid upcoming plugin command or helper: {command}")
                ci_policy.validate_plugin_helper(kind, helper.read_bytes(), source.read_bytes())

        if (root / ".git").exists():
            objects = ci_policy.Objects(root)
            if objects.git("tag", "--list", tag).strip():
                commit = objects.git("rev-parse", "--verify", "refs/tags/" + tag + "^{commit}").decode().strip()
                expected = ci_policy.tagged_commands(objects, objects.inventory(commit))
                if set(actual) != expected:
                    raise ReleaseError("Marketplace commands differ from the published tag")
                return
            if objects.git("rev-parse", "--is-shallow-repository").strip() != b"true":
                raise ReleaseError(f"Published tag unavailable in full checkout: {tag}")
        pinned = OFFLINE_MENUS.get(version)
        if pinned:
            if hashlib.sha256("\n".join(sorted(actual)).encode()).hexdigest() != pinned:
                raise ReleaseError("Marketplace commands differ from the pinned release")
        elif set(actual) != upcoming:
            raise ReleaseError("No offline evidence for this marketplace command list")
    except (OSError, ValueError, KeyError, TypeError, subprocess.SubprocessError) as exc:
        raise ReleaseError(f"Cannot verify marketplace commands: {exc}") from exc


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=ROOT)
    commands = parser.add_subparsers(dest="command", required=True)
    choose = commands.add_parser("next-version")
    choose.add_argument("--version")
    pre = commands.add_parser("preflight")
    pre.add_argument("--test", action="store_true")
    built = commands.add_parser("artifacts")
    built.add_argument("directory", type=Path)
    uploaded = commands.add_parser("verify-upload")
    uploaded.add_argument("directory", type=Path)
    uploaded.add_argument("--test", action="store_true")
    args = parser.parse_args(argv)
    try:
        root = args.root.resolve(strict=True)
        if args.command == "next-version":
            current = tomllib.loads((root / "pyproject.toml").read_text(encoding="utf-8"))["project"]["version"]
            result = {"version": next_version(current, args.version)}
        elif args.command == "preflight":
            result = preflight(root, args.test)
        elif args.command == "artifacts":
            result = artifacts(root, args.directory)
        else:
            result = verify_upload(root, args.directory, args.test)
        print(json.dumps(result))
        return 0
    except (ReleaseError, OSError, ValueError, KeyError, TypeError) as exc:
        print(f"Release check failed: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
