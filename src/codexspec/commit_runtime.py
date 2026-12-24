"""Shared, standalone staged-commit guard; requires only Python 3.11+ and Git.

The agent supplies the message. Original-index snapshot/commit never stage files.
Automatic distill callers can prepare and finalize their explicitly owned profile
delta through the separate distill actions. CLI and installed byte-identical
copies execute this same implementation.
"""

from __future__ import annotations

import hashlib
import json
import os
import re
import shlex
import shutil
import subprocess
import sys
import tempfile
from collections.abc import Iterator, Mapping
from contextlib import contextmanager
from pathlib import Path
from typing import Any, Sequence

GIT_TIMEOUT_SECONDS = 600
GIT_COMMIT_TIMEOUT_SECONDS = 3600
JSON_ACTIONS = frozenset({"commit", "commit-automatic-merge", "distill-prepare", "distill-commit", "distill-close"})
_FALLBACK_LOCAL_ENV_VARS = {
    "GIT_ALTERNATE_OBJECT_DIRECTORIES",
    "GIT_COMMON_DIR",
    "GIT_CONFIG",
    "GIT_CONFIG_COUNT",
    "GIT_CONFIG_PARAMETERS",
    "GIT_DIR",
    "GIT_GRAFT_FILE",
    "GIT_IMPLICIT_WORK_TREE",
    "GIT_INDEX_FILE",
    "GIT_INTERNAL_SUPER_PREFIX",
    "GIT_NO_REPLACE_OBJECTS",
    "GIT_OBJECT_DIRECTORY",
    "GIT_PREFIX",
    "GIT_REPLACE_REF_BASE",
    "GIT_SHALLOW_FILE",
    "GIT_WORK_TREE",
}


class AutomationError(RuntimeError):
    """An automation operation could not safely continue."""

    def __init__(self, code: str, message: str | None = None) -> None:
        super().__init__(f"{code}: {message}" if message else code)
        self.code = code


class GitRunner:
    """Run Git against an explicit repository with caller-local state removed."""

    def __init__(self, *, preserve_configuration: bool = False) -> None:
        self.local_environment_variables = self._discover_local_environment_variables()
        if preserve_configuration:
            # Direct commits operate in the invoking repository. Its command-
            # scope configuration includes hook and signing policies. Foreign
            # repository callers retain the default fully sanitized environment.
            self.local_environment_variables -= {"GIT_CONFIG", "GIT_CONFIG_COUNT", "GIT_CONFIG_PARAMETERS"}

    @staticmethod
    def _discover_local_environment_variables() -> frozenset[str]:
        env = os.environ.copy()
        for name in _FALLBACK_LOCAL_ENV_VARS:
            env.pop(name, None)
        result = _run_git_with_timeout(
            ["git", "rev-parse", "--local-env-vars"],
            env=env,
        )
        reported = set(result.stdout.split()) if result.returncode == 0 else set()
        return frozenset(_FALLBACK_LOCAL_ENV_VARS | reported)

    def environment(self) -> dict[str, str]:
        env = os.environ.copy()
        for name in self.local_environment_variables:
            env.pop(name, None)
        return env

    def run(
        self,
        repository: Path,
        *args: str,
        check: bool = True,
        input_text: str | None = None,
        index_file: Path | None = None,
        reflog_action: str | None = None,
        timeout_seconds: int = GIT_TIMEOUT_SECONDS,
    ) -> subprocess.CompletedProcess[str]:
        environment = self.environment()
        if reflog_action is not None:
            environment.setdefault("GIT_REFLOG_ACTION", reflog_action)
        if index_file is not None:
            environment["GIT_INDEX_FILE"] = str(index_file.resolve())
        result = _run_git_with_timeout(
            ["git", "-C", str(repository), *args],
            input=input_text,
            env=environment,
            timeout_seconds=timeout_seconds,
        )
        if check and result.returncode != 0:
            detail = result.stderr.strip() or result.stdout.strip()
            raise AutomationError("git_command_failed", f"git {' '.join(args)}: {detail}")
        return result


def _run_git_with_timeout(
    command: list[str],
    *,
    input: str | None = None,
    env: Mapping[str, str] | None = None,
    timeout_seconds: int = GIT_TIMEOUT_SECONDS,
) -> subprocess.CompletedProcess[str]:
    try:
        # Text-mode stdin rewrites LF to CRLF on Windows, changing prepared
        # blobs and commit messages. Encode explicitly to preserve input bytes.
        result = subprocess.run(
            command,
            capture_output=True,
            check=False,
            timeout=timeout_seconds,
            input=input.encode("utf-8") if input is not None else None,
            env=env,
        )
        stdout, stderr = (
            value.decode("utf-8").replace("\r\n", "\n").replace("\r", "\n") for value in (result.stdout, result.stderr)
        )
        return subprocess.CompletedProcess(result.args, result.returncode, stdout, stderr)
    except subprocess.TimeoutExpired as exc:
        raise AutomationError("git_command_timeout", f"git {' '.join(command[1:])}") from exc


def validate_message(message: str, scope: str | None = None) -> None:
    if not isinstance(message, str) or not message.strip() or "\0" in message:
        raise AutomationError("invalid_commit_message")
    if scope is None:
        # Direct callers may follow a project-specific convention. Helpers own
        # their fixed feature/blueprint scope and validate it below.
        return
    subject = message.splitlines()[0]
    matched = re.fullmatch(
        r"(build|chore|ci|docs|feat|fix|perf|refactor|revert|style|test)(?:\(([^\n()]+)\))?!?: .+", subject
    )
    if matched is None or (scope is not None and matched.group(2) != scope):
        raise AutomationError("invalid_commit_message", "use the required Conventional Commits scope")


def _head(repository: Path, git: GitRunner) -> str | None:
    result = git.run(repository, "rev-parse", "--verify", "HEAD", check=False)
    return result.stdout.strip() if result.returncode == 0 else None


def _merge_heads(repository: Path, git: GitRunner) -> list[str]:
    path = Path(git.run(repository, "rev-parse", "--path-format=absolute", "--git-path", "MERGE_HEAD").stdout.strip())
    return path.read_text(encoding="ascii").splitlines() if path.exists() else []


def snapshot(repository: Path, *, use_caller_index: bool = True) -> dict[str, Any]:
    """Capture caller index/configuration, or clean state for a managed workspace."""
    git = GitRunner(preserve_configuration=use_caller_index)
    repository = repository.resolve()
    caller_index = os.environ.get("GIT_INDEX_FILE") if use_caller_index else None
    index = (
        Path(caller_index).resolve()
        if caller_index
        else Path(git.run(repository, "rev-parse", "--path-format=absolute", "--git-path", "index").stdout.strip())
    )
    merge_heads = _merge_heads(repository, git)
    difference = git.run(
        repository, "diff", "--cached", "--quiet", "--ignore-submodules=none", check=False, index_file=index
    )
    if difference.returncode not in (0, 1):
        raise AutomationError("git_command_failed", difference.stderr.strip() or "cannot read staged changes")
    empty = difference.returncode == 0
    if empty and not merge_heads:
        raise AutomationError("empty_staged_changes")
    result: dict[str, Any] = {
        "workspace": str(repository),
        "index_file": str(index),
        "head": _head(repository, git),
        "tree": git.run(repository, "write-tree", index_file=index).stdout.strip(),
    }
    if merge_heads:
        result["merge_heads"] = merge_heads
        if empty:
            message_path = Path(
                git.run(repository, "rev-parse", "--path-format=absolute", "--git-path", "MERGE_MSG").stdout.strip()
            )
            result["default_message"] = message_path.read_text(encoding="utf-8")
    return result


def commit_snapshot(
    repository: Path,
    analyzed: dict[str, Any],
    message: str | None,
    *,
    use_caller_index: bool = True,
    merge_hook: bool = False,
) -> dict[str, Any]:
    if not isinstance(analyzed, dict) or not {"workspace", "index_file", "head", "tree"} <= set(analyzed):
        raise AutomationError("analysis_required")
    if message is not None:
        validate_message(message)
    current = snapshot(repository, use_caller_index=use_caller_index)
    if current != analyzed:
        raise AutomationError("stale_analysis", "analyze the current staging area again")
    if "default_message" in current:
        if message is not None:
            raise AutomationError("default_merge_message_required")
    else:
        validate_message(message)
    commit = guarded_commit(
        repository,
        analyzed["head"],
        analyzed["tree"],
        message,
        index_file=Path(analyzed["index_file"]),
        merge_heads=analyzed.get("merge_heads", []),
        merge_hook=merge_hook,
        preserve_configuration=use_caller_index,
    )
    return {"state": "committed", "commit": commit}


def _merge_commit_options(repository: Path, git: GitRunner) -> list[str]:
    """Carry native merge signing/trailer options into the deferred commit.

    Git parses mergeOptions with its alias tokenizer, not POSIX shell syntax.
    A non-shell rev-parse alias lets Git tokenize it without executing its data.
    Options that operate during merge preparation remain with git merge.
    """
    branch = git.run(repository, "symbolic-ref", "--quiet", "HEAD", check=False)
    if branch.returncode:
        return []
    name = branch.stdout.strip().removeprefix("refs/heads/")
    configured = git.run(repository, "config", "--get", f"branch.{name}.mergeOptions", check=False)
    if configured.returncode:
        return []
    quoted = git.run(
        repository,
        "-c",
        "alias.codexspec-merge-options=rev-parse --sq-quote " + configured.stdout.rstrip("\n"),
        "codexspec-merge-options",
    ).stdout
    arguments = iter(shlex.split(quoted))
    result = []
    carried = ("--gpg-sign", "--no-gpg-sign", "--signoff", "--no-signoff")
    takes_value = ("--message", "--file", "--strategy", "--strategy-option", "--into-name", "--cleanup")
    for argument in arguments:
        if argument == "--":
            break
        if argument.startswith("--"):
            option, separator, value = argument.partition("=")
            matches = [name for name in carried if name.startswith(option)]
            if len(matches) == 1:
                result.append(matches[0] + (separator + value if separator else ""))
            elif not separator and any(name.startswith(option) for name in takes_value):
                next(arguments, None)
        elif argument.startswith("-"):
            # Git accepts short bundles. Required arguments consume the rest
            # of the bundle or next argument; -S takes only an attached optional key.
            for offset, letter in enumerate(argument[1:], 2):
                if letter == "S":
                    result.append("-S" + argument[offset:])
                    break
                if letter in "mFsX":
                    if offset == len(argument):
                        next(arguments, None)
                    break
    return result


def guarded_commit(
    repository: Path,
    expected_head: str | None,
    expected_tree: str,
    message: str | None,
    *,
    merge_heads: Sequence[str] = (),
    merge_hook: bool = False,
    paths: Sequence[str] | None = None,
    index_file: Path | None = None,
    preserve_configuration: bool = False,
) -> str:
    """Delegate hooks and reject changes to the analyzed tree before committing."""
    git = GitRunner(preserve_configuration=preserve_configuration)
    if message is None:
        if not merge_heads or git.run(repository, "rev-parse", "HEAD^{tree}").stdout.strip() != expected_tree:
            raise AutomationError("invalid_default_merge_message")
    else:
        validate_message(message)
    if _head(repository, git) != expected_head or _merge_heads(repository, git) != list(merge_heads):
        raise AutomationError("stale_analysis")
    original_hooks = Path(
        git.run(repository, "rev-parse", "--path-format=absolute", "--git-path", "hooks").stdout.strip()
    )
    with tempfile.TemporaryDirectory(prefix="codexspec-commit-hooks-") as temporary:
        directory = Path(temporary)
        manifest = directory / "guard.json"
        manifest.write_text(
            json.dumps(
                {
                    "hooks": str(original_hooks),
                    "head": expected_head,
                    "tree": expected_tree,
                    "merge_heads": list(merge_heads),
                    "merge_hook": merge_hook,
                    "invocation_environment": {
                        key: git.environment().get(key)
                        for key in (
                            "GIT_LITERAL_PATHSPECS",
                            "GIT_EDITOR",
                            "GIT_INDEX_FILE",
                            "GIT_AUTHOR_NAME",
                            "GIT_AUTHOR_EMAIL",
                            "GIT_AUTHOR_DATE",
                        )
                    },
                    "merge_message": (
                        git.run(
                            repository, "rev-parse", "--path-format=absolute", "--git-path", "MERGE_MSG"
                        ).stdout.strip()
                        if merge_hook
                        else None
                    ),
                }
            ),
            encoding="utf-8",
        )
        hook_names = {"pre-commit", "prepare-commit-msg", "commit-msg", "post-commit"}
        if original_hooks.is_dir():
            hook_names.update(p.name for p in original_hooks.iterdir() if p.is_file())
        for name in hook_names:
            if name == manifest.name:
                continue
            command = shlex.join(
                [sys.executable, "-I", "-S", str(Path(__file__).resolve()), "hook", str(manifest), name]
            )
            script = directory / name
            script.write_text("#!/bin/sh\nexec " + command + ' "$@"\n', encoding="utf-8", newline="\n")
            script.chmod(0o755)
        args = ["-c", f"core.hooksPath={directory}", "commit", "--cleanup=verbatim"]
        args.extend(["--no-edit"] if message is None else ["-F", "-"])
        if merge_hook:
            args.extend(_merge_commit_options(repository, git))
        if paths is not None:
            args.extend(["--only", "--", *paths])
        git.run(
            repository,
            "--literal-pathspecs",
            *args,
            input_text=message,
            index_file=index_file,
            reflog_action="merge " + " ".join(merge_heads) if merge_hook else None,
            timeout_seconds=GIT_COMMIT_TIMEOUT_SECONDS,
        )
    commit = git.run(repository, "rev-parse", "HEAD").stdout.strip()
    if git.run(repository, "rev-parse", "HEAD^{tree}").stdout.strip() != expected_tree:
        raise AutomationError("committed_tree_mismatch", f"commit {commit}; do not rewrite history automatically")
    if merge_heads:
        parents = git.run(repository, "show", "-s", "--format=%P", "HEAD").stdout.split()
        if parents != [expected_head, *merge_heads]:
            raise AutomationError(
                "committed_parents_mismatch", f"commit {commit}; do not rewrite history automatically"
            )
    return commit


def _hook_main(manifest_path: str, name: str, arguments: list[str]) -> int:
    """Run inside Git's own hook environment, including its actual commit index."""
    manifest = json.loads(Path(manifest_path).read_text(encoding="utf-8"))
    # Automatic merges use pre-merge-commit; resolved conflicts and direct
    # git-commit callers use pre-commit. A pre-merge hook may itself delegate to
    # pre-commit, so do not invoke both independently.
    original_name = name
    original_arguments = list(arguments)
    message_file = None
    merge_message = None
    if manifest["merge_hook"]:
        if name == "pre-commit":
            original_name = "pre-merge-commit"
        elif name == "post-commit":
            original_name = "post-merge"
            original_arguments = ["0"]
        elif name in {"prepare-commit-msg", "commit-msg"}:
            message_file = Path(arguments[0])
            merge_message = Path(manifest["merge_message"])
            original_arguments = [str(merge_message)]
            if name == "prepare-commit-msg":
                original_arguments.append("merge")
    hook_environment = os.environ.copy()
    # Literal path handling belongs to our commit command, not original hooks:
    # leaking this option can turn wildcard validation into an empty selection.
    restore = ["GIT_LITERAL_PATHSPECS"]
    if manifest["merge_hook"]:
        # Git commit synthesizes an author environment; native merge does not.
        # Preserve explicit caller values, including their original date form.
        restore.extend(["GIT_AUTHOR_NAME", "GIT_AUTHOR_EMAIL", "GIT_AUTHOR_DATE"])
        if name not in {"pre-commit", "prepare-commit-msg", "commit-msg"}:
            # Native merge overrides editor/index only for pre-creation hooks.
            restore.extend(["GIT_EDITOR", "GIT_INDEX_FILE"])
    for key in restore:
        value = manifest["invocation_environment"][key]
        if value is None:
            hook_environment.pop(key, None)
        else:
            hook_environment[key] = value
    hook = Path(manifest["hooks"]) / original_name
    if hook.is_file() and os.access(hook, os.X_OK):
        if merge_message is not None and message_file is not None:
            # Native automatic merge hooks receive MERGE_MSG. Git commit uses
            # COMMIT_EDITMSG internally, so propagate edits in both directions.
            merge_message.write_bytes(message_file.read_bytes())
        # Git's shell launcher handles hook scripts on every supported platform.
        # Unlike `git hook run`, a shell alias preserves stdin (including the
        # reference-transaction records). The shell program is constant; hook
        # paths and arguments remain quoted positional arguments. A nested Git
        # invocation recalculates GIT_PREFIX from the hook root, so restore the
        # original value (or absence) before executing the original hook.
        result = subprocess.run(
            [
                "git",
                "-c",
                f"core.hooksPath={manifest['hooks']}",
                "-c",
                'alias.codexspec-run-hook=!f() { if [ "$1" = set ]; then '
                'GIT_PREFIX="$2"; export GIT_PREFIX; else unset GIT_PREFIX; fi; '
                'shift 2; exec "$@"; }; f',
                "codexspec-run-hook",
                "set" if "GIT_PREFIX" in os.environ else "unset",
                os.environ.get("GIT_PREFIX", ""),
                str(hook),
                *original_arguments,
            ],
            env=hook_environment,
            check=False,
        )
        if merge_message is not None and message_file is not None:
            message_file.write_bytes(merge_message.read_bytes())
        if result.returncode:
            return result.returncode
    if name in {"pre-commit", "prepare-commit-msg", "commit-msg"}:
        tree = subprocess.run(["git", "write-tree"], capture_output=True, text=True, check=False)
        head = subprocess.run(["git", "rev-parse", "--verify", "HEAD"], capture_output=True, text=True, check=False)
        actual_head = head.stdout.strip() if head.returncode == 0 else None
        merge_path = subprocess.run(
            ["git", "rev-parse", "--path-format=absolute", "--git-path", "MERGE_HEAD"],
            capture_output=True,
            text=True,
            check=False,
        )
        path = Path(merge_path.stdout.strip())
        parents = path.read_text(encoding="ascii").splitlines() if path.is_file() else []
        if (
            tree.returncode
            or tree.stdout.strip() != manifest["tree"]
            or actual_head != manifest["head"]
            or merge_path.returncode
            or parents != manifest["merge_heads"]
        ):
            print("stale_analysis: commit content changed; prepare and analyze again", file=sys.stderr)
            return 1
    return 0


_PROFILE_CATEGORIES = {"constraints", "conventions", "pitfalls", "decisions", "strategies", "runbooks"}


def _distill_safe(path: Path) -> None:
    # Windows junctions are not symlinks on supported Python 3.11.
    if path.resolve() != path.absolute():
        raise AutomationError("linked_distill_path", str(path))
    for part in (path, *path.parents):
        if part.is_symlink():
            raise AutomationError("linked_distill_path", str(part))
    if path.exists() and (not path.is_file() or path.stat().st_nlink != 1):
        raise AutomationError("shared_distill_file", str(path))


def _distill_path(repository: Path, name: str) -> Path:
    if not isinstance(name, str):
        raise AutomationError("invalid_distill_path")
    parts = name.split("/")
    if (
        len(parts) != 4
        or parts[:2] != [".codexspec", "profile"]
        or parts[2] not in _PROFILE_CATEGORIES
        or parts[3] in {"", ".", ".."}
        or not parts[3].endswith(".md")
        or any(c in name for c in "\\\0\r\n")
    ):
        raise AutomationError("invalid_distill_path", name)
    path = repository.joinpath(*parts)
    _distill_safe(path)
    if not path.resolve().is_relative_to(repository):
        raise AutomationError("invalid_distill_path", "resolved path escapes the workspace")
    return path


def _distill_hash(path: Path) -> str | None:
    _distill_safe(path)
    return hashlib.sha256(path.read_bytes()).hexdigest() if path.exists() else None


def _distill_entries(repository: Path, git: GitRunner, index: Path | None = None) -> dict[str, str]:
    entries: dict[str, str] = {}
    for entry in git.run(repository, "ls-files", "--stage", "-z", index_file=index).stdout.split("\0"):
        if entry:
            header, name = entry.split("\t", 1)
            entries[name] = entries.get(name, "") + header + "\n"
    for entry in git.run(repository, "ls-files", "-v", "-z", index_file=index).stdout.split("\0"):
        if entry:
            entries[entry[2:]] = entries.get(entry[2:], "") + entry[0]
    return entries


def _distill_identity(repository: Path, git: GitRunner) -> tuple[str, str]:
    if Path(git.run(repository, "rev-parse", "--show-toplevel").stdout.strip()).resolve() != repository:
        raise AutomationError("invalid_distill_workspace")
    for name in ("MERGE_HEAD", "CHERRY_PICK_HEAD", "REVERT_HEAD", "rebase-merge", "rebase-apply", "sequencer"):
        path = Path(git.run(repository, "rev-parse", "--path-format=absolute", "--git-path", name).stdout.strip())
        if path.exists():
            raise AutomationError("integration_in_progress", name)
    head = _head(repository, git)
    branch = git.run(repository, "symbolic-ref", "--quiet", "HEAD", check=False)
    if head is None or branch.returncode:
        raise AutomationError("distill_requires_existing_branch")
    return head, branch.stdout.strip()


def _distill_save(transaction: Path, record: dict[str, Any]) -> None:
    _distill_safe(transaction)
    temporary = transaction.with_suffix(".next")
    _distill_safe(temporary)
    temporary.write_text(json.dumps(record, ensure_ascii=True), encoding="utf-8", newline="\n")
    temporary.chmod(0o600)
    os.replace(temporary, transaction)


def _distill_start(repository: Path, git: GitRunner) -> dict[str, Any]:
    head, branch = _distill_identity(repository, git)
    if os.environ.get("GIT_INDEX_FILE"):
        raise AutomationError("distill_requires_original_index")
    index = Path(git.run(repository, "rev-parse", "--path-format=absolute", "--git-path", "index").stdout.strip())
    _distill_safe(index)
    entries = _distill_entries(repository, git)
    head_entries: dict[str, tuple[str, str]] = {}
    for item in git.run(repository, "ls-tree", "-r", "-z", head, "--", ".codexspec/profile").stdout.split("\0"):
        if item:
            header, name = item.split("\t", 1)
            mode, kind, blob = header.split()
            if kind == "blob" and name.endswith(".md"):
                head_entries[name] = (mode, blob)
    profile = repository / ".codexspec/profile"
    for parent in (profile, profile.parent):
        if parent.is_symlink():
            raise AutomationError("linked_distill_path", str(parent))
    names = set(head_entries)
    names.update(
        name
        for name in entries
        if len(name.split("/")) == 4
        and name.split("/")[:2] == [".codexspec", "profile"]
        and name.split("/")[2] in _PROFILE_CATEGORIES
        and name.endswith(".md")
    )
    if profile.exists():
        for category in _PROFILE_CATEGORIES:
            directory = profile / category
            if directory.is_symlink():
                raise AutomationError("linked_distill_path", str(directory))
            if directory.exists():
                names.update(p.relative_to(repository).as_posix() for p in directory.glob("*.md"))
    before, dirty = {}, []
    tracks_mode = (
        git.run(repository, "config", "--bool", "--get", "core.filemode", check=False).stdout.strip() != "false"
    )
    for name in sorted(names):
        path = _distill_path(repository, name)
        before[name] = _distill_hash(path)
        mode, blob = head_entries.get(name, ("", ""))
        entry = entries.get(name, "")
        clean_index = entry == f"{mode} {blob} 0\nH"
        actual_blob = git.run(repository, "hash-object", f"--path={name}", name).stdout.strip() if path.exists() else ""
        actual_mode = "100755" if path.exists() and path.stat().st_mode & 0o111 else "100644"
        if not clean_index or actual_blob != blob or (tracks_mode and actual_mode != mode):
            dirty.append(name)
    directory = Path(tempfile.mkdtemp(prefix="codexspec-distill-")).resolve()
    try:
        shutil.copyfile(index, directory / "before.index")
        if entries != _distill_entries(repository, git, directory / "before.index"):
            raise AutomationError("stale_distill_index")
        transaction = directory / "state.json"
        _distill_save(
            transaction,
            {
                "workspace": str(repository),
                "head": head,
                "branch": branch,
                "before": before,
                "dirty": dirty,
                "prepared": None,
                "attempts": 0,
                "committed": None,
            },
        )
        return {"state": "started", "workspace": str(repository), "transaction": str(transaction), "dirty": dirty}
    except BaseException:
        shutil.rmtree(directory)
        raise


def _distill_load(repository: Path, body: Any, keys: set[str]) -> tuple[Path, dict[str, Any]]:
    if not isinstance(body, dict) or set(body) != keys or not isinstance(body.get("transaction"), str):
        raise AutomationError("invalid_distill_request")
    transaction = Path(body["transaction"])
    if (
        not transaction.is_absolute()
        or transaction.name != "state.json"
        or not transaction.parent.name.startswith("codexspec-distill-")
        or transaction.parent.parent != Path(tempfile.gettempdir()).resolve()
    ):
        raise AutomationError("invalid_distill_transaction")
    _distill_safe(transaction)
    record = json.loads(transaction.read_text(encoding="utf-8"))
    if (
        not isinstance(record, dict)
        or set(record) != {"workspace", "head", "branch", "before", "dirty", "prepared", "attempts", "committed"}
        or record["workspace"] != str(repository)
        or not isinstance(record["before"], dict)
        or not isinstance(record["dirty"], list)
        or type(record["attempts"]) is not int
    ):
        raise AutomationError("invalid_distill_transaction")
    return transaction, record


def _distill_check_state(
    repository: Path,
    git: GitRunner,
    transaction: Path,
    record: dict[str, Any],
    paths: set[str],
    *,
    completed: str | None = None,
) -> None:
    if _distill_identity(repository, git) != (completed or record["head"], record["branch"]):
        raise AutomationError("stale_distill_identity")
    baseline = transaction.parent / "before.index"
    _distill_safe(baseline)
    original = _distill_entries(repository, git, baseline)
    current = _distill_entries(repository, git)
    if {p: e for p, e in original.items() if p not in paths} != {p: e for p, e in current.items() if p not in paths}:
        raise AutomationError("stale_distill_staging", "unrelated staging changed")
    for path in paths:
        if current.get(path) != original.get(path):
            raise AutomationError("stale_distill_staging", path)


def _distill_prepare(repository: Path, git: GitRunner, body: Any) -> dict[str, Any]:
    transaction, record = _distill_load(repository, body, {"transaction", "files"})
    if record["committed"]:
        raise AutomationError("distill_already_committed")
    files = body["files"]
    if not isinstance(files, dict):
        raise AutomationError("invalid_distill_request")
    changed: dict[str, str | None] = {}
    for name, expected in files.items():
        path = _distill_path(repository, name)
        for original_name in record["before"]:
            original_path = repository / original_name
            if original_name != name and path.exists() and original_path.exists() and path.samefile(original_path):
                raise AutomationError("invalid_distill_path", "aliases a pre-existing profile file")
        if expected is not None and (not isinstance(expected, str) or not re.fullmatch("[0-9a-f]{64}", expected)):
            raise AutomationError("invalid_distill_request")
        if _distill_hash(path) != expected:
            raise AutomationError("stale_distill_content", name)
        if record["before"].get(name) != expected:
            if name in record["dirty"]:
                raise AutomationError("preexisting_profile_changes", name)
            changed[name] = expected
    _distill_check_state(repository, git, transaction, record, set(changed))
    if not changed:
        return {"state": "unchanged", "paths": []}
    index = transaction.parent / "analysis.index"
    _distill_safe(index)
    git.run(repository, "read-tree", record["head"], index_file=index)
    git.run(repository, "--literal-pathspecs", "add", "-A", "--", *sorted(changed), index_file=index)
    tree = git.run(repository, "write-tree", index_file=index).stdout.strip()
    actual_paths = set(
        git.run(
            repository, "diff", "--no-renames", "--name-only", "-z", "--ignore-submodules=none", record["head"], tree
        ).stdout.split("\0")
    ) - {""}
    if actual_paths - set(changed):
        raise AutomationError("invalid_distill_path", "prepared tree changes unowned paths")
    if tree == git.run(repository, "rev-parse", f"{record['head']}^{{tree}}").stdout.strip():
        return {"state": "unchanged", "paths": []}
    analysis = {"workspace": str(repository), "index_file": str(index), "head": record["head"], "tree": tree}
    record["prepared"] = {
        "analysis": analysis,
        "files": changed,
    }
    _distill_save(transaction, record)
    return {"state": "prepared", "analysis": analysis, "paths": sorted(changed), "required_scope": "profile"}


def _distill_completed(repository: Path, git: GitRunner, record: dict[str, Any], message: str) -> str | None:
    head, branch = _distill_identity(repository, git)
    if branch != record["branch"] or head == record["head"]:
        return None
    analysis = record["prepared"]["analysis"]
    submitted = record["prepared"].get("submitted_message")
    if not isinstance(submitted, str) or submitted.rstrip("\n") != message.rstrip("\n"):
        return None
    if (
        git.run(repository, "show", "-s", "--format=%P", head).stdout.strip() == record["head"]
        and git.run(repository, "rev-parse", f"{head}^{{tree}}").stdout.strip() == analysis["tree"]
    ):
        return head
    return None


def validate_distill_binding(repository: Path, git: GitRunner, binding: Any) -> dict[str, Any]:
    """Validate the original capture, including across a helper-owned handoff."""
    transaction, record = _distill_load(repository, binding, {"transaction", "analysis"})
    prepared = record["prepared"]
    if not isinstance(prepared, dict) or binding["analysis"] != prepared["analysis"]:
        raise AutomationError("stale_analysis")
    _distill_check_state(repository, git, transaction, record, set(prepared["files"]))
    for name, expected in prepared["files"].items():
        if _distill_hash(_distill_path(repository, name)) != expected:
            raise AutomationError("stale_distill_content", name)
    index = transaction.parent / "analysis.index"
    _distill_safe(index)
    if (
        prepared["analysis"]["index_file"] != str(index)
        or git.run(repository, "write-tree", index_file=index).stdout.strip() != prepared["analysis"]["tree"]
    ):
        raise AutomationError("stale_analysis")
    return prepared


def _distill_index_signature(path: Path) -> dict[str, Any]:
    """Identify the exact original index file, not only its logical Git entries."""
    _distill_safe(path)
    info = path.stat()
    return {
        "device": info.st_dev,
        "inode": info.st_ino,
        "mtime_ns": info.st_mtime_ns,
        "ctime_ns": info.st_ctime_ns,
        "size": info.st_size,
        "sha256": hashlib.sha256(path.read_bytes()).hexdigest(),
    }


@contextmanager
def _distill_locked_index(repository: Path, git: GitRunner, paths: set[str]) -> Iterator[dict[str, Any]]:
    """Publish a complete native writer reservation before touching the index."""
    original = Path(git.run(repository, "rev-parse", "--path-format=absolute", "--git-path", "index").stdout.strip())
    lock = original.with_name(original.name + ".lock")
    _distill_safe(original)
    _distill_safe(lock)
    with tempfile.TemporaryDirectory(prefix="codexspec-distill-index-", dir=original.parent) as temporary:
        marker = os.urandom(32)
        reservation = Path(temporary) / "reservation"
        # Failed or partial initialization must never leave a native Git lock.
        with reservation.open("xb") as output:
            reservation.chmod(0o600)
            output.write(marker)
            output.flush()
            os.fsync(output.fileno())
        identity = reservation.stat()
        links = 1 if os.name == "nt" else 2

        def owns_lock() -> bool:
            try:
                if lock.resolve() != lock.absolute() or any(part.is_symlink() for part in (lock, *lock.parents)):
                    return False
                current = lock.lstat()
                if (current.st_dev, current.st_ino, current.st_mode, current.st_nlink) != (
                    identity.st_dev,
                    identity.st_ino,
                    identity.st_mode,
                    links,
                ):
                    return False
                with lock.open("rb") as source:
                    return source.read(len(marker) + 1) == marker
            except (OSError, AutomationError):
                return False

        descriptor = None
        try:
            try:
                if os.name == "nt":
                    # Windows rename refuses an existing destination. No link
                    # privilege or hard-link-capable volume is required there.
                    os.rename(reservation, lock)
                else:
                    # Link publishes complete bytes exclusively and pins the
                    # inode until cleanup, including after the writer closes.
                    os.link(reservation, lock, follow_symlinks=False)
            except FileExistsError as exc:
                raise AutomationError("distill_index_busy", "another Git writer owns index.lock") from exc
            descriptor = os.open(lock, os.O_WRONLY | getattr(os, "O_NOFOLLOW", 0) | getattr(os, "O_NONBLOCK", 0))
            observed = os.fstat(descriptor)
            if (observed.st_dev, observed.st_ino) != (identity.st_dev, identity.st_ino) or not owns_lock():
                raise AutomationError("lost_distill_index_lock")
            with os.fdopen(descriptor, "wb"):
                descriptor = None  # The stream now owns the descriptor.
                index = Path(temporary) / "index"
                source = _distill_index_signature(original)
                shutil.copyfile(original, index)
                before = _distill_entries(repository, git, original)
                prepared = {"index": index, "source": source, "publish": False}
                yield prepared
                if not prepared["publish"]:
                    return
                after = _distill_entries(repository, git, index)
                if {p: e for p, e in before.items() if p not in paths} != {
                    p: e for p, e in after.items() if p not in paths
                }:
                    raise AutomationError("stale_distill_staging", "finalization changed unrelated entries")
                _distill_safe(index)
                index.chmod(0o600)
                with index.open("r+b") as candidate:
                    os.fsync(candidate.fileno())
                # Keep the native writer-close boundary before publication.
            if not owns_lock():
                raise AutomationError("lost_distill_index_lock")
            _distill_safe(original)
            os.replace(index, original)
        finally:
            try:
                if descriptor is not None:
                    os.close(descriptor)
            finally:
                if owns_lock():
                    lock.unlink()


def _distill_commit(
    repository: Path,
    git: GitRunner,
    body: Any,
    *,
    required_scope: str = "profile",
    preserve_configuration: bool = True,
) -> dict[str, Any]:
    transaction, record = _distill_load(repository, body, {"transaction", "analysis", "message"})
    prepared = record["prepared"]
    if not isinstance(prepared, dict) or body["analysis"] != prepared["analysis"]:
        raise AutomationError("stale_analysis")
    validate_message(body["message"], required_scope)
    completed = _distill_completed(repository, git, record, body["message"])
    if completed is not None and record["committed"] == completed:
        # The index was already published. Later caller staging belongs to the caller.
        return {"state": "committed", "commit": completed}
    paths = sorted(prepared["files"])
    with _distill_locked_index(repository, git, set(paths)) as current:
        index = current["index"]
        if completed is not None:
            # Repair only the exact file held before the interrupted commit. A later
            # Git write, even one restoring identical entries, is caller-owned.
            if current["source"] == prepared.get("finalizing_index"):
                _distill_check_state(repository, git, transaction, record, set(paths), completed=completed)
                git.run(
                    repository, "--literal-pathspecs", "reset", "--quiet", completed, "--", *paths, index_file=index
                )
                current["publish"] = True
            commit = completed
        else:
            validate_distill_binding(repository, git, {"transaction": str(transaction), "analysis": body["analysis"]})
            if record["attempts"] >= 3:
                raise AutomationError("distill_retry_limit")
            record["attempts"] += 1
            prepared["finalizing_index"] = current["source"]
            prepared["submitted_message"] = body["message"]
            _distill_save(transaction, record)
            git.run(repository, "--literal-pathspecs", "add", "-A", "--", *paths, index_file=index)
            try:
                commit = guarded_commit(
                    repository,
                    record["head"],
                    prepared["analysis"]["tree"],
                    body["message"],
                    paths=paths,
                    index_file=index,
                    preserve_configuration=preserve_configuration,
                )
            except AutomationError:
                commit = _distill_completed(repository, git, record, body["message"])
                if commit is None:
                    raise
            current["publish"] = True
    # This marker means publication settled, not merely that HEAD advanced.
    record["committed"] = commit
    _distill_save(transaction, record)
    return {"state": "committed", "commit": commit}


def _distill_dispatch(repository: Path, action: str, body: Any) -> dict[str, Any]:
    git = GitRunner(preserve_configuration=True)
    if action == "distill-start":
        if body is not None:
            raise AutomationError("invalid_distill_request")
        return _distill_start(repository, git)
    if action == "distill-prepare":
        return _distill_prepare(repository, git, body)
    if action == "distill-commit":
        return _distill_commit(repository, git, body)
    if action == "distill-close":
        transaction, _ = _distill_load(repository, body, {"transaction"})
        for path in transaction.parent.iterdir():
            _distill_safe(path)
            if path.name not in {"state.json", "before.index", "analysis.index"}:
                raise AutomationError("distill_preparation_busy", path.name)
        shutil.rmtree(transaction.parent)
        return {"state": "closed"}
    raise AutomationError("unsupported_commit_staged_action", action)


def dispatch(action: str, body: Any = None) -> dict[str, Any]:
    """Serve the same strict machine protocol through CLI and standalone entry."""
    if action == "snapshot":
        return snapshot(Path.cwd())
    if action in {"commit", "commit-automatic-merge"}:
        if not isinstance(body, dict) or set(body) != {"analysis", "message"} or not isinstance(body["analysis"], dict):
            raise AutomationError("analysis_required")
        # The caller observed whether merge preparation needed conflict
        # resolution. MERGE_HEAD alone cannot tell those two paths apart.
        automatic = action == "commit-automatic-merge"
        if automatic and (not body["analysis"].get("merge_heads") or os.environ.get("GIT_INDEX_FILE")):
            raise AutomationError("automatic_merge_requires_original_merge_index")
        return commit_snapshot(Path.cwd(), body["analysis"], body["message"], merge_hook=automatic)
    if action.startswith("distill-"):
        return _distill_dispatch(Path.cwd().resolve(), action, body)
    raise AutomationError("unsupported_commit_staged_action", action)


def install_helper(directory: Path) -> Path:
    """Install this complete stdlib-only module byte-for-byte."""
    destination = directory.absolute() / "commit-staged-helper.py"
    for part in (destination, *destination.parents):
        if part.is_symlink():
            raise AutomationError("linked_commit_helper", str(part))
    if destination.exists() and (not destination.is_file() or destination.stat().st_nlink != 1):
        raise AutomationError("shared_commit_helper", str(destination))
    directory.mkdir(parents=True, exist_ok=True)
    destination.write_bytes(Path(__file__).read_bytes())
    return destination


def main(arguments: list[str]) -> int:
    """Run without importing CodexSpec or site packages, including inside hooks."""
    try:
        if arguments and arguments[0] == "hook" and len(arguments) >= 3:
            return _hook_main(arguments[1], arguments[2], arguments[3:])
        if len(arguments) != 1:
            raise AutomationError("invalid_arguments", "expected snapshot or commit")
        body = json.loads(sys.stdin.buffer.read().decode("utf-8")) if arguments[0] in JSON_ACTIONS else None
        print(json.dumps(dispatch(arguments[0], body)))
        return 0
    except (AutomationError, OSError, ValueError) as exc:
        print(str(exc), file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
