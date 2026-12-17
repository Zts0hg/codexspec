"""Conservative maintainer CI selection; unknown proof always executes the full profile."""

from __future__ import annotations

import argparse
import ast
import copy
import hashlib
import json
import math
import os
import re
import shlex
import subprocess
import tempfile
import tomllib
import urllib.parse
import urllib.request
from decimal import Decimal
from pathlib import Path
from typing import Any, BinaryIO, Callable

INTERNAL_CLAUDE_COMMANDS = frozenset(
    {"check-i18n-semantics.md", "translate-docs.md", "update-workflow-diagrams.md", "release.md"}
)
# These pre-existing plugin-only commands are still advertised to maintainers.
# Keep them outside template-derived comparison without deleting or rewriting them.
COMPATIBILITY_CLAUDE_COMMANDS = frozenset({"review-python-code.md", "review-react-code.md"})

MARKETPLACE = ".claude-plugin/marketplace.json"
WORKFLOW = ".github/workflows/ci.yml"
API = Callable[[str], Any]
LOCAL_ENV = {
    "GIT_CONFIG",
    "GIT_CONFIG_PARAMETERS",
    "GIT_CONFIG_COUNT",
    "GIT_DIR",
    "GIT_WORK_TREE",
    "GIT_IMPLICIT_WORK_TREE",
    "GIT_INDEX_FILE",
    "GIT_OBJECT_DIRECTORY",
    "GIT_ALTERNATE_OBJECT_DIRECTORIES",
    "GIT_COMMON_DIR",
    "GIT_GRAFT_FILE",
    "GIT_NO_REPLACE_OBJECTS",
    "GIT_REPLACE_REF_BASE",
    "GIT_PREFIX",
    "GIT_INTERNAL_SUPER_PREFIX",
    "GIT_SHALLOW_FILE",
}


class PolicyError(ValueError):
    """Evidence does not establish the requested contract."""


def strict_json(raw: bytes | str) -> Any:
    def pairs(items):
        result = {}
        for key, value in items:
            if key in result:
                raise PolicyError("Duplicate JSON key")
            result[key] = value
        return result

    def constant(_):
        raise PolicyError("Non-finite JSON value")

    def finite(value):
        number = float(value)
        if not math.isfinite(number):
            raise PolicyError("Non-finite JSON number")
        return Decimal(value)

    return json.loads(raw, object_pairs_hook=pairs, parse_constant=constant, parse_float=finite)


def verify_blob_batch(stream: BinaryIO, expected: list[bytes]) -> None:
    """Check git cat-file --batch framing, object identities and all payload bytes."""
    for oid in expected:
        header = stream.readline(128)
        match = re.fullmatch(rb"([0-9a-f]{40}|[0-9a-f]{64}) blob (0|[1-9][0-9]*)\n", header)
        if not match or match[1] != oid:
            raise PolicyError("Missing or unexpected review blob")
        size = int(match[2])
        digest = hashlib.new("sha1" if len(oid) == 40 else "sha256", b"blob " + match[2] + b"\0")
        while size:
            chunk = stream.read(min(size, 65536))
            if not chunk:
                raise PolicyError("Truncated review blob")
            digest.update(chunk)
            size -= len(chunk)
        if stream.read(1) != b"\n" or digest.hexdigest().encode() != oid:
            raise PolicyError("Invalid review blob content or separator")
    if stream.read(1):
        raise PolicyError("Unexpected trailing data in review blob batch")


class Objects:
    def __init__(self, root: Path):
        self.root = root
        self.env = os.environ.copy()
        for key in LOCAL_ENV:
            self.env.pop(key, None)
        discovered = subprocess.run(
            ["git", "rev-parse", "--local-env-vars"],
            env=self.env,
            capture_output=True,
            check=True,
            timeout=30,
        )
        for key in discovered.stdout.decode().split():
            self.env.pop(key, None)

    def git(self, *args: str, data: bytes | None = None, output: BinaryIO | None = None) -> bytes:
        result = subprocess.run(
            ["git", "--no-replace-objects", "-C", str(self.root), *args],
            env=self.env,
            input=data,
            stdout=subprocess.PIPE if output is None else output,
            stderr=subprocess.PIPE,
            check=True,
            timeout=60,
        )
        return result.stdout or b""

    def commit(self, value: str) -> str:
        if not re.fullmatch(r"[0-9a-f]{40}|[0-9a-f]{64}", value):
            raise PolicyError("Explicit object ID required")
        return self.git("rev-parse", "--verify", value + "^{commit}").decode().strip()

    def inventory(self, commit: str) -> dict[bytes, tuple[bytes, bytes, bytes]]:
        result = {}
        for record in self.git("ls-tree", "-rz", "--full-tree", commit).split(b"\0"):
            if record:
                metadata, name = record.split(b"\t", 1)
                mode, kind, oid = metadata.split()
                result[name] = mode, kind, oid
        return result

    @staticmethod
    def blob_id(inventory, path: str) -> bytes:
        mode, kind, oid = inventory.get(path.encode(), (None, None, None))
        if mode not in {b"100644", b"100755"} or kind != b"blob":
            raise PolicyError("Missing regular resource: " + path)
        if not isinstance(oid, bytes) or not re.fullmatch(rb"[0-9a-f]{40}|[0-9a-f]{64}", oid):
            raise PolicyError("Invalid resource object ID: " + path)
        return oid

    def file(self, inventory, path: str) -> bytes:
        return self.git("cat-file", "blob", self.blob_id(inventory, path).decode())

    def verify_review_resources(self, target: dict) -> None:
        """Read the tagged index and verify every referenced or distributed resource."""
        prefix = "templates/review-code/"
        index_path = prefix + "index.md"
        index = self.file(target, index_path).decode()
        indexed = re.findall(r"(?m)^\|[^|]+\|\s*([^|]+?\.md)\s*\|", index)
        if not indexed:
            raise PolicyError("Review resource index is empty")
        paths = {
            prefix + "common.md",
            prefix + "change-review.md",
            "scripts/bash/review-context.sh",
            "scripts/powershell/review-context.ps1",
        }
        paths.update(prefix + path.strip() for path in indexed)
        paths.update(name.decode() for name in target if name.startswith(prefix.encode()))
        # Validate every path before deduplicating immutable blobs in this check.
        ids = {self.blob_id(target, path) for path in paths}
        ids.discard(self.blob_id(target, index_path))
        expected = sorted(ids)
        # Spool binary output so large resources need only bounded memory.
        with tempfile.TemporaryFile() as stream:
            self.git("cat-file", "--batch", data=b"".join(oid + b"\n" for oid in expected), output=stream)
            stream.seek(0)
            verify_blob_batch(stream, expected)


def entry_from(raw):
    data = strict_json(raw)
    entries = [item for item in data["plugins"] if item["name"] == "codexspec"]
    if len(entries) != 1:
        raise PolicyError("Exactly one CodexSpec entry required")
    return data, entries[0]


def validate_startup_hook(raw: bytes) -> None:
    """Validate the tag-owned exec-form hook without executing tag commands."""
    config = strict_json(raw)
    if not isinstance(config, dict) or set(config) != {"hooks"}:
        raise PolicyError("Invalid startup hook configuration")
    events = config["hooks"]
    if not isinstance(events, dict) or set(events) != {"SessionStart"}:
        raise PolicyError("Invalid startup hook events")
    handlers = events["SessionStart"]
    if not isinstance(handlers, list) or len(handlers) != 1:
        raise PolicyError("Invalid SessionStart hook handlers")
    event = handlers[0]
    if (
        not isinstance(event, dict)
        or not {"hooks"} <= set(event) <= {"hooks", "matcher"}
        or event.get("matcher", "") != ""
    ):
        raise PolicyError("Startup hook must cover every session")
    actions = event["hooks"]
    if not isinstance(actions, list) or len(actions) != 1:
        raise PolicyError("Missing startup hook action")
    action = actions[0]
    if not isinstance(action, dict) or set(action) != {"type", "command", "args"}:
        raise PolicyError("Invalid startup hook action")
    if action["type"] != "command" or action["command"] != "git":
        raise PolicyError("Startup hook must use native Git")
    args = action["args"]
    if not isinstance(args, list) or len(args) != 3 or not all(isinstance(item, str) for item in args):
        raise PolicyError("Invalid startup hook arguments")
    prefix = "alias.codexspec-commit-guidance=!printf '%s\\n' "
    if args[0] != "-c" or args[2] != "codexspec-commit-guidance" or not args[1].startswith(prefix):
        raise PolicyError("Invalid startup hook invocation")
    try:
        payload = shlex.split(args[1][len(prefix) :])
    except ValueError as exc:
        raise PolicyError("Invalid startup hook quoting") from exc
    if len(payload) != 1 or args[1] != prefix + shlex.quote(payload[0]):
        raise PolicyError("Startup hook must print one quoted guidance payload")
    guidance = payload[0]
    start, end = "<!-- CODEXSPEC COMMITS START -->", "<!-- CODEXSPEC COMMITS END -->"
    if not guidance.startswith(start + "\n") or guidance.count(start) != 1 or guidance.count(end) != 1:
        raise PolicyError("Startup hook commit guidance is missing")
    commit, tail = guidance.split(end)
    if "/codexspec:commit-staged" not in commit:
        raise PolicyError("Startup hook commit invocation is missing")
    # Validate the tag's optional history block, never unreleased current text.
    if tail:
        first, last = "<!-- CODEXSPEC SPECS START -->", "<!-- CODEXSPEC SPECS END -->"
        if (
            not tail.startswith("\n\n" + first + "\n")
            or not tail.endswith(last)
            or tail.count(first) != 1
            or tail.count(last) != 1
        ):
            raise PolicyError("Invalid startup hook history guidance")


def validate_cli_version(source: str, version: str) -> None:
    """Check the tag-owned literal declaration without executing release code."""
    try:
        module = ast.parse(source)
        # Parsing alone accepts constructs such as a module-level return.
        # Compile without executing any tag-owned imports or statements.
        compile(module, "tag CLI", "exec", dont_inherit=True)
        declarations = [
            node
            for node in module.body
            if isinstance(node, ast.Assign)
            and len(node.targets) == 1
            and isinstance(node.targets[0], ast.Name)
            and node.targets[0].id == "__version__"
        ]
        bindings = []
        for node in ast.walk(module):
            name = None
            if isinstance(node, ast.Name) and isinstance(node.ctx, (ast.Store, ast.Del)):
                name = node.id
            elif isinstance(
                node,
                (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef, ast.ExceptHandler, ast.MatchAs, ast.MatchStar),
            ):
                name = node.name
            elif isinstance(node, ast.MatchMapping):
                name = node.rest
            elif isinstance(node, ast.alias):
                # A wildcard cannot prove which module names it will replace.
                name = "__version__" if node.name == "*" else node.asname or node.name.split(".")[0]
            if name == "__version__":
                bindings.append(node)
        if len(declarations) != 1 or len(bindings) != 1 or ast.literal_eval(declarations[0].value) != version:
            raise PolicyError("Tag CLI version declaration mismatch")
    except (SyntaxError, ValueError, TypeError) as exc:
        raise PolicyError("Tag CLI version declaration invalid: " + str(exc)) from exc


def plugin_commands(names: set[str]) -> set[str]:
    """Derive the public menu for a single source tree, excluding repository-only entries."""
    if (
        not names
        or INTERNAL_CLAUDE_COMMANDS & names
        or any(not re.fullmatch(r"[a-z0-9][a-z0-9-]*\.md", name) for name in names)
    ):
        raise PolicyError("Invalid public command layout")
    return {"./.claude/commands/codexspec/" + name for name in names | COMPATIBILITY_CLAUDE_COMMANDS}


def validate_plugin_helper(kind: str, helper: bytes, source: bytes) -> None:
    if not helper or helper != source:
        raise PolicyError(f"Plugin {kind} helper differs from source")
    try:
        compile(helper, f"tag plugin {kind} helper", "exec", dont_inherit=True)
    except (SyntaxError, ValueError, TypeError) as exc:
        raise PolicyError(f"Plugin {kind} helper is not compilable Python") from exc


def tagged_commands(objects: Objects, target: dict) -> set[str]:
    names = {
        name.decode().removeprefix("templates/commands/")
        for name in target
        if name.startswith(b"templates/commands/") and name.endswith(b".md")
    }
    expected = plugin_commands(names)
    for path in [*("templates/commands/" + name for name in names), *(p.removeprefix("./") for p in expected)]:
        mode, kind, _ = target.get(path.encode(), (None, None, None))
        if mode not in {b"100644", b"100755"} or kind != b"blob":
            raise PolicyError("Missing regular resource: " + path)
    validate_plugin_helper(
        "commit",
        objects.file(target, ".claude/commands/codexspec/commit-staged-helper.py"),
        objects.file(target, "src/codexspec/commit_runtime.py"),
    )
    if "cleanup.md" in names:
        validate_plugin_helper(
            "cleanup",
            objects.file(target, ".claude/commands/codexspec/cleanup-helper.py"),
            objects.file(target, "src/codexspec/cleanup_runtime.py"),
        )
    return expected


def reference(objects: Objects, head: str, repository: str) -> dict:
    current = objects.inventory(head)
    _, entry = entry_from(objects.file(current, MARKETPLACE))
    version = entry["version"]
    if not isinstance(version, str) or not re.fullmatch(
        r"(?:0|[1-9][0-9]*)\.(?:0|[1-9][0-9]*)\.(?:0|[1-9][0-9]*)", version
    ):
        raise PolicyError("Canonical release version required")
    tag = "v" + version
    if entry["source"] != {"source": "github", "repo": repository, "ref": tag}:
        raise PolicyError("Marketplace must reference the repository root at the version tag")
    commit = objects.git("rev-parse", "--verify", "refs/tags/" + tag + "^{commit}").decode().strip()
    if commit == head:
        raise PolicyError("Release source must precede the marketplace update")
    objects.git("merge-base", "--is-ancestor", commit, head)
    target = objects.inventory(commit)
    project = tomllib.loads(objects.file(target, "pyproject.toml").decode())["project"]
    cli = objects.file(target, "src/codexspec/__init__.py").decode()
    validate_cli_version(cli, version)
    if project["version"] != version:
        raise PolicyError("Tag package/CLI version mismatch")
    expected = tagged_commands(objects, target)
    commands = entry["commands"]
    if not isinstance(commands, list) or len(commands) != len(expected) or set(commands) != expected:
        raise PolicyError("Only public/compatibility commands may be exposed")
    if entry["hooks"] != "./.claude/commands/codexspec/hooks/hooks.json" or entry["strict"] is not False:
        raise PolicyError("Invalid root plugin hooks/layout")
    validate_startup_hook(objects.file(target, entry["hooks"].removeprefix("./")))
    objects.verify_review_resources(target)
    return {"tag": tag, "tag_commit": commit}


def validate_reference(root: Path, head: str, repository: str) -> dict:
    try:
        objects = Objects(root)
        return reference(objects, objects.commit(head), repository)
    except (OSError, ValueError, KeyError, TypeError, subprocess.SubprocessError) as exc:
        raise PolicyError("Reference contract failed: " + str(exc)) from exc


def required_steps() -> dict[str, set[str]]:
    result = {
        "Lint (Pre-commit)": {"Checkout", "Setup Python", "Install uv", "Install dependencies", "Run pre-commit"},
        "Build Package": {
            "Checkout",
            "Setup Python",
            "Install build tools",
            "Verify command distribution state",
            "Build package",
            "Inspect package contents",
            "Check package",
        },
    }
    for system in ("ubuntu", "macos", "windows"):
        for version in ("3.11", "3.12"):
            steps = {"Checkout", "Setup Python " + version, "Install dependencies", "Run tests with coverage"}
            if system == "windows":
                steps.add("Verify native Windows junction protection")
            result[f"Test (Python {version}, {system}-latest)"] = steps
    return result


def pages(get: API, path: str, key: str) -> list:
    items = []
    total = None
    page = 1
    while total is None or len(items) < total:
        data = get(path + ("&" if "?" in path else "?") + f"page={page}&per_page=100")
        count, batch = data["total_count"], data[key]
        if type(count) is not int or count < 0 or not isinstance(batch, list) or len(batch) > 100:
            raise PolicyError("Malformed API page")
        if total is not None and count != total:
            raise PolicyError("API collection changed during pagination")
        total = count
        if not batch and len(items) != total:
            raise PolicyError("Incomplete API pagination")
        items.extend(batch)
        if len(items) > total:
            raise PolicyError("Inconsistent API total")
        page += 1
    return items


def full_proof(get: API, repository: str, commit: str) -> dict | None:
    prefix = "/repos/" + repository
    runs = pages(get, prefix + "/actions/workflows/ci.yml/runs?event=push&head_sha=" + commit, "workflow_runs")
    for run in runs:
        if not (
            run["head_sha"] == commit
            and run["head_branch"] == "main"
            and run["event"] == "push"
            and run["path"] == WORKFLOW
            and run["status"] == "completed"
            and run["conclusion"] == "success"
            and run["repository"]["full_name"] == repository
            and run["head_repository"]["full_name"] == repository
            and type(run["id"]) is int
            and run["id"] > 0
            and run["html_url"] == f"https://github.com/{repository}/actions/runs/{run['id']}"
        ):
            continue
        jobs = pages(get, prefix + f"/actions/runs/{run['id']}/jobs?filter=latest", "jobs")
        expected = required_steps()
        for name, mandatory in expected.items():
            matches = [job for job in jobs if job["name"] == name]
            if len(matches) != 1:
                break
            job = matches[0]
            if job["status"] != "completed" or job["conclusion"] != "success":
                break
            successful = {
                step["name"]
                for step in job["steps"]
                if step["status"] == "completed" and step["conclusion"] == "success"
            }
            if not mandatory <= successful:
                break
        else:
            return {"run_id": run["id"], "url": run["html_url"], "scope": "full-released-source"}
    return None


def github_api(path: str):
    token = os.environ.get("GH_TOKEN") or os.environ.get("GITHUB_TOKEN")
    headers = {"Accept": "application/vnd.github+json", "X-GitHub-Api-Version": "2022-11-28"}
    if token:
        headers["Authorization"] = "Bearer " + token
    request = urllib.request.Request("https://api.github.com" + path, headers=headers)
    with urllib.request.urlopen(request, timeout=30) as response:
        return strict_json(response.read())


def assess(root: Path, base: str, head: str, repository: str, get: API = github_api) -> dict:
    result = {
        "schema_version": 1,
        "base": base,
        "head": head,
        "mode": "full",
        "marketplace_changed": True,
        "reason": "unproved-inputs",
        "proof": None,
    }
    try:
        if not re.fullmatch(r"[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+", repository):
            raise PolicyError("Invalid repository")
        objects = Objects(root)
        base, head = objects.commit(base), objects.commit(head)
        before, after = objects.inventory(base), objects.inventory(head)
        marker = MARKETPLACE.encode()
        changed = {name for name in before.keys() | after.keys() if before.get(name) != after.get(name)}
        result["marketplace_changed"] = marker in changed
        if (
            changed != {marker}
            or before[marker][:2] != (b"100644", b"blob")
            or after[marker][:2] != (b"100644", b"blob")
        ):
            result["reason"] = "full-change-scope"
            return result
        old_data, old_entry = entry_from(objects.file(before, MARKETPLACE))
        new_data, new_entry = entry_from(objects.file(after, MARKETPLACE))
        normalized = copy.deepcopy(new_data)
        for item in normalized["plugins"]:
            if item["name"] == "codexspec":
                item["version"] = old_entry["version"]
                item["source"]["ref"] = old_entry["source"]["ref"]
        try:
            equal_metadata = json.dumps(normalized, sort_keys=True) == json.dumps(old_data, sort_keys=True)
        except TypeError:
            # Decimal retains exact numeric input. Floating metadata is outside
            # this closed proof; never coerce it into an apparent equality.
            result["reason"] = "unsupported-metadata-number"
            return result
        if not equal_metadata or new_entry["source"]["ref"] == old_entry["source"]["ref"]:
            return result
        ref = reference(objects, head, repository)
        tagged = objects.inventory(ref["tag_commit"])
        if {k: v for k, v in after.items() if k != marker} != {k: v for k, v in tagged.items() if k != marker}:
            return result
        proof = full_proof(get, repository, ref["tag_commit"])
        # A tag change during the assessment invalidates the whole proof.
        if proof and reference(objects, head, repository) == ref:
            result.update(mode="marketplace", reason="proved-release-pointer", proof=proof, **ref)
    except Exception as exc:
        # Selection is an optimization boundary. Any unavailable or unexpected
        # evidence must run full verification; cancellation still propagates.
        result.update(reason="evidence-error", error=type(exc).__name__)
    return result


def verify_gate(needs: dict) -> None:
    assessment = needs["assess"]
    outputs = assessment["outputs"]
    mode, changed = outputs.get("mode"), outputs.get("marketplace_changed")
    if assessment["result"] != "success" or mode not in {"full", "marketplace"} or changed not in {"true", "false"}:
        raise PolicyError("Assessment must complete with a known profile")
    if mode == "marketplace" and changed != "true":
        raise PolicyError("Marketplace profile requires a changed reference")
    expected = {
        "assess": "success",
        "reference": "success" if changed == "true" else "skipped",
        "marketplace": "success" if mode == "marketplace" else "skipped",
        **{job: "success" if mode == "full" else "skipped" for job in ("lint", "test", "build")},
    }
    if set(needs) != set(expected) or any(needs[job]["result"] != result for job, result in expected.items()):
        raise PolicyError("Required profile verification did not complete successfully")
    if mode == "marketplace":
        proved = outputs.get("tag_commit")
        reference_outputs = needs["reference"].get("outputs")
        actual = reference_outputs.get("tag_commit") if isinstance(reference_outputs, dict) else None
        if not isinstance(proved, str) or not re.fullmatch(r"[0-9a-f]{40}|[0-9a-f]{64}", proved) or actual != proved:
            raise PolicyError("Reference source does not match the successful full-source proof")


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("command", choices=("assess", "reference", "gate"))
    parser.add_argument("--root", type=Path, default=Path.cwd())
    parser.add_argument("--base")
    parser.add_argument("--head")
    parser.add_argument("--repository")
    parser.add_argument("--output", type=Path)
    args = parser.parse_args(argv)
    try:
        if args.command == "gate":
            verify_gate(strict_json(os.environ["NEEDS_JSON"]))
            print("All required profile verification passed")
            return 0
        result = (
            assess(args.root, args.base, args.head, args.repository)
            if args.command == "assess"
            else validate_reference(args.root, args.head, args.repository)
        )
    except (PolicyError, KeyError, TypeError, ValueError) as exc:
        print(str(exc))
        return 1
    text = json.dumps(result, indent=2)
    print(text)
    if args.output:
        args.output.write_text(text + "\n", encoding="utf-8")
    if os.environ.get("GITHUB_OUTPUT"):
        with open(os.environ["GITHUB_OUTPUT"], "a", encoding="utf-8") as output:
            if args.command == "assess":
                output.write(
                    f"mode={result['mode']}\nmarketplace_changed={str(result['marketplace_changed']).lower()}\nreason={result['reason']}\n"
                )
            output.write(f"tag_commit={result.get('tag_commit', '')}\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
