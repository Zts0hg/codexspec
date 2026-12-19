"""Private review lifetime and cleanup helper. Also installed as one stdlib-only file."""

import errno
import hashlib
import hmac
import json
import os
import platform
import re
import secrets
import shutil
import stat
import subprocess
import sys
import time
import unicodedata
from collections.abc import Callable, Iterable
from contextlib import ExitStack, contextmanager
from functools import cache, partial
from itertools import chain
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
    transport: bool = False,
    inspect_protocol: bool = False,
    settings: dict[str, str] | None = None,
    revisions: list[str] | None = None,
) -> subprocess.CompletedProcess[bytes]:
    # Do not borrow a caller's checkout, index, config overrides, trace or object store.
    keep = {"GIT_CONFIG_GLOBAL", "GIT_CONFIG_NOSYSTEM", "GIT_CONFIG_SYSTEM"}
    env = {key: value for key, value in os.environ.items() if key in keep or not key.startswith("GIT_")}
    env.update(
        GIT_ALLOW_PROTOCOL=os.environ.get("GIT_ALLOW_PROTOCOL", "https:ssh:git:file") if transport else "",
        GIT_OPTIONAL_LOCKS="0",
        GIT_LITERAL_PATHSPECS="1",
        GIT_TERMINAL_PROMPT="0",
        GIT_NO_REPLACE_OBJECTS="1",
        GIT_GRAFT_FILE=os.devnull,
        GIT_NO_LAZY_FETCH="1",
        LC_ALL="C",
    )
    if settings:
        # Configured remote values can be sensitive. Keep them out of argv.
        env["GIT_CONFIG_COUNT"] = str(len(settings))
        for i, (key, value) in enumerate(settings.items()):
            env[f"GIT_CONFIG_KEY_{i}"] = key
            env[f"GIT_CONFIG_VALUE_{i}"] = value
    if inspect_protocol:
        # Only the client-side negotiation is inspected, in captured stderr.
        # No trace file, diagnostics or remote data are returned to the caller.
        env["GIT_TRACE_PACKET"] = "1"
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


def tree(
    path: Path, *, contents: bool = False, files: set[str] | None = None, private_round: bool = False
) -> tuple[int, str]:
    """Count logical file bytes. Inspect links themselves. Never traverse a redirect."""
    root = checked(path)
    forbidden = mounts()
    require(not os.path.ismount(path) and path not in forbidden, "unsafe mounted target")
    total = 0
    fingerprint = hashlib.sha256()
    pending = [path]
    while pending:
        parent = pending.pop()
        for child in sorted(parent.iterdir()):
            info = child.lstat()
            mode = info.st_mode
            if files is not None and not stat.S_ISDIR(mode):
                files.add(child.relative_to(path).as_posix())
            if contents or files is not None:
                fingerprint.update(
                    encode(
                        [
                            str(child.relative_to(path)),
                            identity(info),
                            mode,
                            info.st_size,
                            info.st_mtime_ns,
                            info.st_ctime_ns,
                        ]
                    )
                )
            if stat.S_ISLNK(mode):
                if contents:
                    fingerprint.update(encode(os.readlink(child)))
                continue
            require(
                not redirected(info) and info.st_dev == root.st_dev and child not in forbidden, "unsafe nested path"
            )
            if stat.S_ISDIR(mode):
                check_volume(child, info, root.st_dev)
                pending.append(child)
            elif private_round and (stat.S_ISFIFO(mode) or stat.S_ISSOCK(mode)):
                # Closed test fixtures have no file payload. Their lstat metadata
                # already participates in manual approval. Never open a stream.
                continue
            else:
                require(stat.S_ISREG(mode), "unsafe special file")
                total += info.st_size
                if contents:
                    with child.open("rb") as stream:
                        fingerprint.update(hashlib.file_digest(stream, "sha256").digest())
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


# Each layout lists the small identity entries in removal order. Directories
# follow the files they contain, so a failed removal can restore them in reverse.
ProofLayout = dict[str, Literal["file", "directory"]]
RESULT_PROOF: ProofLayout = {"report.md": "file", "envelope.json": "file"}
LEGACY_PROOF: ProofLayout = {
    ".git/objects": "directory",
    ".git/refs": "directory",
    ".git/HEAD": "file",
    ".git/config": "file",
    ".git": "directory",
}
WORK_MARKER = ".codexspec-owner"
WORK_PROOF: ProofLayout = {WORK_MARKER: "file"}
OWNER_PROOF: ProofLayout = {"owner.json": "file"}


def proof_root(path: Path) -> os.stat_result:
    root = checked(path)
    check_volume(path, root, path.parent.lstat().st_dev)
    # Inspecting identity files happens before payload traversal, including
    # when the eventual feature filter excludes the resource.
    require(not any(m.is_relative_to(path) for m in mounts()), "unsafe mounted proof")
    return root


def proof_entries(path: Path, layout: ProofLayout) -> dict[Path, os.stat_result]:
    """Resolve verified identities to actual directory entries, without guessing case."""
    root = proof_root(path)
    # Resolve a parent before its children. Only keep identities required by
    # this proof, even if unrelated payload entries number in the thousands.
    groups: dict[Path, list[str]] = {}
    for name in sorted(layout, key=lambda key: len(Path(key).parts)):
        groups.setdefault(Path(name).parent, []).append(name)
    actual = {Path("."): path}
    verified = {}
    for folder, names in groups.items():
        parent = actual[folder]
        wanted: dict[DirectoryId, Path] = {}
        for name in names:
            relative = Path(name)
            expected = parent / relative.name
            info = check_proof_file(expected) if layout[name] == "file" else checked(expected)
            check_volume(expected, info, root.st_dev)
            key = info.st_dev, info.st_ino
            require(key not in wanted, "ambiguous identity entry")
            wanted[key] = relative
            verified[name] = info
        for entry in parent.iterdir():
            observed = entry.lstat()
            if match := wanted.get((observed.st_dev, observed.st_ino)):
                require(match not in actual, "ambiguous identity entry")
                actual[match] = entry
        require(all(item in actual for item in wanted.values()), "ambiguous identity entry")
    return {actual[Path(name)]: verified[name] for name in layout}


def clear_payload(path: Path, keep: dict[Path, os.stat_result]) -> None:
    """Keep proof files and their directory structure usable after a failed deletion."""
    children = list(path.iterdir())
    require(len(set(children)) == len(children), "ambiguous directory entries")
    for entry, info in keep.items():
        if entry.parent == path:
            require(entry in children and os.path.samestat(info, entry.lstat()), "missing identity during removal")
    for child in children:
        if stat.S_ISDIR(child.lstat().st_mode):
            checked(child)
            if child in keep:
                clear_payload(child, keep)
            else:
                shutil.rmtree(child, onerror=retry_unlink)
        elif child not in keep:
            unlink_file(child)


def remove_proof(path: Path, entries: dict[Path, os.stat_result]) -> None:
    """On a busy final entry, restore only the small identity records we just removed."""
    root_id = identity(checked(path))
    removed: list[tuple[Path, bytes | None]] = []
    try:
        for entry, info in entries.items():
            require(os.path.samestat(info, entry.lstat()), "changed identity during removal")
            if stat.S_ISDIR(info.st_mode):
                checked(entry)
                entry.rmdir()
                removed.append((entry, None))
            else:
                check_proof_file(entry)
                data = entry.read_bytes()
                unlink_file(entry)
                removed.append((entry, data))
        path.rmdir()
    except (OSError, BlockedError):
        require(identity(checked(path)) == root_id, "changed removal target")
        for entry, data_to_restore in reversed(removed):
            checked(entry.parent)
            if data_to_restore is None:
                entry.mkdir(mode=0o700)
            else:
                # Exclusive creation refuses replacement files and links.
                flags = os.O_WRONLY | os.O_CREAT | os.O_EXCL | getattr(os, "O_BINARY", 0)
                with os.fdopen(os.open(entry, flags, 0o600), "wb") as stream:
                    stream.write(data_to_restore)
        raise


def remove_tree(path: Path, size: int, *, proof_paths: ProofLayout) -> JsonObject:
    checked(path)
    try:
        # Even the clone's object and ref directories may contain large or
        # locked payloads. Empty these before removing any discovery metadata.
        entries = proof_entries(path, proof_paths)
        clear_payload(path, entries)
        remove_proof(path, entries)
        require(not os.path.lexists(path), "removal incomplete")
    except OSError as exc:
        raise BlockedError(f"partial removal possible ({exc.errno}), reinspect before retry") from exc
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


def check_rounds(root: Path) -> None:
    rounds = root / "rounds"
    if checked(rounds, missing=True):
        require(not git_storage(rounds), "unsafe cache inside Git directory")


class Repository:
    """Resolve the invoking checkout and its shared Git and review storage."""

    def __init__(self) -> None:
        self.cwd = Path.cwd()
        self.common = Path(line(self.cwd, "rev-parse", "--path-format=absolute", "--git-common-dir"))
        # The store path is stable across checkouts. Its previous occupants
        # must not confer authority on another repository at the same path.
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
        boundary = (base, root.parent.parent, root.parent, root, root / "rounds", root / "cleanup.lock")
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
    claims = {name: owner[name] for name in ("repository", "round", "feature", "folder", "work", "marker")}
    return hmac.digest(key.encode(), encode([claims, state]), "sha256").hex()


@contextmanager
def lifecycle_lock(repo: Repository) -> Iterator[Path]:
    """Verify that a queued lifecycle action still belongs to its original repository."""
    root = repo.store()
    check_rounds(root)
    with locked(root / "cleanup.lock", wait=True):
        current = Repository()
        require(current.owner_id == repo.owner_id and current.store() == root, "repository changed while waiting")
        check_rounds(root)
        yield root


def begin(repo: Repository, request: JsonObject) -> JsonObject:
    """Reserve one exclusive directory and return its private handoff token."""
    fields(request, (), ("feature",))
    feature = feature_arg(request)
    with lifecycle_lock(repo) as root:
        directory(root / "rounds")
        token = secrets.token_hex(32)
        folder = root / "rounds" / secrets.token_hex(16)
        work = folder / "work"
        with ExitStack() as recovery:
            for path in (folder, work):
                path.mkdir(mode=0o700)
                track_creation(path, recovery)
            marker = secrets.token_bytes(32)
            create_control(work / WORK_MARKER, marker, recovery)
            owner: JsonObject = {
                "marker": digest(marker),
                "repository": repo.owner_id,
                "round": folder.name,
                "feature": feature,
                "state": "active",
                "folder": identity(checked(folder)),
                "work": identity(checked(work)),
            }
            owner["proof"] = {state: proof(owner, state, receipt(token, state)) for state in FINAL_STATES}
            write_object(folder / "owner.json", owner)
            recovery.pop_all()
        return {"status": "active", "round": folder.name, "work": str(work), "token": token}


def round_owner(repo: Repository, folder: Path) -> JsonObject:
    require(not any(m.is_relative_to(folder) for m in mounts()), "unsafe mounted round")
    owner = read_object(folder / "owner.json")
    fields(
        owner, ("repository", "round", "feature", "state", "folder", "work", "marker", "proof"), ("reason", "receipt")
    )
    fields(owner["proof"], FINAL_STATES)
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
        require(info and info.st_size == 32 and digest(marker.read_bytes()) == owner["marker"], "work identity changed")
    require({p.name for p in folder.iterdir()} <= {"owner.json", "work"}, "unexpected round contents")
    return owner


def release(folder: Path, size: int) -> JsonObject:
    # Keep the validated receipt until the much larger tree is gone.
    if checked(folder / "work", missing=True):
        remove_tree(folder / "work", size, proof_paths=WORK_PROOF)
    try:
        remove_proof(folder, proof_entries(folder, OWNER_PROOF))
    except OSError as exc:
        raise BlockedError(f"partial removal possible ({exc.errno}), reinspect before retry") from exc
    return {"status": "removed", "bytes_before": size, "bytes_after": 0}


def finish(repo: Repository, request: JsonObject) -> JsonObject:
    """Verify the coordinator and record a hold or a completed handoff before removal."""
    handoff = ("consumers_done", "evidence_saved", "accepted")
    hold = "hold" in request
    fields(request, ("round", "token", *(("hold",) if hold else handoff)))
    require(valid(ROUND, request["round"]) and valid(DIGEST, request["token"]), "invalid ownership")
    with lifecycle_lock(repo) as root:
        folder = root / "rounds" / request["round"]
        require(checked(folder, missing=True), "missing round")
        owner = round_owner(repo, folder)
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
        size, _ = tree(folder, private_round=True)
        write_object(folder / "owner.json", owner)
        return release(folder, size)


def observation(repo: Repository, item: JsonObject, evidence: object) -> JsonObject:
    origin = item.pop("origin_identity", None)
    if item.get("operation"):
        if origin is not None:
            evidence = [evidence, origin]
        item["snapshot"] = digest(encode([repo.key, repo.common_id, item, evidence]))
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
            self.commits[oid] = False
            self.check_common()
            # Alternates and dangling objects can answer an exact lookup even
            # when no local ref, checkout or reflog reaches the commit.
            value = line(self.repo.cwd, "cat-file", "--batch-check", revisions=[oid])
            self.commits[oid] = value.split()[:2] == [oid, "commit"] and not line(
                self.repo.cwd, "rev-list", "--max-count=1", oid, "--not", "--all", "--reflog"
            )
        require(self.commits[oid], "historical commit unavailable")
        return oid

    def comparison_base(self, target: JsonObject, head: str | None) -> None:
        merge = self.commit(target["merge_base_sha"])
        base = self.commit(target["base_sha"]) if "base_sha" in target else None
        if target.get("base_ref") is not None:
            base = self.selected_commit(target["base_ref"], base, head)
        # An older record may only have the merge base. Verify all of
        # the history it does record, without consulting today's base ref.
        if head and base:
            pair = head, base
            if pair not in self.merge_bases:
                self.merge_bases[pair] = set(line(self.repo.cwd, "merge-base", "--all", head, base).splitlines())
            require(merge in self.merge_bases[pair], "conflicting merge base")
        elif tip := head or base:
            require(merge == tip or ancestor(self.repo, merge, tip), "conflicting comparison history")

    def comparison_parent(self, target: JsonObject, arguments: JsonObject) -> None:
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
            self.commit(parent)
            require(parent in parents, "conflicting comparison parent")
        else:
            # The resolver uses the repository's own empty tree, even if
            # the object has never been written to the object database.
            if self.empty_tree is None:
                self.empty_tree = line(self.repo.cwd, "hash-object", "-t", "tree", "--stdin")
            require(parent == self.empty_tree, "conflicting root comparison")
        # A missing legacy argument makes no claim. Explicit null requests
        # the default edge, even if the target omits its position.
        if "parent" in arguments:
            position = arguments["parent"]
            if position is None:
                position = 1 if parents else 0
            else:
                require(type(position) is int and position > 0, "invalid selected parent")
            require(target.get("parent_number", position) == position, "conflicting parent selection")
        else:
            position = target.get("parent_number")
        if "parent" in arguments or "parent_number" in target:
            require(
                type(target.get("parent_number", position)) is int
                and (1 <= position <= len(parents) and parents[position - 1] == parent if parents else position == 0),
                "conflicting parent position",
            )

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
        # Git already knows how to peel tags and follow parent expressions.
        revision = root + (suffix or "") + "^{commit}"
        peeled = line(self.repo.cwd, "rev-parse", "--verify", "--end-of-options", revision)
        require(expected is None or peeled == expected, "conflicting historical object")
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
        sources.comparison_base(target, head)
    else:
        require(
            all(target.get(key) is None for key in ("base_ref", "base_sha", "merge_base_sha")),
            "unexpected comparison base",
        )
    if selector == "commit":
        sources.comparison_parent(target, args)
        if "commit" in args:
            sources.selected_commit(args["commit"], target["commit_sha"], head)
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


def resolver_feature(sources: HistorySources, data: JsonObject, feature: str | None, origin: str | None) -> str | None:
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
            selected, location = result_feature(sources, str(root / override))
            require(selected == feature and (origin is None or origin == location), "conflicting explicit feature")
            origin = location
    return origin


def result_history(
    sources: HistorySources, target: JsonObject, feature: str | None, origin: str | None, path: Path, proof: ProofLayout
) -> str | None:
    """Check the selector and bind any additional ownership evidence to the same result."""
    selector = target["selector"]

    companion = path / "maintenance.json"
    if "maintenance.json" in proof:
        maintenance = read_object(companion)
        require(
            maintenance["schema_version"] == "1" and maintenance["target_fingerprint"] == target["fingerprint"],
            "conflicting result companion",
        )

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
        for name in ("base_ref", "complete_feature", "empty"):
            if name in recorded and name in target:
                require(recorded[name] == target[name], "conflicting resolver target")
        for name in ("base_sha", "parent_number", "segments"):
            if name in recorded and name in target:
                require(encode(recorded[name]) == encode(target[name]), "conflicting resolver comparison")
        head = sources.commit(data["repository"]["head_sha"])
        verify_comparison(sources, {**target, **recorded}, head, arguments)
        # Separate clones can have identical commits. A recorded origin or
        # feature must still identify this repository, including linked callers.
        checkout = sources.origin(Path(data["repository"]["root"]))
        feature_origin = resolver_feature(sources, data, feature, origin)
        return digest(encode([checkout, feature_origin]))
    verify_comparison(sources, target)
    return None


def result_facts(sources: HistorySources, path: Path, proof: ProofLayout) -> JsonObject:
    proof.update(RESULT_PROOF)
    checked(path)
    for name in ("maintenance.json", "manifest.json"):
        if checked(path / name, file=True, missing=True):
            proof[name] = "file"
    proof_entries(path, proof)
    data = read_object(path / "envelope.json")
    fingerprint = data["target"]["fingerprint"]
    require(
        isinstance(fingerprint, str)
        and path.name == "sha256-" + fingerprint[7:]
        and fingerprint.startswith("sha256:")
        and valid(DIGEST, fingerprint[7:])
        and data.get("schema_version") == "3"
        and data.get("mode") == "defect"
        and data.get("verdict") in ("PASS", "FAIL", "INCONCLUSIVE")
        and data["verification"]["status"] == "complete",
        "incomplete or conflicting result",
    )
    coverage = data["requirements_coverage"]
    feature, origin = result_feature(sources, coverage["feature"])
    if "status" in coverage:
        status = coverage["status"]
        allowed = ("complete", "partial") if feature else ("not_evaluated",)
        require(status in allowed, "conflicting requirements coverage")
        target = data["target"]
        if "complete_feature" in target or target["selector"] in ("commit", "uncommitted"):
            require(target.get("complete_feature", False) is (status == "complete"), "conflicting review scope")
    manifest = result_history(sources, data["target"], feature, origin, path, proof)
    if manifest is not None:
        origin = digest(encode([origin, manifest]))
    return {
        "kind": "result",
        "origin_identity": origin,
        "feature": feature,
        "fingerprint": fingerprint,
        "operation": "remove-result",
        "reason": "verify no remaining users, deletion can require a complete review",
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


def clone_branch(path: Path, ref: str, proof: ProofLayout) -> str:
    """Read one validated branch without running Git in a historical checkout."""
    root = path / ".git"
    device = checked(root).st_dev
    loose = root / ref
    # Retain the exact evidence until the last removal step. Proof removal
    # and restoration require children before their parent directories.
    parents: ProofLayout = {}
    for parent in reversed(loose.relative_to(root / "refs").parents):
        folder = root / "refs" / parent
        info = checked(folder, missing=True)
        if info is None:
            break
        check_volume(folder, info, device)
        if parent.parts:
            parents[folder.relative_to(path).as_posix()] = "directory"
    if checked(loose, file=True, missing=True):
        proof[loose.relative_to(path).as_posix()] = "file"
        proof.update(reversed(list(parents.items())))
        proof.update(LEGACY_PROOF)
        proof_entries(path, proof)
        return loose.read_text(encoding="ascii").strip()

    proof[".git/packed-refs"] = "file"
    proof.update(LEGACY_PROOF)
    proof_entries(path, proof)
    name = ref.encode()
    matches = []
    with (root / "packed-refs").open("rb") as stream:
        for row in stream:
            oid, _, branch = row.rstrip(b"\r\n").partition(b" ")
            if branch == name:
                matches.append(oid.decode("ascii"))
    require(len(matches) == 1, "missing or ambiguous historical branch")
    return matches[0]


def mirror_facts(sources: HistorySources, path: Path, proof: ProofLayout) -> JsonObject:
    repo = sources.repo
    # A local clone must name one of this repository's real checkouts. Do
    # not run repository commands in the copy or follow config includes.
    # Verify the common proof before reading config and HEAD. Resolve
    # the actual entry names together after HEAD identifies its branch.
    device = proof_root(path).st_dev
    root = path / ".git"
    root_info = checked(root)
    check_volume(root, root_info, device)
    for folder in (root / "objects", root / "refs"):
        check_volume(folder, checked(folder), device)
    config = root / "config"
    head = root / "HEAD"
    config_info = check_proof_file(config)
    head_info = check_proof_file(head)
    check_volume(config, config_info, device)
    check_volume(head, head_info, device)
    origins = git(
        repo.cwd, "config", "--no-includes", "--file", str(config), "-z", "--get-all", "remote.origin.url"
    ).stdout
    require(origins.count(b"\0") == 1, "ambiguous origin")
    source = Path(os.fsdecode(origins[:-1]))
    origin_identity = sources.origin(source)
    ref = head.read_text(encoding="utf-8").strip()
    feature = ref.removeprefix("ref: refs/heads/")
    if ref.startswith("ref: refs/heads/"):
        name = ref.removeprefix("ref: ")
        git(repo.cwd, "check-ref-format", name)
        commit = clone_branch(path, name, proof)
    else:
        proof.update(LEGACY_PROOF)
        proof_entries(path, proof)
        commit = ref
    require(
        os.path.samestat(root_info, checked(root))
        and os.path.samestat(config_info, check_proof_file(config))
        and os.path.samestat(head_info, check_proof_file(head))
        and ref == head.read_text(encoding="utf-8").strip(),
        "changed historical proof",
    )
    sources.commit(commit)
    require(not os.path.lexists(path / ".git" / "worktrees"), "other worktrees depend on copy")
    return {
        "kind": "legacy",
        "feature": feature if valid(FEATURE, feature) else None,
        "operation": "remove-copy",
        "reason": "local clone, verify disposable contents and inactivity",
        "origin": str(source),
        "origin_identity": origin_identity,
    }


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


def cache_nodes(root: Path) -> Iterator[tuple[Path, str]]:
    """Split known containers at resource boundaries, retaining unknown siblings."""
    containers = {"work", "inputs", "runs", "mirrors", "preparations"}
    forbidden = mounts()
    device = root.stat().st_dev
    # A case-insensitive filesystem can return a different spelling from
    # the one begin() used. Match the actual reservation directory by ID.
    reservations = root / "rounds"
    try:
        reservation_id = reservations.lstat()
    except FileNotFoundError:
        reservation_id = None
    for top in sorted(root.iterdir()):
        if reservation_id is not None and os.path.samestat(top.lstat(), reservation_id):
            top = reservations
        if top.name == "cleanup.lock":
            checked(top, file=True)
            continue
        pending = [top]
        while pending:
            path = pending.pop()
            info = path.lstat()
            if (
                redirected(info)
                or not stat.S_ISDIR(info.st_mode)
                or info.st_dev != device
                or path in forbidden
                or os.path.ismount(path)
            ):
                yield path, "unknown"
                continue
            depth = len(path.relative_to(root).parts)
            if top.name in {"rounds", "results", "loops"}:
                if depth == 1 and top.name != "results" and git_storage(path):
                    yield path, "unknown"
                elif depth == 1:
                    pending.extend(sorted(path.iterdir(), reverse=True))
                else:
                    yield path, top.name
            elif (top.name in containers or top.name.startswith("prepare-")) and depth < 5:
                if os.path.lexists(path / ".git"):
                    yield path, "legacy"
                elif git_storage(path):
                    yield path, "unknown"
                else:
                    pending.extend(sorted(path.iterdir(), reverse=True))
            else:
                yield path, "unknown"


def ledger_evidence(root: Path) -> set[str]:
    directory = root / "loops"
    fingerprints: set[str] = set()
    if checked(directory, missing=True):
        # A mount can hide just the file naming an active result consumer.
        require(
            not os.path.ismount(directory) and not any(m.is_relative_to(directory) for m in mounts()),
            "unsafe ledger storage",
        )
        device = checked(directory).st_dev
        for entry in directory.iterdir():
            check_volume(entry, checked(entry, file=True), device)
            data = read_object(entry)
            # Only the caller can signal end of use. Older or malformed ledgers
            # and unfinished maintenance still protect their referenced results.
            rounds = data.get("rounds")
            settled = (
                data.get("status") == "complete"
                and all(data.get(key) == [] for key in ("pending", "obligations", "pending_maintenance"))
                and isinstance(rounds, list)
                and rounds
                and isinstance(rounds[-1], dict)
                and rounds[-1].get("verdict") == "PASS"
                and rounds[-1].get("review_scope") == {"kind": "complete", "since": None}
                and valid(re.compile(r"sha256:[0-9a-f]{64}"), rounds[-1].get("fingerprint"))
            )
            if not settled:
                matches = re.findall(r"sha256[:-]([0-9a-f]{64})", encode(data).decode(), re.ASCII | re.IGNORECASE)
                fingerprints.update("sha256:" + value.lower() for value in matches)
    return fingerprints


UNREADABLE = (OSError, ValueError, KeyError, TypeError, RecursionError, RuntimeError, subprocess.SubprocessError)


def cache_inventory(
    repo: Repository, feature: str | None, *, target: str | None = None, proof: ProofLayout | None = None
) -> list[JsonObject]:
    # Only locked single-target reinspection exports the verified proof layout.
    require(proof is None or (target and not proof), "invalid proof selection")
    root = repo.store()
    if not checked(root, missing=True):
        return []
    nodes = list(cache_nodes(root))
    rounds = {}
    busy = False
    for path, group in nodes:
        if path.relative_to(root).parts[0] != "rounds":
            continue
        try:
            require(group == "rounds", "unknown use")
            owner = round_owner(repo, path)
            rounds[path] = owner
            if owner["state"] == "active":
                busy = True
        except UNREADABLE:
            busy = True
    try:
        needed = ledger_evidence(root)
    except UNREADABLE:
        needed = None
    items = []
    sources = HistorySources(repo)
    for path, group in nodes:
        label = path.relative_to(root).as_posix()
        if target is not None and label != target:
            continue
        item = protected(path, label, "unknown ownership or use")
        try:
            if group == "rounds":
                owner = rounds[path]
                state = owner["state"]
                item.update(kind="round", state=state, feature=owner["feature"], reason=owner.get("reason", state))
                if state == "released":
                    item["operation"] = "remove-copy"
                elif state == "retained":
                    item["operation"] = "release-hold"
            if group in ("results", "legacy"):
                if group == "results":
                    require(not git_storage(path), "result is a Git repository")
                    if git_storage(path.parent):
                        # Only an attributable clone can contain independent, untracked results.
                        mirror_facts(sources, path.parent, {})
                        check_enclosing_index(path.parent, path)
                    item.update(result_facts(sources, path, proof if proof is not None else {}))
                    if needed is None or item["fingerprint"] in needed:
                        item.update(operation=None, reason="unresolved ledger use")
                else:
                    item.update(mirror_facts(sources, path, proof if proof is not None else {}))
                if busy:
                    item.update(operation=None, reason="active or unknown review use")
        except UNREADABLE as exc:
            reason = "unverified identity or use"
            if isinstance(exc, BlockedError) and str(exc) == "oversized identity file":
                reason = str(exc)
            item.update(operation=None, reason=reason)
        if feature and item.get("feature") != feature:
            continue
        evidence = None
        try:
            if stat.S_ISREG(path.lstat().st_mode):
                item["bytes"] = path.lstat().st_size
            else:
                item["bytes"], evidence = tree(
                    path, contents=bool(item["operation"]), private_round=item["kind"] == "round"
                )
        except UNREADABLE:
            item.update(operation=None, reason="unsafe or unreadable path")
        items.append(observation(repo, item, evidence))
    return sorted(items, key=lambda row: (not row["operation"], row["kind"] == "result", row["id"]))


def verify_selection(items: list[JsonObject], request: JsonObject) -> JsonObject:
    matches = [item for item in items if item["id"] == request["id"]]
    require(len(matches) == 1, "target changed or absent")
    item = matches[0]
    require(
        item.get("operation") == request["operation"] and item.get("snapshot") == request["snapshot"],
        "observation changed, reinspect",
    )
    return item


def apply_cache(repo: Repository, request: JsonObject) -> JsonObject:
    operation = request["operation"]
    root = repo.store()
    require(checked(root, missing=True), "cache absent")
    check_rounds(root)
    with locked(root / "cleanup.lock"):
        repo = Repository()
        require(repo.store() == root, "changed cache location")
        check_rounds(root)
        proof_paths: ProofLayout = {}
        item = verify_selection(cache_inventory(repo, None, target=request["id"], proof=proof_paths), request)
        path = Path(item["path"])
        if operation == "remove-result":
            require(request.get("delete_result") == item["fingerprint"], "explicit result approval required")
        if item["kind"] == "round":
            owner = round_owner(repo, path)
            if operation == "release-hold":
                require(request.get("release_hold") == owner["round"], "explicit hold release required")
            return release(path, item["bytes"])
        require(proof_paths, "missing historical proof")
        return remove_tree(path, item["bytes"], proof_paths=proof_paths)


def inspect(repo: Repository, request: JsonObject) -> JsonObject:
    """Observe only the requested repository resources without creating state."""
    fields(request, ("scope",), ("feature",))
    feature = feature_arg(request)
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
    options: dict[str, tuple[str, ...]] = {
        "remove-result": ("delete_result",),
        "release-hold": ("release_hold",),
        "remove-branch": ("discard_tip",),
    }
    fields(
        request,
        ("operation", "id", "snapshot", "authorized", "dependencies_clear"),
        options.get(operation, ()),
    )
    if "discard_tip" in request:
        require(valid(OID, request["discard_tip"]), "invalid discard tip")
    require(request["authorized"] is True, "authorization required")
    require(request["dependencies_clear"] is True, "unresolved dependencies")
    require(isinstance(request["id"], str) and valid(DIGEST, request["snapshot"]), "invalid selection")
    if request["operation"] in ("remove-copy", "remove-result", "release-hold"):
        return apply_cache(repo, request)
    if request["operation"] in ("remove-worktree", "remove-registration", "remove-branch", "remove-record"):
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


def check_history(common: Path, paths: Iterable[Path], refs: dict[str, tuple[str, str]] | None = None) -> None:
    """The current tip is checked separately. Protect earlier commits outside all direct tips."""
    history = recorded_history(paths)
    if not history:
        return
    if refs is None:
        refs = {name: (oid, target) for name, oid, target, _ in ref_rows(common, git_dir=True)}
    # The selected tip itself is covered by ancestry or explicit local discard.
    # Private refs and other logs are not durable evidence of preservation.
    tips = {
        oid for name, (oid, target) in refs.items() if not target and name.startswith((HEADS, REMOTES, "refs/tags/"))
    }
    require(all(valid(OID, oid) for oid in tips), "unverified history refs")
    history -= tips
    if not history:
        return
    # Supply only validated object IDs on stdin. Even long logs need one walk.
    revisions = [oid + "^{commit}" for oid in sorted(history)] + ["^" + oid for oid in sorted(tips)]
    try:
        missing = line(common, "--git-dir=.", "rev-list", "--max-count=1", "--stdin", revisions=revisions)
    except BlockedError as exc:
        raise BlockedError("history unavailable, preserve the recovery records") from exc
    require(not missing, f"preserve unique history at {missing} before removal")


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
    require(data.get("status") == "ready", "unfinished workspace preparation")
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


def administration(repo: Repository, path: Path, branch: str, exists: bool, readers: "GitReaders") -> Path:
    # Only discovery is shared. Check the selected registration and its reciprocal pointer.
    found = readers.registrations().get(path / ".git", [])
    require(len(found) == 1, "ambiguous Git registration")
    (admin,) = found
    require(read_control(admin / "HEAD") == "ref: " + branch, "wrong registered branch")
    require(git_pointer(admin / "commondir") == repo.common, "wrong common Git directory")
    checked(admin / "index", file=True)
    operations = {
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
        "locked",
    }
    require(
        not any(p.name in operations or p.name.endswith(".lock") for p in admin.iterdir()),
        "Git operation pending, locked or submodule present",
    )
    if exists:
        require({path, path / ".git"}.isdisjoint(mounts()), "unsafe mounted Git pointer")
        require(git_pointer(path / ".git", "gitdir: ") == admin, "wrong Git pointer")
        require(
            Path(line(path, "rev-parse", "--show-toplevel")) == path
            and Path(line(path, "rev-parse", "--path-format=absolute", "--git-common-dir")) == repo.common
            and line(path, "symbolic-ref", "HEAD") == branch,
            "checkout mismatch",
        )
    return admin


def check_single_index(admin: Path) -> None:
    # Reading the index can update a shared index timestamp even when
    # optional locks are disabled. This applies to stale registrations too.
    require(
        not any(p.name.startswith("sharedindex.") for p in admin.iterdir()), "possible split index, inspection unsafe"
    )


WORKTREE_RECOVERY_PATHS = ("logs/HEAD", "logs/ORIG_HEAD", "ORIG_HEAD", "FETCH_HEAD")


def registration_evidence(admin: Path) -> tuple[int, str]:
    """Git removes the entire private directory, including any private refs."""
    check_single_index(admin)
    files: set[str] = set()
    evidence = tree(admin, contents=True, files=files)
    disposable = {"HEAD", "COMMIT_EDITMSG", "commondir", "gitdir", "index", *WORKTREE_RECOVERY_PATHS}
    for name in files:
        require(name in disposable, "unrecognized worktree metadata or private ref")
        checked(admin / name, file=True)
    require(not any(name != "HEAD" for name, _ in root_symbols(admin)), "private symbolic reference")
    return evidence


def index_entries(repo: Repository, admin: Path) -> dict[str, tuple[str, str]]:
    entries = {}
    staged = git(repo.cwd, "--git-dir=" + str(admin), "ls-files", "--stage", "--full-name", "-z")
    for row in staged.stdout.split(b"\0"):
        if row:
            header, raw = row.split(b"\t", 1)
            mode, oid, stage = header.decode("ascii").split()
            require(stage == "0" and mode in ("100644", "100755", "120000"), "unmerged index or submodule")
            entries[os.fsdecode(raw)] = (mode, oid)
    return entries


def crlf_checkouts(path: Path) -> set[str]:
    """Only permit Git's text checkout conversion, never infer it from layout alone."""
    autocrlf = line(path, "config", "--get", "core.autocrlf", codes=(0, 1)).lower()
    enabled = autocrlf in {"true", "yes", "on", "1"}
    eol = line(path, "config", "--get", "core.eol", codes=(0, 1)).lower()
    text_crlf = autocrlf != "input" and (eol == "crlf" or (eol in ("", "native") and os.name == "nt"))
    allowed = set()
    for row in git(path, "ls-files", "--eol", "-z").stdout.split(b"\0"):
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


def file_changes(repo: Repository, admin: Path, path: Path, tip: str, actual: set[str] | None) -> dict[str, list[str]]:
    index = index_entries(repo, admin)
    committed = {}
    for entry in git(repo.cwd, "ls-tree", "--full-tree", "-rz", tip).stdout.split(b"\0"):
        if entry:
            header, raw = entry.split(b"\t", 1)
            mode, kind, oid = header.decode("ascii").split()
            require(kind == "blob", "submodule present")
            committed[os.fsdecode(raw)] = (mode, oid)
    staged = sorted(name for name in index.keys() | committed.keys() if index.get(name) != committed.get(name))
    if actual is None:
        return {"staged": staged}
    crlf = crlf_checkouts(path)
    plain_links = line(path, "config", "--bool", "--get", "core.symlinks", codes=(0, 1)) == "false"
    unstaged = sorted(
        name
        for name, (mode, oid) in index.items()
        if name not in actual or not tracked_content(path / name, mode, oid, name in crlf, plain_links)
    )
    ignored = git(path, "ls-files", "--others", "--ignored", "--exclude-standard", "-z").stdout
    ignored_files = {os.fsdecode(name) for name in ignored.split(b"\0") if name}
    unknown = actual - index.keys() - ignored_files - {".git"}
    return {"staged": staged, "unstaged": unstaged, "untracked": sorted(unknown), "ignored": sorted(ignored_files)}


def registrations_using(repo: Repository, path: Path, branch: str, readers: "GitReaders") -> list[dict[str, str]]:
    entries = []
    for i, entry in enumerate(repo.entries):
        location = Path(entry["worktree"])
        if location == path or entry.get("branch") == branch:
            require(i and location == path and entry.get("branch") == branch, "protected or conflicting checkout")
            require("locked" not in entry, "locked worktree")
            entries.append(entry)
        else:
            if location not in readers.locations:
                readers.locations[location] = dependency_reader(location.resolve)
            require(not readers.locations[location]().is_relative_to(path), "nested registration")
    require(len(entries) <= 1, "ambiguous registrations")
    return entries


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


class GitInputs(NamedTuple):
    merges: dict[str, tuple[str, str, list[str]]]
    fetches: dict[str, set[str]]
    pushes: set[str]
    addresses: dict[str, str]
    direct: set[str]
    rewritten_push: set[str]


def exact_inputs(admin: Path, mapping: str, *, push: bool) -> Iterator[str]:
    """Keep both the branch used by a push expression and every selected ref."""
    source = mapping.removeprefix("+").partition(":")[0]
    if not source or source.startswith("^") or "*" in source:
        return
    if not push:
        yield source
        return
    if literal := re.split(r"[~^]|@\{", source, maxsplit=1)[0]:
        yield literal
    # In this checkout @{-1}@{push} can require two different names.
    # Resolve each prefix before a revision suffix turns it into an object ID.
    for match in re.finditer(r"@\{(?:-[0-9]+|push|upstream|u)\}", source, re.IGNORECASE | re.ASCII):
        result = git(
            admin,
            "--git-dir=.",
            "rev-parse",
            "--verify",
            "--quiet",
            "--symbolic-full-name",
            "--end-of-options",
            source[: match.end()],
            codes=(0, 1, 128),
        )
        if result.returncode == 128:
            # Git treats an explicitly disabled destination and a detached
            # HEAD as fatal even with --quiet. Other failures are uncertain.
            require(
                result.stderr.startswith(
                    (
                        b"fatal: HEAD does not point to a branch",
                        b"fatal: push has no destination (push.default is 'nothing')",
                    )
                ),
                "unverified configured push source",
            )
        elif result.stdout:
            yield os.fsdecode(result.stdout.removesuffix(b"\n"))


def file_remote_inputs(
    admin: Path, configured: dict[str, str], *, selected: str | None = None
) -> Iterator[tuple[str, str, str]]:
    """Read Git's older named transports only where no configured URL overrides them."""
    marker = admin / "commondir"
    common = git_pointer(marker) if checked(marker, file=True, missing=True) else admin
    files: dict[str, dict[str, Path]] = {}
    for location in ("remotes", "branches"):
        directory = common / location
        if not checked(directory, missing=True):
            continue
        for path in (directory / selected,) if selected else directory.iterdir():
            if selected and not checked(path, file=True, missing=True):
                continue
            if path.name in configured or stat.S_ISDIR(path.lstat().st_mode):
                continue
            check_proof_file(path)
            files.setdefault(path.name, {})[location] = path

    for name, definitions in files.items():
        require(name and not any(c in name for c in ":@\r\n"), "ambiguous remote name")
        # Ask the installed Git without contacting a transport. On versions
        # which no longer consume these files, the remote may not exist.
        query = git(admin, "--git-dir=.", "remote", "get-url", "--", name, codes=(0, 2))
        if query.returncode:
            continue
        has_url = False
        if "remotes" in definitions:
            for row in definitions["remotes"].read_bytes().split(b"\n"):
                key, colon, raw = row.partition(b":")
                option = {b"URL": "url", b"Pull": "fetch", b"Push": "push"}.get(key)
                if option and colon:
                    require(b"\0" not in raw, "ambiguous remote definition")
                    value = os.fsdecode(raw.strip())
                    if value:
                        has_url |= option == "url"
                        yield name, option, value
        if not has_url and "branches" in definitions:
            first = definitions["branches"].read_bytes().partition(b"\n")[0].strip()
            require(b"\0" not in first, "ambiguous remote definition")
            address, marker_text, branch = os.fsdecode(first).partition("#")
            if not address:
                continue
            if not marker_text:
                branch = line(admin, "--git-dir=.", "config", "--default", "master", "--get", "init.defaultBranch")
            yield name, "url", address
            yield name, "fetch", HEADS + branch
            # The implicit push source is HEAD, already covered by root symbols.


def configured_inputs(admin: Path, branches: set[str]) -> GitInputs:
    """Collect effective branch, fetch and push readers in this checkout."""
    result = git(
        admin,
        "--git-dir=.",
        "config",
        "--includes",
        "-z",
        "--get-regexp",
        r"^(branch\..*\.(remote|merge|pushremote)|remote\.(pushdefault|.*\..*)|url\..*\.pushinsteadof)$",
        codes=(0, 1),
    )
    sources: dict[str, list[str]] = {}
    remotes: dict[str, str] = {}
    urls: dict[str, str] = {}
    fetches: dict[str, set[str]] = {}
    pushes: set[str] = set()
    named: set[str] = set()
    publish: dict[str, str] = {}
    push_rules: list[tuple[str, str]] = []

    def add_remote(name: str, option: str, value: str) -> None:
        # With no explicit URL, Git can use the remote name itself as a path.
        named.add(name)
        if option in ("url", "pushurl"):
            require(value and len(value.splitlines()) == 1, "ambiguous remote URL")
            if option == "url":
                urls.setdefault(name, value)
        elif option == "push":
            pushes.update(exact_inputs(admin, value, push=True))
        elif option == "fetch":
            for source in exact_inputs(admin, value, push=False):
                fetches.setdefault(name, set()).add(source)

    for row in result.stdout.split(b"\0"):
        if not row:
            continue
        key, _, value = os.fsdecode(row).partition("\n")
        section, _, remainder = key.partition(".")
        name, _, option = remainder.rpartition(".")
        if section == "url":
            push_rules.append((value, name))
        elif section == "remote":
            if remainder == "pushdefault":
                publish[""] = value
                continue
            add_remote(name, option, value)
        elif name in branches:
            if option == "merge":
                sources.setdefault(name, []).append(value)
            elif option == "pushremote":
                publish[name] = value
            else:
                remotes[name] = value

    for name, option, value in file_remote_inputs(admin, urls):
        add_remote(name, option, value)

    merges = {}
    for name, values in sources.items():
        if name in remotes:
            remote = remotes[name]
            merges[name] = remote, urls.get(remote, remote), values
    # Branch defaults can directly name paths, including in checkouts with no
    # upstream. Git's remote get-url handles named remotes only. For an
    # anonymous push, the longest pushInsteadOf prefix precedes insteadOf.
    direct = set(remotes.values()) - named - {"."}
    redirected_push = set()
    outgoing = set(publish.values())
    outgoing.update(value for name, value in remotes.items() if name not in publish and "" not in publish)
    for address in outgoing - named - {"."}:
        matches = (rule for rule in push_rules if address.startswith(rule[0]))
        match = max(matches, key=lambda pair: len(pair[0]), default=None)
        if match is None:
            direct.add(address)
        else:
            prefix, replacement = match
            redirected_push.add(replacement + address.removeprefix(prefix))
    addresses = {name: urls.get(name, name) for name in named}
    return GitInputs(merges, fetches, pushes, addresses, direct, redirected_push)


def current_branches(roots: dict[str, str]) -> set[str]:
    """HEAD can name a branch which has no first commit and thus no ref row."""
    head = roots.get("HEAD", "")
    return {head.removeprefix(HEADS)} if head.startswith(HEADS) else set()


def mapped_merge(admin: Path, remote: str, source: str) -> str:
    """Ask Git to map one additional input using its effective fetch refspecs."""
    # A temporary configuration key gives this input first position without
    # changing the actual branch, its config or any repository files.
    branch = "codexspec-observe-" + secrets.token_hex(16)
    return line(
        admin,
        "--git-dir=.",
        "rev-parse",
        "--verify",
        "--quiet",
        "--symbolic-full-name",
        "--end-of-options",
        branch + "@{upstream}",
        settings={f"branch.{branch}.remote": remote, f"branch.{branch}.merge": source},
        codes=(0, 1),
    )


DirectoryId = tuple[int, int]


def directory_id(path: Path) -> DirectoryId:
    info = checked(path)
    return info.st_dev, info.st_ino


def repository_admins(root: Path) -> Iterator[Path]:
    """Git tries a checkout's inner marker before the literal directory itself."""
    if stat.S_ISDIR(root.lstat().st_mode):
        checked(root)
        if os.path.lexists(root / ".git"):
            yield root / ".git"
    yield root


def local_repository(path: Path, *, reader: bool) -> tuple[Path, Path] | None:
    """Identify the served Git directory without running programs at a configured address."""
    # For each spelling an unusable inner directory can coexist with a
    # valid bare repository. Exhaust both before trying the .git suffix.
    for root in (path, Path(str(path) + ".git")):
        if not os.path.lexists(root):
            continue
        for admin in repository_admins(root):
            if stat.S_ISREG(admin.lstat().st_mode):
                require(reader, "indirect or local endpoint")
                check_proof_file(admin)
                admin = git_pointer(admin, "gitdir: ")
            checked(admin)
            head = admin / "HEAD"
            if not checked(head, file=True, missing=True):
                continue
            if os.path.lexists(admin / "commondir"):
                check_proof_file(admin / "commondir")
                require(reader, "indirect or local endpoint")
                # The private directory serves the common refs and objects.
                common = git_pointer(admin / "commondir")
            else:
                common = admin
            if not all(checked(common / entry, missing=True) for entry in ("objects", "refs")):
                continue
            with head.open("rb") as stream:
                header = stream.read(256)
            if re.match(rb"(?:[a-fA-F0-9]{40}|ref:\s*refs/)", header):
                return root, admin
    return None


def fetch_locations(path: Path) -> Iterator[tuple[Path, DirectoryId]]:
    """A reader can use a checkout, a gitfile or a Git administration directory."""
    if path.name == ".." or path.parent == Path(path.anchor):
        path = installation_directory(path)
    else:
        path = installation_directory(path.parent) / path.name
    if found := local_repository(path, reader=True):
        yield found[0], directory_id(found[1])


class ServingDirectories:
    """Visit each Git directory at most once, stopping at the first match."""

    def __init__(self, common: Path):
        self.pending = git_admins(common)
        self.known: set[DirectoryId] = set()
        self.error: str | None = None

    def includes(self, locations: set[DirectoryId]) -> bool:
        if not self.known.isdisjoint(locations):
            return True
        if self.error is not None:
            raise BlockedError(self.error)
        try:
            for admin in self.pending:
                key = directory_id(admin)
                self.known.add(key)
                if key in locations:
                    return True
        except UNREADABLE as exc:
            # The failed iterator cannot prove that later targets are absent.
            self.error = unavailable_reason(exc)
            raise
        return False


class FetchOrigin(NamedTuple):
    url: str
    locations: set[DirectoryId] | None
    addresses: tuple[Path, ...] = ()

    def serves(self, target: ServingDirectories | str) -> bool:
        if isinstance(target, str):
            return self.url == target or (
                self.locations is None and network_location(self.url) == network_location(target)
            )
        # Every registered administration directory serves the common refs.
        locations = self.locations
        return locations is not None and target.includes(locations)


def fetch_origin(admin: Path, url: str, cwd: Path) -> FetchOrigin:
    # --get-url applies insteadOf without contacting a server. Keep configured
    # URLs, which can contain credentials, off the command line.
    alias = "codexspec-observe-" + secrets.token_hex(16)
    effective = line(
        admin,
        "--git-dir=.",
        "ls-remote",
        "--get-url",
        alias,
        settings={"remote." + alias + ".url": url},
    )
    require(effective and len(effective.splitlines()) == 1, "ambiguous merge URL")
    return resolved_origin(admin, effective, cwd)


def resolved_origin(admin: Path, effective: str, cwd: Path) -> FetchOrigin:
    path = transport_path(effective, reader=True)
    if path is None:
        return FetchOrigin(effective, None)
    if path.is_absolute():
        bases = {cwd}  # Joining an absolute path ignores the base.
    elif checked(admin / "commondir", file=True, missing=True):
        bases = {git_pointer(admin / "gitdir").parent}
    else:
        primary = registrations(admin)[0]
        bases = {Path(primary["worktree"])}
        # Git retains cwd in a bare repository. Both the current invocation
        # and a fetch from the registered root can have live consumers.
        if "bare" in primary and cwd.is_relative_to(admin):
            bases.add(cwd)
    # A gitfile may live inside the checkout being removed even when the
    # Git directory it points at will survive.
    local = dict(pair for base in bases for pair in fetch_locations(base / path))
    return FetchOrigin(effective, set(local.values()), tuple(local))


def registration_origins(admin: Path, cwd: Path, config: GitInputs) -> Iterator[FetchOrigin]:
    """Include named transports even if no branch uses them as its upstream."""
    seen: set[str] = set()
    urls = set(config.addresses.values()) | config.direct
    for url in urls:
        origin = fetch_origin(admin, url, cwd)
        seen.add(origin.url)
        yield origin
    for address in config.rewritten_push - seen:
        yield resolved_origin(admin, address, cwd)
        seen.add(address)
    for name in config.addresses:
        # Push may use a list of URLs or pushInsteadOf, independently of fetch.
        # Only pass a remote name to Git, never a configured URL.
        require(name and not any(c in name for c in ":@\r\n"), "ambiguous remote name")
        destinations = line(admin, "--git-dir=.", "remote", "get-url", "--push", "--all", "--", name)
        require(destinations, "ambiguous push URL")
        for address in destinations.split("\n"):
            require(address, "ambiguous push URL")
            if address not in seen:
                yield resolved_origin(admin, address, cwd)
                seen.add(address)


class AdminQueries:
    """Share read-only Git observations for the lifetime of one inventory."""

    def __init__(self) -> None:
        self.rows = cache(lambda admin: tuple(ref_rows(admin, git_dir=True)))
        self.config = cache(lambda admin, branches: configured_inputs(admin, set(branches)))


def registration_targets(admin: Path, parent: Path, cwd: Path, queries: AdminQueries) -> Iterator[DirectoryId | Path]:
    """Resolve immediate readers and fetch URLs that depend on a worktree registration."""
    roots = dict(root_symbols(admin, immediate=True))
    targets = set(roots.values())
    branches = current_branches(roots)
    for name, _, symbolic, _ in queries.rows(admin):
        if name.startswith(HEADS):
            branches.add(name.removeprefix(HEADS))
        if symbolic:
            # %(symref) follows the chain and may only show its endpoint.
            targets.add(line(admin, "--git-dir=.", "symbolic-ref", "--no-recurse", "--", name))
    config = queries.config(admin, frozenset(branches))
    targets.update(config.pushes)
    for remote, _, sources in config.merges.values():
        if remote == ".":
            targets.update(sources)
    for origin in registration_origins(admin, cwd, config):
        yield from origin.locations or ()
        yield from origin.addresses
    for target in targets:
        prefix, _, rest = target.removeprefix("main-worktree/").partition("/")
        if prefix.casefold() != "worktrees":
            continue
        identifier = rest.partition("/")[0]
        require(Path(identifier).parts == (identifier,) and identifier != "..", "ambiguous worktree reader")
        candidate = checked(parent / identifier, missing=True)
        if candidate:
            yield candidate.st_dev, candidate.st_ino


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
    """Index registration and ref dependencies lazily within a single inventory."""

    def __init__(self, common: Path, cwd: Path):
        self.common = common
        self.cwd = cwd
        self.pending: set[Path] | None = None
        self.unknown: set[Path] = set()
        self.users: dict[DirectoryId, set[Path]] = {}
        self.queries = AdminQueries()
        self.addresses: dict[Path, set[Path]] = {}
        self.refs = dependency_reader(partial(RefDependencies, common, cwd, self.queries))
        self.operations = dependency_reader(lambda: tuple(operation_users(common)))
        self.registrations = dependency_reader(partial(registration_index, common))
        self.locations: dict[Path, Callable[[], Path]] = {}

    def require_unused(self, removed: Path, checkout: Path) -> None:
        if self.pending is None:
            self.pending = set(git_admins(self.common))
        # A single-target inspection never needs the removed context. A
        # subsequent candidate may need it, so leave it pending until then.
        for admin in self.pending - {removed}:
            try:
                for target in registration_targets(admin, removed.parent, self.cwd, self.queries):
                    if isinstance(target, Path):
                        self.addresses.setdefault(target, set()).add(admin)
                    else:
                        self.users.setdefault(target, set()).add(admin)
            except UNREADABLE:
                self.unknown.add(admin)
            self.pending.remove(admin)
        require(not self.unknown - {removed}, "unverified worktree reader")
        users = self.users.get(directory_id(removed), set())
        require(not users - {removed}, "another ref uses this registration")
        for address, consumers in self.addresses.items():
            if consumers - {removed}:
                require(
                    not any(contains_path(base, address, base) for base in (checkout, removed)),
                    "another checkout uses this Git address",
                )


def network_location(url: str) -> tuple[str, bytes]:
    """Compare visible repository locations without credentials or another connection."""
    if "://" not in url:
        host, _, path = url.partition(":")
        return host.rsplit("@", 1)[-1].casefold(), os.fsencode(path.strip("/").removesuffix(".git"))
    parsed = urlsplit(url)
    require(parsed.hostname, "ambiguous network address")
    return (parsed.hostname or "").casefold(), unquote_to_bytes(parsed.path.strip("/").removesuffix(".git"))


class RefDependencies:
    """Snapshot checkout-specific readers for this inventory, never across approvals."""

    def __init__(self, common: Path, cwd: Path, queries: AdminQueries | None = None):
        queries = queries or AdminQueries()
        self.common = common
        self.cwd = cwd
        self.visible_targets: set[str] = set()
        self.names: set[str] = set()
        self.merges: list[tuple[Path, str, str, list[str]]] = []
        self.unmapped: list[tuple[Path, str, str]] = []
        self.fetches: list[tuple[Path, str, str, set[str]]] = []
        self.pushes: set[str] = set()
        self.origins: dict[tuple[Path, str], Callable[[], FetchOrigin]] = {}
        self.providers: dict[Path, ServingDirectories] = {}
        self.targets = dependency_reader(self._targets)
        for admin in git_admins(common):
            checked(admin / "refs", missing=True)
            roots = dict(root_symbols(admin))
            self.visible_targets.update(roots.values())
            branches = current_branches(roots)
            for name, _, symbolic, upstream in queries.rows(admin):
                self.names.add(name)
                if name.startswith(HEADS):
                    branches.add(name.removeprefix(HEADS))
                self.visible_targets.update((symbolic, upstream))
            config = queries.config(admin, frozenset(branches))
            for branch, (remote, url, sources) in config.merges.items():
                self.merges.append((admin, remote, url, sources))
                # A materialized branch row already supplied its first upstream.
                # Unborn branches have no row but can have a working upstream.
                start = 1 if HEADS + branch in self.names else 0
                self.unmapped.extend((admin, remote, value) for value in sources[start:])
            for remote, required in config.fetches.items():
                self.fetches.append((admin, remote, config.addresses.get(remote, remote), required))
            self.pushes.update(config.pushes)

    def _targets(self) -> set[str]:
        # A fetch-only source can be valid without an upstream mapping. Resolve
        # additional local targets only when checking a changed local ref.
        targets = self.visible_targets.copy()
        targets.update(mapped_merge(admin, remote, value) for admin, remote, value in self.unmapped)
        targets.discard("")
        return targets

    def check_source(self, repository: Path | str, ref: str, reason: str) -> None:
        """A merge, fetch or push may require a source without any tracking ref."""
        names = {ref, ref.removeprefix("refs/"), ref.removeprefix(HEADS), ref.removeprefix(REMOTES)}
        if repository == self.common:
            # A push revision can resolve a loose ref with an alternate
            # spelling. Packed names need not share that equivalence.
            for source in self.pushes:
                for name in names:
                    if source.casefold() == name.casefold():
                        alternate = ref.removesuffix(name) + source
                        require(not same_reference(self.common, ref, alternate), reason + ": configured push source")
        for admin, remote, url, sources in chain(self.merges, self.fetches):
            if names.isdisjoint(sources):
                continue
            if remote == ".":
                uses = repository == self.common
            else:
                key = admin, url
                if key not in self.origins:
                    self.origins[key] = dependency_reader(partial(fetch_origin, admin, url, self.cwd))
                origin = self.origins[key]()
                if isinstance(repository, str):
                    uses = origin.serves(repository)
                else:
                    if repository not in self.providers:
                        self.providers[repository] = ServingDirectories(repository)
                    uses = origin.serves(self.providers[repository])
            require(not uses, reason + ": configured merge or fetch source")

    def check(self, ref: str, reason: str) -> None:
        self.check_source(self.common, ref, reason)
        for name in self.names:
            # A packed entry and another loose name can share physical storage.
            if name != ref and (not name.isascii() or name.lower() == ref.lower()):
                require(not same_reference(self.common, ref, name), reason)
                require(not same_reference(self.common / "logs", ref, name), reason)
        for target in self.targets():
            require(not same_reference(self.common, ref, target), reason)


def operation_users(common: Path) -> Iterator[tuple[str | None, str]]:
    """Rebase and bisect can detach HEAD while retaining a claim to a branch."""
    try:
        for admin in git_admins(common):
            for relative in ("rebase-merge/head-name", "rebase-apply/head-name", "BISECT_START"):
                marker = admin / relative
                if checked(marker, file=True, missing=True):
                    value = read_control(marker)
                    target = value if value.startswith("refs/") else HEADS + value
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


def branch_facts(
    repo: Repository,
    refs: dict[str, tuple[str, str]],
    default: str,
    name: str,
    item: JsonObject,
    readers: GitReaders,
) -> JsonObject:
    path = repo.parent / name
    branch = HEADS + name
    tip, symbolic = refs.get(branch, (None, None))
    item.update(
        default=default,
        tip=tip,
        remote={ref: oid for ref, (oid, _) in refs.items() if ref.startswith(REMOTES) and ref.endswith("/" + name)},
    )
    require(not symbolic and name != default, "protected default or symbolic branch")
    check_in_progress(repo.common, branch, readers)
    record = read_record(repo, name, path)
    exists = checked(path, missing=True) is not None
    matches = registrations_using(repo, path, branch, readers)
    require(not exists or matches, "occupied worktree path")
    require(record or (tip and authored(repo, name, tip)), "no verified CodexSpec identity")
    item["record"] = record is not None
    evidence: list[object] = [record, matches]
    if tip:
        base, alias = refs.get(HEADS + default, (None, None))
        if not base or alias:
            raise BlockedError("unknown local default branch")
        verify_direct_tip(repo, HEADS + default, base)
        verify_direct_tip(repo, branch, tip)
        if record:
            require(
                any(ancestor(repo, oid, tip) for oid in record["baselines"]) or authored(repo, name, tip),
                "branch no longer matches preparation",
            )
        merged = ancestor(repo, tip, base)
        missing = [] if merged else line(repo.cwd, "rev-list", tip, "^" + base).splitlines()
        item.update(default_tip=base, merged=merged, missing=missing)
    if matches:
        if not tip or matches[0].get("HEAD") != tip:
            raise BlockedError("registered tip mismatch")
        require(exists != ("prunable" in matches[0]), "unverified missing path")
        admin = administration(repo, path, branch, exists, readers)
        readers.require_unused(admin, path)
        actual: set[str] | None = set() if exists else None
        if exists:
            for owner in path.parents:
                if os.path.lexists(owner / ".git"):
                    check_enclosing_index(owner, path)
            item["bytes"], content = tree(path, files=actual)
            evidence.append(content)
        item["registration_bytes"], registration = registration_evidence(admin)
        check_history(repo.common, (admin / file for file in WORKTREE_RECOVERY_PATHS), refs)
        evidence.append(registration)
        if not exists:
            item["bytes"] = item["registration_bytes"]
        changes = file_changes(repo, admin, path, tip, actual)
        item["changes"] = changes
        require(not any(changes.values()), "resolve working files or index changes first")
        require(not repo.cwd.is_relative_to(path), "leave the invoking worktree first")
        item.update(
            operation="remove-worktree" if exists else "remove-registration", reason="verify no remaining users"
        )
    elif tip:
        evidence.append(reference_storage(repo.common, branch))
        readers.refs().check(branch, "HEAD, symbolic ref, upstream or another name uses this branch")
        check_history(repo.common, [repo.common / "logs" / branch], refs)
        item.update(
            operation="remove-branch",
            bytes=0,
            reason="contained locally" if merged else "explicit history discard needed",
        )
    else:
        # A dangling symbolic branch and an alternate loose spelling can both
        # be missing from the exact keys returned by for-each-ref.
        evidence.append(reference_storage(repo.common, branch))
        require(not os.path.lexists(repo.common / branch), "ambiguous remaining branch storage")
        query = git(repo.cwd, "symbolic-ref", "--quiet", "--no-recurse", branch, codes=(0, 1))
        require(query.returncode == 1, "remaining symbolic branch")
        readers.refs().check(branch, "branch still referenced")
        marker = repo.records / (name + ".json")
        info = checked(marker, file=True)
        item.update(operation="remove-record", reason="obsolete workspace record", path=str(marker), bytes=info.st_size)
        evidence.extend([identity(info), digest(marker.read_bytes())])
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


def branch_inventory(repo: Repository, feature: str | None) -> list[JsonObject]:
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
    readers = GitReaders(repo.common, repo.cwd)
    result = []
    for name in branch_names(repo, feature, refs):
        item = protected(repo.parent / name, name, "unverified feature")
        item.update(kind="feature")
        try:
            branch_facts(repo, refs, default, name, item, readers)
        except UNREADABLE as exc:
            item.update(operation=None, reason=unavailable_reason(exc))
        result.append(item)
    return result


def apply_branch(repo: Repository, request: JsonObject) -> JsonObject:
    name = request["id"]
    require(valid(FEATURE, name), "invalid feature")
    # Check the destination before creating a lock through a mounted parent.
    check_git_mounts(repo.common, repo.parent, repo.records, repo.records / "create.lock")
    with locked(repo.records / "create.lock"):
        # Re-read registrations after acquiring the same lock as workspace preparation.
        repo = Repository()
        item = verify_selection(branch_inventory(repo, name), request)
        operation = request["operation"]
        path = Path(item["path"])
        if operation == "remove-record":
            checked(path, file=True)
            path.unlink()
            require(not os.path.lexists(path), "record still present")
        elif operation == "remove-branch":
            tip = item["tip"]
            require(item["merged"] or request.get("discard_tip") == tip, "explicit discard of this tip required")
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


def check_transport(repo: Repository, name: str, url: str) -> None:
    # Never evaluate program settings supplied by this project. Include
    # worktree and included configuration without logging any keys or values.
    keys = git(repo.cwd, "config", "--includes", "--show-scope", "--name-only", "--list", "-z").stdout
    require(keys.endswith(b"\0"), "unknown transport configuration")
    parts = keys[:-1].split(b"\0")
    require(len(parts) % 2 == 0 and all(parts), "unknown transport configuration")
    if url.startswith("https://") and any(
        key.lower().startswith(b"http.") and key.lower().endswith(b".savecookies") for key in parts[1::2]
    ):
        # A URL-scoped option can override a generic -c. Inspect all scopes
        # without putting the URL or an embedded credential on a command line.
        settings = git(repo.cwd, "config", "--includes", "-z", "--bool", "--get-regexp", r"^http(\..*)?\.savecookies$")
        values = settings.stdout.removesuffix(b"\0").split(b"\0")
        require(all(v.endswith(b"\nfalse") for v in values), "unsafe transport cookie persistence")
    # Git normalizes section and variable names, but the remote subsection
    # is case-sensitive. Even empty overrides in inherited config are unsafe.
    blocked = {f"remote.{name}.{option}".encode("ascii") for option in ("vcs", "receivepack", "uploadpack")}
    for scope, key in zip(parts[::2], parts[1::2]):
        require(key not in blocked, "custom endpoint transport")
        if scope in {b"local", b"worktree"}:
            key = key.lower()
            program = key in {b"core.sshcommand", b"core.askpass", b"core.gitproxy"} or (
                key.startswith(b"credential.") and key.endswith(b".helper")
            )
            require(not program, "custom endpoint transport")


def transport_path(url: str, *, reader: bool = False) -> Path | None:
    """Separate local transports from network URLs without connecting."""
    if url.startswith("file://"):
        parsed = urlsplit(url)
        require(parsed.netloc in ("", "localhost") and not parsed.query and not parsed.fragment, "unsafe file endpoint")
        name = os.fsdecode(unquote_to_bytes(parsed.path))
        if os.name == "nt" and re.match(r"^/[a-zA-Z]:/", name):
            name = name[1:]
        path = Path(name)
        require(path.is_absolute(), "ambiguous file endpoint")
    else:
        path = Path(url)
        if not path.is_absolute():
            if ":" in url and "/" not in url.split(":", 1)[0]:
                require(
                    url.startswith(("https://", "git://", "ssh://"))
                    or (reader and url.startswith("http://"))
                    or ("://" not in url and "::" not in url and not url.startswith("file:")),
                    "unsupported endpoint transport",
                )
                return None
            require(not url.startswith("~"), "ambiguous relative endpoint")
    return path


def local_endpoint(repo: Repository, url: str) -> tuple[list[list[int]], Path] | None:
    """Bind a local transport to its actual Git directory, never an indirect gitfile."""
    path = transport_path(url)
    if path is None:
        return None
    if not path.is_absolute():
        # Git changes to the worktree root for an ordinary checkout.
        # A bare caller resolves a relative transport in its working directory.
        bare = line(repo.cwd, "rev-parse", "--is-bare-repository") == "true"
        base = repo.cwd if bare else Path(line(repo.cwd, "rev-parse", "--show-toplevel"))
        path = base / path
    path = installation_directory(path)
    candidate = local_repository(path, reader=False)
    if candidate is None:
        raise BlockedError("missing local endpoint path")
    path, admin = candidate
    result = [identity(checked(path)), identity(checked(admin))]
    require(
        admin != repo.common and directory_id(admin) != repo.common_id and not os.path.lexists(admin / "commondir"),
        "indirect or local endpoint",
    )
    for name in ("objects", "refs", "HEAD", "config"):
        result.append(identity(checked(admin / name, file=name in ("HEAD", "config"))))
    require(
        not any(m.is_relative_to(admin) or m == path for m in mounts()) and not os.path.ismount(path),
        "unsafe mounted endpoint",
    )
    check_git_mounts(admin, admin)
    require(Path(line(path, "rev-parse", "--absolute-git-dir")) == admin, "ambiguous local endpoint")
    return result, admin


def receiver_state(admin: Path, ref: str, client: tuple[Path, str] | None) -> str:
    """An older local upload-pack may advertise a symbolic branch as a direct ref."""
    storage = reference_storage(admin, ref)
    query = git(admin, "symbolic-ref", "--quiet", "--no-recurse", ref, codes=(0, 1))
    require(query.returncode == 1, "symbolic receiving branch")
    check_in_progress(admin, ref)
    readers = RefDependencies(admin, admin)
    readers.check(ref, "receiving default, checkout or symbolic ref depends on branch")
    if client is not None:
        readers.check_source(*client, "receiving checkout uses client tracking ref")
    check_history(admin, [admin / "logs" / ref])
    return storage


def tracking_state(
    repo: Repository, name: str, feature: str, receiver: Path | str, *, mapped: bool
) -> tuple[str | None, str]:
    """A named push changes the receiver and only the tracking ref it maps."""
    tracking = REMOTES + name + "/" + feature
    storage = reference_storage(repo.common, tracking) if mapped else ""
    if mapped:
        check_in_progress(repo.common, tracking)
    readers = RefDependencies(repo.common, repo.cwd)
    reason = "dependent tracking ref or checkout"
    readers.check_source(receiver, HEADS + feature, reason)
    if not mapped:
        return None, ""
    readers.check(tracking, reason)
    result = git(repo.cwd, "symbolic-ref", "--quiet", "--no-recurse", tracking, codes=(0, 1))
    require(result.returncode == 1, "symbolic tracking ref")
    tip = None
    for ref, value, target, _ in ref_rows(repo.cwd):
        if ref == tracking:
            require(not target and valid(OID, value), "invalid tracking ref")
            tip = value
    require(tip or not os.path.lexists(repo.common / tracking), "ambiguous tracking ref")
    return tip, storage


class LocalReceiver(NamedTuple):
    admin: str
    storage: str


class Endpoint(NamedTuple):
    address: str
    receiving: LocalReceiver | None
    mapped: bool
    tracking: tuple[str | None, str]


def endpoint_mappings(repo: Repository, name: str) -> list[str]:
    """A named push can prune a local destination supplied by a legacy Pull line."""
    prefix = "remote." + name + "."
    configured = git(repo.cwd, "config", "-z", "--get-all", prefix + "fetch", codes=(0, 1))
    mappings = [os.fsdecode(row) for row in configured.stdout.split(b"\0")[:-1]]
    # Only a fetch URL suppresses the file definition. A separate push URL
    # or an existing fetch refspec can coexist with a file-based mapping.
    if git(repo.cwd, "config", "--get-all", prefix + "url", codes=(0, 1)).returncode:
        admin = Path(line(repo.cwd, "rev-parse", "--absolute-git-dir"))
        mappings.extend(value for _, option, value in file_remote_inputs(admin, {}, selected=name) if option == "fetch")
    require(
        all(value.removeprefix("+") == f"refs/heads/*:refs/remotes/{name}/*" for value in mappings),
        "ambiguous endpoint tracking",
    )
    return mappings


def endpoint(repo: Repository, name: str, feature: str) -> Endpoint:
    current = line(repo.cwd, "rev-parse", "--path-format=absolute", "--git-common-dir")
    require(Path(current) == repo.common and directory_id(repo.common) == repo.common_id, "sender repository changed")
    require(
        valid(re.compile(r"[a-zA-Z0-9][a-zA-Z0-9_.-]*"), name) and name in line(repo.cwd, "remote").splitlines(),
        "unknown remote",
    )
    mappings = endpoint_mappings(repo, name)
    fetch = line(repo.cwd, "remote", "get-url", "--all", name)
    push = line(repo.cwd, "remote", "get-url", "--push", "--all", name)
    require(fetch and len(fetch.splitlines()) == 1 and fetch == push, "ambiguous remote endpoint")
    mirror = line(repo.cwd, "config", "--bool", "--get", f"remote.{name}.mirror", codes=(0, 1))
    require(mirror != "true", "mirror endpoint")
    check_transport(repo, name, fetch)
    # Never return URLs or Git diagnostics to the caller.
    local = local_endpoint(repo, fetch)
    address = digest(encode([fetch, mappings, local[0] if local else None]))
    client = (repo.common, REMOTES + name + "/" + feature) if mappings else None
    receiving = LocalReceiver(str(local[1]), receiver_state(local[1], HEADS + feature, client)) if local else None
    tracking = tracking_state(repo, name, feature, local[1] if local else fetch, mapped=bool(mappings))
    if mappings:
        check_history(repo.common, [repo.common / "logs" / (REMOTES + name + "/" + feature)])
    return Endpoint(address, receiving, bool(mappings), tracking)


def remote_name_matches(name: str, target: str) -> bool:
    """The network cannot prove whether two spellings share loose storage."""
    # The selected feature ref is restricted to lowercase ASCII.
    return unicodedata.normalize("NFC", name).casefold() == target


def remote_heads(repo: Repository, name: str, target: str, *, network: bool) -> tuple[str, dict[str, str]]:
    # A tag or note can be a symbolic user even when all branch tips are direct.
    result = git(repo.cwd, "ls-remote", "--symref", name, transport=True, inspect_protocol=network)
    if network:
        # Protocol v0 can hide non-HEAD symrefs. Requesting v2 does not prove
        # the server negotiated it. Require the actual ls-refs exchange.
        packets = [row.split(b"packet:", 1)[1].strip() for row in result.stderr.splitlines() if b"packet:" in row]
        require(
            b"ls-remote< version 2" in packets
            and b"ls-remote> command=ls-refs" in packets
            and b"ls-remote> symrefs" in packets,
            "remote symbolic reference reporting unavailable",
        )
    output = result.stdout
    heads = {}
    symbolic: dict[str, str] = {}
    default = None
    for row in output.splitlines():
        value, ref = os.fsdecode(row).split("\t")
        if network and ref != target:
            require(not remote_name_matches(ref, target), "ambiguous remote ref spelling")
            if value.startswith("ref: "):
                require(not remote_name_matches(value[5:], target), "dependent remote ref")
        if ref != "HEAD" and not ref.startswith(HEADS):
            require(value != "ref: " + target, "dependent remote ref")
            continue
        if ref == "HEAD" and value.startswith("ref: " + HEADS):
            require(default is None, "ambiguous remote default")
            default = value[5:]
        elif value.startswith("ref: "):
            # A v2 symbolic branch has both a declaration and an object row.
            destination = value.removeprefix("ref: ")
            require(ref != "HEAD" and ref != target and ref not in symbolic, "ambiguous remote ref")
            require(destination.startswith("refs/") and destination != target, "dependent remote ref")
            symbolic[ref] = destination
        else:
            require(valid(OID, value) and ref not in heads, "ambiguous remote ref")
            heads[ref] = value
    for ref, destination in symbolic.items():
        require(ref in heads and ref != destination and ref != default, "ambiguous remote ref")
        if destination.startswith(HEADS):
            require(heads[ref] == heads.get(destination), "ambiguous remote ref")
    if not default or not heads.get("HEAD") or heads.get(default) != heads["HEAD"]:
        raise BlockedError("unknown remote default")
    return default, heads


def remote_merged(repo: Repository, observed: Endpoint, tip: str, default: str) -> bool:
    """A complete sender may be able to walk beyond the receiver's shallow boundary."""
    try:
        if not ancestor(repo, tip, default):
            return False
        if observed.receiving is None:
            return True
        admin = Path(observed.receiving.admin)
        result = git(admin, "--git-dir=.", "merge-base", "--is-ancestor", tip, default, codes=(0, 1))
        return result.returncode == 0
    except BlockedError as exc:
        raise BlockedError("remote history unavailable") from exc


def remote(repo: Repository, request: JsonObject) -> JsonObject:
    """Observe a requested remote or delete one approved merged ref with a lease."""
    execute = "delete_ref" in request
    required = ("feature", "remote", "requested")
    fields(request, required + (("authorized", "delete_ref", "snapshot") if execute else ()))
    require(request["requested"] is True, "direct remote request required")
    feature = feature_arg(request)
    if not feature:
        raise BlockedError("invalid feature")
    name = request["remote"]
    ref = HEADS + feature
    if execute:
        require(
            request["authorized"] is True and request["delete_ref"] == ref and valid(DIGEST, request["snapshot"]),
            "separate remote authorization required",
        )
    check_git_mounts(repo.common, repo.records)
    observed = endpoint(repo, name, feature)
    default, heads = remote_heads(repo, name, ref, network=observed.receiving is None)
    require(default != ref, "protected remote default")
    require(ref in heads, "remote branch changed or absent")
    tip = heads[ref]
    merged = remote_merged(repo, observed, tip, heads[default])
    # A named push also prunes the mapped tracking ref and its reflog.
    # The lease covers only the receiving branch, which may have moved
    # away from history still held locally.
    tracking_tip = observed.tracking[0] if observed.mapped else None
    facts = {
        "remote": name,
        "tracking_tip": tracking_tip,
        "ref": ref,
        "tip": tip,
        "default": default.removeprefix(HEADS),
        "default_tip": heads[default],
        "merged": merged,
    }
    snapshot = digest(encode([repo.owner_id, facts, observed]))
    if execute:
        require(merged, "remote history not merged")
        require(request["snapshot"] == snapshot, "remote observation changed")
    if merged and tracking_tip and tracking_tip != tip:
        require(
            ancestor(repo, tracking_tip, heads[default]),
            f"preserve unmerged local tracking history at {tracking_tip} before remote deletion",
        )
    record = read_record(repo, feature, repo.parent / feature)
    require(
        authored(repo, feature, tip) or (record and any(ancestor(repo, base, tip) for base in record["baselines"])),
        "unverified remote feature",
    )
    if not execute:
        return {"status": "inspected", **facts, "snapshot": snapshot if merged else None}
    require(endpoint(repo, name, feature) == observed, "endpoint or tracking changed")
    require(remote_merged(repo, observed, tip, heads[default]), "remote history not merged")
    git(
        repo.cwd,
        "push",
        "--porcelain",
        "--no-follow-tags",
        "--recurse-submodules=no",
        f"--force-with-lease={ref}:{tip}",
        name,
        ":" + ref,
        transport=True,
    )
    require(endpoint(repo, name, feature).address == observed.address, "endpoint changed after push, reinspect")
    after_default, after = remote_heads(repo, name, ref, network=observed.receiving is None)
    final = endpoint(repo, name, feature)
    require(
        final.address == observed.address
        and (final.tracking[0] is None if observed.mapped else final.tracking == observed.tracking)
        and ref not in after
        and after_default == default
        and after[default] == heads[default],
        "remote removal unverified, reinspect",
    )
    return {"status": "removed", **facts}


OPERATIONS = {"begin": begin, "finish": finish, "inspect": inspect, "apply": apply, "remote": remote}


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
