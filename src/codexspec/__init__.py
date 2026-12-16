#!/usr/bin/env python3
"""
CodexSpec - A Requirements-First SDD toolkit for Claude Code.

This toolkit provides a structured approach to software development using
executable specifications that guide AI-assisted implementation.
"""

import json
import os
import re
import secrets
import subprocess
import sys
import webbrowser
from datetime import datetime
from pathlib import Path
from typing import Any, Optional

import typer
import yaml
from rich.console import Console
from rich.panel import Panel
from rich.prompt import Confirm, Prompt
from rich.table import Table
from rich.text import Text

from .automation import (
    AUTO_DEV_HEARTBEAT_INTERVAL_SECONDS,
    AutoDevGit,
    AutoDevOwnership,
    AutomationError,
    BlueprintStore,
    OwnershipError,
    ensure_dedicated_workspace,
    locate_dedicated_workspace,
    locate_repository,
)
from .blueprint import PROTOCOL_VERSION
from .commands.installer import (
    COMMANDS_SUBDIR,
    detect_old_structure,
    get_commands_metadata,
    get_installed_commands_metadata,
    install_commands_to_subdir,
    migrate_old_commands,
    should_update_commands,
    update_installed_command_frontmatter,
)
from .commit_guidance import inject_commit_guidance
from .distill_review.domain import ReviewError, ReviewService
from .distill_review.lease import ActiveSessionError, ReviewLease
from .distill_review.server import create_server
from .distill_review.session import SessionError, SessionStore, ensure_runtime_ignored
from .distill_review.terminal import localized_error, localized_result, run_text_review, safe_terminal
from .distill_review.transaction import ProfileTransaction, TransactionError
from .i18n import (
    generate_config_content,
    get_explicit_language_key,
    get_interaction_language,
    get_language_name,
    get_supported_languages,
    is_supported_language,
    normalize_locale,
    update_language_field,
)
from .integrations import get_integrations
from .profile import ensure_profile_scaffold, inject_profile_block
from .review_maintenance import read_auto_maintenance, write_auto_maintenance
from .review_standards import install_review_standards
from .specs_context import inject_specs_context
from .translator import SUPPORTED_LANGUAGES, translate
from .worktrees import (
    MAINTENANCE_NAME,
    WorkspaceManager,
    feature_name,
    read_worktrees,
    validate_write_path,
    write_config_scalar,
    write_destination,
    write_worktrees,
)

# Version info
__version__ = "0.7.33"
__author__ = "CodexSpec Team"

# Constitution file path constants
CONSTITUTION_IMPORT_PATH = "@.codexspec/memory/constitution.md"
CONSTITUTION_FILE_PATH = ".codexspec/memory/constitution.md"
MARKDOWNLINT_DISABLE_MD041 = "<!-- markdownlint-disable MD041 -->\n"

app = typer.Typer(
    name="codexspec",
    help="CodexSpec - A Requirements-First SDD toolkit for Claude Code",
    add_completion=False,
)
console = Console()


@app.command("_worktree-helper", hidden=True)
def worktree_helper(
    action: str = typer.Argument(...),
    name: Optional[str] = typer.Option(None, "--name"),
    feature: Optional[str] = typer.Option(None, "--feature"),
    verification: Optional[Path] = typer.Option(None, "--verification"),
) -> None:
    """Return structured workspace facts; never emit shell code for callers to evaluate."""
    recovery: dict[str, Any] = {}
    result: dict[str, Any]
    try:
        from .worktrees import checkout_root

        root = checkout_root(Path.cwd())
        if action == "setting":
            result = {"enabled": read_worktrees(root / ".codexspec/config.yml")}
        elif action == "finish-initial" and verification:
            from .automation import finish_initial_workspace

            result = finish_initial_workspace(
                locate_repository(root), json.loads(verification.read_text(encoding="utf-8"))
            )
        elif action == "route":
            result = {"status": "ready", "workspace": str(write_destination(root))}
        elif action == "create" and not read_worktrees(root / ".codexspec/config.yml"):
            result = {"status": "disabled", "workspace": str(root.resolve())}
        else:
            manager = WorkspaceManager(root)
            if action == "create":
                if bool(name) == bool(feature):
                    raise AutomationError("expected_name_or_feature")
                identity = feature if feature else feature_name(name or "")
                branch, path, _ = manager._identity(identity)
                recovery = {"branch": branch, "workspace": str(path)}
                result = manager.create(identity, reuse=feature is not None)
            elif action == "resolve" and feature:
                result = manager.resolve(feature)
            elif action == "maintenance":
                result = manager.create(MAINTENANCE_NAME)
            elif action == "finish" and feature and verification:
                result = manager.finish(feature, json.loads(verification.read_text(encoding="utf-8")))
            else:
                raise AutomationError("invalid_workspace_action", action)
        print(json.dumps(result, ensure_ascii=False))
        if result.get("status") in {"creating", "merge_requires_resolution", "merge_requires_verification"}:
            raise typer.Exit(3)
    except (AutomationError, OSError, ValueError) as exc:
        print(json.dumps({**recovery, "status": "blocked", "error": str(exc)}, ensure_ascii=False))
        raise typer.Exit(1) from exc


@app.command("_distill-review-helper", hidden=True)
def distill_review_helper(
    project_root: Path = typer.Option(Path("."), "--project-root"),
    mode: str = typer.Option("html", "--mode"),
    manifest: Optional[Path] = typer.Option(None, "--manifest"),
    no_open: bool = typer.Option(False, "--no-open"),
    discard_draft: bool = typer.Option(False, "--discard-draft"),
) -> None:
    """Run the deterministic local carrier used by the distill command."""
    root = project_root.resolve()
    language = get_interaction_language(root / ".codexspec" / "config.yml")
    if mode not in {"html", "text"}:
        _review_result(language, {"status": "invalid_input", "error": "invalid_mode"})
        raise typer.Exit(2)
    if not root.is_dir() or not (root / ".codexspec" / "profile").is_dir():
        _review_result(language, {"status": "invalid_input", "error": "invalid_project_root"})
        raise typer.Exit(2)
    try:
        root = write_destination(root)
    except (AutomationError, OSError) as exc:
        _review_result(language, {"status": "invalid_input", "error": str(exc)})
        raise typer.Exit(2) from exc
    language = get_interaction_language(root / ".codexspec" / "config.yml")
    if not (root / ".codexspec" / "profile").is_dir():
        _review_result(
            language, {"status": "invalid_input", "error": "missing_destination_profile", "project_root": str(root)}
        )
        raise typer.Exit(2)
    store = SessionStore(root)
    lease = ReviewLease(root)
    try:
        lease.acquire({"state": "starting", "mode": mode})
    except ActiveSessionError as exc:
        # Machine output reports the running session, but its capability token and
        # token-bearing URL belong to the session that printed them.
        session = {key: value for key, value in exc.metadata.items() if key not in {"capability", "url"}}
        _review_result(language, {"status": "active_session", "session": session})
        return
    except (AutomationError, SessionError, OSError) as exc:
        _review_result(language, {"status": "invalid_input", "error": str(exc)})
        raise typer.Exit(2) from exc
    server = None
    try:
        try:
            ProfileTransaction.recover(root, store)
        except (TransactionError, SessionError, OSError):
            if not discard_draft:
                raise
            # A failed recovery must not brick the documented escape hatch: an
            # explicit discard abandons the draft and the stuck journal together.
        if discard_draft:
            store.discard()
            store.discard_transaction()
            _review_result(language, {"status": "discarded"})
            return
        draft = store.load()
        service = ReviewService.from_project(
            root,
            manifest_path=manifest,
            draft=draft,
            interaction_language=language,
        )
    except (ReviewError, SessionError, TransactionError, OSError) as exc:
        _review_result(language, {"status": "invalid_input", "error": str(exc)})
        raise typer.Exit(2) from exc
    if not service.records and not service.clusters and not (service.draft.decisions or service.draft.deferred):
        _review_result(language, {"status": "nothing_to_review"})
        return
    try:
        if mode == "text":
            lease.update({"mode": "text"})
            result = run_text_review(service, store)
            typer.echo()
            _machine_json(result)
            return
        token = secrets.token_urlsafe(32)
        server = create_server(service, store, token=token)
        url = f"http://127.0.0.1:{server.server_port}/#token={token}"
        lease.update({"mode": "html", "port": server.server_port, "capability": token, "url": url})
        try:
            opened = False if no_open else webbrowser.open(url)
        except (OSError, webbrowser.Error):
            opened = False
        if not opened:
            typer.echo(url)
        server.timeout = 0.5
        while not server.stop_event.is_set():
            server.handle_request()
        _review_result(language, server.final_result or {"status": "finished"})
    except (ReviewError, SessionError, TransactionError, OSError) as exc:
        failure: dict[str, object] = {"status": "invalid_input", "error": str(exc)}
        if isinstance(exc, TransactionError):
            failure["records"] = exc.records
            failure["failures"] = exc.failures
        _review_result(language, failure)
        raise typer.Exit(2) from exc
    finally:
        if server is not None:
            server.server_close()
        lease.release()


def get_version() -> str:
    """Return the current version of codexspec."""
    return __version__


def get_templates_dir() -> Path:
    """Get the templates directory path.

    This function handles multiple installation scenarios:
    1. Wheel install: templates are in codexspec/templates (same level as __init__.py)
    2. Development: templates are in project root (../templates from src/codexspec)
    3. Editable install: templates are in project root
    """
    # Path 1: Wheel install - templates packaged inside codexspec package
    # __file__ = site-packages/codexspec/__init__.py
    # parent / "templates" = site-packages/codexspec/templates
    installed_templates = Path(__file__).parent / "templates"
    if installed_templates.exists():
        return installed_templates

    # Path 2: Development/editable install - templates in project root
    # __file__ = .../src/codexspec/__init__.py
    # parent.parent.parent = .../ (project root)
    dev_templates = Path(__file__).parent.parent.parent / "templates"
    if dev_templates.exists():
        return dev_templates

    # Path 3: Fallback - return the installed path (will trigger warning if not exists)
    return installed_templates


def get_scripts_dir() -> Path:
    """Get the scripts directory path.

    Similar to get_templates_dir(), handles multiple installation scenarios:
    1. Wheel install: scripts are in codexspec/scripts (same level as __init__.py)
    2. Development: scripts are in project root (../scripts from src/codexspec)
    3. Editable install: scripts are in project root
    """
    # Path 1: Wheel install - scripts packaged inside codexspec package
    installed_scripts = Path(__file__).parent / "scripts"
    if installed_scripts.exists():
        return installed_scripts

    # Path 2: Development/editable install - scripts in project root
    dev_scripts = Path(__file__).parent.parent.parent / "scripts"
    if dev_scripts.exists():
        return dev_scripts

    # Path 3: Fallback - return the installed path (will trigger warning if not exists)
    return installed_scripts


def check_command_exists(command: str) -> bool:
    """Check if a command is available in PATH."""
    try:
        subprocess.run(
            ["which", command] if sys.platform != "win32" else ["where", command],
            capture_output=True,
            check=False,
        )
        return True
    except Exception:
        return False


@app.command()
def version() -> None:
    """Display version and system information."""
    console.print(
        Panel.fit(
            f"[bold blue]CodexSpec[/bold blue] version [green]{__version__}[/green]\n"
            f"Python: {sys.version.split()[0]}\n"
            f"Platform: {sys.platform}",
            title="Version Info",
        )
    )


@app.command()
def check() -> None:
    """Check for installed tools and dependencies."""
    table = Table(title="Tool Check")
    table.add_column("Tool", style="cyan")
    table.add_column("Status", style="green")
    table.add_column("Path", style="dim")

    tools = [
        ("git", "Git version control"),
        ("claude", "Claude Code CLI"),
        ("uv", "UV package manager"),
        ("python", "Python interpreter"),
    ]

    for cmd, desc in tools:
        exists = check_command_exists(cmd)
        status = "[green]Installed[/green]" if exists else "[red]Not Found[/red]"
        path = ""
        if exists:
            try:
                result = subprocess.run(
                    ["which", cmd] if sys.platform != "win32" else ["where", cmd],
                    capture_output=True,
                    text=True,
                    check=False,
                )
                path = result.stdout.strip().split("\n")[0] if result.stdout else ""
            except Exception:
                path = "Unknown"
        table.add_row(f"{cmd} ({desc})", status, path)

    console.print(table)


def _machine_json(value: object) -> None:
    sys.stdout.write(json.dumps(value, sort_keys=True, separators=(",", ":")) + "\n")


def _review_result(language: str, value: dict[str, object]) -> None:
    status = str(value.get("status", "invalid_input"))
    if status in {"invalid_input", "conflict"}:
        raw_records = value.get("records")
        raw_failures = value.get("failures")
        records = [str(item) for item in raw_records] if isinstance(raw_records, list) else None
        failures = [str(item) for item in raw_failures] if isinstance(raw_failures, list) else None
        message = localized_error(
            language,
            str(value.get("error", status)),
            records=records,
            failures=failures,
        )
    else:
        message = localized_result(language, status)
    typer.echo(safe_terminal(message))
    _machine_json(value)


def _stdin_json() -> dict:
    try:
        value = json.loads(sys.stdin.read() or "{}")
    except json.JSONDecodeError as exc:
        raise AutomationError("invalid_json", str(exc)) from exc
    if not isinstance(value, dict):
        raise AutomationError("invalid_json_object")
    return value


def _automation_failure(exc: Exception) -> None:
    if isinstance(exc, AutomationError) and exc.code == "initial_merge_requires_verification":
        _machine_json(json.loads(str(exc).split(": ", 1)[1]))
        raise typer.Exit(3)
    typer.echo(str(exc), err=True)
    raise typer.Exit(1)


def _analysis_request(body: dict[str, Any], *, token: bool = False) -> None:
    keys = {"preparation_id", "analyzed_tree", "message"} | ({"token"} if token else set())
    if set(body) != keys or not all(isinstance(body[key], str) for key in keys):
        raise AutomationError("analysis_required", "prepare staging and use commit-staged -p before finalizing")


@app.command("_commit-staged-helper", hidden=True)
def commit_staged_helper(action: str = typer.Argument(...)) -> None:
    """Guard original-index commits and explicitly owned automatic profile deltas."""
    from .commit_runtime import dispatch

    try:
        _machine_json(
            dispatch(
                action,
                _stdin_json() if action in {"commit", "distill-prepare", "distill-commit", "distill-close"} else None,
            )
        )
    except (AutomationError, OSError, ValueError) as exc:
        _automation_failure(exc)


@app.command("_blueprint-helper", hidden=True)
def blueprint_helper(
    action: str = typer.Argument(..., help="Internal helper action"),
    ensure: bool = typer.Option(False, "--ensure", help="Create the dedicated workspace when missing"),
    auto_dev_token: str | None = typer.Option(None, "--auto-dev-token", help="Fence an auto-dev status update"),
) -> None:
    """Internal machine interface for blueprint inspection and mutation."""
    try:
        context = locate_repository(Path.cwd())
        workspace = ensure_dedicated_workspace(context) if ensure else locate_dedicated_workspace(context)
        store = BlueprintStore(workspace)
        if action == "inspect":
            if auto_dev_token is not None:
                raise AutomationError("unexpected_auto_dev_token")
            content, current_hash = store.inspect()
            _machine_json(
                {
                    "protocol_version": PROTOCOL_VERSION,
                    "repository_root": str(context.repository_root),
                    "worktree_path": str(workspace.path),
                    "blueprint_exists": workspace.blueprint_path.exists(),
                    "blueprint_hash": current_hash,
                    "content": content.decode("utf-8"),
                }
            )
            return
        if action == "prepare":
            _machine_json(store.prepare(sys.stdin.buffer.read(), owner_token=auto_dev_token))
            return
        if action == "apply":
            body = _stdin_json()
            _analysis_request(body)
            _machine_json(
                store.apply_and_commit(
                    body["preparation_id"],
                    body["analyzed_tree"],
                    body["message"],
                    owner_token=auto_dev_token,
                )
            )
            return
        if action == "discard":
            from .staged_commits import PreparedCommits

            body = _stdin_json()
            if set(body) != {"preparation_id"} or not isinstance(body["preparation_id"], str):
                raise AutomationError("invalid_preparation")
            if auto_dev_token is not None:
                AutoDevOwnership(context).assert_owner(auto_dev_token)
            PreparedCommits(workspace).discard(body["preparation_id"], kind="blueprint", token=auto_dev_token)
            _machine_json({"state": "discarded"})
            return
        raise AutomationError("unsupported_blueprint_helper_action", action)
    except (AutomationError, OwnershipError, OSError, UnicodeError, ValueError) as exc:
        _automation_failure(exc)


def _validate_auto_dev_request(action: str, body: dict[str, Any]) -> None:
    """Reject malformed requests before ownership or workspace mutations."""
    if action == "acquire":
        if body:
            raise AutomationError("unexpected_fields")
        return
    token_only = {"renew", "assert-owner", "release", "sync-default", "abort-sync"}
    if action not in token_only | {
        "prepare-sync-verification",
        "continue-sync",
        "prepare-feature",
        "commit-feature",
        "discard-feature",
    }:
        raise AutomationError("unsupported_auto_dev_helper_action", action)
    if not isinstance(body.get("token"), str):
        raise AutomationError("missing_token")
    if action in token_only:
        if set(body) != {"token"}:
            raise AutomationError("unexpected_fields")
    elif action == "prepare-sync-verification":
        if (
            set(body) != {"token", "resolved_paths"}
            or not isinstance(body["resolved_paths"], list)
            or not body["resolved_paths"]
            or not all(isinstance(path, str) for path in body["resolved_paths"])
        ):
            raise AutomationError("invalid_prepare_sync_request")
    elif action == "continue-sync":
        if set(body) not in (
            {"token", "checks_passed"},
            {"token", "checks_passed", "analysis", "message"},
        ) or not isinstance(body.get("checks_passed"), bool):
            raise AutomationError("invalid_continue_sync_request")
    elif action == "prepare-feature":
        if (
            set(body) not in ({"token", "feature_id", "paths"}, {"token", "feature_id", "paths", "distill"})
            or (
                "distill" in body
                and (
                    not isinstance(body["distill"], dict)
                    or set(body["distill"]) != {"transaction", "analysis"}
                    or not isinstance(body["distill"]["transaction"], str)
                    or not isinstance(body["distill"]["analysis"], dict)
                )
            )
            or not isinstance(body["feature_id"], str)
            or not isinstance(body["paths"], list)
            or not all(isinstance(path, str) for path in body["paths"])
        ):
            raise AutomationError("invalid_prepare_feature_request")
    elif action == "commit-feature":
        _analysis_request(body, token=True)
    elif action == "discard-feature":
        if set(body) != {"token", "preparation_id"} or not isinstance(body["preparation_id"], str):
            raise AutomationError("invalid_preparation")


@app.command("_auto-dev-helper", hidden=True)
def auto_dev_helper(action: str = typer.Argument(..., help="Internal helper action")) -> None:
    """Internal machine interface for auto-dev ownership and Git writes."""
    try:
        body = _stdin_json()
        _validate_auto_dev_request(action, body)
        context = locate_repository(Path.cwd())
        ownership = AutoDevOwnership(context)
        if action == "acquire":
            token = ownership.acquire()
            try:
                workspace = ensure_dedicated_workspace(context)
                service = AutoDevGit(workspace, ownership)
                merge_recovery = service.recover_merge_ownership(token)
                if merge_recovery["state"] == "none":
                    BlueprintStore(workspace).recover_pending_transaction(owner_token=token)
                elif BlueprintStore(workspace).recovery_path.exists():
                    raise AutomationError("concurrent_recovery_records")
            except Exception:
                ownership.release(token)
                raise
            _machine_json(
                {
                    "state": "acquired",
                    "token": token,
                    "worktree_path": str(workspace.path),
                    "heartbeat_interval_seconds": AUTO_DEV_HEARTBEAT_INTERVAL_SECONDS,
                    "merge_recovery": merge_recovery,
                }
            )
            return
        token = body["token"]
        # Ownership operations must remain usable even if the worktree is missing.
        if action == "renew":
            ownership.renew(token)
            _machine_json({"state": "renewed"})
            return
        if action == "assert-owner":
            ownership.assert_owner(token)
            _machine_json({"state": "owner"})
            return
        if action == "release":
            ownership.release(token)
            _machine_json({"state": "released"})
            return

        # Only acquire may initialize a workspace; follow-up actions must not repair
        # missing state or fetch/merge history before their operation is validated.
        workspace = locate_dedicated_workspace(context)
        service = AutoDevGit(workspace, ownership)
        if action == "sync-default":
            result = service.sync_default(token)
        elif action == "prepare-sync-verification":
            result = service.prepare_sync_verification(token, body["resolved_paths"])
        elif action == "abort-sync":
            result = service.abort_sync(token)
        elif action == "continue-sync":
            result = service.continue_sync(
                token, checks_passed=body["checks_passed"], analysis=body.get("analysis"), message=body.get("message")
            )
        elif action == "prepare-feature":
            result = service.prepare_feature(token, body["feature_id"], body["paths"], distill=body.get("distill"))
        elif action == "commit-feature":
            result = service.commit_feature(token, body["preparation_id"], body["analyzed_tree"], body["message"])
        elif action == "discard-feature":
            from .staged_commits import PreparedCommits

            ownership.assert_owner(token)
            PreparedCommits(workspace).discard(body["preparation_id"], kind="feature", token=token)
            result = {"state": "discarded"}
        else:
            raise AutomationError("unsupported_auto_dev_helper_action", action)
        _machine_json(result)
    except (AutomationError, OwnershipError, OSError, ValueError) as exc:
        _automation_failure(exc)


@app.command("show-blueprint")
def show_blueprint() -> None:
    """Print the dedicated worktree's current blueprint without changing it."""
    context = None
    try:
        context = locate_repository(Path.cwd())
        workspace = locate_dedicated_workspace(context)
        if not workspace.blueprint_path.is_file():
            raise AutomationError("missing_blueprint")
        content = workspace.blueprint_path.read_bytes()
        sys.stdout.buffer.write(content)
        sys.stdout.buffer.flush()
    except (AutomationError, OSError) as exc:
        code = exc.code if isinstance(exc, AutomationError) else "blueprint_read_failed"
        config_file = context.repository_root / ".codexspec/config.yml" if context else None
        language = get_interaction_language(config_file) if config_file else "en"
        message = translate(f"cli.show_blueprint.{code}", language)
        if message.startswith("cli.show_blueprint."):
            message = translate("cli.show_blueprint.unknown", language, error=str(exc))
        typer.echo(message, err=True)
        raise typer.Exit(1)


# workflow.auto_next toggle (used by the ``config --auto-next`` option).
# Defined here because ``config()``'s ``flag_value`` default is evaluated at
# function-definition time.
_AUTO_NEXT_TRUE = {"on", "true", "1", "yes"}
_AUTO_NEXT_FALSE = {"off", "false", "0", "no"}
_AUTO_NEXT_SENTINEL = "__toggle__"
_AUTO_NEXT_ACCEPTED = "on/off, true/false, 1/0, yes/no"

# workflow.auto_distill toggle. Unlike auto_next, auto_distill defaults to ON
# (opt-out): only the literal ``false`` disables it. Reuses the auto_next token
# sets for parsing; a distinct sentinel keeps the bare-toggle rewrites separate.
_AUTO_DISTILL_SENTINEL = "__toggle_distill__"
_AUTO_MAINTENANCE_SENTINEL = "__toggle_maintenance__"

# review.decided_by: who decides about a review-code finding whose trigger lies
# outside the project's real operating context. ``reviewer`` (default) keeps
# today's behavior; ``ask`` lets the user decide once.
_DECIDED_BY_VALUES = ("reviewer", "ask")
_DECIDED_BY_DEFAULT = "reviewer"
_DECIDED_BY_ACCEPTED = ", ".join(_DECIDED_BY_VALUES)


class _DecidedByRefusal(str):
    """Why the writer refuses config.yml; typed so it never collides with a stored value."""


# Writer refusal codes, as reported by the display; any other refusal is "unsupported layout".
_DECIDED_BY_REFUSALS = {
    "invalid_review_config": "unparseable",
    "duplicate_config_key": "duplicate keys",
    "invalid_review_section": "invalid review section",
}


@app.command()
def config(
    set_lang: Optional[str] = typer.Option(
        None,
        "--set-lang",
        "-l",
        help="Set the output language (e.g., en, zh-CN, ja)",
    ),
    set_commit_lang: Optional[str] = typer.Option(
        None,
        "--set-commit-lang",
        "-c",
        help="Set the commit message language (defaults to output language)",
    ),
    set_interaction_lang: Optional[str] = typer.Option(
        None,
        "--set-interaction-lang",
        help="Set the interaction language (LLM dialogue + codexspec CLI terminal output)",
    ),
    set_document_lang: Optional[str] = typer.Option(
        None,
        "--set-document-lang",
        help="Set the document language (generated requirements/spec/plan/tasks files)",
    ),
    list_langs: bool = typer.Option(
        False,
        "--list-langs",
        help="List all supported languages",
    ),
    # ``--auto-next`` accepts an explicit value (on/off|true/false|1/0|yes/no).
    # The bare form (toggle) is rewritten to ``--auto-next=<sentinel>`` by
    # ``_normalize_auto_next_argv`` in ``main()``: Click 8.3 no longer honors
    # ``flag_value`` for a bare optional-value option (it errors "requires an
    # argument"), so the bare case is handled before Click parses.
    auto_next: Optional[str] = typer.Option(
        None,
        "--auto-next",
        help="Toggle workflow.auto_next (bare), or set it (on/off|true/false|1/0|yes/no).",
    ),
    # ``--auto-distill`` mirrors ``--auto-next``; the bare toggle is rewritten to
    # ``--auto-distill=<sentinel>`` by ``_normalize_auto_distill_argv`` in ``main()``.
    auto_distill: Optional[str] = typer.Option(
        None,
        "--auto-distill",
        help="Toggle workflow.auto_distill (bare), or set it (on/off|true/false|1/0|yes/no).",
    ),
    auto_maintenance: Optional[str] = typer.Option(
        None,
        "--auto-maintenance",
        help="Set automatic incremental maintenance (on/off; default on), or toggle with the bare option.",
    ),
    worktrees: Optional[str] = typer.Option(
        None, "--worktrees", help="Toggle checkout-local worktree isolation (default on), or set on/off."
    ),
    decided_by: Optional[str] = typer.Option(
        None,
        "--decided-by",
        help="Set review.decided_by (reviewer|ask): who decides about out-of-context review findings.",
    ),
) -> None:
    """
    View or modify CodexSpec project configuration.

    This command displays the current configuration or allows you to modify
    settings such as the output language for internationalization.

    Examples:
        codexspec config                       # Show current configuration
        codexspec config --set-lang zh-CN      # Set language to Chinese
        codexspec config --set-commit-lang en  # Set commit messages to English
        codexspec config --auto-next           # Toggle workflow.auto_next
        codexspec config --auto-distill off    # Disable workflow.auto_distill (default on)
        codexspec config --decided-by ask      # Ask the user about out-of-context review findings
        codexspec config --list-langs          # List supported languages
    """
    # Handle list languages
    if list_langs:
        table = Table(title="Supported Languages")
        table.add_column("Code", style="cyan")
        table.add_column("Name", style="green")
        table.add_column("Status", style="dim")

        for code, name in get_supported_languages():
            table.add_row(code, name, "Supported")
        console.print(table)
        return

    # Find config file
    config_file = Path.cwd() / ".codexspec" / "config.yml"

    if not config_file.exists():
        console.print("[yellow]No CodexSpec project found in current directory.[/yellow]")
        console.print("Run [cyan]codexspec init[/cyan] to create a new project.")
        raise typer.Exit(1)

    # Validate values before creating any destination workspace.
    for value, sentinel, option in (
        (auto_next, _AUTO_NEXT_SENTINEL, "--auto-next"),
        (auto_distill, _AUTO_DISTILL_SENTINEL, "--auto-distill"),
        (auto_maintenance, _AUTO_MAINTENANCE_SENTINEL, "--auto-maintenance"),
        (worktrees, "__toggle_worktrees__", "--worktrees"),
    ):
        if value is not None and value != sentinel:
            try:
                parse_auto_next_value(value)
            except ValueError:
                console.print(f"[red]Invalid {option} value:[/red] {value!r}")
                raise typer.Exit(1)
    if decided_by is not None:
        try:
            parse_decided_by_value(decided_by)
        except ValueError:
            console.print(f"[red]Invalid --decided-by value:[/red] {decided_by!r}")
            console.print(f"Accepted values: {_DECIDED_BY_ACCEPTED}.")
            raise typer.Exit(1)
    modifying = any(
        value is not None
        for value in (
            auto_next,
            auto_distill,
            auto_maintenance,
            worktrees,
            decided_by,
            set_lang,
            set_commit_lang,
            set_interaction_lang,
            set_document_lang,
        )
    )
    if modifying:
        try:
            isolated = read_worktrees(config_file)
            destination = write_destination(config_file.parent.parent)
            config_file = destination / ".codexspec" / "config.yml"
            if isolated:
                validate_write_path(destination, config_file)
                if set_lang is not None or set_interaction_lang is not None:
                    _validate_command_frontmatter(destination)
            if not config_file.is_file():
                raise AutomationError("missing_destination_config", str(config_file))
            console.print(f"Configuration destination: {config_file}", markup=False, soft_wrap=True)
            console.print("Changes apply to this checkout; other checkouts receive them through Git integration.")
        except (AutomationError, OSError) as exc:
            console.print(str(exc), markup=False)
            raise typer.Exit(1) from exc
    if worktrees is not None:
        target = (
            not read_worktrees(config_file) if worktrees == "__toggle_worktrees__" else parse_auto_next_value(worktrees)
        )
        try:
            write_worktrees(config_file, target)
        except (AutomationError, OSError) as exc:
            console.print(str(exc), markup=False)
            raise typer.Exit(1) from exc
        console.print(f"workflow.worktrees = {str(target).lower()}")
        return

    # Handle review.decided_by set
    if decided_by is not None:
        mode = parse_decided_by_value(decided_by)
        if _write_review_decided_by(config_file, mode):
            console.print(f"[green]review.decided_by = {mode}[/green]")
        else:
            console.print("[red]Failed to update review.decided_by[/red]")
            raise typer.Exit(1)
        return

    # Maintenance is an independent repair policy, never a stage-advance switch.
    if auto_maintenance is not None:
        try:
            target = (
                not read_auto_maintenance(config_file)
                if auto_maintenance == _AUTO_MAINTENANCE_SENTINEL
                else parse_auto_next_value(auto_maintenance)
            )
            write_auto_maintenance(config_file, target)
        except (AutomationError, OSError, ValueError) as exc:
            console.print(str(exc), markup=False)
            raise typer.Exit(1) from exc
        console.print(f"workflow.auto_maintenance = {str(target).lower()}")
        return

    # Handle auto-next toggle/set
    if auto_next is not None:
        if auto_next == _AUTO_NEXT_SENTINEL:
            target = not _read_auto_next(config_file)
        else:
            try:
                target = parse_auto_next_value(auto_next)
            except ValueError:
                console.print(f"[red]Invalid --auto-next value:[/red] {auto_next!r}")
                console.print(f"Accepted values: {_AUTO_NEXT_ACCEPTED} (or pass --auto-next bare to toggle).")
                raise typer.Exit(1)
        if _write_auto_next(config_file, target):
            state = "enabled" if target else "disabled"
            console.print(f"[green]auto_next {state}[/green] (workflow.auto_next = {str(target).lower()})")
        else:
            console.print("[red]Failed to update workflow.auto_next[/red]")
            raise typer.Exit(1)
        return

    # Handle auto-distill toggle/set
    if auto_distill is not None:
        if auto_distill == _AUTO_DISTILL_SENTINEL:
            target = not _read_auto_distill(config_file)
        else:
            try:
                target = parse_auto_distill_value(auto_distill)
            except ValueError:
                console.print(f"[red]Invalid --auto-distill value:[/red] {auto_distill!r}")
                console.print(f"Accepted values: {_AUTO_NEXT_ACCEPTED} (or pass --auto-distill bare to toggle).")
                raise typer.Exit(1)
        if _write_auto_distill(config_file, target):
            state = "enabled" if target else "disabled"
            console.print(f"[green]auto_distill {state}[/green] (workflow.auto_distill = {str(target).lower()})")
        else:
            console.print("[red]Failed to update workflow.auto_distill[/red]")
            raise typer.Exit(1)
        return

    # Handle set language
    if set_lang:
        normalized = normalize_locale(set_lang)
        if not is_supported_language(normalized):
            console.print(f"[yellow]Warning: '{set_lang}' is not in the list of commonly supported languages.[/yellow]")
            console.print(
                "It may still work if Claude supports it. "
                "Run [cyan]codexspec config --list-langs[/cyan] to see supported languages."
            )

        # Read existing config
        config_content = config_file.read_text(encoding="utf-8")

        # Update language setting using simple string replacement
        lines = config_content.split("\n")
        new_lines = []
        in_language_section = False
        updated = False

        for line in lines:
            if line.strip().startswith("language:"):
                in_language_section = True
                new_lines.append(line)
            elif in_language_section and line.strip().startswith("output:"):
                # Update the output line
                indent = len(line) - len(line.lstrip())
                new_lines.append(" " * indent + f'output: "{normalized}"')
                updated = True
                in_language_section = False
            else:
                new_lines.append(line)

        if updated:
            config_file.write_text("\n".join(new_lines), encoding="utf-8")
            lang_name = get_language_name(normalized)
            console.print(f"[green]Language set to:[/green] {normalized} ({lang_name})")
        else:
            console.print("[red]Failed to update language setting[/red]")
            raise typer.Exit(1)
        _rerender_command_frontmatter(config_file)
        return

    # Handle set commit language
    if set_commit_lang:
        normalized = normalize_locale(set_commit_lang)
        if not is_supported_language(normalized):
            console.print(
                f"[yellow]Warning: '{set_commit_lang}' is not in the list of commonly supported languages.[/yellow]"
            )
            console.print(
                "It may still work if Claude supports it. "
                "Run [cyan]codexspec config --list-langs[/cyan] to see supported languages."
            )

        # Read existing config
        config_content = config_file.read_text(encoding="utf-8")

        # Update or add commit language setting
        lines = config_content.split("\n")
        new_lines = []
        in_language_section = False
        found_commit = False
        output_indent = 2  # Default indent for language section

        for i, line in enumerate(lines):
            if line.strip().startswith("language:"):
                in_language_section = True
                new_lines.append(line)
            elif in_language_section and line.strip().startswith("output:"):
                output_indent = len(line) - len(line.lstrip())
                new_lines.append(line)
            elif in_language_section and line.strip().startswith("commit:"):
                # Update existing commit line
                indent = len(line) - len(line.lstrip())
                new_lines.append(" " * indent + f'commit: "{normalized}"')
                found_commit = True
                in_language_section = False
            elif in_language_section and (
                line.strip().startswith("templates:")
                or (not line.strip().startswith(" ") and line.strip() and not line.strip().startswith("#"))
            ):
                # We've reached templates or another section without finding commit
                # Insert commit before templates
                if not found_commit:
                    new_lines.append(" " * output_indent + f'commit: "{normalized}"')
                    found_commit = True
                new_lines.append(line)
                in_language_section = False
            else:
                new_lines.append(line)

        # If we never found a place to add commit, append it after output
        if not found_commit and in_language_section:
            new_lines.append(" " * output_indent + f'commit: "{normalized}"')

        config_file.write_text("\n".join(new_lines), encoding="utf-8")
        lang_name = get_language_name(normalized)
        console.print(f"[green]Commit message language set to:[/green] {normalized} ({lang_name})")
        return

    # Handle set interaction language
    if set_interaction_lang:
        normalized = normalize_locale(set_interaction_lang)
        if not is_supported_language(normalized):
            console.print(
                f"[yellow]Warning: '{set_interaction_lang}' is not in the list of "
                "commonly supported languages.[/yellow]"
            )
            console.print(
                "It may still work if Claude supports it. "
                "Run [cyan]codexspec config --list-langs[/cyan] to see supported languages."
            )
        if update_language_field(config_file, "interaction", normalized):
            lang_name = get_language_name(normalized)
            console.print(f"[green]Interaction language set to:[/green] {normalized} ({lang_name})")
        else:
            console.print("[red]Failed to update interaction language setting[/red]")
            raise typer.Exit(1)
        _rerender_command_frontmatter(config_file)
        return

    # Handle set document language
    if set_document_lang:
        normalized = normalize_locale(set_document_lang)
        if not is_supported_language(normalized):
            console.print(
                f"[yellow]Warning: '{set_document_lang}' is not in the list of commonly supported languages.[/yellow]"
            )
            console.print(
                "It may still work if Claude supports it. "
                "Run [cyan]codexspec config --list-langs[/cyan] to see supported languages."
            )
        if update_language_field(config_file, "document", normalized):
            lang_name = get_language_name(normalized)
            console.print(f"[green]Document language set to:[/green] {normalized} ({lang_name})")
        else:
            console.print("[red]Failed to update document language setting[/red]")
            raise typer.Exit(1)
        return

    # Display current configuration
    try:
        policy = str(read_auto_maintenance(config_file)).lower()
    except (AutomationError, OSError) as exc:
        policy = f"invalid ({exc})"
    console.print(f"Effective workflow.auto_maintenance: {policy}", markup=False)
    console.print(f"Effective workflow.worktrees: {str(read_worktrees(config_file)).lower()}")
    stored_mode = _read_review_decided_by(config_file)
    if stored_mode in _DECIDED_BY_VALUES:
        console.print(f"Effective review.decided_by: {stored_mode}")
    elif isinstance(stored_mode, _DecidedByRefusal):
        console.print(
            f"review.decided_by: config.yml cannot be managed ({stored_mode}); "
            "fix the file by hand before setting it with --decided-by.",
            markup=False,
        )
    else:
        console.print(
            f"review.decided_by: invalid value {stored_mode!r} (accepted: {_DECIDED_BY_ACCEPTED}); "
            "review-code rejects it until it is corrected.",
            markup=False,
        )
    console.print(
        Panel(
            config_file.read_text(encoding="utf-8"),
            title=f"Configuration: {config_file}",
            border_style="blue",
        )
    )


@app.command("list-commands")
def list_commands() -> None:
    """List all available CodexSpec slash commands.

    This command displays all available CodexSpec slash commands grouped by category,
    showing their display names and descriptions.
    """

    # Get user's language preference (CLI terminal output uses the interaction language)
    language = get_interaction_language()

    metadata = get_installed_commands_metadata()

    # Group by category
    categories: dict[str, list] = {
        "core": [],
        "enhanced": [],
        "git": [],
        "review": [],
        "utility": [],
    }
    for cmd in metadata:
        cat = cmd["category"]
        if cat in categories:
            categories[cat].append(cmd)

    console.print()
    console.print(f"[bold]{translate('cli.list_commands.header', language, count=len(metadata))}[/bold]")
    console.print()

    for cat, commands in categories.items():
        if commands:
            cat_msg = translate(f"cli.list_commands.category_{cat}", language, count=len(commands))
            console.print(f"[bold cyan]{cat_msg}[/bold cyan]")
            for cmd in commands:
                label = Text(f"  {cmd['display_name']:<30} ")
                console.print(label.append(safe_terminal(cmd["description"]), style="dim"))
            console.print()

    console.print(f"[dim]{translate('cli.list_commands.usage_hint', language)}[/dim]")


@app.command()
def scan(
    start_dir: Path = typer.Argument(..., help="Root directory to scan recursively."),
    upgrade: bool = typer.Option(False, "--upgrade", help="Ask which discovered projects to upgrade."),
    yes: bool = typer.Option(
        False, "--yes", help="Upgrade all eligible projects without prompting; requires --upgrade."
    ),
):
    """Find CodexSpec installations; optionally upgrade them to the newest stable release."""
    from .installations.cli import run_scan

    raise typer.Exit(run_scan(start_dir, upgrade=upgrade, yes=yes, console=console))


@app.command()
def init(
    project_name: Optional[str] = typer.Argument(
        None,
        help="Name for your new project directory (use '.' or --here for current directory)",
    ),
    here: bool = typer.Option(
        False,
        "--here",
        "-h",
        help="Initialize project in the current directory",
    ),
    ai: str = typer.Option(
        "claude",
        "--ai",
        "-a",
        help="AI assistant to use (default: claude)",
    ),
    lang: Optional[str] = typer.Option(
        None,
        "--lang",
        "-l",
        help=(
            "Output (base) language (e.g., en, zh-CN, ja). interaction/document/commit "
            "fall back to it. Prompted on first-time init if not given in a TTY."
        ),
    ),
    interaction_lang: Optional[str] = typer.Option(
        None,
        "--interaction-lang",
        help=("Interaction language (LLM dialogue + codexspec CLI output); overrides --lang for this dimension."),
    ),
    document_lang: Optional[str] = typer.Option(
        None,
        "--document-lang",
        help="Document language (generated requirements/spec/plan/tasks); overrides --lang.",
    ),
    commit_lang: Optional[str] = typer.Option(
        None,
        "--commit-lang",
        help="Commit-message language; overrides --lang.",
    ),
    force: bool = typer.Option(
        False,
        "--force",
        "-f",
        help=(
            "Overwrite regenerable files (commands/scripts) and auto-confirm prompts "
            "(skips the language prompt and command-update/migration confirms). "
            "User-authored content is preserved: language config is updated surgically "
            "and an existing CLAUDE.md body is never overwritten (only the constitution "
            "@import is prepended if missing)."
        ),
    ),
    no_git: bool = typer.Option(
        False,
        "--no-git",
        help="Skip git repository initialization",
    ),
    debug: bool = typer.Option(
        False,
        "--debug",
        "-d",
        help="Enable detailed debug output",
    ),
) -> None:
    """
    Initialize a new CodexSpec project.

    This command sets up the directory structure and installs the necessary
    slash commands for Claude Code to use the CodexSpec workflow.

    Examples:
        codexspec init my-project
        codexspec init my-project --ai claude
        codexspec init my-project --lang zh-CN
        codexspec init . --ai claude
        codexspec init --here --ai claude
        codexspec init . --force --ai claude
        codexspec init my-project --interaction-lang en --document-lang zh-CN --commit-lang en
    """
    # When init() is invoked directly (not via the Typer CLI), typer.Option defaults
    # arrive as OptionInfo sentinels rather than None. Coerce the language params to
    # Optional[str] so the resolution logic below is robust in both call paths.
    lang = lang if isinstance(lang, str) else None
    interaction_lang = interaction_lang if isinstance(interaction_lang, str) else None
    document_lang = document_lang if isinstance(document_lang, str) else None
    commit_lang = commit_lang if isinstance(commit_lang, str) else None
    ai = ai if isinstance(ai, str) else "claude"
    ai = ai.lower().strip()
    try:
        integrations = get_integrations(ai)
    except ValueError as exc:
        console.print(f"[red]Error:[/red] {exc}")
        raise typer.Exit(1) from exc
    integration_keys = {integration.key for integration in integrations}

    # Determine target directory first — needed to detect an existing config.yml
    # before resolving the language base (REQ-007).
    if here or project_name == ".":
        target_dir = Path.cwd()
    elif project_name:
        target_dir = Path.cwd() / project_name
    else:
        console.print(f"[red]{translate('cli.init.error_no_project_name', 'en')}[/red]")
        raise typer.Exit(1)

    from .cleanup_runtime import installation_directory

    try:
        target_dir = installation_directory(target_dir)
    except (OSError, ValueError) as exc:
        console.print(str(exc), markup=False)
        raise typer.Exit(1) from exc

    from .installations.metadata import checked_path

    def checked_output(name: str) -> Path:
        # Earlier output paths can become reachable through a later writer
        # between preparation, installation and interactive confirmations.
        try:
            return checked_path(target_dir, name, writing=True)
        except (OSError, ValueError) as exc:
            console.print(str(exc), markup=False)
            raise typer.Exit(1) from exc

    def create_text(name: str, content: str) -> None:
        try:
            with checked_output(name).open("x", encoding="utf-8") as stream:
                stream.write(content)
        except OSError as exc:
            console.print(str(exc), markup=False)
            raise typer.Exit(1) from exc

    config_name = ".codexspec/config.yml"
    config_file = checked_output(config_name)
    config_exists = config_file.exists()

    def _normalize_lang_option(raw: str) -> str:
        """Normalize a language flag value; warn (do not error) if unsupported."""
        normalized = normalize_locale(raw)
        if not is_supported_language(normalized):
            console.print(f"[yellow]Warning: '{raw}' is not in the list of commonly supported languages.[/yellow]")
            console.print(
                "It may still work if Claude supports it. "
                "Run [cyan]codexspec config --list-langs[/cyan] to see supported languages."
            )
        return normalized

    # Per-dimension overrides: each flag maps to exactly one config key, with no
    # CLI-level precedence between them (DEC-001).
    lang_overrides: dict[str, str] = {}
    if interaction_lang is not None:
        lang_overrides["interaction"] = _normalize_lang_option(interaction_lang)
    if document_lang is not None:
        lang_overrides["document"] = _normalize_lang_option(document_lang)
    if commit_lang is not None:
        lang_overrides["commit"] = _normalize_lang_option(commit_lang)

    # The output base is determinable if --lang was given OR all three specific
    # dimensions are explicit (output is then irrelevant). Otherwise it must be
    # prompted (first-time, TTY) or defaulted (first-time, non-TTY); on an
    # existing config with no flag, everything is preserved (REQ-007).
    output_value: Optional[str] = None
    if lang is not None:
        output_value = _normalize_lang_option(lang)
    base_determinable = output_value is not None or (
        "interaction" in lang_overrides and "document" in lang_overrides and "commit" in lang_overrides
    )
    prompted_base = False
    if base_determinable:
        # Output base already resolved (or None when only dimension flags were
        # given); no prompt needed to resolve it.
        pass
    elif config_exists:
        # Existing project: preserve every unspecified key (REQ-007); no prompt.
        pass
    elif sys.stdin.isatty():
        try:
            output_value = normalize_locale(prompt_language_selection())
            prompted_base = True
        except KeyboardInterrupt:
            console.print()
            console.print("[yellow]Selection cancelled, using default language (en)[/yellow]")
            output_value = "en"
    else:
        output_value = "en"

    # Render/CLI-message language = the effective interaction language for THIS
    # run (frontmatter descriptions are an interaction-language artifact). This is
    # deliberately decoupled from output_value/prompted_base above, which only
    # drive config writing and the first-time prompt. Precedence: explicit
    # --interaction-lang -> explicitly-configured interaction -> --lang (output
    # base) -> explicitly-configured output -> "en". Existing interaction is
    # deliberately stronger than --lang; existing output is only a fallback when
    # this run did not provide a new base.
    if "interaction" in lang_overrides:
        normalized_lang = lang_overrides["interaction"]
    elif config_exists and (explicit_interaction := get_explicit_language_key(config_file, "interaction")) is not None:
        normalized_lang = explicit_interaction
    elif output_value is not None:
        normalized_lang = output_value
    elif config_exists and (explicit_output := get_explicit_language_key(config_file, "output")) is not None:
        normalized_lang = explicit_output
    else:
        normalized_lang = "en"

    if debug:
        console.print(f"[dim]Target directory: {target_dir}[/dim]")
        console.print(f"[dim]AI assistant: {ai}[/dim]")
        console.print(
            f"[dim]Language base: {output_value} (messages: {normalized_lang}); overrides: {lang_overrides}[/dim]"
        )

    # Check if directory exists and handle accordingly
    if target_dir.exists() and not here and project_name != ".":
        if not force:
            console.print(f"[red]{translate('cli.init.error_dir_exists', normalized_lang, path=target_dir)}[/red]")
            console.print(translate("cli.init.error_use_force", normalized_lang))
            raise typer.Exit(1)

    from .installations.metadata import CLEANUP_PATHS, METADATA, SHARED_CLEANUP_HELPER
    from .installations.render import render_installation
    from .installations.retirement import installation_metadata, prepare_retirement, selected_path
    from .installations.upgrade import CleanupInstall, apply_plan, state

    def confirm_command_change(message: str) -> bool:
        approved = Confirm.ask(message, default=True)
        # Users may edit the command or its installation record while the
        # prompt is open. The answer only covers the inspected destinations.
        try:
            cleanup.check()
        except (OSError, ValueError) as exc:
            console.print(str(exc), markup=False)
            raise typer.Exit(1) from exc
        return approved

    command_update_approved = False
    try:
        previous_metadata_state = state(target_dir, METADATA)
        previous_installation = installation_metadata(target_dir)
        cleanup_inputs = {
            name: state(target_dir, name) for name in CLEANUP_PATHS if selected_path(name, integration_keys)
        }
        cleanup_inputs[METADATA] = previous_metadata_state
        expected_installation = render_installation(target_dir, ai, normalized_lang)
        cleanup = CleanupInstall(target_dir, cleanup_inputs, force, expected_installation, previous_installation)
        cleanup.check()
        retirement_plan = prepare_retirement(target_dir, integration_keys, expected_installation, commands_only=False)
        if state(target_dir, METADATA) != previous_metadata_state:
            raise ValueError("installation metadata changed during preparation")
        if retirement_plan is not None:
            if "claude" in integration_keys and not force:
                command_update_approved = confirm_command_change(translate("cli.init.update_confirm", normalized_lang))
                if not command_update_approved:
                    console.print("Installation update incomplete; command updates were declined.", markup=False)
                    raise typer.Exit(1)
            apply_plan(retirement_plan)
    except (OSError, ValueError, RuntimeError) as exc:
        console.print(str(exc), markup=False)
        raise typer.Exit(1) from exc

    # Create directory if needed
    if not target_dir.exists():
        target_dir.mkdir(parents=True)
        console.print(f"[green]Created directory:[/green] {target_dir}")

    # Create .codexspec directory structure
    codexspec_dir = target_dir / ".codexspec"
    codexspec_dir.mkdir(exist_ok=True)

    # Create subdirectories
    (codexspec_dir / "memory").mkdir(exist_ok=True)
    (codexspec_dir / "specs").mkdir(exist_ok=True)
    (codexspec_dir / "templates").mkdir(exist_ok=True)
    (codexspec_dir / "templates" / "docs").mkdir(exist_ok=True)
    (codexspec_dir / "scripts").mkdir(exist_ok=True)

    # Ensure the profile scaffold unconditionally (independent of integrations),
    # so knowledge distilled later is effective immediately with no re-init and
    # no dangling reference. Non-destructive: existing profile files are kept.
    ensure_profile_scaffold(target_dir)
    ensure_runtime_ignored(target_dir, install_managed_file=True)

    from .commit_runtime import install_helper

    install_helper(codexspec_dir / "scripts")
    try:
        cleanup.install_helper(target_dir / SHARED_CLEANUP_HELPER)
    except (OSError, ValueError) as exc:
        console.print(str(exc), markup=False)
        raise typer.Exit(1) from exc

    # Copy helper scripts based on platform
    scripts_source_dir = get_scripts_dir()
    if scripts_source_dir.exists():
        if sys.platform == "win32":
            # Windows: copy PowerShell scripts
            ps_scripts = scripts_source_dir / "powershell"
            if ps_scripts.exists():
                for script_file in ps_scripts.glob("*.ps1"):
                    script_data = script_file.read_bytes()
                    script_name = f".codexspec/scripts/{script_file.name}"
                    checked_output(script_name).write_bytes(script_data)
                    console.print(f"[green]Copied script:[/green] {script_file.name}")
            else:
                console.print("[yellow]Warning: PowerShell scripts directory not found[/yellow]")
        else:
            # macOS/Linux: copy Bash scripts
            bash_scripts = scripts_source_dir / "bash"
            if bash_scripts.exists():
                for script_file in bash_scripts.glob("*.sh"):
                    script_data = script_file.read_bytes()
                    script_name = f".codexspec/scripts/{script_file.name}"
                    checked_output(script_name).write_bytes(script_data)
                    if script_file.name in {"create-new-feature.sh", "check-prerequisites.sh", "review-context.sh"}:
                        dest_file = checked_output(script_name)
                        dest_file.chmod(dest_file.stat().st_mode | 0o111)
                    console.print(f"[green]Copied script:[/green] {script_file.name}")
            else:
                console.print("[yellow]Warning: Bash scripts directory not found[/yellow]")
    else:
        console.print("[yellow]Warning: Scripts directory not found[/yellow]")

    # Copy docs templates
    docs_templates_dir = get_templates_dir() / "docs"
    if docs_templates_dir.exists():
        for template_file in docs_templates_dir.glob("*.md"):
            template_text = template_file.read_text(encoding="utf-8")
            dest_file = checked_output(f".codexspec/templates/docs/{template_file.name}")
            dest_file.write_text(template_text, encoding="utf-8")
            console.print(f"[green]Copied template:[/green] {template_file.name}")
    else:
        console.print("[yellow]Warning: Docs templates directory not found[/yellow]")

    # Get templates directory
    templates_dir = get_templates_dir() / "commands"
    if not templates_dir.exists():
        # Templates directory is part of the wheel; if it's missing the
        # install is broken and we cannot recover.
        console.print(
            f"[red]{translate('cli.init.error_templates_missing', normalized_lang, path=str(templates_dir))}[/red]"
        )
        raise typer.Exit(1)

    refresh_review_standards = force
    if "claude" in integration_keys:
        # Create .claude/commands directory for slash commands
        claude_dir = target_dir / ".claude"
        claude_commands_dir = claude_dir / "commands"
        claude_commands_dir.mkdir(parents=True, exist_ok=True)

        # Target subdirectory for CodexSpec commands
        codexspec_commands_dir = claude_commands_dir / COMMANDS_SUBDIR

        # Check for old structure and migrate if needed
        old_files = detect_old_structure(claude_dir)
        migration_happened = False
        if old_files:
            console.print()
            console.print(
                f"[yellow]{translate('cli.init.migration_found', normalized_lang, count=len(old_files))}[/yellow]"
            )
            console.print(f"[dim]{translate('cli.init.migration_old_structure', normalized_lang)}[/dim]")
            console.print(f"[dim]{translate('cli.init.migration_new_structure', normalized_lang)}[/dim]")

            if force or confirm_command_change(translate("cli.init.migration_confirm", normalized_lang)):
                if migrate_old_commands(claude_dir, old_files):
                    console.print(f"[green]{translate('cli.init.migration_complete', normalized_lang)}[/green]")
                    migration_happened = True
                else:
                    console.print(f"[red]{translate('cli.init.migration_failed', normalized_lang)}[/red]")
            else:
                console.print(f"[dim]{translate('cli.init.migration_skipped', normalized_lang)}[/dim]")

        updating = migration_happened or should_update_commands(codexspec_dir)
        if updating and not migration_happened:
            console.print()
        if (
            not updating
            or force
            or command_update_approved
            or confirm_command_change(translate("cli.init.update_confirm", normalized_lang))
        ):
            try:
                count = install_commands_to_subdir(
                    codexspec_commands_dir,
                    templates_dir,
                    force=force or updating,
                    language=normalized_lang,
                    cleanup=cleanup,
                )
            except (OSError, ValueError, RuntimeError) as exc:
                console.print(str(exc), markup=False)
                raise typer.Exit(1) from exc
            if updating:
                refresh_review_standards = True
                console.print(f"[green]{translate('cli.init.commands_updated', normalized_lang, count=count)}[/green]")
            else:
                cmd_path = f".claude/commands/{COMMANDS_SUBDIR}/"
                msg = translate("cli.init.commands_installed", normalized_lang, count=count, path=cmd_path)
                console.print(f"[green]{msg}[/green]")

    for integration in integrations:
        if integration.key == "claude":
            continue
        try:
            count = integration.install(
                target_dir, templates_dir, force=force, language=normalized_lang, cleanup=cleanup
            )
        except (OSError, ValueError, RuntimeError) as exc:
            console.print(str(exc), markup=False)
            raise typer.Exit(1) from exc
        console.print(
            f"[green]{translate('cli.init.commands_installed', normalized_lang, count=count, path='.agents/skills/')}"
            "[/green]"
        )

    # Shared resources are installed once, outside platform-specific branches.
    try:
        install_review_standards(get_templates_dir() / "review-code", target_dir, force=refresh_review_standards)
    except (AutomationError, OSError) as exc:
        console.print(str(exc), markup=False)
        raise typer.Exit(1) from exc

    # Create constitution template
    constitution_file = codexspec_dir / "memory" / "constitution.md"
    if not constitution_file.exists():
        constitution_file.write_text(_get_default_constitution(), encoding="utf-8")
        msg = translate("cli.init.created_file", normalized_lang, file=".codexspec/memory/constitution.md")
        console.print(f"[green]{msg}[/green]")

    # Apply language settings surgically (DEC-001 / CON-005 / REQ-005 / REQ-010).
    # Build the full {key: value} map to write: the output base (if resolved) plus
    # the per-dimension overrides. config.yml is never fully regenerated -- not
    # even under --force -- and keys the user did not specify are always preserved.
    keys_to_write: dict[str, str] = {}
    if output_value is not None:
        keys_to_write["output"] = output_value
    keys_to_write.update(lang_overrides)

    wrote_keys: list[str] = []
    if keys_to_write:
        if not config_exists:
            # Fresh project: emit only the chosen keys (sparse config).
            config_content = generate_config_content(
                output=keys_to_write.get("output"),
                interaction=keys_to_write.get("interaction"),
                document=keys_to_write.get("document"),
                commit=keys_to_write.get("commit"),
                created=datetime.now().strftime("%Y-%m-%d"),
            )
            config_content = _set_config_ai_content(config_content, ai)
            create_text(config_name, config_content)
            wrote_keys = list(keys_to_write.keys())
            lang_name = get_language_name(normalized_lang)
            msg = translate(
                "cli.init.created_file",
                normalized_lang,
                file=f".codexspec/config.yml (language: {lang_name})",
            )
            console.print(f"[green]{msg}[/green]")
        else:
            # Existing project: update each chosen key in place, preserving the rest.
            for key, value in keys_to_write.items():
                if update_language_field(checked_output(config_name), key, value):
                    wrote_keys.append(key)
    if checked_output(config_name).exists():
        _update_project_ai(config_file, ai)

    # Non-blocking notice of which language keys were set (REQ-010).
    if wrote_keys:
        details = ", ".join(f"{k}={keys_to_write[k]}" for k in wrote_keys)
        console.print(f"[dim]{translate('cli.init.language_key_set', normalized_lang, details=details)}[/dim]")

    # Discoverability hint after a first-time interactive base selection (REQ-009).
    if prompted_base:
        console.print(f"[dim]{translate('cli.init.language_dimensions_hint', normalized_lang)}[/dim]")

    if "claude" in integration_keys:
        # Create CLAUDE.md
        # CLAUDE.md is user-authored content (like the constitution), not a
        # regenerable artifact (like commands/scripts). Never overwrite an existing
        # body -- even under --force. --force only auto-confirms the one safe,
        # idempotent change: prepending the constitution @import if it is missing.
        claude_md = checked_output("CLAUDE.md")
        if not claude_md.exists():
            project_name = target_dir.name
            create_text("CLAUDE.md", _get_claude_md_content(project_name))
            console.print(f"[green]{translate('cli.init.created_file', normalized_lang, file='CLAUDE.md')}[/green]")
        else:
            # Existing CLAUDE.md: ensure the compliance @import, never clobber the body.
            if not has_compliance_section(claude_md):
                if force or confirm_add_compliance(normalized_lang):
                    prepend_compliance_section(checked_output("CLAUDE.md"))
                    console.print(f"[green]{translate('cli.init.compliance_added', normalized_lang)}[/green]")

        # Inject the profile block AFTER creation/compliance so it never clobbers
        # the compliance @import or the user's body (bounded, idempotent).
        inject_profile_block(checked_output("CLAUDE.md"))
        inject_commit_guidance(checked_output("CLAUDE.md"), "/codexspec:commit-staged")
        inject_specs_context(checked_output("CLAUDE.md"))

    # Initialize git if requested
    if not no_git and not (target_dir / ".git").exists():
        try:
            subprocess.run(["git", "init"], cwd=target_dir, check=True, capture_output=True)
            console.print(f"[green]{translate('cli.init.git_initialized', normalized_lang)}[/green]")
        except subprocess.CalledProcessError:
            console.print(f"[yellow]{translate('cli.init.git_failed', normalized_lang)}[/yellow]")

    # Record only a verified installation, never bless files retained by nonforce init.
    from .installations.metadata import publish_metadata
    from .installations.render import render_installation

    try:
        expected = render_installation(target_dir, ai, normalized_lang)
        retained = [
            name
            for name in (previous_installation or {}).get("files", {})
            if name not in expected and os.path.lexists(target_dir / name)
        ]
        if retained:
            raise ValueError(
                "installation update incomplete; recorded files remain outside the updated inventory: "
                + ", ".join(retained)
            )
        if state(target_dir, METADATA) != previous_metadata_state:
            raise ValueError("installation metadata changed during installation")
        publish_metadata(target_dir, __version__, ai, normalized_lang, expected, before_publish=cleanup.unchanged)
    except (OSError, ValueError, AutomationError) as exc:
        key = "cli.init.metadata_not_recorded"
        message = translate(key, normalized_lang, reason=str(exc))
        if message == key:
            message = translate(key, "en", reason=str(exc))
        console.print(message, markup=False)
        raise typer.Exit(1) from exc

    # Print success message with command summary
    console.print()
    _print_command_summary(normalized_lang, ai=ai)

    project_nav = project_name if project_name and project_name != "." else "."
    console.print(
        Panel.fit(
            f"[bold green]{translate('cli.init.success_message', normalized_lang)}[/bold green]\n\n"
            f"{translate('cli.init.success_project_dir', normalized_lang, path=str(target_dir))}\n\n"
            f"[bold]{translate('cli.init.next_steps', normalized_lang)}[/bold]\n"
            f"1. {translate('cli.init.next_step_navigate', normalized_lang, path=project_nav)}\n"
            f"2. {_next_step_start(integration_keys, normalized_lang)}\n"
            f"3. {_next_step_invocation(integrations, 'constitution')}\n"
            f"4. {_next_step_invocation(integrations, 'specify')}",
            title=translate("cli.init.success_title", normalized_lang),
        )
    )

    # Git management tip
    console.print()
    console.print(f"[bold]{translate('cli.init.tips_header', normalized_lang)}[/bold]")
    console.print(f"   - {_git_tip(integration_keys, normalized_lang)}")
    console.print(f"   - {translate('cli.init.tips_list_commands', normalized_lang)}")
    console.print(f"   - {translate('cli.init.tips_edit', normalized_lang)}")

    # Remind user to customize constitution
    console.print()
    important_header = translate("cli.init.important_header", normalized_lang)
    important_msg = translate("cli.init.important_message", normalized_lang)
    console.print(f"[yellow]{important_header}[/yellow] {important_msg}")
    console.print(f"[yellow]{_important_action(integrations, normalized_lang)}[/yellow]")


def _validate_command_frontmatter(root: Path) -> None:
    commands = root / ".claude" / "commands" / COMMANDS_SUBDIR
    validate_write_path(root, commands)
    if commands.exists() and not commands.is_dir():
        raise AutomationError("unsafe_write_path", str(commands))
    for command in commands.glob("*.md"):
        validate_write_path(root, command)


def _rerender_command_frontmatter(config_file: Path) -> None:
    """Re-render installed command frontmatter in the current interaction language.

    Called after a ``config`` language change so ``.claude/commands/codexspec/*.md``
    descriptions follow the new interaction language immediately, mirroring what
    ``init`` does. No-op when commands are not installed. Languages without a
    pre-translated cache are not re-rendered here (that path would invoke the
    ``claude`` CLI once per command); the user is advised to run ``codexspec init``.
    """
    commands_subdir = config_file.parent.parent / ".claude" / "commands" / COMMANDS_SUBDIR
    if not commands_subdir.exists():
        return
    language = get_interaction_language(config_file)  # re-read AFTER the config write
    if language != "en" and language not in SUPPORTED_LANGUAGES:
        console.print(f"[dim]Run [cyan]codexspec init[/cyan] to update command descriptions for {language}.[/dim]")
        return
    templates_dir = get_templates_dir() / "commands"
    if not templates_dir.exists():
        return
    update_installed_command_frontmatter(commands_subdir, templates_dir, language=language)
    console.print(f"[dim]Updated command descriptions to: {get_language_name(language)}[/dim]")


def _set_config_ai_content(content: str, ai: str) -> str:
    """Set project.ai in freshly generated config content."""
    return content.replace('  ai: "claude"', f'  ai: "{ai}"')


def _update_project_ai(config_file: Path, ai: str) -> None:
    """Update the project.ai field in config.yml when present."""
    try:
        content = config_file.read_text(encoding="utf-8")
        updated, count = re.subn(
            r'^(\s*ai:\s*)["\']?[^"\'\n]+["\']?\s*$',
            rf'\g<1>"{ai}"',
            content,
            flags=re.MULTILINE,
        )
        if count:
            config_file.write_text(updated, encoding="utf-8")
    except OSError:
        return


# --- workflow.auto_next toggle helpers -------------------------------------


def parse_auto_next_value(raw: str) -> bool:
    """Parse an explicit ``--auto-next`` value into a boolean.

    Accepts ``on/off``, ``true/false``, ``1/0``, ``yes/no`` (case-insensitive,
    surrounding whitespace ignored). Raises ``ValueError`` for any other token
    so the caller can report the error and exit non-zero.
    """
    token = (raw or "").strip().lower()
    if token in _AUTO_NEXT_TRUE:
        return True
    if token in _AUTO_NEXT_FALSE:
        return False
    raise ValueError(f"invalid --auto-next value: {raw!r}")


def _read_auto_next(config_file: Path) -> bool:
    """Return True only when ``workflow.auto_next`` is the literal ``true``.

    An absent key/section, ``false``, or any malformed value is treated as
    ``False`` — matching the runtime rule that only literal ``true`` enables
    auto-next.
    """
    try:
        content = config_file.read_text(encoding="utf-8")
    except OSError:
        return False
    in_workflow = False
    for line in content.splitlines():
        if not line.strip():
            continue
        if not line[0].isspace():  # top-level key (or comment)
            key = line.split("#", 1)[0].strip()
            in_workflow = key == "workflow:"
            continue
        if in_workflow:
            match = re.match(r"^\s*auto_next:\s*(\S+?)\s*(?:#.*)?$", line)
            if match:
                return match.group(1) == "true"
    return False


def _write_auto_next(config_file: Path, value: bool) -> bool:
    """Set ``workflow.auto_next`` to an unquoted boolean.

    Three cases: (1) the key exists under the ``workflow:`` section — update
    the value in place; (2) the section exists but the key is absent — insert
    ``auto_next: <bool>`` as its first child; (3) the section is absent —
    append a ``workflow:`` section at the end of the file. All other lines and
    comments are preserved; the inserted line is bare (no reconstructed
    comment). Returns ``False`` on I/O error.
    """
    try:
        content = config_file.read_text(encoding="utf-8")
    except OSError:
        return False

    token = "true" if value else "false"
    lines = content.split("\n")

    workflow_idx: Optional[int] = None
    in_workflow = False
    for i, line in enumerate(lines):
        if not line.strip():
            continue
        if not line[0].isspace():
            key = line.split("#", 1)[0].strip()
            in_workflow = key == "workflow:"
            if in_workflow:
                workflow_idx = i
            continue
        if in_workflow and re.match(r"^\s*auto_next:\s*\S+", line):
            indent = line[: len(line) - len(line.lstrip())]
            lines[i] = f"{indent}auto_next: {token}"
            return _dump_lines(config_file, lines)

    if workflow_idx is not None:
        lines.insert(workflow_idx + 1, f"  auto_next: {token}")
        return _dump_lines(config_file, lines)

    section = f"workflow:\n  auto_next: {token}"
    if not content:
        new_content = section + "\n"
    elif content.endswith("\n"):
        new_content = content + "\n" + section + "\n"
    else:
        new_content = content + "\n\n" + section + "\n"
    try:
        config_file.write_text(new_content, encoding="utf-8")
    except OSError:
        return False
    return True


def _dump_lines(path: Path, lines: list[str]) -> bool:
    """Write ``lines`` joined by newlines; return False on I/O error."""
    try:
        path.write_text("\n".join(lines), encoding="utf-8")
    except OSError:
        return False
    return True


# --- workflow.auto_distill toggle helpers ----------------------------------


def parse_auto_distill_value(raw: str) -> bool:
    """Parse an explicit ``--auto-distill`` value into a boolean.

    Accepts the same tokens as ``--auto-next`` (``on/off``, ``true/false``,
    ``1/0``, ``yes/no``; case-insensitive, surrounding whitespace ignored).
    Raises ``ValueError`` for any other token.
    """
    token = (raw or "").strip().lower()
    if token in _AUTO_NEXT_TRUE:
        return True
    if token in _AUTO_NEXT_FALSE:
        return False
    raise ValueError(f"invalid --auto-distill value: {raw!r}")


def _read_auto_distill(config_file: Path) -> bool:
    """Return True unless ``workflow.auto_distill`` is the literal ``false``.

    ``auto_distill`` defaults to enabled (opt-out): an absent key/section, an
    explicit ``true``, or any non-``false`` value enables it; only the literal
    ``false`` disables it. A missing file also reads as enabled.
    """
    try:
        content = config_file.read_text(encoding="utf-8")
    except OSError:
        return True
    in_workflow = False
    for line in content.splitlines():
        if not line.strip():
            continue
        if not line[0].isspace():  # top-level key (or comment)
            key = line.split("#", 1)[0].strip()
            in_workflow = key == "workflow:"
            continue
        if in_workflow:
            match = re.match(r"^\s*auto_distill:\s*(\S+?)\s*(?:#.*)?$", line)
            if match:
                return match.group(1) != "false"
    return True


def _write_auto_distill(config_file: Path, value: bool) -> bool:
    """Set ``workflow.auto_distill`` to an unquoted boolean.

    Mirrors ``_write_auto_next``: (1) update the value in place when the key
    exists under ``workflow:``; (2) insert it as the section's first child when
    the section exists but the key is absent; (3) append a ``workflow:`` section
    when absent. Preserves all other lines/comments. Returns ``False`` on I/O
    error.
    """
    try:
        content = config_file.read_text(encoding="utf-8")
    except OSError:
        return False

    token = "true" if value else "false"
    lines = content.split("\n")

    workflow_idx: Optional[int] = None
    in_workflow = False
    for i, line in enumerate(lines):
        if not line.strip():
            continue
        if not line[0].isspace():
            key = line.split("#", 1)[0].strip()
            in_workflow = key == "workflow:"
            if in_workflow:
                workflow_idx = i
            continue
        if in_workflow and re.match(r"^\s*auto_distill:\s*\S+", line):
            indent = line[: len(line) - len(line.lstrip())]
            lines[i] = f"{indent}auto_distill: {token}"
            return _dump_lines(config_file, lines)

    if workflow_idx is not None:
        lines.insert(workflow_idx + 1, f"  auto_distill: {token}")
        return _dump_lines(config_file, lines)

    section = f"workflow:\n  auto_distill: {token}"
    if not content:
        new_content = section + "\n"
    elif content.endswith("\n"):
        new_content = content + "\n" + section + "\n"
    else:
        new_content = content + "\n\n" + section + "\n"
    try:
        config_file.write_text(new_content, encoding="utf-8")
    except OSError:
        return False
    return True


# --- review.decided_by helpers ---------------------------------------------


def parse_decided_by_value(raw: str) -> str:
    """Parse a ``review.decided_by`` value (``reviewer`` or ``ask``).

    Case-insensitive; surrounding whitespace is ignored. Raises ``ValueError``
    for any other token so callers can report it instead of guessing a mode.
    """
    token = (raw or "").strip().lower()
    if token in _DECIDED_BY_VALUES:
        return token
    raise ValueError(f"invalid review.decided_by value: {raw!r}")


def _yaml_has_duplicate_keys(content: str) -> bool:
    """Return True when any YAML mapping in ``content`` repeats a key."""
    try:
        root = yaml.compose(content)
    except yaml.YAMLError:
        return False
    stack = [root] if root is not None else []
    seen_nodes: set[int] = set()
    while stack:
        node = stack.pop()
        if id(node) in seen_nodes:
            continue
        seen_nodes.add(id(node))
        if isinstance(node, yaml.MappingNode):
            keys = [key.value for key, _ in node.value if isinstance(key, yaml.ScalarNode)]
            if len(keys) != len(set(keys)):
                return True
            stack.extend(value for _, value in node.value)
        elif isinstance(node, yaml.SequenceNode):
            stack.extend(node.value)
    return False


def _read_review_decided_by(config_file: Path) -> str:
    """Return the effective ``review.decided_by`` value, or why the file cannot be managed.

    Validity comes from the writer itself: the file is checked with a dry run of
    ``write_config_scalar`` (the writer behind ``--decided-by``), so a state shown as
    valid is always settable and a successful write is never shown as invalid. A file
    the writer refuses yields a ``_DecidedByRefusal`` (``"unparseable"``,
    ``"duplicate keys"``, ``"invalid review section"``, or ``"unsupported layout"``),
    typed so a stored value with the same text is never mistaken for one. Otherwise the value is
    the one YAML resolves (merge keys included): ``reviewer`` when absent, ``"null"``
    for null, text for non-strings, so callers report invalid values rather than
    masking them as the default. An absent or unreadable file yields ``reviewer``.
    """
    try:
        content = config_file.read_bytes().decode("utf-8")
    except (OSError, UnicodeDecodeError):
        return _DECIDED_BY_DEFAULT
    try:
        write_config_scalar(
            config_file,
            "review",
            "decided_by",
            _DECIDED_BY_DEFAULT,
            _DECIDED_BY_DEFAULT,
            error_prefix="review",
            invalid_section_code="invalid_review_section",
            dry_run=True,
        )
        data = yaml.safe_load(content)
    except (AutomationError, yaml.YAMLError) as exc:
        code = getattr(exc, "code", "invalid_review_config")
        return _DecidedByRefusal(_DECIDED_BY_REFUSALS.get(code, "unsupported layout"))
    review = data.get("review") if isinstance(data, dict) else None
    if not isinstance(review, dict) or "decided_by" not in review:
        return _DECIDED_BY_DEFAULT
    value = review["decided_by"]
    if value is None:
        return "null"
    return value if isinstance(value, str) else str(value)


def _write_review_decided_by(config_file: Path, value: str) -> bool:
    """Set ``review.decided_by`` to ``reviewer`` or ``ask``.

    Delegates to the shared surgical writer used for ``workflow.worktrees``, which
    preserves comments, line endings, and every other value, handles block and
    flow mappings, and writes atomically only when the parsed document equals the
    original with just this key replaced. Returns ``False`` (file untouched) when
    the edit cannot be made that way or on I/O error; raises ``ValueError`` for an
    invalid value.
    """
    token = parse_decided_by_value(value)
    try:
        write_config_scalar(
            config_file,
            "review",
            "decided_by",
            token,
            token,
            error_prefix="review",
            invalid_section_code="invalid_review_section",
        )
    except (AutomationError, OSError):
        return False
    return True


def _next_step_start(integration_keys: set[str], language: str) -> str:
    """Return a target-aware start instruction."""
    if integration_keys == {"codex"}:
        return "Start Codex in this project directory: codex"
    if integration_keys == {"claude", "codex"}:
        return "Start Claude Code or Codex in this project directory"
    return translate("cli.init.next_step_start_claude", language)


def _next_step_invocation(integrations: list, command_name: str) -> str:
    """Return a target-aware next-step command invocation."""
    invocation = integrations[0].invocation_for(command_name)
    if command_name == "constitution":
        return f"Use {invocation} to establish project principles"
    return f"Use {invocation} to create your first specification"


def _git_tip(integration_keys: set[str], language: str) -> str:
    """Return a target-aware git management tip."""
    if integration_keys == {"codex"}:
        return "Add .agents/ to Git if you want Codex skills versioned: git add .agents/"
    if integration_keys == {"claude", "codex"}:
        return "Add .claude/ and .agents/ to Git if you want AI entrypoints versioned"
    return translate("cli.init.tips_git", language)


def _important_action(integrations: list, language: str) -> str:
    """Return target-aware constitution command reminder."""
    if integrations and integrations[0].key == "codex":
        return f"Run {integrations[0].invocation_for('constitution')} to customize it for your project."
    return translate("cli.init.important_action", language)


def _print_command_summary(language: str = "en", ai: str = "claude") -> None:
    """Print a summary of installed commands grouped by category."""
    metadata = get_commands_metadata()
    integrations = get_integrations(ai)
    primary = integrations[0]

    # Group by category
    categories: dict[str, list] = {
        "core": [],
        "enhanced": [],
        "git": [],
        "review": [],
        "utility": [],
    }
    for cmd in metadata:
        cat = cmd["category"]
        if cat in categories:
            categories[cat].append(cmd)

    if primary.key == "claude":
        summary = translate("cli.init.commands_summary", language, count=len(metadata), path=COMMANDS_SUBDIR)
        console.print(f"[bold]{summary}[/bold]")
    elif ai == "both":
        console.print(f"[bold]Installed {len(metadata)} CodexSpec entrypoints for Claude Code and Codex CLI[/bold]")
    else:
        console.print(f"[bold]Installed {len(metadata)} CodexSpec skills to .agents/skills/[/bold]")
    console.print()

    for cat, commands in categories.items():
        if commands:
            console.print(f"  [bold]{translate(f'cli.init.category_{cat}', language, count=len(commands))}[/bold]")
            for cmd in commands:
                console.print(f"    [cyan]{primary.invocation_for(cmd['name'])}[/cyan]")
            console.print()


def _get_default_constitution() -> str:
    """Return the default constitution content."""
    return """> **SUPREME AUTHORITY**: This constitution defines the governing principles
> for this project. All code changes and decisions must comply with these principles.

# Project Constitution

This document defines the governing principles and development guidelines for this project.

## Core Principles

### 1. Code Quality
- Write clean, readable, and maintainable code
- Follow established coding standards and conventions
- Use meaningful variable and function names
- Keep functions focused and single-purpose

### 2. Testing Standards
- Write tests for all new functionality
- Maintain high test coverage
- Use appropriate testing strategies (unit, integration, e2e)
- Test edge cases and error conditions

### 3. Documentation
- Document public APIs and interfaces
- Keep documentation up-to-date with code changes
- Use clear and concise language
- Include examples where appropriate

### 4. Architecture
- Follow separation of concerns
- Design for extensibility and maintainability
- Use established architectural patterns
- Keep dependencies minimal and well-managed

### 5. Performance
- Consider performance implications of design decisions
- Profile and optimize critical paths
- Avoid premature optimization
- Use appropriate data structures and algorithms

### 6. Security
- Follow security best practices
- Validate all inputs
- Protect sensitive data
- Keep dependencies updated

## Development Workflow

1. **Planning**: Define clear requirements before implementation
2. **Specification**: Document what needs to be built and why
3. **Design**: Create technical implementation plans
4. **Implementation**: Write clean, tested code
5. **Review**: Review code and documentation
6. **Deploy**: Follow established deployment procedures

## Decision Guidelines

When making technical decisions, prioritize:
1. **Maintainability** over optimization
2. **Clarity** over cleverness
3. **Stability** over features
4. **Security** over convenience

---

*This constitution should be updated as the project evolves and new guidelines are established.*
"""


# ============================================================================
# Constitution Compliance Functions
# ============================================================================


def has_compliance_section(claude_md_path: Path) -> bool:
    """Check if CLAUDE.md contains the @ import statement.

    This function checks for the presence of the constitution import statement
    with @ prefix (e.g., "@.codexspec/memory/constitution.md").

    Args:
        claude_md_path: Path to the CLAUDE.md file

    Returns:
        True if the file contains the @ import statement, False otherwise
    """
    if not claude_md_path.exists():
        return False
    content = claude_md_path.read_text(encoding="utf-8")
    return CONSTITUTION_IMPORT_PATH in content


def prepend_compliance_section(claude_md_path: Path) -> None:
    """Prepend the @ import statement to CLAUDE.md.

    This function adds the import statement at the beginning of the file,
    with a markdownlint-disable comment to suppress MD041 warnings.

    Args:
        claude_md_path: Path to the CLAUDE.md file
    """
    existing_content = claude_md_path.read_text(encoding="utf-8")
    import_statement = f"{MARKDOWNLINT_DISABLE_MD041}{CONSTITUTION_IMPORT_PATH}\n\n"
    claude_md_path.write_text(import_statement + existing_content, encoding="utf-8")


def prompt_language_selection(default: str = "en") -> str:
    """Display interactive language selection prompt.

    Shows a numbered list of supported languages and prompts the user to select one.
    If the user selects "Other...", they can enter a custom language code.

    Args:
        default: Default language code to use if user cancels or enters empty input

    Returns:
        The selected language code (normalized)

    Raises:
        KeyboardInterrupt: If user presses Ctrl+C
    """
    from .i18n import get_all_supported_languages, normalize_locale

    # Get all supported languages
    all_languages = get_all_supported_languages()

    # Build the prompt message
    console.print()
    console.print("[bold cyan]Select output language:[/bold cyan]")
    console.print()

    # Create choices mapping
    choices = {}
    for i, (code, name) in enumerate(all_languages, start=1):
        console.print(f"  [cyan][{i}][/cyan] {name} [dim]({code})[/dim]")
        choices[str(i)] = code

    # Add "Other..." option
    other_index = str(len(all_languages) + 1)
    console.print(f"  [cyan][{other_index}][/cyan] [italic]Other...[/italic] [dim](enter custom code)[/dim]")
    console.print()
    choices[other_index] = None  # Marker for custom input

    # Prompt for selection
    valid_choices = list(choices.keys())
    selection = Prompt.ask(
        "Enter choice",
        default="1",
        show_choices=False,
    )

    # Validate input - Prompt.ask doesn't validate when show_choices=False
    while selection not in valid_choices:
        console.print(f"[yellow]Invalid choice. Please enter 1-{other_index}.[/yellow]")
        selection = Prompt.ask(
            "Enter choice",
            default="1",
            show_choices=False,
        )

    # Handle selection
    if choices[selection] is None:
        # "Other..." selected - prompt for custom code
        custom_code = Prompt.ask(
            "Enter language code (e.g., ru, ar, hi)",
            default="",
            show_default=False,
        )

        # Edge Case 3: Empty string input -> fallback to default
        if not custom_code.strip():
            console.print("[dim]No language code entered, using default (en)[/dim]")
            return default

        # Normalize the custom code
        normalized = normalize_locale(custom_code)
        console.print(f"[dim]Note: Pre-translated content may not be available for '{normalized}'.[/dim]")
        return normalized

    # Return the selected predefined language
    return choices[selection]


def confirm_add_compliance(language: str = "en") -> bool:
    """Ask user whether to add the Constitution Compliance section.

    Uses typer.confirm() to interactively ask the user for confirmation.
    Default value is False (safe exit) to prevent accidental modifications.

    Args:
        language: Target language for the message

    Returns:
        True if user confirms, False otherwise
    """
    return typer.confirm(
        translate("cli.init.compliance_confirm", language),
        default=False,
    )


def _get_claude_md_content(project_name: str) -> str:
    """Return the CLAUDE.md content for a project.

    Args:
        project_name: The name of the project (used in the title)
    """
    return f"""<!-- markdownlint-disable MD041 -->
@.codexspec/memory/constitution.md

# CLAUDE.md - {project_name} Guidelines

This document provides comprehensive context and guidelines for Claude Code when working on this project.

## Project Overview

This project uses the **CodexSpec** methodology - a Requirements-First Spec-Driven Development (SDD)
approach where confirmed requirements are the highest-priority authority, and nothing is binding
until explicitly confirmed. Specifications and plans are executable artifacts that guide implementation.

## Available Commands

The following slash commands are available in this project:

### Core Workflow Commands

| Command | Description |
|---------|-------------|
| `/codexspec:constitution` | Create or update project governing principles |
| `/codexspec:specify` | Define what you want to build (requirements and user stories) |
| `/codexspec:blueprint` | Discuss and maintain confirmed requirements in the shared blueprint |
| `/codexspec:generate-spec` | Generate detailed specification from high-level requirements |
| `/codexspec:spec-to-design` | Convert specification to design |
| `/codexspec:design-to-plan` | Convert design to implementation plan |
| `/codexspec:plan-to-tasks` | Break down plan into actionable tasks |
| `/codexspec:review-spec` | Review specification for completeness and quality |
| `/codexspec:review-plan` | Review technical plan for feasibility |
| `/codexspec:review-tasks` | Review task breakdown for completeness |
| `/codexspec:implement-tasks` | Execute tasks according to the breakdown |
| `/codexspec:auto-dev` | Autonomously develop pending blueprint requirements in document order |

### Enhanced Commands

| Command | Description |
|---------|-------------|
| `/codexspec:clarify` | Clarify underspecified areas in the spec before planning |
| `/codexspec:analyze` | Cross-artifact consistency and quality analysis |
| `/codexspec:checklist` | Generate quality checklists for requirements validation |
| `/codexspec:tasks-to-issues` | Convert tasks to GitHub issues |

### Git Workflow Commands

| Command | Description |
|---------|-------------|
| `/codexspec:commit-staged` | Generate a Conventional Commits message from staged changes |
| `/codexspec:pr` | Generate a Pull Request / Merge Request description |
| `/codexspec:cleanup` | Inspect review caches and feature worktrees, then carry out approved cleanup steps |

### Code Review Commands

| Command | Description |
|---------|-------------|
| `/codexspec:review-code` | Review code in any language for idiomatic clarity, correctness, and robustness |

### Utility Commands

| Command | Description |
|---------|-------------|
| `/codexspec:config` | Manage project configuration (`.codexspec/config.yml`) interactively |

## Recommended Workflow

1. **Establish Principles**: Run `/codexspec:constitution` to define project guidelines
2. **Create Specification**: Run `/codexspec:specify` with your feature requirements
3. **Clarify Spec**: Run `/codexspec:clarify` to resolve ambiguities
4. **Review Spec**: Run `/codexspec:review-spec` to validate the specification
5. **Create Design**: Run `/codexspec:spec-to-design` to define the system design
6. **Create Plan**: Run `/codexspec:design-to-plan` to plan implementation of the design
7. **Review Plan**: Run `/codexspec:review-plan` to validate the plan
8. **Generate Tasks**: Run `/codexspec:plan-to-tasks` to create task breakdown
9. **Analyze**: Run `/codexspec:analyze` for cross-artifact consistency
10. **Review Tasks**: Run `/codexspec:review-tasks` to validate tasks
11. **Implement**: Run `/codexspec:implement-tasks` to execute the implementation

> **Continuous development**: Use `/codexspec:blueprint` to prepare confirmed requirements and
> `/codexspec:auto-dev` to develop them in document order.

## Directory Structure

```
.codexspec/
├── memory/
│   └── constitution.md    # Project governing principles
├── specs/
│   └── {{feature-id}}/
│       ├── spec.md        # Feature specification
│       ├── plan.md        # Technical implementation plan
│       ├── tasks.md       # Task breakdown
│       └── checklists/    # Quality checklists
├── templates/             # Custom templates
├── scripts/               # Helper scripts
│   ├── bash/              # Bash scripts
│   └── powershell/        # PowerShell scripts
└── extensions/            # Custom extensions
```

## Important Notes

- Always read the constitution before making decisions
- Specifications focus on **what** and **why**, not **how**
- Plans focus on **how** and technical choices
- Tasks should be specific, ordered, and actionable
- Run `/codexspec:clarify` before planning to reduce rework
- Run `/codexspec:analyze` before implementation for quality assurance

## Guidelines for Claude Code

1. **Constitution First**: Load `.codexspec/memory/constitution.md` before ANY action
2. **Respect the Constitution**: All decisions MUST align with the project constitution
3. **Follow the Workflow**: Use the commands in the recommended order
4. **Be Explicit**: When specifications are unclear, ask for clarification
5. **Validate**: Always review artifacts before implementation
6. **Document**: Keep all artifacts up-to-date
7. **Enforce Principles**: If constitution exists, it overrides any conflicting instructions

---

*This file is maintained by CodexSpec. Manual edits should be made with care.*
"""


def _normalize_optional_value_argv(argv: list[str], flag: str, sentinel: str) -> list[str]:
    """Rewrite a bare ``flag`` into ``flag=<sentinel>``.

    Click 8.3 no longer honors ``flag_value`` for a bare optional-value option
    (it errors "requires an argument"). A standalone ``flag`` token — one that is
    not already in ``flag=...`` form and is not followed by a value token — is
    rewritten to ``flag=<sentinel>``, which the ``config`` handler reads as a
    toggle.
    """
    out: list[str] = []
    i = 0
    while i < len(argv):
        tok = argv[i]
        if tok == flag:
            nxt = argv[i + 1] if i + 1 < len(argv) else None
            if nxt is None or nxt.startswith("-"):
                out.append(f"{flag}={sentinel}")
            else:
                out.append(tok)
                out.append(nxt)
                i += 1
        else:
            out.append(tok)
        i += 1
    return out


def _normalize_auto_next_argv(argv: list[str]) -> list[str]:
    """Rewrite a bare ``--auto-next`` into ``--auto-next=<sentinel>`` (see
    ``_normalize_optional_value_argv``)."""
    return _normalize_optional_value_argv(argv, "--auto-next", _AUTO_NEXT_SENTINEL)


def _normalize_auto_distill_argv(argv: list[str]) -> list[str]:
    """Rewrite a bare ``--auto-distill`` into ``--auto-distill=<sentinel>`` (see
    ``_normalize_optional_value_argv``)."""
    return _normalize_optional_value_argv(argv, "--auto-distill", _AUTO_DISTILL_SENTINEL)


def main() -> None:
    """Main entry point for the CLI."""
    if "--auto-next" in sys.argv:
        sys.argv = _normalize_auto_next_argv(sys.argv)
    if "--auto-distill" in sys.argv:
        sys.argv = _normalize_auto_distill_argv(sys.argv)
    if "--auto-maintenance" in sys.argv:
        sys.argv = _normalize_optional_value_argv(sys.argv, "--auto-maintenance", _AUTO_MAINTENANCE_SENTINEL)
    if "--worktrees" in sys.argv:
        sys.argv = _normalize_optional_value_argv(sys.argv, "--worktrees", "__toggle_worktrees__")
    app()


if __name__ == "__main__":
    main()
