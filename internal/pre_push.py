"""Verify this repository's installed copies against each outgoing Git tree."""

import argparse
import io
import os
import re
import shlex
import subprocess
import sys
import tempfile
from pathlib import Path
from unittest.mock import patch

from internal.ci_policy import Objects

# Compare renderers as data. An unrelated outgoing branch must not supply
# executable Python to a local Git hook.
RENDERERS = (
    "commands/installer.py",
    "integrations/claude.py",
    "integrations/codex.py",
    "commit_guidance.py",
    "specs_context.py",
    "translator.py",
    "installations/metadata.py",
)
# Only read installation inputs and outputs. Never execute an outgoing checkout.
FILES = {
    *("src/codexspec/" + path for path in RENDERERS),
    "AGENTS.md",
    "CLAUDE.md",
    ".codexspec/.gitignore",
    ".codexspec/config.yml",
    ".codexspec/installation.json",
    "src/codexspec/commit_runtime.py",
    "src/codexspec/cleanup_runtime.py",
}
TREES = (
    ".agents/skills/",
    ".claude/commands/codexspec/",
    ".codexspec/scripts/",
    ".codexspec/templates/docs/",
    ".codexspec/review-code/",
    "templates/commands/",
    "internal/command_templates/",
    "templates/translations/",
    "scripts/bash/",
    "templates/docs/",
    "templates/review-code/",
)
PLUGIN = ".claude/commands/codexspec"


def snapshot(objects: Objects, commit: str, root: Path) -> None:
    """Read raw blobs, unaffected by filters, export-ignore, or dirty files."""
    inventory = objects.inventory(commit)
    blobs = {}
    for raw in inventory:
        name = os.fsdecode(raw)
        if name in FILES or name.startswith(TREES):
            if "\\" in name or ":" in name or any(p in ("", ".", "..") for p in name.split("/")):
                raise ValueError(f"Invalid snapshot path {name!r}")
            blobs[name] = objects.blob_id(inventory, name)
    batch = io.BytesIO(objects.git("cat-file", "--batch", data=b"".join(oid + b"\n" for oid in blobs.values())))
    for name, oid in blobs.items():
        actual, kind, size = batch.readline().split()
        body = batch.read(int(size))
        if (actual, kind, len(body), batch.read(1)) != (oid, b"blob", int(size), b"\n"):
            raise ValueError(f"Incomplete Git object for {name}")
        path = root / name
        path.parent.mkdir(exist_ok=True, parents=True)
        with path.open("xb") as stream:
            stream.write(body)


def check_copies(root: Path) -> None:
    """Use local renderers with the outgoing templates, translations and helper bytes."""
    from codexspec.installations.metadata import digest, read_metadata
    from internal.command_template_fragments import _interaction_language, check_outputs, check_self_bootstrap

    authoring = root / "internal/command_templates"
    check_outputs(authoring / "sources", authoring / "fragments", root / "templates/commands")

    data = read_metadata(root)
    if not data or data.get("ai") != "both":
        raise ValueError("Expected the repository's installation.json for both hosts")
    language = _interaction_language(root)
    if language != data.get("interaction_language"):
        raise ValueError("Installation language differs from .codexspec/config.yml")

    sources = {}
    for src, dst, pattern in (
        ("templates/review-code", ".codexspec/review-code", "**/*.md"),
        ("templates/docs", ".codexspec/templates/docs", "*.md"),
        ("scripts/bash", ".codexspec/scripts", "*.sh"),
    ):
        for path in (root / src).glob(pattern):
            sources[f"{dst}/{path.relative_to(root / src).as_posix()}"] = path
    runtime = root / "src/codexspec"
    from codexspec import __file__ as package

    for renderer in RENDERERS:
        if (runtime / renderer).read_bytes() != (Path(package).parent / renderer).read_bytes():
            raise ValueError(f"Different renderer {renderer}. Check this revision from a matching worktree.")
    for command, module in (("cleanup", "cleanup"), ("commit-staged", "commit")):
        for directory in (PLUGIN, ".codexspec/scripts"):
            sources[f"{directory}/{command}-helper.py"] = runtime / f"{module}_runtime.py"
    for name, source in sources.items():
        if (root / name).read_bytes() != source.read_bytes():
            raise ValueError(f"Stale copy {name} of {source.relative_to(root)}")

    required = set(sources) | {"AGENTS.md", "CLAUDE.md", ".codexspec/.gitignore", f"{PLUGIN}/hooks/hooks.json"}
    for command in (root / "templates/commands").glob("*.md"):
        required.update((f"{PLUGIN}/{command.name}", f".agents/skills/codexspec-{command.stem}/SKILL.md"))
    if difference := required.symmetric_difference(data["files"]):
        raise ValueError(f"Installation inventory differs for {sorted(difference)}")
    for name, expected in data["files"].items():
        if digest(name, (root / name).read_bytes()) != expected:
            raise ValueError(f"Stale installation.json checksum for {name}")

    # The installer obtains portable helper bytes from its modules' file paths.
    # Point only these data reads at the snapshot. No imports from the pushed ref.
    with (
        patch("codexspec.cleanup_runtime.__file__", str(runtime / "cleanup_runtime.py")),
        patch("codexspec.commit_runtime.__file__", str(runtime / "commit_runtime.py")),
        patch("codexspec.translator.get_translations_dir", return_value=root / "templates/translations"),
    ):
        check_self_bootstrap(root, language=language)


def check_updates(objects: Objects, updates) -> None:
    checked = set()
    for line in updates:
        _, oid, _, _ = line.rsplit(maxsplit=3)
        if re.fullmatch(rb"0{40}|0{64}", oid):
            continue  # Ref deletion.
        commit = objects.commit(oid.decode("ascii"))
        if commit not in checked:
            print(f"Checking repository copies at {commit}", file=sys.stderr)
            with tempfile.TemporaryDirectory(prefix="cs-push-") as directory:
                root = Path(directory).resolve()
                snapshot(objects, commit, root)
                check_copies(root)
            checked.add(commit)


def hook_path() -> Path:
    return Path(subprocess.check_output(["git", "rev-parse", "--git-path", "hooks/pre-push"], text=True).strip())


def hook_bytes() -> bytes:
    # Worktrees share hooks. Keep this entry usable in older checkouts without
    # depending on a feature worktree's lifetime or its absolute interpreter path.
    source = Path(__file__).read_text(encoding="utf-8")
    launch = 'import sys\nsys.path[:0] = ["src", "."]\n'
    script = (
        """#!/bin/sh
# CodexSpec repository self-bootstrap check
for python in .venv/bin/python .venv/Scripts/python.exe python python3; do
    if command -v "$python" >/dev/null 2>&1; then
        exec "$python" -I -B -c """
        + shlex.quote(launch + source)
        + """
    fi
done
echo 'Python with CodexSpec development dependencies is required' >&2
exit 1
"""
    )
    return script.encode()


def installed() -> bool:
    path = hook_path()
    return not path.is_symlink() and path.is_file() and os.access(path, os.X_OK) and path.read_bytes() == hook_bytes()


def install() -> None:
    if subprocess.run(["git", "config", "--get", "core.hooksPath"], stdout=subprocess.DEVNULL).returncode != 1:
        raise ValueError("Custom core.hooksPath configured. Preserve existing hooks and review installation manually.")
    path = hook_path()
    if installed():
        return
    if path.is_symlink() or path.exists():
        raise ValueError(f"Preserve the existing hook at {path}. Review it before installing.")
    if path.absolute() != path.resolve():
        raise ValueError(f"Refusing a redirected hooks directory at {path.parent}")
    path.parent.mkdir(parents=True, exist_ok=True)
    content = hook_bytes()
    with path.open("xb") as stream:
        stream.write(content)
    path.chmod(0o755)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--install", action="store_true")
    mode.add_argument("--check", metavar="REV")
    args = parser.parse_args()
    try:
        if args.install:
            install()
        else:
            objects = Objects(Path.cwd())
            if args.check:
                oid = objects.git("rev-parse", "--verify", "--end-of-options", args.check + "^{commit}").strip()
                check_updates(objects, [b"check " + oid + b" check -"])
            else:
                check_updates(objects, sys.stdin.buffer)
    except (OSError, ValueError, subprocess.CalledProcessError) as error:
        print(f"Repository copy check failed: {error}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
