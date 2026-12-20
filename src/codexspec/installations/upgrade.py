"""Explicit update plans checked against Git before any project writes."""

from __future__ import annotations

import os
import re
import stat
import subprocess
import tempfile
import unicodedata
from collections.abc import Callable, Collection, Generator
from contextlib import closing
from dataclasses import dataclass, field
from functools import partial
from pathlib import Path

import yaml
from packaging.version import Version

from .discovery import ReadOnlyGit
from .metadata import (
    BLOCK,
    CLAUDE_CLEANUP_HELPER,
    CLEANUP_PATHS,
    CLEANUP_TEMPLATE,
    CODEX_CLEANUP_SKILL,
    CONTEXT_FILES,
    METADATA,
    atomic_write,
    checked_path,
    digest,
    managed_path,
    metadata_bytes,
    read_metadata,
)


class UnsafeProjectError(ValueError):
    """Safety inspection refused this project before application began."""


@dataclass(frozen=True)
class FileState:
    data: bytes | None
    mode: int | None


@dataclass
class Plan:
    root: Path
    version: str
    files: dict[str, bytes]
    changes: dict[str, bytes | None]
    originals: dict[str, FileState]
    inputs: dict[str, FileState] = field(default_factory=dict)


def state(root: Path, name: str) -> FileState:
    return _file_state(checked_path(root, name, writing=True))


def _install_state(root: Path, name: str) -> FileState:
    if name not in {CLEANUP_TEMPLATE, Path(CLAUDE_CLEANUP_HELPER).name}:
        return state(root, name)
    # A direct custom bundle uses local names outside the managed project layout.
    from codexspec.cleanup_runtime import check_output_mounts, checked

    path = root / name
    checked(path, file=True, missing=True)
    check_output_mounts(root.parent, path)
    return _file_state(path)


def _file_state(path: Path) -> FileState:
    try:
        info = path.stat()
        return FileState(path.read_bytes(), stat.S_IMODE(info.st_mode))
    except FileNotFoundError:
        return FileState(None, None)


def project_options(root: Path) -> tuple[str, str]:
    from codexspec.i18n import normalize_locale

    config = checked_path(root, ".codexspec/config.yml")
    try:
        data = yaml.safe_load(config.read_text(encoding="utf-8")) if config.exists() else {}
    except RecursionError as exc:
        raise ValueError("project configuration nesting is too deep") from exc
    except (OSError, yaml.YAMLError) as exc:
        raise ValueError(f"cannot read project configuration: {exc}") from exc
    if data is None:
        data = {}
    if not isinstance(data, dict):
        raise ValueError("invalid project configuration")
    project = data.get("project", {})
    languages = data.get("language", {})
    if not isinstance(project, dict) or not isinstance(languages, dict):
        raise ValueError("invalid project/language configuration")
    ai = project.get("ai")
    if ai is None:
        claude = (root / ".claude/commands/codexspec").is_dir()
        codex = any((root / ".agents/skills").glob("codexspec-*/SKILL.md"))
        ai = "both" if claude and codex else "claude" if claude else "codex" if codex else None
    if not isinstance(ai, str) or ai not in {"claude", "codex", "both"}:
        raise ValueError("cannot determine existing Claude/Codex installation choice")
    language = languages.get("interaction", languages.get("output", "en"))
    if not isinstance(language, str) or not language.strip():
        raise ValueError("invalid interaction language")
    return ai, normalize_locale(language)


def user_body(data: bytes) -> str:
    text = data.decode("utf-8").replace("\r\n", "\n")
    text = BLOCK.sub("", text)
    return "\n".join(line for line in text.splitlines() if line != "@.codexspec/memory/constitution.md").strip()


def _destination_repositories(path: Path) -> list[Path]:
    """An empty nested index can hide files still owned by an enclosing checkout."""
    return [directory for directory in path.parents if os.path.lexists(directory / ".git")]


def check_cleanup_destinations(root: Path, names: Collection[str], *, overwrite: bool) -> None:
    """Check new outputs before any writes, including destinations outside the standard layout."""
    from codexspec.cleanup_runtime import check_output_mounts, checked, installation_directory

    root = installation_directory(root)
    missing = []
    for name in sorted(names):
        path = root / name
        exists = checked(path, file=True, missing=True)
        # A custom install may name the command directory itself as its root.
        check_output_mounts(root.parent if path.parent == root else root, path)
        if exists or overwrite:
            continue
        missing.append(path)
    _verify_missing(missing)


def _verify_missing(paths: list[Path], git: ReadOnlyGit | None = None) -> None:
    # Check every relevant index, including enclosing checkouts and deletions
    # where one or more parent directories are already gone.
    by_owner: dict[Path, list[str]] = {}
    for path in paths:
        for directory in _destination_repositories(path):
            names = by_owner.setdefault(directory, [])
            names.append(path.relative_to(directory).as_posix())
            # A directory we need to create may have been a tracked file.
            # Stop at the first existing parent to avoid querying siblings.
            for parent in path.parents:
                if parent == directory or os.path.lexists(parent):
                    break
                names.append(parent.relative_to(directory).as_posix())
    for repository, names in by_owner.items():
        # Git also returns descendants of directory pathspecs. A missing
        # parent conflicts only if the parent itself was a file.
        if git is None:
            git = ReadOnlyGit()
        known = _indexed_or_staged(repository, names, git)
        if not known:
            continue
        # A parent pathspec can also return a differently cased sibling.
        # Match aliases only where the destination lookup ignores case.
        exact = set(names)
        aliases = {
            unicodedata.normalize("NFD", name).casefold()
            for name in exact
            if not _case_sensitive_destination(repository, name)
        }
        for entry in known.split(b"\0"):
            deleted = os.fsdecode(entry)
            if deleted in exact or unicodedata.normalize("NFD", deleted).casefold() in aliases:
                raise ValueError(f"locally deleted affected file: {deleted}")


def _case_sensitive_destination(repository: Path, name: str) -> bool:
    """Use the volume's case behavior even when the deletion removed its parent."""
    from codexspec.cleanup_runtime import distinct_case

    witness = (repository / name).parent
    while witness != repository:
        if os.path.lexists(witness) and any(c.isascii() and c.isalpha() for c in witness.name):
            break
        witness = witness.parent
    if witness == repository:
        witness = repository / ".git"
    return distinct_case(witness.parent, witness)


def _destination_pathspec(repository: Path, name: str) -> str:
    flags = "literal" if _case_sensitive_destination(repository, name) else "icase,literal"
    return f":({flags}){name}"


def _indexed_or_staged(repository: Path, paths: list[str], git: ReadOnlyGit) -> bytes:
    try:
        # Never let a custom installation directory turn into a Git pattern.
        paths = [_destination_pathspec(repository, name) for name in paths]
        # The index still names an unstaged deletion. The cached diff sees
        # staged deletions and works on a new branch without a first commit.
        tracked = git.run(repository, "ls-files", "-z", "--", *paths, pathspec_magic=True)
        staged = git.run(
            repository,
            "diff",
            "--cached",
            "--no-ext-diff",
            "--no-textconv",
            "--no-renames",
            "--name-only",
            "-z",
            "--",
            *paths,
            pathspec_magic=True,
        )
    except (OSError, subprocess.SubprocessError) as exc:
        raise ValueError(f"cannot inspect installation files: {exc}") from exc
    # Keep Git's NUL delimiters and tracked-first diagnostics. A batch can
    # include both a tracked sibling and a staged-only deletion.
    return tracked + staged


def _enclosing_paths(owner: Path, paths: dict[str, str], git: ReadOnlyGit) -> dict[str, str]:
    """Scope one enclosing index query back to the individual destinations."""
    names = set(paths.values())
    found = _indexed_or_staged(owner, list(paths.values()), git)
    if not found:
        return {}
    if len(names) == 1:
        return paths
    hits = {os.fsdecode(item) for item in found.split(b"\0") if item}
    # Git can match an alias or a directory prefix. Keep the single-path
    # decision when a returned spelling does not uniquely identify its input.
    spellings = {unicodedata.normalize("NFD", name).casefold() for name in names}
    if not hits <= names or len(spellings) != len(names):
        return {key: name for key, name in paths.items() if name in hits or _indexed_or_staged(owner, [name], git)}
    return {key: name for key, name in paths.items() if name in hits}


def check_cleanup_ownership(
    root: Path, files: dict[str, bytes], previous: dict | None, *, protect_edits: bool = False
) -> None:
    """A clean tracked file at a newly introduced path may belong to the project."""
    recorded = (previous or {}).get("files", {})
    targets = CLEANUP_PATHS & files.keys()
    if protect_edits:
        check_cleanup_destinations(root, targets, overwrite=False)
    git = None
    for name in sorted(targets):
        original = state(root, name)
        if original.data is None or original.data == files[name]:
            continue
        if name not in recorded:
            raise ValueError(f"unrecorded cleanup file: {name}")
        # Init refreshes the shared helper and can refresh the Claude command
        # after confirmation. The Codex installer skips an existing skill.
        if not protect_edits or name == CODEX_CLEANUP_SKILL:
            continue
        kind = "helper" if name.endswith(".py") else "command"
        if digest(name, original.data) != recorded[name]:
            raise ValueError(f"locally modified cleanup {kind}: {name}")
        # The inventory normalizes line endings. Before replacing different bytes
        # in a checkout, verify the blob, index and effective conversion policy.
        path = root.absolute() / name
        owners = _destination_repositories(path)
        try:
            if not owners and b"\r\n" in original.data:
                raise ValueError("line-ending conversion policy unavailable")
            for owner in owners:
                if git is None:
                    git = ReadOnlyGit()
                relative = path.relative_to(owner).as_posix()
                _verify_owner(git, owner, {name: relative}, {name: original}, enclosing=owner != owners[0])
        except (OSError, ValueError, subprocess.SubprocessError) as exc:
            raise ValueError(f"cannot verify clean cleanup {kind}: {name}: {exc}") from exc


@dataclass
class CleanupInstall:
    """Keep the inspected destinations and their ownership record through publication."""

    root: Path
    inputs: dict[str, FileState]
    force: bool
    expected: dict[str, bytes] | None = None
    previous: dict | None = None

    @classmethod
    def direct(
        cls, root: Path, names: Collection[str], *, force: bool, render: Callable[[], str], custom: bool = False
    ) -> CleanupInstall:
        # Custom command directories have no project installation record.
        selected = set(names)
        if not custom:
            selected.add(METADATA)
        inputs = {name: _install_state(root, name) for name in selected}
        if not custom and force and inputs[METADATA].data is not None:
            from codexspec import cleanup_runtime

            # Use the same ownership comparison as init. An unrecorded but
            # byte-identical output is a valid repeat of a direct install.
            expected = {
                name: Path(cleanup_runtime.__file__).read_bytes()
                if name == CLAUDE_CLEANUP_HELPER
                else render().replace("\n", os.linesep).encode("utf-8")
                for name in names
            }
            return cls(root, inputs, force, expected, read_metadata(root))
        return cls(root, inputs, force)

    def unchanged(self) -> None:
        check_inputs(self.root, self.inputs)

    def check(self, target: str | None = None) -> None:
        """Verify all selected files at preflight and the pending file at its write."""
        names = self.inputs.keys() - {METADATA} if target is None else {target}
        self.unchanged()
        if self.expected is not None:
            files = {name: self.expected[name] for name in names}
            check_cleanup_ownership(self.root, files, self.previous, protect_edits=not self.force)
        elif not self.force:
            check_cleanup_destinations(self.root, names, overwrite=False)
        self.unchanged()

    def _name(self, path: Path) -> str:
        name = path.relative_to(self.root).as_posix()
        if name == METADATA or name not in self.inputs:
            raise ValueError(f"uninspected cleanup destination: {name}")
        return name

    def _installed(self, name: str, data: bytes) -> None:
        actual = _install_state(self.root, name)
        if actual.data != data or (self.expected is not None and data != self.expected.get(name)):
            raise ValueError(f"cleanup installation changed during publication: {name}")
        self.inputs[name] = actual

    def install_helper(self, path: Path) -> None:
        from codexspec import cleanup_runtime

        name = self._name(path)
        self.unchanged()
        cleanup_runtime.install_helper(path.parent, before_publish=lambda: self.check(name))
        self._installed(name, Path(cleanup_runtime.__file__).read_bytes())

    def write_command(self, path: Path, content: str) -> None:
        name = self._name(path)
        # Match Path.write_text's native newline policy in both host renderers.
        data = content.replace("\n", os.linesep).encode("utf-8")
        self.unchanged()
        atomic_write(path, data, self.inputs[name].mode, before_publish=lambda: self.check(name))
        self._installed(name, data)


def prepare_plan(root: Path, version: str, ai: str, language: str, files: dict[str, bytes]) -> Plan:
    """Make the entire proposed write set explicit without modifying the project."""
    root = root.absolute()
    target = Version(version)
    previous = read_metadata(root)
    if previous is None:
        raise ValueError(f"existing installation has no managed-file inventory: {METADATA}")
    if previous and previous.get("installed_version") and Version(previous["installed_version"]) > target:
        raise ValueError(f"recorded version is newer than target {version}")
    if not files or any(not managed_path(name) or not isinstance(data, bytes) for name, data in files.items()):
        raise ValueError("invalid target file inventory")
    check_cleanup_ownership(root, files, previous)
    changes: dict[str, bytes | None] = {}
    originals = {}
    for name, desired in files.items():
        original = state(root, name)
        if name in CONTEXT_FILES and original.data is not None and user_body(original.data) != user_body(desired):
            raise ValueError(f"target would replace project-owned context: {name}")
        if original.data != desired:
            changes[name] = desired
            originals[name] = original
    retired = set(previous["files"])
    for name in sorted(retired):
        if name not in files:
            if name in CONTEXT_FILES or name == ".codexspec/.gitignore":
                raise ValueError(f"target omits previously enabled project context: {name}")
            original = state(root, name)
            if original.data is not None:
                changes[name] = None
                originals[name] = original
    metadata = metadata_bytes(version, ai, language, files)
    original = state(root, METADATA)
    if original.data != metadata:
        changes[METADATA] = metadata
        originals[METADATA] = original
    inputs = {name: state(root, name) for name in (METADATA, ".codexspec/config.yml", "CLAUDE.md", "AGENTS.md")}
    return Plan(root, version, files, changes, originals, inputs)


def _entries(raw: bytes, *, index: bool) -> dict[str, tuple[str, str]]:
    result = {}
    for row in raw.split(b"\0"):
        if not row:
            continue
        attributes, name = row.split(b"\t", 1)
        mode, middle, last = attributes.decode("ascii").split()
        if index and last != "0":
            raise ValueError(f"unmerged affected file: {os.fsdecode(name)}")
        key = os.fsdecode(name)
        if key in result:
            raise ValueError(f"ambiguous Git entry: {key}")
        result[key] = (mode, middle if index else last)
    return result


def _normalizes_crlf(git: ReadOnlyGit, repository: Path, name: str) -> bool:
    """Read Git's effective conversion policy without running a clean filter."""
    # check-attr prints the same word for boolean text and literal text=set.
    # ls-files reports the resolved action, including legacy crlf and eol.
    header, _, path = git.run(repository, "ls-files", "--eol", "-z", "--", name).partition(b"\t")
    fields = header.split(maxsplit=2)
    if path != os.fsencode(name) + b"\0" or len(fields) != 3 or not fields[2].startswith(b"attr/"):
        raise ValueError(f"cannot determine Git text policy: {name}")
    index, work, attributes = fields
    policy = attributes.removeprefix(b"attr/").split()
    if not policy:
        autocrlf = git.run(repository, "config", "--get", "core.autocrlf", check=False).strip().lower()
        if (
            autocrlf != b"input"
            and git.run(repository, "config", "--bool", "--get", "core.autocrlf", check=False).strip() != b"true"
        ):
            return False
    else:
        if policy[1:] not in ([], [b"eol=lf"], [b"eol=crlf"]):
            return False
        if policy[0] == b"text":
            return True
        if policy[0] != b"text=auto":
            return False
    # Automatic conversion excludes binary files and existing CRLF blobs.
    return index == b"i/lf" and work in {b"w/crlf", b"w/mixed"}


def preflight(plan: Plan) -> None:
    """Prove affected files clean, including edits hidden by index optimization flags."""
    originals = dict(plan.originals)
    # An unchanged ownership record still authorizes writes and retirements.
    if METADATA in plan.inputs and plan.inputs[METADATA].data is not None:
        originals[METADATA] = plan.inputs[METADATA]
    for name, original in {**plan.originals, **plan.inputs}.items():
        if plan.originals.get(name, original) != original or state(plan.root, name) != original:
            raise ValueError(f"file changed after preparation: {name}")
    _verify_destinations(plan.root, originals)


def _verify_destinations(root: Path, originals: dict[str, FileState]) -> None:
    from codexspec.cleanup_runtime import installation_directory

    # Discard a lexical '..' only after checking the component it traversed.
    # Otherwise the same Git owner may appear as an additional checkout.
    root = installation_directory(root)
    # Reuse only the sanitized process environment within this inspection.
    # Each preflight and publication check starts here with fresh Git reads.
    git = ReadOnlyGit()
    repository = Path(os.fsdecode(git.run(root, "rev-parse", "--show-toplevel")).strip()).resolve()
    try:
        prefix = root.resolve().relative_to(repository).as_posix()
    except ValueError as exc:
        raise ValueError("installation does not belong to the inspected repository") from exc
    paths = {name: name if prefix == "." else f"{prefix}/{name}" for name in originals}
    git.run(repository, "rev-parse", "--verify", "HEAD")
    # The manifest grants write authority even if it will not be rewritten.
    # Its index and each other affected index may belong to multiple checkouts.
    absent = {name for name, original in originals.items() if original.data is None}
    _verify_missing([root / name for name in sorted(absent)], git)
    additional: dict[Path, dict[str, str]] = {}
    for name in originals.keys() - absent:
        path = root / name
        for owner in _destination_repositories(path):
            if owner != repository:
                additional.setdefault(owner, {})[name] = path.relative_to(owner).as_posix()
    for owner, selected in additional.items():
        _verify_owner(git, owner, selected, originals, enclosing=owner in repository.parents)
    if paths:
        _verify_git_files(git, repository, paths, originals)


def _verify_owner(
    git: ReadOnlyGit, owner: Path, paths: dict[str, str], originals: dict[str, FileState], *, enclosing: bool
) -> None:
    if enclosing:
        paths = _enclosing_paths(owner, paths, git)
        if not paths:
            return
    toplevel = os.fsdecode(git.run(owner, "rev-parse", "--show-toplevel")).removesuffix("\n")
    if Path(toplevel).resolve() != owner:
        raise ValueError(f"cannot verify Git worktree for {next(iter(paths))}")
    _verify_git_files(git, owner, paths, originals)


@dataclass(frozen=True)
class _TrackedFile:
    name: str
    git_name: str
    data: bytes
    mode: int
    git_mode: str
    oid: str


def _committed_blobs(git: ReadOnlyGit, repository: Path, ids: list[str]) -> Generator[bytes, None, None]:
    """Read regular files in path order, without buffering the entire installation in memory."""
    if not ids:
        return
    if not all(re.fullmatch(r"[0-9a-f]{40}|[0-9a-f]{64}", oid) for oid in ids):
        raise ValueError("invalid installation blob ID")
    if len(ids) == 1:
        yield git.run(repository, "cat-file", "blob", ids[0])
        return
    with tempfile.TemporaryFile() as stream:
        if not git.try_local_blobs(repository, ids, stream):
            # Some Git versions fail the entire local batch on a partial clone.
            # Discard the incomplete stream and check each path in its original order.
            for oid in ids:
                yield git.run(repository, "cat-file", "blob", oid)
            return
        end = stream.seek(0, os.SEEK_END)
        stream.seek(0)
        for oid in ids:
            header = stream.readline(128)
            if header == oid.encode("ascii") + b" missing\n":
                # Only this path is now due. Require the same individual read as before.
                yield git.run(repository, "cat-file", "blob", oid)
                continue
            match = re.fullmatch(rb"([0-9a-f]{40}|[0-9a-f]{64}) blob (0|[1-9][0-9]*)\n", header)
            if not match or match[1] != oid.encode("ascii"):
                raise ValueError("missing or unexpected installation blob")
            size = int(match[2])
            if size >= end - stream.tell():
                raise ValueError("truncated installation blob")
            data = stream.read(size)
            if len(data) != size or stream.read(1) != b"\n":
                raise ValueError("invalid installation blob boundary")
            yield data
        if stream.read(1):
            raise ValueError("unexpected trailing installation blob data")


def _verify_git_files(
    git: ReadOnlyGit, repository: Path, paths: dict[str, str], originals: dict[str, FileState]
) -> None:
    index = _entries(git.run(repository, "ls-files", "--stage", "-z", "--", *paths.values()), index=True)
    head = _entries(git.run(repository, "ls-tree", "-r", "-z", "HEAD", "--", *paths.values()), index=False)
    filemode = git.run(repository, "config", "--bool", "--default", "true", "--get", "core.filemode").strip()
    # Verify the same prefix as individual reads. A later staged conflict
    # must not hide an earlier change in the working tree.
    pending = []
    conflict = None
    for name, git_name in paths.items():
        original = originals[name]
        staged = index.get(git_name)
        if staged != head.get(git_name):
            conflict = f"staged local modification: {name}"
        elif staged is None:
            if original.data is None:
                continue
            conflict = f"untracked or ignored affected file: {name}"
        elif staged[0] not in {"100644", "100755"}:
            conflict = f"unsupported Git file type: {name}"
        elif original.data is None or original.mode is None:
            conflict = f"locally deleted affected file: {name}"
        else:
            pending.append(_TrackedFile(name, git_name, original.data, original.mode, *staged))
            continue
        break

    with closing(_committed_blobs(git, repository, [entry.oid for entry in pending])) as contents:
        for entry, committed_data in zip(pending, contents, strict=True):
            actual = entry.data
            # Observed CRLF bytes alone do not establish a clean Git conversion.
            if actual != committed_data and b"\r\n" in actual and _normalizes_crlf(git, repository, entry.git_name):
                actual = actual.replace(b"\r\n", b"\n")
            if actual != committed_data:
                raise ValueError(f"unstaged local modification: {entry.name}")
            if filemode == b"true" and bool(entry.mode & stat.S_IXUSR) != (entry.git_mode == "100755"):
                raise ValueError(f"local executable-mode modification: {entry.name}")
    if conflict:
        raise ValueError(conflict)


def check_inputs(root: Path, inputs: dict[str, FileState]) -> None:
    """Check the approved bytes and mode again at a publication boundary."""
    for name, original in inputs.items():
        if _install_state(root, name) != original:
            raise ValueError(f"installation input changed during application: {name}")


def apply_plan(plan: Plan) -> None:
    try:
        preflight(plan)
    except (OSError, ValueError, subprocess.SubprocessError) as exc:
        raise UnsafeProjectError(str(exc)) from exc
    written = 0
    inputs = dict(plan.inputs)
    authority = {METADATA: inputs[METADATA]} if METADATA in inputs and inputs[METADATA].data is not None else {}

    def verify_pending(name: str) -> None:
        # The index and authority can change while a replacement is prepared.
        _verify_destinations(plan.root, {**authority, name: plan.originals[name]})
        check_inputs(plan.root, {**inputs, name: plan.originals[name]})

    def verify_result() -> None:
        for name, expected in plan.files.items():
            current = checked_path(plan.root, name, writing=True).read_bytes()
            if current != expected and (name in CLEANUP_PATHS or digest(name, current) != digest(name, expected)):
                raise ValueError(f"final content does not match target: {name}")
        for name, desired in plan.changes.items():
            if desired is None and os.path.lexists(checked_path(plan.root, name, writing=True)):
                raise ValueError(f"retired file remains after application: {name}")
        if authority:
            _verify_destinations(plan.root, authority)
        check_inputs(plan.root, inputs)

    try:
        for name, desired in plan.changes.items():
            if name == METADATA:
                continue
            path = checked_path(plan.root, name, writing=True)
            if desired is None:
                verify_pending(name)
                path.unlink()
            else:
                check_inputs(plan.root, inputs)
                mode = plan.originals[name].mode
                if mode is None and name.startswith(".codexspec/scripts/") and name.endswith(".sh"):
                    mode = 0o755
                atomic_write(path, desired, mode, before_publish=partial(verify_pending, name))
            written += 1
            # This input has become an output. Final verification covers it.
            inputs.pop(name, None)
        if METADATA in plan.changes:
            record = plan.changes[METADATA]
            if record is None:
                raise ValueError("installation metadata cannot be retired")
            atomic_write(checked_path(plan.root, METADATA, writing=True), record, before_publish=verify_result)
            written += 1
            if state(plan.root, METADATA).data != record:
                raise ValueError("installation metadata changed during publication")
        else:
            verify_result()
    except (OSError, ValueError, subprocess.SubprocessError) as exc:
        if written:
            raise RuntimeError(f"partial upgrade; cannot confirm installation: {exc}") from exc
        raise
