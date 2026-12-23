"""Private review lifetime and cleanup helper. Also installed as one stdlib-only file."""

import errno
import hashlib
import hmac
import json
import os
import platform
import re
import secrets
import stat
import subprocess
import sys
import time
import unicodedata
from collections.abc import Callable, Iterable
from contextlib import ExitStack, contextmanager
from functools import cache, partial
from pathlib import Path
from typing import Any, BinaryIO, Iterator, Literal, NamedTuple, TypeVar, overload
from urllib.parse import unquote_to_bytes, urlsplit

JsonObject = dict[str, Any]

FEATURE = re.compile(r"[0-9]{4}-[0-9]{4}-[0-9]{4}[a-z0-9]{2}-[a-z0-9][a-z0-9-]*")
OID = re.compile(r"(?:[0-9a-f]{40}|[0-9a-f]{64})")
ROUND = re.compile(r"[0-9a-f]{32}")
DIGEST = re.compile(r"[0-9a-f]{64}")


class BlockedError(ValueError):
    """An unmet precondition. No fallback to a less restrictive operation."""


def require(condition: object, reason: str) -> None:
    if not condition:
        raise BlockedError(reason)


def fields(data: object, required: tuple[str, ...], optional: tuple[str, ...] = ()) -> None:
    require(isinstance(data, dict) and set(required) <= data.keys() <= set(required) | set(optional), "invalid request")


def unique_object(pairs: list[tuple[str, Any]]) -> JsonObject:
    result = dict(pairs)
    require(len(result) == len(pairs), "duplicate field")
    return result


def parse(raw: bytes) -> JsonObject:
    value = json.loads(raw.decode("utf-8"), object_pairs_hook=unique_object)
    require(isinstance(value, dict), "expected an object")
    return value


def encode(value: object) -> bytes:
    return json.dumps(value, sort_keys=True, separators=(",", ":"), allow_nan=False).encode()


def digest(value: bytes) -> str:
    return hashlib.sha256(value).hexdigest()


def valid(pattern: re.Pattern[str], value: object) -> bool:
    return isinstance(value, str) and pattern.fullmatch(value) is not None


def feature_arg(data: JsonObject) -> str | None:
    if "feature" in data:
        require(valid(FEATURE, data["feature"]), "invalid feature")
    return data.get("feature")


def git(
    cwd: Path,
    *args: str,
    codes: tuple[int, ...] = (0,),
    revisions: list[str] | None = None,
) -> subprocess.CompletedProcess[bytes]:
    # Do not borrow a caller's checkout, index, config overrides, trace or object store.
    keep = {"GIT_CONFIG_GLOBAL", "GIT_CONFIG_NOSYSTEM", "GIT_CONFIG_SYSTEM"}
    env = {key: value for key, value in os.environ.items() if key in keep or not key.startswith("GIT_")}
    env.update(
        GIT_ALLOW_PROTOCOL="",
        GIT_OPTIONAL_LOCKS="0",
        GIT_LITERAL_PATHSPECS="1",
        GIT_TERMINAL_PROMPT="0",
        GIT_NO_REPLACE_OBJECTS="1",
        GIT_GRAFT_FILE=os.devnull,
        GIT_NO_LAZY_FETCH="1",
        LC_ALL="C",
    )
    result = subprocess.run(
        ["git", "-c", "core.fsmonitor=false", "-c", "gc.auto=0", *args],
        cwd=cwd,
        env=env,
        stdin=subprocess.DEVNULL if revisions is None else None,
        input=None if revisions is None else ("\n".join(revisions) + "\n").encode("ascii"),
        capture_output=True,
        timeout=180,
    )
    # Diagnostics can contain credentials and local paths.
    require(result.returncode in codes, f"Git {args[0]} failed ({result.returncode})")
    return result


def line(cwd: Path, *args: str, **kwargs: Any) -> str:
    return os.fsdecode(git(cwd, *args, **kwargs).stdout.removesuffix(b"\n"))


def registrations(cwd: Path) -> list[dict[str, str]]:
    records = []
    for chunk in git(cwd, "worktree", "list", "--porcelain", "-z").stdout.split(b"\0\0"):
        if not chunk:
            continue
        entry = {}
        for item in chunk.split(b"\0"):
            name, _, value = os.fsdecode(item).partition(" ")
            require(name not in entry, "ambiguous registration")
            entry[name] = value
        require(Path(entry.get("worktree", "")).is_absolute(), "invalid registration")
        records.append(entry)
    require(records, "no primary checkout")
    return records


def redirected(info: os.stat_result) -> bool:
    return stat.S_ISLNK(info.st_mode) or bool(
        getattr(info, "st_file_attributes", 0) & getattr(stat, "FILE_ATTRIBUTE_REPARSE_POINT", 0x400)
    )


@overload
def checked(path: Path, *, file: bool = False, missing: Literal[False] = False) -> os.stat_result: ...


@overload
def checked(path: Path, *, file: bool = False, missing: Literal[True]) -> os.stat_result | None: ...


def checked(path: Path, *, file: bool = False, missing: bool = False) -> os.stat_result | None:
    """Inspect every existing ancestor before following any child."""
    require(path.is_absolute() and ".." not in path.parts, "unsafe path")
    current = Path(path.anchor)
    for part in path.parts[1:]:
        current /= part
        try:
            info = current.lstat()
        except FileNotFoundError:
            require(missing, "missing path")
            return None
        if redirected(info):
            kind = "symbolic link" if stat.S_ISLNK(info.st_mode) else "reparse point"
            raise BlockedError(f"unsafe redirected path ({kind})")
        if current == path and file:
            require(stat.S_ISREG(info.st_mode) and info.st_nlink == 1, "unsafe control file")
        else:
            require(stat.S_ISDIR(info.st_mode), "unsafe directory")
    require(current != Path(path.anchor), "unsafe filesystem root")
    return info


def directory(path: Path) -> None:
    checked(path, missing=True)
    path.mkdir(mode=0o700, parents=True, exist_ok=True)
    checked(path)


def identity(info: os.stat_result) -> list[int]:
    return [info.st_dev, info.st_ino]


def check_proof_file(path: Path) -> os.stat_result:
    """A proof has to fit the restoration limit before granting or performing removal."""
    info = checked(path, file=True)
    require(info.st_size <= 32 * 1024**2, "oversized identity file")
    return info


def read_object(path: Path) -> JsonObject:
    check_proof_file(path)
    return parse(path.read_bytes())


def rollback_creation(path: Path, created: os.stat_result, payload: bytes | None = None) -> None:
    """Undo only an unpublished creation, never a replacement or a nonempty tree."""
    current = checked(path, file=payload is not None, missing=True)
    if current is None or not os.path.samestat(current, created):
        return
    if payload is None:
        path.rmdir()
    elif current.st_size <= len(payload) and payload.startswith(path.read_bytes()):
        path.unlink()


def track_creation(
    path: Path, recovery: ExitStack, descriptor: int | None = None, data: bytes | None = None
) -> os.stat_result:
    """Arm identity-bound rollback immediately after an exclusive create."""

    def identify() -> os.stat_result:
        # Windows may report different identities through fstat and lstat.
        if descriptor is not None and os.name != "nt":
            return os.fstat(descriptor)
        return path.stat(follow_symlinks=False)

    try:
        created = identify()
    except OSError:
        # One bounded retry is for recovery only. Never guess an identity
        # or proceed with publication after an inspection failed.
        recovery.callback(rollback_creation, path, identify(), data)
        raise
    recovery.callback(rollback_creation, path, created, data)
    require(os.path.samestat(created, checked(path, file=data is not None)), "changed creation")
    return created


def create_control(path: Path, data: bytes, recovery: ExitStack, *, mode: int | None = None) -> None:
    with path.open("xb") as handle:
        created = track_creation(path, recovery, handle.fileno(), data)
        if mode is not None and hasattr(os, "fchmod"):
            os.fchmod(handle.fileno(), mode & 0o777)
        handle.write(data)
    require(os.path.samestat(checked(path, file=True), created) and path.read_bytes() == data, "changed creation")


def publish_control(
    path: Path, data: bytes, *, preserve_mode: bool = False, before_publish: Callable[[], None] | None = None
) -> None:
    original = checked(path, file=True, missing=True)
    temp = path.with_name("." + secrets.token_hex(16))
    with ExitStack() as recovery:
        mode = original.st_mode if preserve_mode and original is not None else None
        create_control(temp, data, recovery, mode=mode)
        if before_publish is not None:
            before_publish()
        current = checked(path, file=True, missing=True)
        require(
            (original is None and current is None)
            or (original is not None and current is not None and os.path.samestat(original, current)),
            "changed publication target",
        )
        temp.replace(path)
        recovery.pop_all()


def write_object(path: Path, data: JsonObject) -> None:
    publish_control(path, encode(data))


def open_lock(path: Path) -> tuple[os.stat_result | None, BinaryIO]:
    original = checked(path, file=True, missing=True)
    if original is None:
        try:
            return None, path.open("x+b")
        except FileExistsError:
            original = checked(path, file=True)
    return original, path.open("r+b")


def acquire_lock(handle: BinaryIO, wait: bool) -> None:
    # Simultaneous reviews can queue. Manual mutations require a fresh
    # observation if the store is already being changed.
    deadline = time.monotonic() + 30
    while True:
        try:
            if os.name == "nt":
                import msvcrt

                handle.seek(0)
                msvcrt.locking(handle.fileno(), msvcrt.LK_NBLCK, 1)  # type: ignore[attr-defined]
            else:
                import fcntl

                fcntl.flock(handle.fileno(), fcntl.LOCK_EX | fcntl.LOCK_NB)
            return
        except OSError as exc:
            busy = exc.errno in (errno.EAGAIN, errno.EWOULDBLOCK, errno.EACCES, errno.EDEADLK)
            if not wait or not busy or time.monotonic() >= deadline:
                raise BlockedError("cleanup lock busy or unavailable") from exc
            time.sleep(0.05)


@contextmanager
def locked(path: Path, *, wait: bool = False) -> Iterator[None]:
    directory(path.parent)
    original, stream = open_lock(path)
    with stream as handle:
        opened = os.fstat(handle.fileno())
        current = checked(path, file=True)
        # Windows uses different stat sources for paths and descriptors. Compare
        # full identities within each source, not across the two Windows APIs.
        require(
            (original is None or identity(original) == identity(current))
            and (opened.st_mode, opened.st_size) == (current.st_mode, current.st_size)
            and (os.name == "nt" or identity(opened) == identity(current)),
            "unsafe lock",
        )
        acquire_lock(handle, wait)
        require(
            identity(checked(path, file=True)) == identity(current)
            and identity(os.fstat(handle.fileno())) == identity(opened),
            "changed lock",
        )
        yield


def mount_origins() -> dict[Path, tuple[bytes, Path]]:
    """Map mountpoints to device and filesystem root, including Linux bind mounts."""
    # Script renderers may target a different platform from the filesystem host.
    if platform.system() != "Linux":
        return {}

    def decoded(value: bytes) -> Path:
        raw = re.sub(rb"\\([0-7]{3})", lambda m: bytes([int(m[1], 8)]), value)
        return Path(os.fsdecode(raw))

    result = {}
    for row in Path("/proc/self/mountinfo").read_bytes().splitlines():
        device, root, point = row.split()[2:5]
        result[decoded(point)] = (device, decoded(root))
    return result


def mounts() -> set[Path]:
    return set(mount_origins())


def check_volume(path: Path, info: os.stat_result, device: int) -> None:
    """Check the local boundary even on systems without a mount table."""
    require(info.st_dev == device and not os.path.ismount(path), "unsafe mounted path")


def mounted_location(path: Path, origins: dict[Path, tuple[bytes, Path]]) -> tuple[bytes, Path]:
    for point in (path, *path.parents):
        if point in origins:
            device, root = origins[point]
            return device, root / path.relative_to(point)
    raise BlockedError("unknown mounted location")


def distinct_case(directory: Path, sibling: Path) -> bool:
    """Use an existing sibling to establish case sensitivity without creating a probe."""
    if sibling.parent != directory:
        return False
    for index, char in enumerate(sibling.name):
        if char.isascii() and char.isalpha():
            alternate = sibling.with_name(sibling.name[:index] + char.swapcase() + sibling.name[index + 1 :])
            original = sibling.lstat()
            try:
                return not os.path.samestat(original, alternate.lstat())
            except FileNotFoundError:
                return True
    return False


def contains_path(parent: Path, child: Path, sibling: Path) -> bool:
    """Compare identities through the last existing parent and names beyond it."""
    if child.is_relative_to(parent):
        return True
    base = parent
    while True:
        try:
            info = base.stat()
            break
        except FileNotFoundError:
            if base == base.parent:
                raise
            base = base.parent
    missing = parent.relative_to(base).parts
    for ancestor in (child, *child.parents):
        try:
            matches = os.path.samestat(info, ancestor.stat())
        except FileNotFoundError:
            continue
        if not matches:
            continue
        candidate = child.relative_to(ancestor).parts[: len(missing)]
        if candidate == missing:
            return True
        left = unicodedata.normalize("NFD", "/".join(missing))
        right = unicodedata.normalize("NFD", "/".join(candidate))
        return left.casefold() == right.casefold() and (left == right or not distinct_case(base, sibling))
    return False


class TreeEntry(NamedTuple):
    info: os.stat_result
    content: bytes | None = None


TreeEntries = dict[Path, TreeEntry]
ProofFiles = dict[Path, os.stat_result]


def content_digest(path: Path, info: os.stat_result) -> bytes:
    if stat.S_ISLNK(info.st_mode):
        return encode(os.readlink(path))
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").digest()


def private_work(scope: Path, parent: Path) -> bool:
    parts = parent.relative_to(scope).parts
    if len(parts) < 3:
        return False
    # Each alias must name the same physical entry at its own level.
    work = scope.joinpath(*parts[:3])
    return (
        cache_spelling(work.parent.parent).name == "rounds"
        and valid(ROUND, cache_spelling(work.parent).name)
        and cache_spelling(work).name == "work"
    )


def metadata(info: os.stat_result) -> tuple[list[int], int, int, int, int]:
    return identity(info), info.st_mode, info.st_size, info.st_mtime_ns, info.st_ctime_ns


def tree(
    path: Path,
    *,
    contents: bool = False,
    files: set[str] | None = None,
    private_round: bool = False,
    feature_cache: bool = False,
    nested_repositories: list[str] | None = None,
    entries: TreeEntries | None = None,
    errors: list[str] | None = None,
) -> tuple[int, str]:
    """Count logical file bytes. Inspect links themselves. Never traverse a redirect."""
    root = checked(path)
    forbidden = mounts()
    require(not os.path.ismount(path) and path not in forbidden, "unsafe mounted target")
    total = 0
    fingerprint = hashlib.sha256()
    pending = [path]
    if entries is not None:
        entries[path] = TreeEntry(root)
    while pending:
        parent = pending.pop()
        try:
            if nested_repositories is not None and parent != path and git_storage(parent):
                # A nested checkout has its own index and local files.
                nested_repositories.append(parent.relative_to(path).as_posix())
                continue
            if feature_cache and not private_work(path, parent):
                require(not git_storage(parent), "independent Git storage in feature cache")
            children = sorted(parent.iterdir())
        except OSError:
            if errors is None or files is None:
                raise
            errors.append("incomplete file inventory")
            files.add(parent.relative_to(path).as_posix())
            continue
        for child in children:
            try:
                info = child.lstat()
                mode = info.st_mode
                if not stat.S_ISLNK(mode):
                    require(
                        not redirected(info) and info.st_dev == root.st_dev and child not in forbidden,
                        "unsafe nested path",
                    )
                    if stat.S_ISDIR(mode):
                        check_volume(child, info, root.st_dev)
            except (OSError, BlockedError):
                if errors is None or files is None:
                    raise
                errors.append("incomplete file inventory")
                files.add(child.relative_to(path).as_posix())
                continue
            if entries is not None:
                require(child not in entries, "ambiguous directory entries")
                entries[child] = TreeEntry(info)
            if files is not None and not stat.S_ISDIR(mode):
                files.add(child.relative_to(path).as_posix())
            if contents or files is not None:
                fingerprint.update(encode([str(child.relative_to(path)), *metadata(info)]))
            if not stat.S_ISLNK(mode):
                if stat.S_ISDIR(mode):
                    pending.append(child)
                    continue
                if private_round and (stat.S_ISFIFO(mode) or stat.S_ISSOCK(mode)):
                    # Closed test fixtures have no payload. Never open a stream.
                    continue
                if errors is not None and not stat.S_ISREG(mode):
                    errors.append("unsafe special file")
                    continue
                require(stat.S_ISREG(mode), "unsafe special file")
                total += info.st_size
            if contents:
                try:
                    content = content_digest(child, info)
                except UNREADABLE as exc:
                    if errors is None:
                        raise
                    errors.append(unavailable_reason(exc))
                    continue
                fingerprint.update(content)
                if entries is not None:
                    entries[child] = TreeEntry(info, content)
    return total, digest(encode([identity(root), fingerprint.hexdigest()]))


def retry_unlink(function: Any, name: str | Path, error: tuple[Any, Any, Any]) -> None:
    """Handle Windows read-only Git objects without chmod on a link or a shared file."""
    if isinstance(error[1], FileNotFoundError):
        return
    if os.name != "nt" or function not in (os.unlink, os.remove) or not isinstance(error[1], PermissionError):
        raise error[1]
    path = Path(name)
    try:
        info = checked(path, file=True, missing=True)
        if info is None:
            return
        if info.st_mode & stat.S_IWRITE:
            raise error[1]
        path.chmod(stat.S_IWRITE)
        function(name)
    except FileNotFoundError:
        pass


def unlink_file(path: Path) -> None:
    try:
        os.unlink(path)
    except OSError:
        retry_unlink(os.unlink, path, sys.exc_info())


# Direct proof files survive until the payload is gone. Their order controls
# unlink and, after an interruption, reverse-order recovery.
ProofLayout = list[str]
RESULT_PROOF = ["report.md", "envelope.json"]
WORK_MARKER = ".codexspec-owner"
WORK_PROOF = [WORK_MARKER]
OWNER_PROOF = ["owner.json"]


def proof_root(path: Path) -> os.stat_result:
    root = checked(path)
    check_volume(path, root, path.parent.lstat().st_dev)
    # Inspecting identity files happens before payload traversal, including
    # when the eventual feature filter excludes the resource.
    require(not any(m.is_relative_to(path) for m in mounts()), "unsafe mounted proof")
    return root


def proof_entries(path: Path, layout: ProofLayout) -> ProofFiles:
    """Resolve direct proof files in removal order, preserving their actual spelling."""
    root = proof_root(path)
    wanted: dict[DirectoryId, str] = {}
    verified = {}
    for name in layout:
        require(Path(name).name == name and name not in ("", ".", ".."), "invalid proof file")
        entry = path / name
        info = check_proof_file(entry)
        check_volume(entry, info, root.st_dev)
        key = info.st_dev, info.st_ino
        require(key not in wanted, "ambiguous identity entry")
        wanted[key] = name
        verified[name] = info
    actual = {}
    for child in path.iterdir():
        observed = child.lstat()
        if match := wanted.get((observed.st_dev, observed.st_ino)):
            require(match not in actual, "ambiguous identity entry")
            actual[match] = child
    require(len(actual) == len(layout), "missing identity entry")
    return {actual[name]: verified[name] for name in layout}


def verify_entries(path: Path, entries: TreeEntries) -> None:
    """Catch concurrent edits to entries already visited while hashing a large tree."""
    require(path in entries, "changed target")
    # Windows ctime can be the creation time. A copy can preserve mtime
    # and size even when the approved file contents have changed.
    for entry, (info, content) in entries.items():
        require(metadata(entry.lstat()) == metadata(info), "changed entry")
        if content is not None:
            require(content_digest(entry, info) == content, "changed file contents")
    # Check membership after the potentially long read, before any removal.
    members = {path}
    for entry, (info, _) in entries.items():
        require(metadata(entry.lstat()) == metadata(info), "changed entry")
        if stat.S_ISDIR(info.st_mode):
            members.update(entry.iterdir())
    require(members == entries.keys(), "changed directory contents")


def clear_payload(path: Path, keep: ProofFiles, entries: TreeEntries) -> None:
    """Remove only observed names, children first. A late addition keeps its directory alive."""
    unlinked: dict[DirectoryId, int] = {}
    for child, (info, content) in reversed(entries.items()):
        if child == path or child in keep:
            continue
        checked(child.parent)
        current = child.lstat()
        if stat.S_ISDIR(info.st_mode):
            # Unlinking our own children has changed directory timestamps.
            require(os.path.samestat(info, current) and not redirected(current), "changed cache directory")
            check_volume(child, current, info.st_dev)
            child.rmdir()
        else:
            # Two private local clones can share a Git object. Each
            # successful unlink changes the other names' ctime and link count.
            key = info.st_dev, info.st_ino
            removed = unlinked.get(key, 0)
            before, now = metadata(info), metadata(current)
            require(
                current.st_nlink == info.st_nlink - removed and (before[:-1] == now[:-1] if removed else before == now),
                "changed cache file",
            )
            if content is not None:
                require(content_digest(child, info) == content, "changed cache contents")
                # The open stream can still refer to the old file after a replacement.
                latest = child.lstat()
                require(metadata(latest) == now and latest.st_nlink == current.st_nlink, "changed cache file")
            unlink_file(child)
            if info.st_nlink > 1:
                unlinked[key] = removed + 1


def remove_proof(path: Path, entries: ProofFiles, observed: TreeEntries | None = None) -> None:
    """Restore direct proof files on failure, never replacing another writer's files."""
    root_id = identity(checked(path))
    removed: list[tuple[Path, bytes]] = []
    try:
        for entry, info in entries.items():
            require(metadata(check_proof_file(entry)) == metadata(info), "changed identity during removal")
            data = entry.read_bytes()
            if observed and (expected := observed[entry].content) is not None:
                require(hashlib.sha256(data).digest() == expected, "changed identity contents")
            require(metadata(check_proof_file(entry)) == metadata(info), "changed identity after read")
            unlink_file(entry)
            removed.append((entry, data))
        path.rmdir()
    except (OSError, BlockedError):
        require(identity(checked(path)) == root_id, "changed removal target")
        for entry, data_to_restore in reversed(removed):
            checked(entry.parent)
            flags = os.O_WRONLY | os.O_CREAT | os.O_EXCL | getattr(os, "O_BINARY", 0)
            with os.fdopen(os.open(entry, flags, 0o600), "wb") as stream:
                stream.write(data_to_restore)
        raise


def remove_tree(path: Path, size: int, *, proof_paths: ProofLayout, entries: TreeEntries) -> JsonObject:
    try:
        proof = proof_entries(path, proof_paths)
        require(os.path.samestat(checked(path), entries[path].info), "changed removal target")
        require(
            all(p in entries and metadata(entries[p].info) == metadata(info) for p, info in proof.items()),
            "changed removal proof",
        )
        clear_payload(path, proof, entries)
        remove_proof(path, proof, entries)
        require(not os.path.lexists(path), "removal incomplete")
    except (OSError, BlockedError) as exc:
        reason = exc.errno if isinstance(exc, OSError) else str(exc)
        raise BlockedError(f"partial removal possible ({reason}), reinspect before retry") from exc
    return {"status": "removed", "bytes_before": size, "bytes_after": 0}


def git_storage(path: Path) -> bool:
    """Recognize a checkout or Git administration directory without following its markers."""

    def present(name: str) -> bool:
        try:
            (path / name).lstat()
        except FileNotFoundError:
            return False
        return True

    return present(".git") or (present("HEAD") and (present("commondir") or (present("objects") and present("refs"))))


def cache_views(root: Path, origins: dict[Path, tuple[bytes, Path]]) -> Iterator[Path]:
    """Locate other visible ancestors hidden by a mount above the cache base."""
    yield root
    if not origins:
        return
    device, source = mounted_location(root, origins)
    for point, (other, base) in origins.items():
        if other != device or not source.is_relative_to(base):
            continue
        candidate = point / source.relative_to(base)
        # A deeper mount may hide this spelling of the source.
        if candidate != root and mounted_location(candidate, origins) == (device, source):
            checked(candidate, missing=True)
            yield candidate


class Repository:
    """Resolve the invoking checkout and its shared Git and review storage."""

    def __init__(self, *, equivalence: JsonObject | None = None) -> None:
        self.equivalence = equivalence
        self.cwd = Path.cwd()
        self.common = Path(line(self.cwd, "rev-parse", "--path-format=absolute", "--git-common-dir"))
        # Manual cleanup locates a feature by this path. A live grant or
        # review handoff also needs the current repository identity.
        self.common_id = directory_id(self.common)
        self.key = digest(str(self.common).encode())
        self.owner_id = digest(encode([self.key, self.common_id]))
        self.entries = registrations(self.cwd)
        self.primary = Path(self.entries[0]["worktree"])
        self.parent = Path(str(self.primary) + "-codexspec-worktrees")
        self.records = self.common / "codexspec-workspaces"

    def store(self) -> Path:
        """Locate the shared review root without creating or following redirects into it."""
        if os.name == "nt":
            base = Path(os.environ["LOCALAPPDATA"])
        else:
            base = Path(os.environ.get("XDG_CACHE_HOME") or Path.home() / ".cache")
        root = base / "codexspec" / "review" / self.key
        checked(root, missing=True)
        # A bind mount can keep the device ID while replacing an entire
        # repository namespace, including the lock and ownership records.
        boundary = (base, root.parent.parent, root.parent, root, root / "cleanup.lock")
        forbidden = mounts()
        for part in boundary:
            require(part not in forbidden and not os.path.ismount(part), "unsafe mounted cache boundary")
        origins = mount_origins()
        for view in cache_views(root, origins):
            for parent in (view, *view.parents):
                require(not git_storage(parent), "unsafe cache inside checkout or Git directory")
        protected = [self.common, self.parent, *(Path(entry["worktree"]) for entry in self.entries)]
        for path in protected:
            real = path.resolve(strict=False)
            require(
                not contains_path(real, root, self.primary) and not contains_path(root, real, self.primary),
                "unsafe cache location",
            )
            if origins:
                # The mount may expose a subtree below the protected directory,
                # so none of the visible ancestors need share its inode.
                device, source = mounted_location(real, origins)
                cache_device, cache = mounted_location(root, origins)
                require(
                    device != cache_device or not (source.is_relative_to(cache) or cache.is_relative_to(source)),
                    "unsafe mounted cache location",
                )
        return root


FINAL_STATES = ("retained", "released")
HOLD_REASONS = ("reproduction", "interrupted", "requested", "uncertain")


def receipt(token: str, state: str) -> str:
    """Reveal only the selected outcome's key, never the original token or the other key."""
    return hmac.digest(token.encode(), state.encode(), "sha256").hex()


def proof(owner: JsonObject, state: str, key: str) -> str:
    claims = {name: owner[name] for name in ("repository", "round", "feature", "folder", "work", "marker", "uses")}
    if "audit" in owner:
        claims["audit"] = owner["audit"]
    return hmac.digest(key.encode(), encode([claims, state]), "sha256").hex()


@contextmanager
def lifecycle_lock(repo: Repository, *, reservation: JsonObject | None = None) -> Iterator[Path]:
    """Verify that a queued lifecycle action still belongs to its original repository."""
    root = repo.store()
    # Reject an existing foreign container before creating a lock. The
    # reservation checks it again after acquiring that lock.
    if reservation is not None and checked(root, missing=True):
        safe_container(root, scope_path(root, reservation.get("feature")) / "rounds")
    with locked(root / "cleanup.lock", wait=True):
        current = Repository()
        require(current.owner_id == repo.owner_id and current.store() == root, "repository changed while waiting")
        yield root


FINGERPRINT = re.compile(r"sha256:[0-9a-f]{64}")


def scope_path(root: Path, feature: str | None) -> Path:
    return root / "features" / feature if feature else root / "standalone"


def safe_container(root: Path, folder: Path) -> bool:
    """Check every namespace boundary before creating or reading a child."""
    current = root
    forbidden = mounts()
    device = checked(root).st_dev
    for part in folder.relative_to(root).parts:
        current /= part
        info = checked(current, missing=True)
        if not info:
            return False
        check_volume(current, info, device)
        require(current not in forbidden and not git_storage(current), "unsafe cache container")
    return True


def cache_spelling(path: Path) -> Path:
    """Use a protocol spelling only when it names the same directory entry."""
    spelling = unicodedata.normalize("NFC", path.name).casefold()
    if spelling == path.name or spelling in {"", ".", ".."}:
        return path
    canonical = path.with_name(spelling)
    try:
        return canonical if os.path.samestat(canonical.lstat(), path.lstat()) else path
    except FileNotFoundError:
        return path


def cache_children(path: Path) -> Iterator[Path]:
    for entry in sorted(path.iterdir()):
        yield cache_spelling(entry)


def scopes(root: Path) -> Iterator[Path]:
    yield root / "standalone"
    features = root / "features"
    try:
        if safe_container(root, features):
            for child in cache_children(features):
                if valid(FEATURE, child.name):
                    yield child
    except (BlockedError, OSError):
        # Never follow a redirected feature container to find a reservation.
        return


def find_round(root: Path, key: str) -> Path:
    found = []
    for scope in scopes(root):
        folder = scope / "rounds" / key
        try:
            present = safe_container(root, folder.parent)
        except (BlockedError, OSError):
            # A damaged sibling is not a candidate. Keep checking all safe
            # locations for duplicate IDs and authenticate the chosen owner.
            continue
        if present and checked(folder, missing=True):
            found.append(folder)
    require(len(found) == 1, "missing, unsafe or ambiguous round")
    return found[0]


def check_round_scope(root: Path, path: Path, owner: JsonObject) -> None:
    scope = path.parent.parent
    expected = scope_path(root, owner["feature"])
    require(scope == expected, "conflicting round scope")


def marker_digest(marker: bytes, owner: JsonObject) -> str:
    """Check an active reservation's claims before relying on its reader list."""
    claims = {key: owner[key] for key in ("repository", "round", "feature", "folder", "work", "uses")}
    return digest(marker + encode(claims))


def begin(repo: Repository, request: JsonObject) -> JsonObject:
    """Reserve one exclusive directory and return its private handoff token."""
    fields(request, (), ("feature", "uses"))
    feature = feature_arg(request)
    uses = request.get("uses", [])
    require(isinstance(uses, list) and all(valid(FINGERPRINT, key) for key in uses), "invalid readers")
    with lifecycle_lock(repo, reservation=request) as root:
        scope = scope_path(root, feature)
        if not safe_container(root, scope / "rounds"):
            directory(scope / "rounds")
        require(safe_container(root, scope / "rounds"), "unsafe cache scope")
        token = secrets.token_hex(32)
        folder = scope / "rounds" / secrets.token_hex(16)
        work = folder / "work"
        with ExitStack() as recovery:
            for path in (folder, work):
                path.mkdir(mode=0o700)
                track_creation(path, recovery)
            marker = secrets.token_bytes(32)
            create_control(work / WORK_MARKER, marker, recovery)
            owner: JsonObject = {
                "repository": repo.owner_id,
                "round": folder.name,
                "feature": feature,
                "state": "active",
                "folder": identity(checked(folder)),
                "work": identity(checked(work)),
                "uses": uses,
            }
            owner["marker"] = marker_digest(marker, owner)
            owner["proof"] = {state: proof(owner, state, receipt(token, state)) for state in FINAL_STATES}
            write_object(folder / "owner.json", owner)
            recovery.pop_all()
        return {
            "status": "active",
            "round": folder.name,
            "work": str(work),
            "token": token,
            "scope": str(scope),
            "repository": repo.owner_id,
        }


def check_recorded_device(repo: Repository, record: JsonObject, reason: str) -> None:
    """If a review receipt specifies a Git device, verify it for handoff or reuse."""
    if "git_device" in record:
        device = record["git_device"]
        require(record.get("feature") is not None and type(device) is int and device == repo.common_id[0], reason)


def round_owner(repo: Repository, folder: Path) -> JsonObject:
    proof_entries(folder, OWNER_PROOF)
    owner = read_object(folder / "owner.json")
    fields(
        owner,
        ("repository", "round", "feature", "state", "folder", "work", "marker", "proof", "uses"),
        ("reason", "receipt", "audit", "git_device"),
    )
    require(
        isinstance(owner["uses"], list) and all(valid(FINGERPRINT, key) for key in owner["uses"]), "invalid readers"
    )
    fields(owner["proof"], FINAL_STATES)
    check_recorded_device(repo, owner, "invalid ownership")
    state = owner["state"]
    require(
        valid(ROUND, folder.name)
        and owner["round"] == folder.name
        and owner["repository"] == repo.owner_id
        and owner["folder"] == identity(checked(folder))
        and all(valid(DIGEST, value) for value in owner["proof"].values())
        and valid(DIGEST, owner["marker"])
        and (owner["feature"] is None or valid(FEATURE, owner["feature"]))
        and state in ("active", *FINAL_STATES)
        and (owner.get("reason") in HOLD_REASONS if state == "retained" else "reason" not in owner),
        "invalid ownership",
    )
    if "audit" in owner:
        require(
            state == "released"
            and owner["feature"] is None
            and owner.get("uses") == []
            and isinstance(owner["audit"], dict),
            "invalid audit receipt",
        )
    if state == "active":
        require("receipt" not in owner, "unexpected handoff")
    else:
        key = owner.get("receipt", "")
        require(
            valid(DIGEST, key) and hmac.compare_digest(owner["proof"][state], proof(owner, state, key)),
            "invalid handoff",
        )
    current = checked(folder / "work", missing=True)
    require(
        (current is None and state in FINAL_STATES) or (current and identity(current) == owner["work"]),
        "work identity changed",
    )
    if current:
        marker = folder / "work" / WORK_MARKER
        info = checked(marker, file=True, missing=True)
        require(info is not None and info.st_size == 32, "work identity changed")
        check_volume(folder / "work", current, folder.stat().st_dev)
        check_volume(marker, info, current.st_dev)
        require(marker_digest(marker.read_bytes(), owner) == owner["marker"], "work identity changed")
    return owner


def has_evidence(folder: Path) -> bool:
    return any(p.name not in {"work", "owner.json"} for p in cache_children(folder))


def release(folder: Path, size: int, owner: JsonObject, entries: TreeEntries) -> JsonObject:
    # Only work belongs to automatic release. Never remove evidence during
    # handoff, even if publication was interrupted or files are unfamiliar.
    require(owner["state"] in FINAL_STATES, "incomplete handoff")
    keep = has_evidence(folder)
    if keep and owner["state"] == "retained":
        # Manual release must be recoverable even if deletion stops between
        # the work directory and the publication or final owner record.
        key = secrets.token_hex(32)
        owner.update(state="released", receipt=key)
        owner.pop("reason", None)
        owner["proof"]["released"] = proof(owner, "released", key)
        write_object(folder / "owner.json", owner)
    if keep:
        size = 0
    if current := checked(folder / "work", missing=True):
        # Use the observed spelling only when it identifies the same private
        # directory. Another case-sensitive sibling remains evidence.
        matches = [p for p, item in entries.items() if p.parent == folder and os.path.samestat(item.info, current)]
        require(len(matches) == 1 and identity(current) == owner["work"], "changed work directory")
        work = matches[0]
        payload = {p: item for p, item in entries.items() if p.is_relative_to(work)}
        if keep:
            size = sum(info.st_size for info, _ in payload.values() if stat.S_ISREG(info.st_mode))
        remove_tree(work, size, proof_paths=WORK_PROOF, entries=payload)
    if keep:
        return {"status": "removed", "bytes_before": size, "bytes_after": 0, "evidence_retained": True}
    try:
        remove_proof(folder, proof_entries(folder, OWNER_PROOF))
    except OSError as exc:
        raise BlockedError(f"partial removal possible ({exc.errno}), reinspect before retry") from exc
    return {"status": "removed", "bytes_before": size, "bytes_after": 0}


def finish(repo: Repository, request: JsonObject) -> JsonObject:
    """Verify the coordinator and record a hold or a completed handoff before removal."""
    handoff = ("consumers_done", "evidence_saved", "accepted")
    hold = "hold" in request
    fields(request, ("round", "token", *(("hold",) if hold else handoff)), () if hold else ("audit_files",))
    require(valid(ROUND, request["round"]) and valid(DIGEST, request["token"]), "invalid ownership")
    with lifecycle_lock(repo) as root:
        folder = find_round(root, request["round"])
        owner = round_owner(repo, folder)
        check_round_scope(root, folder, owner)
        state = "retained" if hold else "released"
        key = receipt(request["token"], state)
        require(
            owner["state"] == "active" and hmac.compare_digest(owner["proof"][state], proof(owner, state, key)),
            "invalid ownership",
        )
        owner.update(state=state, receipt=key)
        if hold:
            reason = request["hold"]
            require(reason in HOLD_REASONS, "invalid hold")
            owner.update(reason=reason)
            write_object(folder / "owner.json", owner)
            return {"status": "retained", "reason": reason, "work": str(folder / "work")}
        require(all(request[key] is True for key in handoff), "incomplete handoff")
        if "audit_files" in request:
            require(owner["feature"] is None and owner.get("uses") == [], "expected standalone audit")
            declared = request["audit_files"]
            require(isinstance(declared, list) and all(isinstance(p, str) for p in declared), "invalid audit files")
            records = audit_records(folder)
            require(sorted(declared) == sorted(records), "unexpected audit files")
            owner["audit"] = records
            owner["proof"]["released"] = proof(owner, "released", owner["receipt"])
        entries: TreeEntries = {}
        selected = folder / "work" if has_evidence(folder) else folder
        size, _ = tree(selected, private_round=True, entries=entries)
        verify_entries(selected, entries)
        write_object(folder / "owner.json", owner)
        return release(folder, size, owner, entries)


def merge_identity(evidence: JsonObject) -> JsonObject:
    """Keep the observed default tip for display, outside the approval identity."""
    return {key: value for key, value in evidence.items() if key != "default_tip"}


def observation(repo: Repository, item: JsonObject, evidence: object) -> JsonObject:
    origin = item.pop("origin_identity", None)
    if item.get("operation"):
        if origin is not None:
            evidence = [evidence, origin]
        selected = item
        if "merge_evidence" in item:
            selected = dict(item, merge_evidence=merge_identity(item["merge_evidence"]))
        item["snapshot"] = digest(encode([repo.key, repo.common_id, selected, evidence]))
    return item


def protected(path: Path, label: str, reason: str) -> JsonObject:
    return {"path": str(path), "id": label, "kind": "unknown", "operation": None, "reason": reason, "bytes": None}


class HistorySources:
    """Share physical origin and object checks only within a single cache inventory."""

    def __init__(self, repo: Repository):
        self.repo = repo
        self.common_checked: bool | None = None
        self.origins: dict[str, str | None] = {}
        self.commits: dict[str, bool] = {}
        self.parents: dict[str, list[str]] = {}
        self.merge_bases: dict[tuple[str, str], set[str]] = {}
        self.empty_tree: str | None = None

    def check_common(self) -> None:
        if self.common_checked is None:
            self.common_checked = False
            common = self.repo.common
            require(directory_id(common) == self.repo.common_id, "changed Git directory")
            check_git_mounts(common, history=True)
            self.common_checked = True
        require(self.common_checked, "unverified Git directory")

    def origin(self, source: Path) -> str:
        key = str(source)
        if key not in self.origins:
            self.origins[key] = None
            self.origins[key] = live_origin(self.repo, source, checks=self)
        result = self.origins[key]
        if result is None:
            raise BlockedError("unverified historical origin")
        return result

    def commit(self, oid: object) -> str:
        if not isinstance(oid, str) or not valid(OID, oid):
            raise BlockedError("invalid historical commit")
        if oid not in self.commits:
            self.check_common()
            # Alternates and dangling objects can answer an exact lookup even
            # when no local ref, checkout or reflog reaches the commit.
            value = line(self.repo.cwd, "cat-file", "--batch-check", revisions=[oid]).split()[:2]
            require(value in ([oid, "commit"], [oid, "missing"]), "conflicting historical object type")
            self.commits[oid] = value == [oid, "commit"] and not line(
                self.repo.cwd, "rev-list", "--max-count=1", oid, "--not", "--all", "--reflog"
            )
        if not self.commits[oid]:
            raise BlockedError("historical commit unavailable")
        return oid

    def comparison_base(self, target: JsonObject, head: str | None) -> None:
        base = target.get("base_sha")
        if target.get("base_ref") is not None:
            base = self.selected_commit(target["base_ref"], base, head)
        merge = self.commit(target["merge_base_sha"])
        if base:
            self.commit(base)
        if head:
            self.commit(head)
        # An older record may only have the merge base. Verify all of
        # the history it does record, without consulting today's base ref.
        if head and base:
            pair = head, base
            if pair not in self.merge_bases:
                self.merge_bases[pair] = set(line(self.repo.cwd, "merge-base", "--all", head, base).splitlines())
            require(merge in self.merge_bases[pair], "conflicting merge base")
        elif tip := head or base:
            require(merge == tip or ancestor(self.repo, merge, tip), "conflicting comparison history")

    def comparison_parent(self, target: JsonObject, arguments: JsonObject, head: str | None) -> None:
        # An omitted argument makes no claim. Explicit null selects the default.
        position = target.get("parent_number")
        if "parent_number" in target:
            require(type(position) is int and position >= 0, "invalid recorded parent")
        if "parent" in arguments:
            selected = arguments["parent"]
            if selected is None:
                require(position in (None, 0, 1), "conflicting default parent")
            else:
                require(type(selected) is int and selected > 0, "invalid selected parent")
                require(position is None or position == selected, "conflicting parent selection")
                position = selected
        require(target["commit_sha"] != target["parent_sha"], "conflicting comparison parent")
        # Validate the selector before any lookup can short-circuit with
        # unavailable history. A recorded root always uses the empty tree.
        if self.empty_tree is None:
            self.empty_tree = line(self.repo.cwd, "hash-object", "-t", "tree", "--stdin")
        if position is not None:
            require((position == 0) == (target["parent_sha"] == self.empty_tree), "conflicting parent position")
        if "commit" in arguments:
            self.selected_commit(arguments["commit"], target["commit_sha"], head)
        commit = self.commit(target["commit_sha"])
        if commit not in self.parents:
            # A shallow boundary can look like a root in a revision walk.
            # The stored commit still contains the real, ordered parent IDs.
            raw = git(self.repo.cwd, "cat-file", "commit", commit).stdout
            header = raw.partition(b"\n\n")[0].split(b"\n")
            self.parents[commit] = [p[7:].decode("ascii") for p in header if p.startswith(b"parent ")]
        parents = self.parents[commit]
        parent = target["parent_sha"]
        if parents:
            require(parent in parents, "conflicting comparison parent")
        else:
            # The resolver uses the repository's own empty tree, even if
            # the object has never been written to the object database.
            require(parent == self.empty_tree, "conflicting root comparison")
        if "parent" in arguments and position is None:
            position = 1 if parents else 0
        if position is not None:
            require(
                1 <= position <= len(parents) and parents[position - 1] == parent if parents else position == 0,
                "conflicting parent position",
            )
        if parents:
            self.commit(parent)

    def selected_commit(self, value: object, expected: str | None, head: str | None) -> str | None:
        """Resolve only fixed inputs. A branch name may have moved since the review."""
        if not isinstance(value, str) or not value.strip() or "\0" in value:
            raise BlockedError("invalid recorded revision")
        fixed = re.fullmatch(r"(HEAD|@|[0-9a-fA-F]{40}|[0-9a-fA-F]{64})([~^].*)?", value)
        if not fixed:
            return expected
        root, suffix = fixed.groups()
        if root in ("HEAD", "@"):
            if head is None:
                return expected
            root = head
        if not suffix and root.lower() == expected:
            return expected
        self.check_common()
        # Git already knows how to peel tags and follow parent expressions.
        revision = root + (suffix or "") + "^{commit}"
        peeled = line(self.repo.cwd, "rev-parse", "--verify", "--quiet", "--end-of-options", revision, codes=(0, 1))
        if not peeled:
            # A revision can name a tag object or an ancestor expression.
            # Whether the original object exists is independent of the
            # spelling and of the separately recorded, peeled commit.
            oid = root.lower()
            if line(self.repo.cwd, "cat-file", "--batch-check", revisions=[oid]) == f"{oid} missing":
                raise BlockedError("historical revision root unavailable")
        require(peeled and (expected is None or peeled == expected), "conflicting historical object")
        return self.commit(peeled)


def verify_comparison(
    sources: HistorySources, target: JsonObject, head: str | None = None, arguments: JsonObject | None = None
) -> None:
    """Reconcile all recorded endpoints before giving a result an owner."""
    selector = target["selector"]
    args = arguments or {}
    if selector in ("commit", "uncommitted"):
        require(target.get("complete_feature", False) is False, "conflicting review scope")
    if selector != "commit":
        require(args.get("commit") is None and args.get("parent") is None, "unexpected selected commit")
    if args.get("base_override") is not None:
        require(
            selector in ("default", "committed") and args["base_override"] == target.get("base_ref"),
            "conflicting selected base",
        )
    if selector in ("default", "committed"):
        if "base_ref" in target:
            require(isinstance(target["base_ref"], str) and target["base_ref"].strip(), "invalid base reference")
        require(valid(OID, target["merge_base_sha"]), "invalid merge base")
        if "base_sha" in target:
            require(valid(OID, target["base_sha"]), "invalid base commit")
    else:
        require(
            all(target.get(key) is None for key in ("base_ref", "base_sha", "merge_base_sha")),
            "unexpected comparison base",
        )
    if selector == "commit":
        require(valid(OID, target["commit_sha"]) and valid(OID, target["parent_sha"]), "invalid comparison")
    else:
        require(selector in ("default", "committed", "uncommitted"), "unknown historical selector")
        require(
            all(target.get(key) is None for key in ("commit_sha", "parent_sha", "parent_number")),
            "unexpected comparison parent",
        )
    if "segments" in target:
        endpoints = {}
        if selector in ("default", "committed"):
            endpoints["committed"] = (target["merge_base_sha"], head)
        if selector in ("default", "uncommitted"):
            endpoints.update(staged=(head, "index"), unstaged=("index", "worktree"), untracked=("none", "worktree"))
        if selector == "commit":
            endpoints["commit"] = (target["parent_sha"], target["commit_sha"])
        segments = target["segments"]
        require(isinstance(segments, list) and segments, "invalid historical segments")
        for segment in segments:
            require(
                isinstance(segment, dict) and endpoints.pop(segment["name"], None) == (segment["from"], segment["to"]),
                "conflicting comparison segment",
            )
    # A missing graph can only excuse graph checks, never inconsistent records.
    if selector in ("default", "committed"):
        sources.comparison_base(target, head)
    elif selector == "commit":
        sources.comparison_parent(target, args, head)
    if head is not None and selector in ("commit", "uncommitted"):
        sources.commit(head)


def result_feature(sources: HistorySources, value: str | None) -> tuple[str | None, str | None]:
    """Bind absolute resolver paths to the checkout that establishes their scope."""
    if value is None or valid(FEATURE, value):
        return value, None
    path = Path(value)
    relative = Path(".codexspec/specs") / path.name
    require(valid(FEATURE, path.name) and ".." not in path.parts, "ambiguous feature")
    if path.is_absolute():
        checkouts = {Path(entry["worktree"]) for entry in sources.repo.entries if "bare" not in entry}
        require(any(path == checkout / relative for checkout in checkouts), "foreign feature")
        base = path.parents[2]
        origin = sources.origin(base)
        require(not any(path.is_relative_to(m) and m.is_relative_to(base) for m in mounts()), "mounted feature")
        device = checked(base).st_dev
        for entry in (path.parent.parent, path.parent, path):
            check_volume(entry, checked(entry), device)
        return path.name, digest(encode([origin, identity(checked(path))]))
    require(path == relative, "ambiguous feature")
    return path.name, None


def resolver_feature(
    sources: HistorySources,
    data: JsonObject,
    feature: str | None,
    origin: str | None,
) -> str | None:
    """Reconcile optional attribution without inferring a past branch from the current checkout."""
    details = data.get("feature", {})
    arguments = data.get("arguments", {})
    repository = data["repository"]
    named = feature is not None
    if "status" in details:
        require(details["status"] == ("resolved" if named else "not_resolved"), "conflicting feature status")
    if "source" in details:
        allowed = ("explicit", "branch") if named else ("none",)
        require(details["source"] in allowed, "conflicting feature source")

    root = Path(repository["root"])
    if "path" in details:
        resolved, location = result_feature(sources, details["path"])
        require(resolved == feature, "conflicting result feature")
        if location is not None:
            require(origin is None or location == origin, "conflicting feature checkout")
            origin = location

    source = details.get("source")
    if source == "branch":
        require(repository.get("current_branch", feature) == feature, "conflicting feature branch")
        if origin is not None:
            _, local = result_feature(sources, str(root / ".codexspec/specs" / str(feature)))
            require(origin == local, "foreign branch feature")
    if "feature_override" in arguments:
        override = arguments["feature_override"]
        if override is None:
            require(source != "explicit", "missing explicit feature")
        else:
            require(named and source in (None, "explicit"), "unexpected explicit feature")
            argument = Path(override)
            if ".." in argument.parts and not argument.anchor:
                # The resolver retains both the original argument and the
                # absolute feature path. Match the shortest relative spelling
                # between the two checked locations without following detours.
                destination = Path(details["path"])
                require(
                    destination.is_absolute() and Path(os.path.relpath(destination, root)) == argument,
                    "ambiguous relative feature",
                )
                argument = destination
            selected, location = result_feature(sources, str(root / argument))
            require(selected == feature and (origin is None or origin == location), "conflicting explicit feature")
            origin = location
    return origin


def check_companion(path: Path, fingerprint: str) -> None:
    companion = path / "maintenance.json"
    if checked(companion, file=True, missing=True):
        maintenance = read_object(companion)
        require(
            maintenance["schema_version"] == "1" and maintenance["target_fingerprint"] == fingerprint,
            "conflicting result companion",
        )


def result_history(
    sources: HistorySources,
    target: JsonObject,
    feature: str | None,
    origin: str | None,
    path: Path,
    proof: ProofLayout,
) -> str | None:
    """Check the selector and bind any additional ownership evidence to the same result."""
    selector = target["selector"]

    check_companion(path, target["fingerprint"])

    manifest = path / "manifest.json"
    # The uncommitted selector has no commit field in its envelope. Keep
    # such a result unless the resolver recorded the original checkout.
    require(selector != "uncommitted" or "manifest.json" in proof, "missing result manifest")
    if "manifest.json" in proof:
        data = read_object(manifest)
        require(
            data["schema_version"] == "1"
            and data["status"] == "ok"
            and data["mode"] == "defect"
            and data["selector"] == selector,
            "conflicting result manifest",
        )
        recorded = data["target"]
        details = data.get("feature", {})
        arguments = data.get("arguments", {})
        require(
            isinstance(recorded, dict)
            and isinstance(details, dict)
            and isinstance(arguments, dict)
            and recorded.get("selector", selector) == selector,
            "invalid resolver metadata",
        )
        for name in ("merge_base_sha", "commit_sha", "parent_sha"):
            require(recorded.get(name) == target.get(name), "conflicting result history")
        require(
            all(encode(recorded[k]) == encode(target[k]) for k in recorded.keys() & target.keys()),
            "conflicting resolver comparison",
        )
        repository = data["repository"]
        head = repository["head_sha"]
        require(valid(OID, head), "invalid historical head")
        if ORIGIN not in proof:
            # The review and the explicit feature can be in different checkouts.
            # Reconcile each origin independently before consulting Git history.
            root = Path(repository["root"])
            checkout = sources.origin(root)
            feature_origin = resolver_feature(sources, data, feature, origin)
            origin = digest(encode([checkout, feature_origin]))
        # A bound publication already authenticates the original manifest and envelope.
        verify_comparison(sources, {**target, **recorded}, head, arguments)
        return origin
    verify_comparison(sources, target)
    return None


ORIGIN = "review-origin.json"


def published_entries(path: Path, *, exact_names: bool = False) -> list[str]:
    """Record the round payload without walking disposable verification copies."""
    device = proof_root(path).st_dev
    names = []
    pending = [path]
    while pending:
        folder = pending.pop()
        for actual in folder.iterdir():
            entry = cache_spelling(actual)
            if folder == path and entry.name in ("owner.json", "work", ORIGIN):
                continue
            # Receipts compare the original evidence names supplied by the
            # author. Protocol aliases still identify the reserved entries.
            if exact_names:
                entry = actual
            info = entry.lstat()
            check_volume(entry, info, device)
            if stat.S_ISDIR(info.st_mode):
                checked(entry)
                pending.append(entry)
            else:
                checked(entry, file=True)
            names.append(entry.relative_to(path).as_posix())
    return sorted(names)


def audit_records(folder: Path) -> dict[str, str]:
    """Bind only declared standalone scorecard files, never an incomplete defect result."""
    require(not os.path.lexists(folder / ORIGIN), "unexpected audit binding")
    names = published_entries(folder, exact_names=True)
    require("report.md" in names, "missing audit report")
    records = {}
    for name in names:
        require(
            name == "report.md" or (Path(name).name == name and name.endswith((".log", ".txt"))),
            "unexpected audit file",
        )
        path = folder / name
        checked(path, file=True)
        with path.open("rb") as stream:
            records[name] = hashlib.file_digest(stream, "sha256").hexdigest()
    return records


def result_binding(repo: Repository, path: Path, feature: str | None, proof: ProofLayout) -> JsonObject:
    """Preserve the independently admitted identity files across worktree removal."""
    return {
        "repository": repo.owner_id,
        "feature": feature,
        "directory": identity(checked(path)),
        "result": path.name,
        "records": {name: digest((path / name).read_bytes()) for name in proof if name != ORIGIN},
    }


def bind_result(repo: Repository, request: JsonObject) -> JsonObject:
    fields(request, ("round", "token", "fingerprint"))
    key = request["fingerprint"]
    require(
        valid(FINGERPRINT, key) and valid(ROUND, request["round"]) and valid(DIGEST, request["token"]), "invalid result"
    )
    with lifecycle_lock(repo) as root:
        folder = find_round(root, request["round"])
        owner = round_owner(repo, folder)
        check_round_scope(root, folder, owner)
        require(owner["state"] == "active", "inactive publication")
        expected = proof(owner, "released", receipt(request["token"], "released"))
        require(hmac.compare_digest(owner["proof"]["released"], expected), "invalid ownership")
        path = folder
        require(safe_container(root, path), "missing result")
        require(not os.path.lexists(path / ORIGIN), "result already bound")
        layout: ProofLayout = []
        facts = result_facts(HistorySources(repo), path, layout)
        require(
            facts["feature"] == owner["feature"] and facts["fingerprint"] == key, "conflicting feature or fingerprint"
        )
        with ExitStack() as rollback:
            binding = result_binding(repo, path, owner["feature"], layout)
            binding["payload"] = published_entries(path)
            create_control(path / ORIGIN, encode(binding), rollback)
            rollback.pop_all()
        return {"status": "bound", "fingerprint": key}


def recorded_feature(value: str | None) -> str | None:
    if value is None or valid(FEATURE, value):
        return value
    path = Path(value)
    require(
        valid(FEATURE, path.name) and ".." not in path.parts and path.parts[-3:-1] == (".codexspec", "specs"),
        "invalid recorded feature",
    )
    return path.name


def result_envelope(path: Path, proof: ProofLayout) -> JsonObject:
    proof.extend(RESULT_PROOF)
    checked(path)
    for name in ("maintenance.json", "manifest.json", ORIGIN):
        if checked(path / name, file=True, missing=True):
            proof.append(name)
    proof_entries(path, proof)
    data = read_object(path / "envelope.json")
    fingerprint = data["target"]["fingerprint"]
    require(
        path.parent.name == "rounds"
        and valid(ROUND, path.name)
        and valid(FINGERPRINT, fingerprint)
        and data.get("schema_version") == "3"
        and data.get("mode") == "defect"
        and data.get("verdict") in ("PASS", "FAIL", "INCONCLUSIVE")
        and data["verification"]["status"] in ("complete", "incomplete"),
        "incomplete or conflicting result",
    )
    coverage = data["requirements_coverage"]
    feature = recorded_feature(coverage["feature"])
    if "status" in coverage:
        status = coverage["status"]
        allowed = ("complete", "partial") if feature else ("not_evaluated",)
        require(status in allowed, "conflicting requirements coverage")
        target = data["target"]
        if "manifest.json" in proof:
            target = {**read_object(path / "manifest.json")["target"], **target}
        if "complete_feature" in target or target["selector"] in ("commit", "uncommitted"):
            require(target.get("complete_feature", False) is (status == "complete"), "conflicting review scope")
    return data


def result_facts(sources: HistorySources, path: Path, proof: ProofLayout) -> JsonObject:
    data = result_envelope(path, proof)
    coverage = data["requirements_coverage"]
    fingerprint = data["target"]["fingerprint"]
    if ORIGIN in proof:
        feature = recorded_feature(coverage["feature"])
        binding = read_object(path / ORIGIN)
        origin = digest(encode(binding))
        payload = binding.pop("payload", None)
        check_recorded_device(sources.repo, binding, "changed result origin")
        binding.pop("git_device", None)
        require(binding == result_binding(sources.repo, path, feature, proof), "changed result origin")
        # Partial removal may have reclaimed payload files. Never extend
        # a verified grant to unrecorded material on a retry.
        require(isinstance(payload, list) and set(published_entries(path)) <= set(payload), "unknown evidence")
    else:
        feature, origin = result_feature(sources, coverage["feature"])
    manifest = result_history(sources, data["target"], feature, origin, path, proof)
    if manifest is not None:
        origin = digest(encode([origin, manifest]))
    if not feature and data["verification"]["status"] != "complete":
        return dict(
            kind="result",
            feature=feature,
            fingerprint=fingerprint,
            operation=None,
            reason="incomplete review verification",
        )
    return {
        "kind": "result",
        "origin_identity": origin,
        "feature": feature,
        "fingerprint": fingerprint,
        "operation": "remove-result",
        "reason": "verified result ownership, deletion can require a complete review",
    }


def git_pointer(path: Path, prefix: str = "") -> Path:
    """Interpret a Git pointer relative to its own file, without following it."""
    raw = read_control(path)
    require(raw.startswith(prefix) and len(raw) > len(prefix), "invalid Git pointer")
    value = Path(raw[len(prefix) :])
    if value.is_absolute():
        require(".." not in value.parts, "ambiguous absolute Git pointer")
        return value
    # A canonical relative path can ascend from a checked parent. Crossing
    # a child and then backing out could disguise a redirect at that child.
    require(not value.anchor, "ambiguous relative Git pointer")
    target = Path(os.path.normpath(path.parent / value))
    require(Path(os.path.relpath(target, path.parent)) == value, "ambiguous relative Git pointer")
    return target


class RedirectedGitTreeError(BlockedError):
    """A Git metadata tree is redirected below verified workspace boundaries."""


def check_git_mounts(common: Path, *boundaries: Path, history: bool = False) -> None:
    """An overlay can hide either proof of ownership or a surviving reader."""
    trees = tuple(
        common / name for name in ("worktrees", "refs", "remotes", "branches", "rebase-apply", "rebase-merge")
    )
    if history:
        trees += (common / "logs",)
    points = {common, *trees, *boundaries}
    forbidden = mounts()
    require(
        points.isdisjoint(forbidden)
        and not any(os.path.ismount(path) for path in points)
        and not any(
            (mount.parent == common and mount.is_file()) or any(mount.is_relative_to(tree) for tree in trees)
            for mount in forbidden
            if mount.is_relative_to(common)
        ),
        "unsafe mounted Git metadata",
    )
    # Mount tables do not report redirects. Check the tree on all systems
    # before asking Git for refs. A nested overlay can conceal a private reader.
    device = checked(common).st_dev
    pending = list(trees)
    while pending:
        node = pending.pop()
        try:
            info = node.lstat()
        except FileNotFoundError:
            if node in trees:
                continue
            raise
        if redirected(info):
            raise RedirectedGitTreeError("unsafe or changed Git metadata, redirected tree, inventory incomplete")
        require(info.st_dev == device, "unsafe mounted Git metadata")
        if stat.S_ISDIR(info.st_mode):
            if not forbidden:
                check_volume(node, info, device)
            pending.extend(node.iterdir())
        else:
            require(node not in trees and stat.S_ISREG(info.st_mode), "unsafe nested Git metadata")


def live_origin(repo: Repository, source: Path, *, checks: HistorySources | None = None) -> str:
    """Admit a local source before touching it and bind the approval to the live checkout."""
    entries = [entry for entry in repo.entries if Path(entry["worktree"]) == source]
    if source != repo.common:
        require(len(entries) == 1 and "prunable" not in entries[0] and "bare" not in entries[0], "foreign copy")
    # Ordinary primary and bare sources have no gitfile to validate later.
    # Check their boundaries before any return, including a primary checkout
    # containing the common directory of a linked source.
    marker = source / ".git"
    boundaries = {source}
    if repo.common.is_relative_to(repo.primary):
        boundaries.add(repo.primary)
    if source != repo.common:
        boundaries.add(marker)
        if source != repo.primary:
            boundaries.add(source.parent)
    # Only the common Git tree is shared. Each distinct checkout has its
    # own boundaries, pointer files and registration to verify.
    (checks or HistorySources(repo)).check_common()
    require(
        boundaries.isdisjoint(mounts()) and not any(os.path.ismount(p) for p in boundaries),
        "unsafe mounted Git metadata",
    )
    evidence = [identity(checked(source)), identity(checked(repo.common))]
    if source == repo.common:
        return digest(encode(evidence))

    admin = repo.common
    if marker != repo.common:
        evidence.append(identity(check_proof_file(marker)))
        admin = git_pointer(marker, "gitdir: ")
        if source == repo.primary:
            require(admin == repo.common, "foreign primary")
        else:
            require(admin.parent == repo.common / "worktrees" and admin.name != "..", "foreign registration")
            registration = checked(admin)
            check_volume(admin, registration, repo.common_id[0])
            evidence.append(identity(registration))
            for filename, expected in (("gitdir", marker), ("commondir", repo.common)):
                control = admin / filename
                evidence.append(identity(check_proof_file(control)))
                require(git_pointer(control) == expected, "inconsistent source registration")
    observed = line(
        source, "rev-parse", "--path-format=absolute", "--show-toplevel", "--absolute-git-dir", "--git-common-dir"
    )
    require([Path(value) for value in observed.splitlines()] == [source, admin, repo.common], "foreign checkout")
    return digest(encode(evidence))


def check_enclosing_index(owner: Path, path: Path) -> None:
    """An enclosing checkout can track the directory or a file below it independently."""
    prefix = path.relative_to(owner).as_posix()
    # A staged deletion is absent from ls-files but still present in HEAD.
    flags = "literal" if distinct_case(path.parent, path) else "icase,literal"
    admin = Path(line(owner, "rev-parse", "--absolute-git-dir"))
    check_single_index(admin)
    for query in (
        ("ls-files", "-z"),
        ("diff", "--cached", "--no-renames", "--no-ext-diff", "--no-textconv", "--name-only", "-z"),
    ):
        rows = git(owner, "--no-literal-pathspecs", *query, "--", f":({flags}){prefix}").stdout
        require(not rows, "tracked by enclosing checkout")


UNREADABLE = (OSError, ValueError, KeyError, TypeError, RecursionError, RuntimeError, subprocess.SubprocessError)


class FeatureIntegration:
    """Read the integration branch once per inspection, independently of review versions."""

    def __init__(
        self, sources: HistorySources, inventory: tuple[dict[str, tuple[str, str]], str] | None = None
    ) -> None:
        self.sources = sources
        self.repo = sources.repo
        self.inventory = inventory
        self._default = dependency_reader(self._read_default)
        self._occupied = dependency_reader(self._registered_names)
        self._facts: dict[str, JsonObject] = {}

    def _registered_names(self) -> dict[str, set[str]]:
        """Associate current and original checkout names with their live branches."""
        names: dict[str, set[str]] = {}
        for i, entry in enumerate(self.repo.entries):
            branch = entry.get("branch", "").removeprefix(HEADS)
            names.setdefault(branch, set()).add(branch)
            if i:
                names.setdefault(Path(entry["worktree"]).name.casefold(), set()).add(branch)
        parent = self.repo.common / "worktrees"
        if checked(parent, missing=True):
            for admin in parent.iterdir():
                # Git keeps the original name after a move and can append
                # digits for a collision. Consider each possible original.
                candidate = admin.name.casefold()
                if not valid(FEATURE, candidate):
                    continue
                branch = read_control(admin / "HEAD").removeprefix("ref: " + HEADS)
                names.setdefault(candidate, set()).add(branch)
                while candidate[-1].isdecimal():
                    candidate = candidate[:-1]
                    names.setdefault(candidate, set()).add(branch)
        return names

    def _tip(self, refs: dict[str, tuple[str, str]], ref: str) -> str | None:
        # A dangling symbolic ref can be absent from for-each-ref. A loose
        # alias can also shadow an enumerated packed ref on this volume.
        reference_storage(self.repo.common, ref)
        if ref not in refs:
            require(not os.path.lexists(self.repo.common / ref), "ambiguous branch storage")
            response = git(self.repo.cwd, "symbolic-ref", "--quiet", "--no-recurse", "--", ref, codes=(0, 1))
            require(response.returncode == 1, "dangling symbolic branch")
            return None
        oid, symbolic = refs[ref]
        require(not symbolic, "symbolic branch")
        for other in refs:
            if other != ref and other.casefold() == ref.casefold():
                require(not same_reference(self.repo.common, ref, other), "ambiguous branch spelling")
        verify_direct_tip(self.repo, ref, oid)
        return oid

    def _read_default(self) -> tuple[dict[str, tuple[str, str]], str, str]:
        self.sources.check_common()
        refs, default = self.inventory or references(self.repo)
        require(default and HEADS + default in refs, "unknown local default branch")
        tip = self._tip(refs, HEADS + default)
        if tip is None:
            raise BlockedError("missing local default tip")
        return refs, default, tip

    def facts(self, name: str) -> JsonObject:
        if name not in self._facts:
            try:
                self._facts[name] = self._inspect(name)
            except UNREADABLE as exc:
                self._facts[name] = dict(merged=None, merge_evidence=unavailable_reason(exc))
        return self._facts[name].copy()

    def _identified(self, name: str, tip: str, *, retired: bool = False) -> bool:
        if authored(self.repo, name, tip):
            return True
        # Direct reviews need no workflow documents. A verified workspace
        # ties the branch to its starting commits, which alone prove nothing.
        record = read_record(self.repo, name, self.repo.parent / name)
        if record is None:
            # After branch cleanup only the exact merge assessment survives.
            return retired
        if record.get("status") != "ready" or tip in record["baselines"]:
            return False
        return any(ancestor(self.repo, base, tip) for base in record["baselines"])

    def _inspect(self, name: str) -> JsonObject:
        require(valid(FEATURE, name), "invalid feature name")
        refs, default, base = self._default()
        require(name != default, "protected default branch")
        tip = self._tip(refs, HEADS + name)
        evidence: JsonObject = dict(default=default, default_tip=base, feature=name, tip=tip)
        registered = self._occupied().get(name, set())
        if registered:
            require(tip is not None and registered == {name}, "feature checkout or registration still present")
        assessment = self.repo.equivalence
        if tip is None:
            require(checked(self.repo.parent / name, missing=True) is None, "feature checkout still present")
            if assessment and assessment["feature"] == name:
                # The branch was retired between approved components.
                require(self._identified(name, assessment["tip"], retired=True), "missing merged feature record")
                evidence.update(retired_tip=assessment["tip"], equivalence=assessment["evidence"])
                return dict(merged=True, merge_evidence=evidence)
        else:
            if assessment and (assessment["feature"], assessment["tip"]) == (name, tip):
                # The default tip records context at inspection. Only new
                # feature work invalidates a historical merge assessment.
                evidence.update(default_tip=assessment["default_tip"], equivalence=assessment["evidence"])
                if "recovery" in assessment:
                    evidence["recovery"] = sorted(assessment["recovery"])
            elif tip != base and not ancestor(self.repo, tip, base):
                return dict(merged=False, merge_evidence=evidence)
        # A starting commit alone proves nothing. The feature record can
        # survive on the merged tip even after main reverts the change.
        identified = self._identified(name, tip) if tip else authored(self.repo, name, base)
        require(identified, "no integrated feature record")
        return dict(merged=True, merge_evidence=evidence)


def feature_inventory(
    sources: HistorySources, root: Path, feature: str | None, target: str | None, entries: TreeEntries | None
) -> Iterator[JsonObject]:
    integration = FeatureIntegration(sources)
    features = root / "features"
    try:
        if not safe_container(root, features):
            return
        paths = [features / feature] if feature else list(cache_children(features))
    except UNREADABLE:
        yield protected(features, "features", "unsafe or unreadable feature cache")
        return

    for scope in paths:
        name = scope.name
        label = "features/" + name
        if not valid(FEATURE, name) or (target and label != target):
            continue
        item = protected(scope, label, "feature delivery unverified")
        item.update(kind="feature-cache", feature=name, merged=None)
        evidence = None
        try:
            if not safe_container(root, scope):
                continue
            # The selected directory is the unit of approval. Never use a
            # round's claims or a surviving ledger to infer its eligibility.
            proof_root(scope)
            safe_container(root, scope / "rounds")
            item.update(integration.facts(name))
            if item["merged"] is True:
                item.update(operation="remove-feature-cache", reason="removal can require a fresh review")
            item["bytes"], evidence = tree(
                scope, contents=bool(item["operation"]), private_round=True, feature_cache=True, entries=entries
            )
        except UNREADABLE:
            item.update(operation=None, reason="unsafe or unreadable feature cache")
        yield observation(sources.repo, item, evidence)


def standalone_action(
    sources: HistorySources, path: Path, owner: JsonObject, item: JsonObject, layout: ProofLayout
) -> None:
    state = owner["state"]
    item.update(kind="round", round=owner["round"], state=state, reason=owner.get("reason", state))
    if state == "active":
        return
    if state == "retained":
        item["operation"] = "release-hold"
    elif checked(path / "work", missing=True) or not has_evidence(path):
        item.update(operation="remove-copy", reason="private work only")
    elif "audit" in owner:
        # Partial removal can reclaim logs. The scorecard and every
        # remaining file must still match the verified handoff.
        records = audit_records(path)
        require(records.items() <= owner["audit"].items(), "changed audit evidence")
        layout.extend(OWNER_PROOF)
        layout.append("report.md")
        proof_entries(path, layout)
        item.update(
            kind="result",
            operation="remove-result",
            reason="verified audit handoff",
            fingerprint="sha256:" + digest(encode(owner["audit"])),
        )
    else:
        require(checked(path / ORIGIN, file=True, missing=True), "missing publication proof")
        facts = result_facts(sources, path, layout)
        require(facts["feature"] is None, "conflicting publication owner")
        layout.extend(OWNER_PROOF)
        item.update(facts)


def standalone_inventory(
    sources: HistorySources, root: Path, target: str | None, proof: ProofLayout | None, entries: TreeEntries | None
) -> Iterator[JsonObject]:
    rounds = root / "standalone" / "rounds"
    try:
        if not safe_container(root, rounds):
            return
        paths = list(cache_children(rounds))
    except UNREADABLE:
        yield protected(rounds, "standalone/rounds", "unsafe or unreadable standalone reviews")
        return

    busy = False
    rows = []
    for path in paths:
        label = path.relative_to(root).as_posix()
        item = protected(path, label, "unverified standalone review")
        item["feature"] = None
        evidence = None
        verified_owner = False
        try:
            require(safe_container(root, path), "missing round")
            owner = round_owner(sources.repo, path)
            check_round_scope(root, path, owner)
            verified_owner = True
            busy |= owner["state"] != "released"
            if target and label != target:
                continue
            standalone_action(sources, path, owner, item, proof if proof is not None else [])
            item["bytes"], evidence = tree(path, contents=bool(item["operation"]), private_round=True, entries=entries)
        except UNREADABLE as exc:
            busy |= not verified_owner
            item.update(operation=None, reason=str(exc) if isinstance(exc, BlockedError) else "unverified review")
        if not target or label == target:
            rows.append((item, evidence))
    for item, evidence in rows:
        if busy and item["operation"] == "remove-result":
            item.update(operation=None, reason="active or unknown review use")
        yield observation(sources.repo, item, evidence)


def cache_inventory(
    repo: Repository,
    feature: str | None,
    *,
    target: str | None = None,
    proof: ProofLayout | None = None,
    entries: TreeEntries | None = None,
) -> list[JsonObject]:
    require((proof is None and entries is None) or (target and not proof and not entries), "invalid proof selection")
    root = repo.store()
    if not checked(root, missing=True):
        return []
    sources = HistorySources(repo)
    rows: list[JsonObject] = []
    if not target or target.startswith("features/"):
        rows.extend(feature_inventory(sources, root, feature, target, entries))
    if not feature and (not target or target.startswith("standalone/rounds/")):
        rows.extend(standalone_inventory(sources, root, target, proof, entries))
    return rows


def verify_selection(items: list[JsonObject], request: JsonObject) -> JsonObject:
    matches = [item for item in items if item["id"] == request["id"]]
    require(len(matches) == 1, "target changed or absent")
    item = matches[0]
    require(
        item.get("operation") == request["operation"] and item.get("snapshot") == request["snapshot"],
        "observation changed, reinspect",
    )
    return item


def prune_scope(root: Path, path: Path) -> JsonObject | None:
    """Only release empty, recognized directories below a selected scope."""
    scope = root / "standalone"
    # Only ancestors of the removed item can have become empty. A sibling
    # may be unavailable and has no bearing on this operation's outcome.
    for folder in dict.fromkeys((path.parent, scope)):
        try:
            if safe_container(root, folder) and not any(folder.iterdir()):
                folder.rmdir()
        except UNREADABLE as exc:
            # The selected removal was already verified. Report the
            # optional cleanup separately, without acting on more parents.
            reason = str(exc) if isinstance(exc, BlockedError) else type(exc).__name__
            return {"path": str(folder), "reason": reason}
    return None


def apply_cache(repo: Repository, request: JsonObject) -> JsonObject:
    root = repo.store()
    require(checked(root, missing=True), "cache absent")
    with locked(root / "cleanup.lock"):
        current = Repository(equivalence=repo.equivalence)
        require(current.owner_id == repo.owner_id and current.store() == root, "changed cache location or repository")
        layout: ProofLayout = []
        entries: TreeEntries = {}
        rows = cache_inventory(current, None, target=request["id"], proof=layout, entries=entries)
        item = verify_selection(rows, request)
        path = Path(item["path"])
        verify_entries(path, entries)
        operation = item["operation"]
        if operation == "remove-feature-cache":
            # Git writers can change the feature during the payload read.
            fresh = Repository(equivalence=repo.equivalence)
            require(fresh.owner_id == current.owner_id and fresh.store() == root, "changed cache repository")
            facts = FeatureIntegration(HistorySources(fresh)).facts(item["feature"])
            require(
                facts["merged"] is True
                and merge_identity(facts["merge_evidence"]) == merge_identity(item["merge_evidence"]),
                "changed delivery",
            )
            require(safe_container(root, path), "missing feature cache")
            return remove_tree(path, item["bytes"], proof_paths=[], entries=entries)

        require(request.get("dependencies_clear") is True, "unresolved dependencies")
        if operation == "remove-result":
            require(request.get("delete_result") == item["fingerprint"], "explicit result approval required")
            result = remove_tree(path, item["bytes"], proof_paths=layout, entries=entries)
        else:
            owner = round_owner(current, path)
            if operation == "release-hold":
                require(request.get("release_hold") == owner["round"], "explicit hold release required")
            result = release(path, item["bytes"], owner, entries)
        if warning := prune_scope(root, path):
            result["prune_warning"] = warning
        return result


def delivery_assessment(request: JsonObject, name: str | None) -> JsonObject | None:
    """Accept verified merge evidence or explicit user confirmation for one feature revision."""
    if "equivalence" not in request:
        return None
    decision = request["equivalence"]
    require(
        isinstance(decision, dict)
        and decision.keys() - {"recovery"} == {"feature", "tip", "default_tip", "evidence"}
        and valid(FEATURE, name)
        and name == decision["feature"]
        and valid(OID, decision["tip"])
        and valid(OID, decision["default_tip"])
        and isinstance(decision["evidence"], str)
        and decision["evidence"].strip(),
        "invalid equivalence assessment",
    )
    if "recovery" in decision:
        commits = decision["recovery"]
        require(
            isinstance(commits, list)
            and commits
            and all(valid(OID, oid) for oid in commits)
            and len(set(commits)) == len(commits),
            "invalid recovery equivalence",
        )
    return decision


def inspect(repo: Repository, request: JsonObject) -> JsonObject:
    """Observe only the requested repository resources without creating state."""
    fields(request, ("scope",), ("feature", "equivalence"))
    feature = feature_arg(request)
    repo.equivalence = delivery_assessment(request, feature)
    scope = request["scope"]
    require(scope in ("all", "cache", "branches"), "invalid scope")
    response: JsonObject = {"status": "inspected", "repository": repo.key}
    if scope in ("all", "cache"):
        response["cache"] = cache_inventory(repo, feature)
    if scope in ("all", "branches"):
        response["branches"] = branch_inventory(repo, feature)
    return response


def apply(repo: Repository, request: JsonObject) -> JsonObject:
    """Revalidate and execute one selected local operation with its own approvals."""
    operation = request.get("operation")
    if not isinstance(operation, str):
        raise BlockedError("invalid request")
    options = {
        "remove-result": ("delete_result",),
        "release-hold": ("release_hold",),
        "remove-feature-cache": ("equivalence",),
        "remove-worktree": ("equivalence", "disposable", "dependency_evidence"),
        "remove-registration": ("equivalence", "dependency_evidence"),
        "remove-record": ("equivalence", "dependency_evidence"),
        "remove-branch": ("equivalence", "dependency_evidence"),
    }
    fields(
        request,
        ("operation", "id", "snapshot", "authorized"),
        ("dependencies_clear", *options.get(operation, ())),
    )
    require(request["authorized"] is True, "authorization required")
    name = request["id"]
    require(isinstance(name, str) and valid(DIGEST, request["snapshot"]), "invalid selection")
    if operation == "remove-feature-cache":
        prefix = "features/"
        require(name.startswith(prefix), "invalid feature cache")
        name = name.removeprefix(prefix)
        require(valid(FEATURE, name), "invalid feature cache")
    repo.equivalence = delivery_assessment(request, name)
    if operation in ("remove-copy", "remove-result", "remove-feature-cache", "release-hold"):
        return apply_cache(repo, request)
    if operation in ("remove-worktree", "remove-registration", "remove-branch", "remove-record"):
        require(request.get("dependencies_clear") is True, "unresolved dependencies")
        return apply_branch(repo, request)
    raise BlockedError("invalid operation")


HEADS = "refs/heads/"
REMOTES = "refs/remotes/"


def reference_storage(admin: Path, ref: str) -> str:
    """Bind approval to the loose ref, packed store, reflog and their real parents."""
    require(ref.startswith((HEADS, REMOTES)) and ".." not in ref.split("/"), "unsafe reference")
    require(not os.path.lexists(admin / "reftable"), "unsupported reference storage")
    paths = [admin / ref, admin / "logs" / ref, admin / "packed-refs"]
    evidence = []
    boundaries = mounts()
    visited: set[Path] = set()
    for leaf in paths:
        for part in [admin, *(p for p in reversed(leaf.parents) if p != admin and p.is_relative_to(admin)), leaf]:
            if part in visited:
                continue
            visited.add(part)
            info = checked(admin) if part == admin else checked(part, file=part == leaf, missing=True)
            if info is None:
                continue
            require(part not in boundaries and not os.path.ismount(part), "unsafe mounted reference storage")
            evidence.append((str(part.relative_to(admin)), identity(info), info.st_ctime_ns if part == leaf else None))
        require(not os.path.lexists(leaf.with_name(leaf.name + ".lock")), "busy reference storage")
    return digest(encode(evidence))


def ref_rows(cwd: Path, *, git_dir: bool = False) -> Iterator[tuple[str, str, str, str]]:
    """Read the current Git view. Each caller decides which rows need validation."""
    prefix = ("--git-dir=.",) if git_dir else ()
    result = git(cwd, *prefix, "for-each-ref", "--format=%(refname)%00%(objectname)%00%(symref)%00%(upstream)")
    for row in result.stdout.splitlines():
        name, tip, symbolic, upstream = os.fsdecode(row).split("\0")
        yield name, tip, symbolic, upstream


def recorded_history(paths: Iterable[Path]) -> set[str]:
    """Read both sides of reflog entries and every checkout-only recovery pointer."""
    history = set()
    for path in paths:
        if not checked(path, file=True, missing=True):
            continue
        with path.open("rb") as stream:
            for row in stream:
                if path.name == "FETCH_HEAD":
                    values = [row.partition(b"\t")[0]]
                elif path.name == "ORIG_HEAD" and path.parent.name != "logs":
                    values = [row.rstrip(b"\r\n")]
                else:
                    parts = row.split(b" ", 2)
                    require(len(parts) == 3, "unverified history in reflog")
                    values = parts[:2]
                for value in values:
                    oid = os.fsdecode(value)
                    require(valid(OID, oid), "unverified history pointer")
                    if oid.strip("0"):
                        history.add(oid)
    return history


def recovery_commits(common: Path, paths: Iterable[Path], refs: dict[str, tuple[str, str]]) -> list[str]:
    """The current tip is checked separately. Protect earlier commits outside all direct tips."""
    history = recorded_history(paths)
    if not history:
        return []
    # The selected tip itself is covered by the delivery check.
    # Private refs and other logs are not durable evidence of preservation.
    tips = {
        oid for name, (oid, target) in refs.items() if not target and name.startswith((HEADS, REMOTES, "refs/tags/"))
    }
    require(all(valid(OID, oid) for oid in tips), "unverified history refs")
    history -= tips
    if not history:
        return []
    # Supply only validated object IDs on stdin. Even long logs need one walk.
    revisions = [oid + "^{commit}" for oid in sorted(history)] + ["^" + oid for oid in sorted(tips)]
    try:
        missing = line(common, "--git-dir=.", "rev-list", "--stdin", revisions=revisions).splitlines()
    except BlockedError as exc:
        raise BlockedError("history unavailable, preserve the recovery records") from exc
    require(all(valid(OID, oid) for oid in missing), "unverified recovery history")
    return sorted(missing)


def references(repo: Repository) -> tuple[dict[str, tuple[str, str]], str]:
    refs = {}
    for name, tip, symbolic, _ in ref_rows(repo.cwd):
        require(valid(OID, tip), "invalid ref")
        refs[name] = (tip, symbolic)
    names = line(repo.cwd, "remote").splitlines()
    remote = "origin" if "origin" in names else names[0] if names else None
    if remote:
        prefix = REMOTES + remote + "/"
        # for-each-ref omits a symbolic HEAD when its tracking ref was pruned.
        # Follow the entire symbolic chain, including a missing terminal ref.
        # A cycle or an invalid chain is a Git error, never a fallback to main.
        target = line(repo.cwd, "symbolic-ref", "--quiet", prefix + "HEAD", codes=(0, 1))
        if target:
            return refs, target.removeprefix(prefix) if target.startswith(prefix) else ""
    for name in ("main", "master"):
        if HEADS + name in refs:
            return refs, name
    return refs, line(repo.cwd, "config", "--get", "init.defaultBranch", codes=(0, 1))


def verify_direct_tip(repo: Repository, ref: str, expected: str) -> None:
    """A differently spelled loose file can shadow an enumerated packed ref."""
    direct = git(repo.cwd, "symbolic-ref", "--quiet", "--no-recurse", "--", ref, codes=(0, 1))
    require(direct.returncode == 1, "unexpected symbolic branch")
    actual = line(repo.cwd, "show-ref", "--verify", "--hash", "--", ref)
    require(actual == expected, "branch lookup conflicts with inventory")


def ancestor(repo: Repository, tip: str, default: str) -> bool:
    return git(repo.cwd, "merge-base", "--is-ancestor", tip, default, codes=(0, 1)).returncode == 0


def authored(repo: Repository, name: str, tip: str) -> bool:
    base = ".codexspec/specs/" + name + "/"
    entries = git(
        repo.cwd, "ls-tree", "--full-tree", "-z", tip, "--", base + "requirements.md", base + "spec.md"
    ).stdout
    return any(row.startswith((b"100644 blob ", b"100755 blob ")) for row in entries.split(b"\0"))


def read_record(repo: Repository, name: str, path: Path) -> JsonObject | None:
    record = repo.records / (name + ".json")
    require(record not in mounts(), "unsafe mounted workspace record")
    if not checked(record, file=True, missing=True):
        return None
    data = read_object(record)
    known = {"branch", "workspace", "baselines", "status", "warnings", "diagnostic", "merge_hook"}
    require(data.keys() <= known, "unrecognized workspace metadata")
    bases = data.get("baselines")
    warnings = data.get("warnings", [])
    require(
        isinstance(warnings, list)
        and all(isinstance(warning, str) for warning in warnings)
        and isinstance(data.get("diagnostic", ""), str)
        and isinstance(data.get("merge_hook", False), bool)
        and data.get("branch") == name
        and data.get("workspace") == str(path)
        and isinstance(bases, list)
        and 1 <= len(bases) <= 2
        and all(valid(OID, value) for value in bases),
        "workspace identity mismatch",
    )
    return data


def read_control(path: Path) -> str:
    checked(path, file=True)
    return path.read_text(encoding="utf-8").removesuffix("\n")


def registration_index(common: Path) -> dict[Path, list[Path]]:
    """Keep all matches, including ambiguous pointers and missing worktrees."""
    parent = common / "worktrees"
    checked(parent)
    addresses: dict[Path, list[Path]] = {}
    for admin in parent.iterdir():
        checked(admin)
        marker = admin / "gitdir"
        if checked(marker, file=True, missing=True):
            addresses.setdefault(git_pointer(marker), []).append(admin)
    return addresses


def operation_branches(admin: Path) -> Iterator[str]:
    """Identify a pending operation's original branch in its own checkout."""
    for relative in ("rebase-merge/head-name", "rebase-apply/head-name", "BISECT_START"):
        marker = admin / relative
        if checked(marker, file=True, missing=True):
            value = read_control(marker)
            yield value if value.startswith("refs/") else HEADS + value


def administration(
    repo: Repository, path: Path, branch: str, exists: bool, readers: "GitReaders", detached_tip: str | None = None
) -> Path:
    # Only discovery is shared. Check the selected registration and its reciprocal pointer.
    found = readers.registrations().get(path / ".git", [])
    require(len(found) == 1, "ambiguous Git registration")
    (admin,) = found
    require(git_pointer(admin / "commondir") == repo.common, "wrong common Git directory")
    if detached_tip is not None:
        require(
            exists and valid(OID, detached_tip) and list(operation_branches(admin)) == [branch],
            "unverified detached checkout",
        )
    require(read_control(admin / "HEAD") == (detached_tip or "ref: " + branch), "wrong registered branch")
    if exists:
        require({path, path / ".git"}.isdisjoint(mounts()), "unsafe mounted Git pointer")
        require(git_pointer(path / ".git", "gitdir: ") == admin, "wrong Git pointer")
        require(
            Path(line(path, "rev-parse", "--show-toplevel")) == path
            and Path(line(path, "rev-parse", "--path-format=absolute", "--git-common-dir")) == repo.common,
            "checkout mismatch",
        )
        if detached_tip is not None:
            require(line(path, "rev-parse", "--verify", "HEAD^{commit}") == detached_tip, "checkout tip mismatch")
        else:
            require(line(path, "symbolic-ref", "HEAD") == branch, "checkout mismatch")
    return admin


def check_checkout_use(admin: Path, path: Path | None) -> None:
    """Check removal-only restrictions separately from safe index discovery."""
    checked(admin / "index", file=True)
    operations = {
        "locked",
        "MERGE_HEAD",
        "CHERRY_PICK_HEAD",
        "REVERT_HEAD",
        "REBASE_HEAD",
        "BISECT_START",
        "rebase-merge",
        "rebase-apply",
        "sequencer",
        "MERGE_AUTOSTASH",
        "modules",
    }
    require(
        not any(p.name in operations or p.name.endswith(".lock") for p in admin.iterdir()),
        "Git operation pending, locked or submodule present",
    )
    if path is not None:
        for owner in path.parents:
            if os.path.lexists(owner / ".git"):
                check_enclosing_index(owner, path)


def check_single_index(admin: Path) -> None:
    # Reading the index can update a shared index timestamp even when
    # optional locks are disabled. This applies to stale registrations too.
    for path in admin.iterdir():
        require(not path.name.startswith("sharedindex."), "possible split index, inspection unsafe")
        require(not path.name.endswith(".lock"), "active Git lock, inspection unsafe")


WORKTREE_RECOVERY_PATHS = ("logs/HEAD", "logs/ORIG_HEAD", "ORIG_HEAD", "FETCH_HEAD")


def registration_evidence(admin: Path, tip: str, entries: TreeEntries | None) -> tuple[int, str]:
    """Git removes the entire private directory, including any private refs."""
    files: set[str] = set()
    evidence = tree(admin, contents=True, files=files, entries=entries)
    disposable = {"HEAD", "COMMIT_EDITMSG", "commondir", "gitdir", "index", *WORKTREE_RECOVERY_PATHS}
    if "AUTO_MERGE" in files:
        # A completed rebase can leave the last merge tree. Only discard
        # a pointer to the exact tree already retained by the current tip.
        expected = line(admin, "--git-dir=.", "rev-parse", "--verify", tip + "^{tree}")
        require(read_control(admin / "AUTO_MERGE") == expected, "unverified worktree merge tree")
        disposable.add("AUTO_MERGE")
    for name in files:
        require(name in disposable, "unrecognized worktree metadata or private ref")
        checked(admin / name, file=True)
    require(not any(name != "HEAD" for name, _ in root_symbols(admin)), "private symbolic reference")
    return evidence


def index_entries(repo: Repository, admin: Path) -> tuple[dict[str, tuple[str, str]], set[str], set[str]]:
    entries = {}
    unmerged: set[str] = set()
    submodules: set[str] = set()
    staged = git(repo.cwd, "--git-dir=" + str(admin), "ls-files", "--stage", "--full-name", "-z")
    for row in staged.stdout.split(b"\0"):
        if row:
            header, raw = row.split(b"\t", 1)
            mode, oid, stage = header.decode("ascii").split()
            name = os.fsdecode(raw)
            if mode == "160000":
                submodules.add(name)
            else:
                require(mode in ("100644", "100755", "120000"), "unsupported index mode")
            if stage == "0":
                entries[name] = (mode, oid)
            else:
                # A conflict can have several versions and no stage-zero entry.
                unmerged.add(name)
    return entries, unmerged, submodules


def crlf_checkouts(path: Path, paths: list[str]) -> set[str]:
    """Only permit Git's text checkout conversion, never infer it from layout alone."""
    rows = git(path, "ls-files", "--eol", "-z", "--", *paths).stdout.split(b"\0")
    if not any(row.startswith(b"i/lf ") and b"w/crlf" in row.partition(b"\t")[0] for row in rows):
        return set()
    autocrlf = line(path, "config", "--get", "core.autocrlf", codes=(0, 1)).lower()
    enabled = autocrlf in {"true", "yes", "on", "1"}
    eol = line(path, "config", "--get", "core.eol", codes=(0, 1)).lower()
    text_crlf = autocrlf != "input" and (eol == "crlf" or (eol in ("", "native") and os.name == "nt"))
    allowed = set()
    for row in rows:
        if row:
            header, raw = row.split(b"\t", 1)
            index, work, attrs = header.split(maxsplit=2)
            policy = attrs.removeprefix(b"attr/").split()
            if (
                index == b"i/lf"
                and work == b"w/crlf"
                and b"-text" not in policy
                and b"eol=lf" not in policy
                and (
                    enabled
                    or b"eol=crlf" in policy
                    or (text_crlf and any(p in (b"text", b"text=auto") for p in policy))
                )
            ):
                allowed.add(os.fsdecode(raw))
    return allowed


def tracked_content(path: Path, mode: str, oid: str, crlf: bool, plain_links: bool) -> bool:
    """Compare raw bytes including assume-unchanged and skip-worktree entries. Never run filters."""
    info = path.lstat()
    algorithm = "sha1" if len(oid) == 40 else "sha256"
    checksum = hashlib.new(algorithm)
    if stat.S_ISLNK(info.st_mode):
        target = os.fsencode(os.readlink(path))
        checksum.update(f"blob {len(target)}\0".encode() + target)
        return mode == "120000" and not plain_links and checksum.hexdigest() == oid
    if not stat.S_ISREG(info.st_mode) or redirected(info):
        return False
    if mode == "120000":
        if not plain_links:
            return False
        crlf = False  # The file holds the literal target, never converted text.
    if os.name != "nt" and bool(info.st_mode & stat.S_IXUSR) != (mode == "100755"):
        return False
    if crlf:
        data = path.read_bytes().replace(b"\r\n", b"\n")
        checksum.update(f"blob {len(data)}\0".encode() + data)
        return checksum.hexdigest() == oid
    checksum.update(f"blob {info.st_size}\0".encode())
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            checksum.update(chunk)
    return checksum.hexdigest() == oid


def file_changes(
    repo: Repository, admin: Path, path: Path, tip: str, actual: set[str] | None, nested: list[str]
) -> dict[str, list[str]]:
    checked(admin / "index", file=True)
    check_single_index(admin)
    index, unmerged, submodules = index_entries(repo, admin)
    committed = {}
    for entry in git(repo.cwd, "ls-tree", "--full-tree", "-rz", tip).stdout.split(b"\0"):
        if entry:
            header, raw = entry.split(b"\t", 1)
            mode, kind, oid = header.decode("ascii").split()
            name = os.fsdecode(raw)
            if kind == "commit" and mode == "160000":
                submodules.add(name)
            else:
                require(kind == "blob", "unsupported tree entry")
            committed[name] = (mode, oid)
    staged = sorted(
        name for name in (index.keys() | committed.keys()) - unmerged if index.get(name) != committed.get(name)
    )
    changes = {"staged": staged}
    if unmerged:
        changes["unmerged"] = sorted(unmerged)
    if submodules:
        changes["submodules"] = sorted(submodules)
    if actual is None:
        return changes
    # With nested repositories, constrain both working-tree queries to the
    # files already observed outside those boundaries. An empty pathspec
    # would ask Git to scan the entire checkout.
    roots = {directory_id(path / root) for root in nested}

    def inside_repository(name: str) -> bool:
        # Resolve aliases from the outside in. Never inspect a child of a root.
        parent = path
        for part in Path(name).parts[:-1]:
            parent /= part
            try:
                info = parent.lstat()
            except FileNotFoundError:
                break
            if not stat.S_ISDIR(info.st_mode) or redirected(info):
                break
            if (info.st_dev, info.st_ino) in roots:
                return True
        return False

    paths = sorted(actual - {".git"}) if roots else []
    scan = not roots or bool(paths)
    crlf = crlf_checkouts(path, paths) if scan else set()
    plain_links = any(mode == "120000" for mode, _ in index.values()) and (
        line(path, "config", "--bool", "--get", "core.symlinks", codes=(0, 1)) == "false"
    )
    unstaged = []
    for name, (mode, oid) in index.items():
        if roots and name not in actual and inside_repository(name):
            continue  # Opaque descendants are neither inspected nor known to be missing.
        if mode == "160000":
            # A gitlink represents a directory. Never use it as a blob or descend with Git.
            if name in actual:
                unstaged.append(name)
        elif name not in actual or not tracked_content(path / name, mode, oid, name in crlf, plain_links):
            unstaged.append(name)
    ignored = (
        git(path, "ls-files", "--others", "--ignored", "--exclude-standard", "-z", "--", *paths).stdout if scan else b""
    )
    ignored_files = {os.fsdecode(name) for name in ignored.split(b"\0") if name}
    unknown = actual - index.keys() - unmerged - ignored_files - {".git"}
    return {**changes, "unstaged": sorted(unstaged), "untracked": sorted(unknown), "ignored": sorted(ignored_files)}


def registrations_using(
    repo: Repository, path: Path, branch: str, readers: "GitReaders"
) -> tuple[list[dict[str, str]], bool]:
    entries = []
    nested = False
    for i, entry in enumerate(repo.entries):
        location = Path(entry["worktree"])
        if location == path or entry.get("branch") == branch:
            expected = None if "detached" in entry else branch
            require(i and location == path and entry.get("branch") == expected, "protected or conflicting checkout")
            entries.append(entry)
        else:
            if location not in readers.locations:
                readers.locations[location] = dependency_reader(location.resolve)
            if readers.locations[location]().is_relative_to(path):
                nested = True
    require(len(entries) <= 1, "ambiguous registrations")
    return entries, nested


def git_admins(common: Path) -> Iterator[Path]:
    """Include the primary Git directory even when it has no checkout."""
    checked(common)
    yield common
    parent = common / "worktrees"
    if checked(parent, missing=True):
        for admin in parent.iterdir():
            checked(admin)
            require(git_pointer(admin / "commondir") == common, "unexpected common Git directory")
            yield admin


def same_reference(common: Path, ref: str, target: str) -> bool:
    """Names identify packed refs. Loose refs can also share a filesystem identity."""
    if ref == target:
        return True
    # Git can resolve an alternate spelling of the directory itself on
    # case-insensitive storage. The file identity still decides equivalence.
    if target[:5].casefold() != "refs/":
        return False
    current = checked(common / ref, file=True, missing=True)
    if not current:
        return False
    other = checked(common / target, file=True, missing=True)
    return other is not None and os.path.samestat(current, other)


def root_symbols(admin: Path, *, immediate: bool = False) -> Iterator[tuple[str, str]]:
    """Older Git omits one-level refs such as ORIG_HEAD from for-each-ref."""
    checked(admin / "HEAD", file=True)
    for path in admin.iterdir():
        info = path.lstat()
        require(not redirected(info), "unsafe redirected Git metadata")
        if not stat.S_ISREG(info.st_mode):
            continue
        # Root filenames need not follow a particular case or suffix. Leave
        # resolution (including chains and worktree-specific refs) to Git.
        checked(path, file=True)
        with path.open("rb") as stream:
            if stream.read(4) != b"ref:":
                continue
        flags = ("--no-recurse",) if immediate else ()
        target = line(admin, "--git-dir=.", "symbolic-ref", "--quiet", *flags, "--", path.name)
        yield path.name, target


DirectoryId = tuple[int, int]


def directory_id(path: Path) -> DirectoryId:
    info = checked(path)
    return info.st_dev, info.st_ino


class GitInputs:
    """Record literal dependencies and leave complex Git semantics to the caller."""

    def __init__(self) -> None:
        self.direct: set[str] = set()
        self.addresses: set[Path] = set()
        self.questions: set[str] = set()
        self.rewritten: set[str] = set()

    def mapping(self, kind: str, mapping: str, *, local: bool = True) -> None:
        value = mapping.removeprefix("+")
        if kind == "fetch" and re.fullmatch(r"refs/heads/\*:refs/remotes/[^*]+/\*", value):
            return
        source, _, target = value.partition(":")
        if not source or re.search(r"[\^~*]|@\{", source):
            self.questions.add(f"{kind} expression")
        elif local:
            self.direct.add(source)
        if kind == "fetch" and target and not target.startswith(REMOTES):
            self.questions.add("fetch mapping")

    def configure(
        self, checkout: Path, config: dict[str, list[str]], remotes: dict[str, list[str]], local: set[Path]
    ) -> None:
        # Git expands both fetch and push addresses of a named remote.
        # Leave anonymous addresses, overrides and mapping ambiguities visible.
        def address(value: str) -> bool:
            try:
                path = transport_path(value)
            except ValueError:
                self.questions.add("complex Git address")
                return False
            if path is None:
                return False
            resolved = local_address(checkout, path)
            self.addresses.add(resolved)
            if resolved not in local:
                self.questions.add("local Git address")
            return resolved in local

        here = {"."}
        for name, urls in remotes.items():
            if not urls:
                self.questions.add("unresolved Git address")
                continue
            if address(urls[0]):
                here.add(name)
            for value in urls[1:]:
                address(value)

        # Bind all matching candidates. Leave precedence and actual use to Git.
        def rewrites(suffix: str) -> list[tuple[str, str]]:
            return [
                (prefix, key[4 : -len(suffix)])
                for key, values in config.items()
                if key.startswith("url.") and key.endswith(suffix)
                for prefix in values
            ]

        fetch_rewrites = rewrites(".insteadof")
        push_rewrites = fetch_rewrites + rewrites(".pushinsteadof")
        for key, values in config.items():
            if key.endswith((".remote", ".pushremote")) or key == "remote.pushdefault":
                rules = fetch_rewrites if key.endswith(".remote") else push_rewrites
                for value in values:
                    if value != "." and value not in remotes:
                        candidates = [base + value[len(prefix) :] for prefix, base in rules if value.startswith(prefix)]
                        if candidates:
                            self.rewritten.update(candidates)
                        elif address(value):
                            here.add(value)
                        self.questions.add("anonymous Git address")
        for key, values in config.items():
            prefix, _, kind = key.rpartition(".")
            if prefix.startswith("remote.") and kind in {"fetch", "push"}:
                for mapping in values:
                    self.mapping(kind, mapping, local=kind == "push" or prefix.removeprefix("remote.") in here)
            elif prefix.startswith("branch.") and kind == "merge":
                remote = config.get(prefix + ".remote", [])
                if any(name in here for name in remote):
                    self.direct.update(values)
                elif len(values) > 1 or len(remote) != 1:
                    self.questions.add("additional merge inputs")


def local_address(checkout: Path, path: Path) -> Path:
    absolute = checkout / path
    normalized = Path(os.path.normpath(absolute))
    if ".." in absolute.parts:
        require(absolute.resolve() == normalized.resolve(), "ambiguous local Git address")
    return normalized


def address_state(path: Path) -> list[object]:
    """A local address can change its Git pointer without any config edit."""
    state: list[object] = [str(path)]
    for entry in (path, path / ".git"):
        try:
            info = entry.lstat()
        except FileNotFoundError:
            break
        if stat.S_ISDIR(info.st_mode):
            state.append(identity(checked(entry)))
        else:
            state.append(content_digest(entry, check_proof_file(entry)).hex())
            break
    return state


def remote_files(common: Path) -> list[tuple[str, str]]:
    """Bind file-based definitions without recreating Git's precedence rules."""
    result = []
    for name in ("remotes", "branches"):
        folder = common / name
        pending = [folder] if checked(folder, missing=True) else []
        while pending:
            for path in sorted(pending.pop().iterdir()):
                if stat.S_ISDIR(path.lstat().st_mode):
                    checked(path)
                    pending.append(path)
                else:
                    check_proof_file(path)
                    result.append((path.relative_to(common).as_posix(), digest(path.read_bytes())))
    return result


class GitReader(NamedTuple):
    checkout: Path
    inputs: GitInputs
    targets: set[str]
    names: set[str]
    fingerprint: str


def configured_inputs(admin: Path, checkout: Path, local: set[Path], files: list[tuple[str, str]]) -> GitReader:
    """Read effective configuration once per checkout. Never expose addresses in the response."""
    roots = dict(root_symbols(admin, immediate=True))
    rows = list(ref_rows(admin, git_dir=True))
    targets = set(roots.values())
    for root, target in roots.items():
        if not target.startswith(HEADS):
            targets.add(line(admin, "--git-dir=.", "symbolic-ref", "--quiet", "--", root))
    for name, _, symbolic, upstream in rows:
        if symbolic:
            targets.update((symbolic, line(admin, "--git-dir=.", "symbolic-ref", "--no-recurse", "--", name)))
        if upstream:
            targets.add(upstream)

    result = git(
        admin,
        "--git-dir=.",
        "config",
        "--includes",
        "-z",
        "--get-regexp",
        r"^(branch\..*\.(remote|merge|pushremote)|remote\..*|url\..*\.(push)?insteadof|push\.default)$",
        codes=(0, 1),
    )
    config: dict[str, list[str]] = {}
    for row in result.stdout.split(b"\0"):
        if row:
            key, _, value = os.fsdecode(row).partition("\n")
            config.setdefault(key, []).append(value)
    remotes: dict[str, list[str]] = {}
    for key in config:
        prefix = key.rpartition(".")[0]
        if not prefix.startswith("remote."):
            continue
        remote = prefix.removeprefix("remote.")
        if remote in remotes:
            continue
        remotes[remote] = []
        if not remote or any(c in remote for c in ":@\r\n"):
            continue
        if prefix + ".url" not in config:
            remotes[remote].append(line(admin, "--git-dir=.", "ls-remote", "--get-url", "--", remote))
            remotes[remote].extend(config.get(prefix + ".pushurl", []))
            continue
        for flags in ((), ("--push",)):
            effective = line(admin, "--git-dir=.", "remote", "get-url", *flags, "--all", "--", remote)
            remotes[remote].extend(effective.split("\n"))

    inputs = GitInputs()
    inputs.configure(checkout, config, remotes, local)
    if files:
        inputs.questions.add("file-based remote configuration")
    fingerprint = ""
    if inputs.questions:
        # A switch and switch back can change @{-1} without changing a single tip.
        log = admin / "logs/HEAD"
        history = ""
        if checked(log, file=True, missing=True):
            with log.open("rb") as stream:
                history = hashlib.file_digest(stream, "sha256").hexdigest()
        # Resolve legacy definitions offline, in this reader's config.
        urls = {line(admin, "--git-dir=.", "ls-remote", "--get-url", "--", name.split("/", 1)[1]) for name, _ in files}
        paths = inputs.addresses - local
        for url in urls | inputs.rewritten:
            if (transport := transport_path(url)) is not None:
                paths.add(local_address(checkout, transport))
        # Git also tries the sibling with a .git suffix for local transports.
        candidates = paths | {Path(str(path) + ".git") for path in paths}
        addresses = [address_state(path) for path in sorted(candidates)]
        fingerprint = digest(
            encode([directory_id(admin), digest(result.stdout), remotes, files, rows, roots, history, addresses])
        )
    return GitReader(checkout, inputs, targets, {row[0] for row in rows}, fingerprint)


def unavailable_reason(exc: BaseException) -> str:
    return str(exc) if isinstance(exc, BlockedError) else "unsafe or unreadable state"


_T = TypeVar("_T")


def dependency_reader(read: Callable[[], _T]) -> Callable[[], _T]:
    """Keep an observation or its failure for one read-only inventory only."""
    failure: str | None = None

    @cache
    def get() -> _T:
        nonlocal failure
        if failure is not None:
            raise BlockedError(failure)
        try:
            return read()
        except UNREADABLE as exc:
            failure = unavailable_reason(exc)
            raise

    return get


class GitReaders:
    """Observe each verified Git directory once per inventory and again on approval."""

    def __init__(self, common: Path, cwd: Path, primary: Path | None = None):
        self.common = common
        self.cwd = cwd
        self.primary = primary
        self.readers = dependency_reader(self._readers)
        self.operations = dependency_reader(lambda: tuple(operation_users(common)))
        self.registrations = dependency_reader(partial(registration_index, common))
        self.locations: dict[Path, Callable[[], Path]] = {}

    def _readers(self) -> dict[Path, Callable[[], GitReader]]:
        primary = self.primary or Path(registrations(self.cwd)[0]["worktree"])
        directories = {self.common: primary}
        if checked(self.common / "worktrees", missing=True):
            for marker, admins in self.registrations().items():
                directories.update((admin, marker.parent) for admin in admins)
        require(set(directories) == set(git_admins(self.common)), "unverified Git registration")
        local = set(directories) | set(directories.values()) | {path / ".git" for path in directories.values()}
        files = remote_files(self.common)
        return {
            admin: dependency_reader(partial(configured_inputs, admin, checkout, local, files))
            for admin, checkout in sorted(directories.items())
        }

    def _check_branch(self, reader: GitReader, branch: str, reason: str) -> None:
        for name in reader.names:
            if name != branch and (not name.isascii() or name.lower() == branch.lower()):
                require(not same_reference(self.common, branch, name), reason)
                require(not same_reference(self.common / "logs", branch, name), reason)
        for target in reader.targets:
            require(not same_reference(self.common, branch, target), reason)
        for source in reader.inputs.direct:
            for name in (branch, branch.removeprefix("refs/"), branch.removeprefix(HEADS)):
                if source.casefold() == name.casefold():
                    target = branch.removesuffix(name) + source
                    require(not same_reference(self.common, branch, target), reason + ": configured source")

    @staticmethod
    def _check_registration(reader: GitReader, removed: Path, path: Path) -> None:
        for target in reader.targets | reader.inputs.direct:
            prefix, _, rest = target.removeprefix("main-worktree/").partition("/")
            if prefix.casefold() == "worktrees":
                identifier = rest.partition("/")[0]
                require(Path(identifier).parts == (identifier,) and identifier != "..", "ambiguous worktree reader")
                candidate = checked(removed.parent / identifier, missing=True)
                require(
                    not candidate or (candidate.st_dev, candidate.st_ino) != directory_id(removed),
                    "another ref uses this registration",
                )
        for address in reader.inputs.addresses:
            require(address not in {path, path / ".git", removed}, "another ref uses this registration")
            require(
                not any(contains_path(base, address, base) for base in (path, removed)),
                "another checkout uses this Git address",
            )

    def checks(self, item: JsonObject, removed: Path | None) -> list[JsonObject]:
        checks = []
        for admin, read in self.readers().items():
            if admin == removed:
                continue
            reader = read()
            if removed is not None:
                self._check_registration(reader, removed, Path(item["path"]))
            else:
                reason = (
                    "HEAD, symbolic ref, upstream or another name uses this branch"
                    if item["tip"]
                    else "branch still referenced"
                )
                self._check_branch(reader, HEADS + item["id"], reason)
            for reason in sorted(reader.inputs.questions):
                check = {"git_dir": str(admin), "checkout": str(reader.checkout), "reason": reason}
                binding = [
                    item["id"],
                    item["operation"],
                    item["path"],
                    merge_identity(item["merge_evidence"]),
                    check,
                    reader.fingerprint,
                ]
                checks.append(dict(check, id=digest(encode(binding))))
        return checks


def check_dependencies(item: JsonObject, request: JsonObject) -> None:
    expected = {entry["id"] for entry in item.get("dependency_checks", [])}
    if not expected:
        require("dependency_evidence" not in request, "unexpected dependency evidence")
        return
    evidence = request.get("dependency_evidence")
    require(
        isinstance(evidence, dict)
        and evidence.keys() == expected
        and all(isinstance(note, str) and note.strip() for note in evidence.values()),
        "missing or stale dependency evidence",
    )


def operation_users(common: Path) -> Iterator[tuple[str | None, str]]:
    """Rebase and bisect can detach HEAD while retaining a claim to a branch."""
    try:
        for admin in git_admins(common):
            for target in operation_branches(admin):
                yield target, "branch in use by Git"
            updates = admin / "rebase-merge/update-refs"
            if checked(updates, file=True, missing=True):
                for target in read_control(updates).splitlines():
                    yield target, "branch in use by rebase"
    except UNREADABLE as exc:
        # Earlier positive claims still explain their affected branches.
        # The unreadable remainder prevents clearing any other candidate.
        yield None, unavailable_reason(exc)


def check_in_progress(common: Path, branch: str, readers: GitReaders | None = None) -> None:
    users = readers.operations() if readers is not None else operation_users(common)
    for target, reason in users:
        require(target is not None and not same_reference(common, branch, target), reason)


class WorktreeGuard:
    """Retain the two trees visited while rechecking one approved operation."""

    def __init__(self) -> None:
        self.checkout: TreeEntries = {}
        self.registration: TreeEntries = {}
        self.refs: dict[str, tuple[str, str]] = {}
        self.record: JsonObject | None = None
        self.storage = ""
        self.marker: tuple[list[int], str] | None = None

    def verify(self, repo: Repository, item: JsonObject) -> None:
        # Workspace creation is serialized, but Git and ordinary file writers
        # may have changed the checkout while the helper hashed its contents.
        path = repo.parent / item["id"]
        branch = HEADS + item["id"]
        exists = item["operation"] == "remove-worktree"
        check_git_mounts(repo.common, repo.parent, repo.records, repo.records / "create.lock", history=True)
        current = Repository(equivalence=repo.equivalence)
        default_ref = HEADS + item["default"]

        def registrations_at_check(repository: Repository) -> list[dict[str, str]]:
            return [dict(row, HEAD="") if row.get("branch") == default_ref else row for row in repository.entries]

        require(
            current.owner_id == repo.owner_id and registrations_at_check(current) == registrations_at_check(repo),
            "changed Git registration",
        )
        require(read_record(current, item["id"], path) == self.record, "changed workspace record")
        refs, default = references(current)
        require(
            default == item["default"] and default_ref in refs and not refs[default_ref][1], "changed default branch"
        )
        require(refs == {**self.refs, default_ref: refs[default_ref]}, "changed Git references")
        if item["tip"]:
            verify_direct_tip(current, branch, item["tip"])

        readers = GitReaders(current.common, current.cwd, current.primary)
        check_in_progress(current.common, branch, readers)
        if item["operation"] in {"remove-record", "remove-branch"}:
            require(readers.checks(item, None) == item.get("dependency_checks", []), "changed dependency checks")
            require(checked(path, missing=True) is None, "checkout reappeared")
            require(reference_storage(current.common, branch) == self.storage, "changed branch storage")
            if self.marker:
                marker = Path(item["path"])
                require(
                    (identity(checked(marker, file=True)), digest(marker.read_bytes())) == self.marker, "changed record"
                )
            return
        admin = administration(current, path, branch, exists, readers)
        check_checkout_use(admin, path if exists else None)
        require(readers.checks(item, admin) == item.get("dependency_checks", []), "changed dependency checks")
        try:
            verify_entries(admin, self.registration)
            if exists:
                verify_entries(path, self.checkout)
            else:
                require(checked(path, missing=True) is None, "checkout reappeared")
        except UNREADABLE as exc:
            raise BlockedError("worktree or registration changed, reinspect") from exc


def branch_facts(
    repo: Repository,
    refs: dict[str, tuple[str, str]],
    default: str,
    name: str,
    item: JsonObject,
    readers: GitReaders,
    guard: WorktreeGuard | None,
) -> JsonObject:
    path = repo.parent / name
    branch = HEADS + name
    tip, symbolic = refs.get(branch, (None, None))
    item.update(
        default=default,
        tip=tip,
        tracking={ref: oid for ref, (oid, _) in refs.items() if ref.startswith(REMOTES) and ref.endswith("/" + name)},
    )
    require(not symbolic and name != default, "protected default or symbolic branch")
    record = read_record(repo, name, path)
    exists = checked(path, missing=True) is not None
    matches, nested_registration = registrations_using(repo, path, branch, readers)
    require(not exists or matches, "occupied worktree path")
    # The delivery check already verified feature identity at this tip.
    # Without that proof we still identify a checkout to report its local changes.
    if not record:
        require(tip and (item["merged"] is True or authored(repo, name, tip)), "no verified CodexSpec identity")
    elif tip and item["merged"] is not True:
        require(
            tip in record["baselines"]
            or any(ancestor(repo, oid, tip) for oid in record["baselines"])
            or authored(repo, name, tip),
            "branch no longer matches preparation",
        )
    item["record"] = record is not None
    if guard:
        guard.refs, guard.record = refs, record
    evidence: list[object] = [record, matches]
    if matches:
        checkout_tip = matches[0].get("HEAD", "")
        detached = "detached" in matches[0]
        if not tip or (not detached and checkout_tip != tip):
            raise BlockedError("registered tip mismatch")
        # A persistent worktree lock protects retirement. It need not hide
        # a present checkout whose Git identity and index are safe to read.
        locked = "locked" in matches[0]
        require(not locked or exists, "locked worktree")
        require(exists != ("prunable" in matches[0]), "unverified missing path")
        admin = administration(repo, path, branch, exists, readers, checkout_tip if detached else None)
        if detached:
            item["checkout_tip"] = checkout_tip
        nested: list[str] = []
        actual: set[str] | None = set() if exists else None
        errors: list[str] = []
        if exists:
            size, content = tree(
                path,
                contents=not locked,
                files=actual,
                errors=errors,
                nested_repositories=nested,
                entries=guard.checkout if guard else None,
            )
            if nested:
                item["repositories"] = sorted(nested)
            if not locked and not nested and not errors:
                item["bytes"] = size
            evidence.append(content)
        # Git classifies the independently observed paths. An unsafe index
        # leaves those names available without guessing their status.
        try:
            require("incomplete file inventory" not in errors, "incomplete file inventory")
            changes = file_changes(repo, admin, path, checkout_tip, actual, nested)
        except UNREADABLE:
            if actual is not None:
                item["files"] = sorted((actual - {".git"}).union(nested))
            raise
        item["changes"] = changes
        if errors:
            raise BlockedError(errors[0])
        require(not detached, "branch in use by Git")
        require(not changes.get("submodules"), "submodule present")
        require(not changes.get("unmerged"), "pending index conflicts")

    # A pending operation or unfinished preparation can still have a safe,
    # readable checkout. Only consider retirement after listing its files.
    check_in_progress(repo.common, branch, readers)
    require(record is None or record.get("status") == "ready", "unfinished workspace preparation")
    require(not nested_registration, "nested registration")
    if matches:
        require(not locked, "locked worktree")
        check_checkout_use(admin, path if exists else None)
        if nested:
            raise BlockedError("independent Git storage in worktree")
        item["registration_bytes"], registration = registration_evidence(
            admin, tip, guard.registration if guard else None
        )
        evidence.append(registration)
        if not exists:
            item["bytes"] = item["registration_bytes"]
        item["recovery"] = recovery_commits(repo.common, (admin / file for file in WORKTREE_RECOVERY_PATHS), refs)
        require(
            not any(paths for kind, paths in changes.items() if kind != "ignored"),
            "resolve working files or index changes first",
        )
        require(not repo.cwd.is_relative_to(path), "leave the invoking worktree first")
        item.update(
            operation="remove-worktree" if exists else "remove-registration",
            reason="verify no remaining users and approve disposable files"
            if changes.get("ignored")
            else "verify no remaining users",
        )
    else:
        storage = reference_storage(repo.common, branch)
        evidence.append(storage)
        if guard:
            guard.storage = storage
    if not matches and tip:
        item["recovery"] = recovery_commits(repo.common, [repo.common / "logs" / branch], refs)
        item.update(operation="remove-branch", bytes=0, reason="verified delivery")
    elif not matches:
        # A dangling symbolic branch and an alternate loose spelling can both
        # be missing from the exact keys returned by for-each-ref.
        require(not os.path.lexists(repo.common / branch), "ambiguous remaining branch storage")
        query = git(repo.cwd, "symbolic-ref", "--quiet", "--no-recurse", branch, codes=(0, 1))
        require(query.returncode == 1, "remaining symbolic branch")
        marker = repo.records / (name + ".json")
        info = checked(marker, file=True)
        item.update(operation="remove-record", reason="obsolete workspace record", path=str(marker), bytes=info.st_size)
        stamp = (identity(info), digest(marker.read_bytes()))
        evidence.extend(stamp)
        if guard:
            guard.marker = stamp
        item["recovery"] = []
    if missing := item["recovery"]:
        delivery = item["merge_evidence"]
        require(
            item["merged"] is True and delivery.get("equivalence") and delivery.get("recovery") == missing,
            f"preserve unique history at {missing[0]} before removal",
        )
    else:
        require(not (repo.equivalence or {}).get("recovery"), "unexpected recovery assessment")
    require(item["merged"] is True, "feature delivery not established")
    if checks := readers.checks(item, admin if matches else None):
        item.update(dependency_checks=checks, reason="verify complex Git dependencies offline")
    return observation(repo, item, evidence)


def branch_names(repo: Repository, feature: str | None, refs: Iterable[str] = ()) -> list[str]:
    """Candidate labels alone never authorize any action."""
    names = {ref.removeprefix(HEADS) for ref in refs if ref.startswith(HEADS)}
    names.update(entry.get("branch", "").removeprefix(HEADS) for entry in repo.entries)
    names.update(Path(entry["worktree"]).name for entry in repo.entries[1:])
    if checked(repo.records, missing=True):
        names.update(p.stem for p in repo.records.iterdir() if p.suffix == ".json")
    if checked(repo.parent, missing=True):
        names.update(p.name for p in repo.parent.iterdir())
    return sorted(name for name in names if valid(FEATURE, name) and (not feature or name == feature))


def branch_inventory(repo: Repository, feature: str | None, guard: WorktreeGuard | None = None) -> list[JsonObject]:
    try:
        check_git_mounts(repo.common, repo.parent, repo.records, repo.records / "create.lock")
    except RedirectedGitTreeError as exc:
        # Registrations, workspace paths and record names can still explain
        # what is protected. Do not query refs or suggest the selection is empty.
        names = branch_names(repo, feature)
        if not names:
            raise
        return [protected(repo.parent / name, name, str(exc)) | {"kind": "feature"} for name in names]

    refs, default = references(repo)
    integration = FeatureIntegration(HistorySources(repo), (refs, default))
    readers = GitReaders(repo.common, repo.cwd, repo.primary)
    result = []
    for name in branch_names(repo, feature, refs):
        item = protected(repo.parent / name, name, "unverified feature")
        item.update(kind="feature", **integration.facts(name))
        try:
            branch_facts(repo, refs, default, name, item, readers, guard)
        except UNREADABLE as exc:
            item.update(operation=None, reason=unavailable_reason(exc))
        result.append(item)
    return result


def check_disposable(ignored: list[str], submitted: object) -> None:
    """Compare the approved file names against the fresh sorted inventory."""
    require(
        isinstance(submitted, list)
        and all(isinstance(name, str) for name in submitted)
        and sorted(submitted) == ignored,
        "disposable paths must match all remaining ignored files",
    )


def apply_branch(repo: Repository, request: JsonObject) -> JsonObject:
    name = request["id"]
    require(valid(FEATURE, name), "invalid feature")
    # Check the destination before creating a lock through a mounted parent.
    check_git_mounts(repo.common, repo.parent, repo.records, repo.records / "create.lock")
    with locked(repo.records / "create.lock"):
        # Re-read registrations after acquiring the same lock as workspace preparation.
        repo = Repository(equivalence=repo.equivalence)
        guard = WorktreeGuard()
        item = verify_selection(branch_inventory(repo, name, guard), request)
        check_dependencies(item, request)
        operation = request["operation"]
        path = Path(item["path"])
        if operation == "remove-worktree":
            check_disposable(item["changes"]["ignored"], request.get("disposable", []))
        guard.verify(repo, item)
        if operation == "remove-record":
            checked(path, file=True)
            path.unlink()
            require(not os.path.lexists(path), "record still present")
        elif operation == "remove-branch":
            tip = item["tip"]
            git(repo.cwd, "update-ref", "--no-deref", "-d", HEADS + name, tip)
            require(HEADS + name not in references(repo)[0], "branch still present")
        else:
            git(repo.cwd, "worktree", "remove", str(path))
            require(
                not os.path.lexists(path) and all(Path(w["worktree"]) != path for w in registrations(repo.cwd)),
                "worktree removal incomplete",
            )
            require(references(repo)[0].get(HEADS + name) == (item["tip"], ""), "branch changed during removal")
        return {"status": "removed", "bytes_before": item["bytes"], "bytes_after": 0}


def transport_path(url: str) -> Path | None:
    """Separate local transports from network URLs without connecting."""
    require(not url.startswith(("//", "\\\\")), "nonlocal file path")
    if url.startswith("file://"):
        parsed = urlsplit(url)
        require(parsed.netloc in ("", "localhost") and not parsed.query and not parsed.fragment, "unsafe file endpoint")
        name = os.fsdecode(unquote_to_bytes(parsed.path))
        if os.name == "nt" and re.match(r"^/[a-zA-Z]:/", name):
            name = name[1:]
        path = Path(name)
        require(path.is_absolute() and not name.startswith(("//", "\\\\")), "ambiguous file endpoint")
    else:
        path = Path(url)
        if not path.is_absolute():
            if re.fullmatch(r"[^/:@\s]+@[^/:@\s]+:.+", url):
                return None
            if ":" in url and "/" not in url.split(":", 1)[0]:
                require(
                    url.startswith(("https://", "http://", "git://", "ssh://"))
                    or ("://" not in url and "::" not in url and not url.startswith("file:")),
                    "unsupported endpoint transport",
                )
                return None
            require(not url.startswith("~"), "ambiguous relative endpoint")
    return path


OPERATIONS = {
    "bind-result": bind_result,
    "begin": begin,
    "finish": finish,
    "inspect": inspect,
    "apply": apply,
}


def installation_directory(path: Path) -> Path:
    """Normalize parent components only after checking the paths they leave."""
    absolute = Path.cwd() / path
    require(absolute.is_absolute(), "unsafe installation path")
    folder = Path(absolute.anchor)
    for part in absolute.parts[1:]:
        if part == "..":
            if folder != folder.parent:
                checked(folder, missing=True)
            folder = folder.parent
        else:
            folder /= part
    checked(folder, missing=True)
    return folder


def check_output_mounts(boundary: Path, path: Path) -> None:
    """Reject mounted output files and directories below a verified root."""
    require(path.is_relative_to(boundary), "unsafe installation boundary")
    forbidden = mounts()
    while path != boundary:
        require(path not in forbidden and not os.path.ismount(path), "unsafe mounted installation path")
        path = path.parent


def check_helper_destination(folder: Path, *, overwrite: bool) -> None:
    destination = folder / "cleanup-helper.py"
    exists = checked(destination, file=True, missing=True)
    check_output_mounts(folder.parent, destination)
    if exists and not overwrite:
        require(destination.read_bytes() == Path(__file__).read_bytes(), "cleanup-helper.py already exists")


def install_helper(directory_path: Path, *, before_publish: Callable[[], None] | None = None) -> Path:
    """Install this exact stdlib-only file without following links or sharing control files."""
    folder = installation_directory(directory_path)
    destination = folder / "cleanup-helper.py"
    check_helper_destination(folder, overwrite=True)
    directory(folder)
    source = Path(__file__).read_bytes()
    if destination.exists() and destination.read_bytes() == source:
        return destination
    publish_control(destination, source, preserve_mode=True, before_publish=before_publish)
    return destination


def main(args: list[str]) -> int:
    """Dispatch one private JSON request without leaking Git diagnostics."""
    try:
        require(sys.version_info >= (3, 11), "Python 3.11+ required")
        require(len(args) == 1 and args[0] in OPERATIONS, "invalid operation")
        request = parse(sys.stdin.buffer.read())
        result = OPERATIONS[args[0]](Repository(), request)
    except UNREADABLE as exc:
        reason = str(exc) if isinstance(exc, BlockedError) else type(exc).__name__
        print(json.dumps({"status": "blocked", "error": reason}))
        return 1
    print(json.dumps(result))
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
