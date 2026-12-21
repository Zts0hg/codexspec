"""Closed marketplace-source proof: real Git and adverse Actions evidence."""

import copy
import hashlib
import http.client
import io
import json
import shlex
import subprocess
import sys
import tomllib
from pathlib import Path
from unittest.mock import Mock, call

import pytest

from internal import ci_policy as policy
from tests.automation_test_support import git, make_repo
from tests.cleanup_git_seed import seed_factory
from tests.release_support import install_release_plugin

ROOT = Path(__file__).resolve().parents[1]


def commit(repo):
    git(repo, "add", "-A")
    git(repo, "commit", "-m", "test: fixture")
    return git(repo, "rev-parse", "HEAD").stdout.strip()


def make_release_repo(tmp_path):
    repo = make_repo(tmp_path / "repo")
    files = [
        "pyproject.toml",
        "src/codexspec/__init__.py",
        "src/codexspec/commit_runtime.py",
        "src/codexspec/cleanup_runtime.py",
        ".claude-plugin/marketplace.json",
        ".github/workflows/ci.yml",
    ]
    for directory in (
        "templates/commands",
        "templates/review-code",
        "scripts/bash",
        "scripts/powershell",
    ):
        files.extend(str(p.relative_to(ROOT)) for p in (ROOT / directory).rglob("*") if p.is_file())
    for name in files:
        target = repo / name
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes((ROOT / name).read_bytes())
    install_release_plugin(ROOT, repo)
    data = json.loads((repo / policy.MARKETPLACE).read_text())
    version = tomllib.loads((repo / "pyproject.toml").read_text(encoding="utf-8"))["project"]["version"]
    # A pointer-only update fixture uses the tagged menu on both sides.
    data["plugins"][0]["commands"] = _prospective_commands(repo)
    data["plugins"][0]["source"]["ref"] = "v0.7.0"
    data["plugins"][0]["version"] = "0.7.0"
    (repo / policy.MARKETPLACE).write_text(json.dumps(data))
    base = commit(repo)
    git(repo, "tag", "v" + version)
    data["plugins"][0]["source"]["ref"] = "v" + version
    data["plugins"][0]["version"] = version
    (repo / policy.MARKETPLACE).write_text(json.dumps(data))
    head = commit(repo)
    return repo, base, head, version


@pytest.fixture(scope="module")
def _release_seed(tmp_path_factory, isolated_git_config):
    def build(root, _patch):
        _, base, head, version = make_release_repo(root)
        return base, head, version

    return seed_factory(tmp_path_factory, isolated_git_config, build)


@pytest.fixture
def release_repo(tmp_path, _release_seed):
    seed, details = _release_seed()
    seed.restore(tmp_path.resolve())
    return tmp_path / "repo", *details


def test_release_fixture_keeps_tags_and_changes_private(release_repo, _release_seed, tmp_path_factory):
    repo, base, head, version = release_repo
    tag = "v" + version
    git(repo, "tag", "-d", tag)
    git(repo, "rm", "--", policy.MARKETPLACE)
    copy_root = tmp_path_factory.mktemp("second").resolve()
    seed, _ = _release_seed()
    seed.restore(copy_root)
    other = copy_root / "repo"
    assert git(other, "rev-parse", tag).stdout.strip() == base
    assert git(other, "rev-parse", "HEAD").stdout.strip() == head
    assert not git(other, "--no-optional-locks", "status", "--porcelain").stdout
    assert (other / policy.MARKETPLACE).is_file()
    assert not (repo / policy.MARKETPLACE).exists()
    assert not (repo / ".git/index").samefile(other / ".git/index")


def test_release_fixture_uses_product_outputs_even_before_self_bootstrap(tmp_path, monkeypatch):
    source, _, _, _ = make_release_repo(tmp_path)
    commands = source / ".claude/commands/codexspec"
    for name in ("cleanup.md", "cleanup-helper.py", "commit-staged-helper.py", "hooks/hooks.json"):
        (commands / name).write_bytes(b"stale")
    monkeypatch.setattr(sys.modules[__name__], "ROOT", source)
    target = tmp_path / "next"
    target.mkdir()
    repo, base, head, _ = make_release_repo(target)
    assert policy.validate_reference(repo, head, "Zts0hg/codexspec")["tag_commit"] == base
    command = repo / ".claude/commands/codexspec/cleanup.md"
    assert command.read_text(encoding="utf-8") == (repo / "templates/commands/cleanup.md").read_text(encoding="utf-8")
    assert (commands / "cleanup.md").read_bytes() == b"stale"


def evidence(sha):
    run = {
        "id": 123,
        "html_url": "https://github.com/Zts0hg/codexspec/actions/runs/123",
        "head_sha": sha,
        "head_branch": "main",
        "event": "push",
        "path": ".github/workflows/ci.yml",
        "status": "completed",
        "conclusion": "success",
        "repository": {"full_name": "Zts0hg/codexspec"},
        "head_repository": {"full_name": "Zts0hg/codexspec"},
    }
    # Freeze actual Actions shape independently of the production obligation map.
    jobs = json.loads((ROOT / "tests/fixtures/ci-full-success.json").read_text())["jobs"]
    return run, jobs


def client_for(run, jobs):
    def get(path):
        if "/jobs?" in path:
            return {"total_count": len(jobs), "jobs": jobs}
        return {"total_count": 1, "workflow_runs": [run]}

    return get


def runs_query(sha):
    return f"/repos/Zts0hg/codexspec/actions/workflows/ci.yml/runs?event=push&head_sha={sha}&page=1&per_page=100"


def assert_full_fallback(result, *, reason="unproved-inputs", error=None):
    assert result["mode"] == "full" and result["marketplace_changed"] and result["proof"] is None
    if error is None:
        assert result["reason"] == reason and "error" not in result
    else:
        assert result["reason"] == "evidence-error" and result["error"] == error.__name__


def assert_changed_scope(repo, base, head):
    """A mixed change must select the full suite before asking for run evidence."""
    api = Mock()
    result = policy.assess(repo, base, head, "Zts0hg/codexspec", api)
    api.assert_not_called()
    assert_full_fallback(result, reason="full-change-scope")


def test_review_objects_read_once_per_reference_check(release_repo, monkeypatch):
    repo, base, head, _ = release_repo
    objects = policy.Objects(repo)
    target = objects.inventory(base)
    resources = {
        oid
        for name, (_, _, oid) in target.items()
        if name.startswith(b"templates/review-code/") or name.endswith((b"review-context.sh", b"review-context.ps1"))
    }
    # Two paths, different executable modes, same object. Each path must still be checked.
    alias = b"templates/review-code/another-name.md"
    common = target[b"templates/review-code/common.md"][2]
    target[alias] = (b"100755", b"blob", common)
    inventory = objects.inventory
    monkeypatch.setattr(objects, "inventory", lambda commit: target if commit == base else inventory(commit))
    commands = Mock(wraps=objects.git)
    monkeypatch.setattr(objects, "git", commands)

    for _ in range(2):
        commands.reset_mock()
        assert policy.reference(objects, head, "Zts0hg/codexspec")["tag_commit"] == base
        reads = [c for c in commands.call_args_list if c.args[0] == "cat-file"]
        batches = [c for c in reads if c.args[1] == "--batch"]
        assert len(batches) == 1
        requested = batches[0].kwargs["data"].splitlines()
        assert common in requested and len(requested) == len(set(requested))
        direct = [c.args[2].encode() for c in reads if c.args[1] == "blob" and c.args[2].encode() in resources]
        assert set(requested + direct) == resources and len(requested + direct) == len(resources)

    target[alias] = (b"120000", b"blob", common)
    with pytest.raises(policy.PolicyError, match="Missing regular resource"):
        policy.reference(objects, head, "Zts0hg/codexspec")

    target[alias] = (b"100644", b"blob", b"0" * len(common))
    with pytest.raises(policy.PolicyError, match="Missing or unexpected review blob"):
        objects.verify_review_resources(target)


@pytest.mark.parametrize("invalid", [None, "abc", b"1" * 39, b"a" * 41, b"F" * 40, b"a" * 40 + b"\nb"])
def test_batch_rejects_invalid_ids_before_querying_git(invalid):
    target = {b"entry": (b"100644", b"blob", invalid)}
    with pytest.raises(policy.PolicyError, match="Invalid resource object ID"):
        policy.Objects.blob_id(target, "entry")


def batch_record(data, algorithm="sha1"):
    size = str(len(data)).encode()
    oid = hashlib.new(algorithm, b"blob " + size + b"\0" + data).hexdigest().encode()
    return oid, oid + b" blob " + size + b"\n" + data + b"\n"


@pytest.mark.parametrize("algorithm", ["sha1", "sha256"])
def test_batch_checks_empty_and_binary_blobs_in_bounded_reads(algorithm):
    class BoundedReads(io.BytesIO):
        def read(self, size=-1):
            assert 0 <= size <= 65536
            return super().read(size)

    a, first = batch_record(b"", algorithm)
    b, second = batch_record(b"x\n\x00y" * 65536, algorithm)
    policy.verify_blob_batch(BoundedReads(first + second), [a, b])


@pytest.mark.parametrize(
    "defect",
    [
        "empty",
        "missing",
        "wrong-id",
        "wrong-type",
        "negative",
        "non-numeric",
        "non-canonical",
        "oversized",
        "truncated",
        "separator",
        "extra",
        "changed",
        "order",
        "short-batch",
        "trailing",
    ],
)
def test_batch_rejects_incomplete_or_unrelated_data(defect):
    first, record = batch_record(b"abc")
    second, last = batch_record(b"\n\0")
    payload = {
        "empty": b"",
        "missing": first + b" missing\n" + last,
        "wrong-id": record.replace(first, second) + last,
        "wrong-type": record.replace(b" blob ", b" tree ") + last,
        "negative": record.replace(b" 3\n", b" -1\n") + last,
        "non-numeric": record.replace(b" 3\n", b" x\n") + last,
        "non-canonical": record.replace(b" 3\n", b" 03\n") + last,
        "oversized": record.replace(b" 3\n", b" " + b"9" * 512 + b"\n") + last,
        "truncated": record[:-2],
        "separator": record[:-1] + b"X" + last,
        "extra": record + b"\n" + last,
        "changed": record.replace(b"abc", b"xyz") + last,
        "order": last + record,
        "short-batch": record,
        "trailing": record + last + b"extra",
    }[defect]
    with pytest.raises(policy.PolicyError):
        policy.verify_blob_batch(io.BytesIO(payload), [first, second])


@pytest.mark.parametrize("fault", ["unavailable", "truncated"])
def test_batch_failure_blocks_reference_and_prevents_reuse(release_repo, monkeypatch, fault):
    repo, base, head, _ = release_repo
    original = policy.Objects.git
    batches = []

    def fail_batch(self, *args, **kwargs):
        if args == ("cat-file", "--batch"):
            batches.append(args)
            if fault == "unavailable":
                raise subprocess.CalledProcessError(1, args)
            kwargs["output"].write(b"incomplete")
            return b""
        return original(self, *args, **kwargs)

    monkeypatch.setattr(policy.Objects, "git", fail_batch)
    api = Mock(wraps=client_for(*evidence(base)))
    result = policy.assess(repo, base, head, "Zts0hg/codexspec", api)
    api.assert_not_called()
    assert_full_fallback(result, error=subprocess.CalledProcessError if fault == "unavailable" else policy.PolicyError)
    with pytest.raises(policy.PolicyError, match="Reference contract failed"):
        policy.validate_reference(repo, head, "Zts0hg/codexspec")
    assert len(batches) == 2


@pytest.mark.parametrize(
    ("index", "message"),
    [
        (b"no indexed rows", "Review resource index is empty"),
        (b"| Rules | absent.md |\n", r"Missing regular resource: templates/review-code/absent\.md"),
    ],
)
def test_batch_rejects_invalid_index_before_reading_other_blobs(tmp_path, monkeypatch, index, message):
    objects = policy.Objects(tmp_path)
    oid, _ = batch_record(index)
    target = {
        name: (b"100644", b"blob", b"f" * 40)
        for name in (
            b"templates/review-code/common.md",
            b"templates/review-code/change-review.md",
            b"scripts/bash/review-context.sh",
            b"scripts/powershell/review-context.ps1",
        )
    }
    target[b"templates/review-code/index.md"] = (b"100644", b"blob", oid)
    commands = Mock(return_value=index)
    monkeypatch.setattr(objects, "git", commands)
    with pytest.raises(policy.PolicyError, match=message):
        objects.verify_review_resources(target)
    commands.assert_called_once_with("cat-file", "blob", oid.decode())


def test_closed_pointer_update_records_full_source_proof(release_repo):
    repo, base, head, version = release_repo
    run, jobs = evidence(base)
    result = policy.assess(repo, base, head, "Zts0hg/codexspec", client_for(run, jobs))
    assert result["mode"] == "marketplace"
    assert result["proof"]["run_id"] == 123
    assert result["tag_commit"] == base
    assert result["tag"] == "v" + version
    assert policy.validate_reference(repo, head, "Zts0hg/codexspec")["tag_commit"] == base


@pytest.mark.parametrize(
    "path,content",
    [
        ("src/code.py", "changed"),
        ("uv.lock", "changed"),
        (".github/workflows/ci.yml", "changed"),
        ("README.md", "changed"),
    ],
)
def test_mixed_changes_cannot_reuse(release_repo, path, content):
    repo, base, head, _ = release_repo
    target = repo / path
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(content)
    head = commit(repo)
    assert_changed_scope(repo, base, head)


@pytest.mark.parametrize(
    "field,value",
    [
        ("head_sha", "0" * 40),
        ("event", "pull_request"),
        ("head_branch", "feature"),
        ("path", ".github/workflows/other.yml"),
        ("conclusion", "failure"),
        ("status", "in_progress"),
        ("repository", {"full_name": "evil/repo"}),
        ("head_repository", {"full_name": "evil/repo"}),
    ],
)
def test_untrusted_run_falls_back(release_repo, field, value):
    repo, base, head, _ = release_repo
    run, jobs = evidence(base)
    run[field] = value
    api = Mock(wraps=client_for(run, jobs))
    result = policy.assess(repo, base, head, "Zts0hg/codexspec", api)
    api.assert_called_once_with(runs_query(base))
    assert_full_fallback(result)


@pytest.mark.parametrize(
    "defect",
    [
        "missing-job",
        "failed-job",
        "cancelled-job",
        "skipped-test",
        "missing-native",
        "missing-native-312",
        "skipped-build",
        "duplicate-job",
        "malformed",
    ],
)
def test_incomplete_full_evidence_falls_back(release_repo, defect):
    repo, base, head, _ = release_repo
    run, jobs = evidence(base)
    if defect == "missing-job":
        jobs.pop()
    elif defect == "duplicate-job":
        jobs.append(copy.deepcopy(jobs[0]))
    elif defect == "failed-job":
        jobs[0]["conclusion"] = "failure"
    elif defect == "cancelled-job":
        jobs[0]["conclusion"] = "cancelled"
    elif defect == "malformed":
        jobs[0]["steps"] = None
    else:
        wanted = {
            "skipped-test": "Run tests with coverage",
            "missing-native": "Verify native Windows junction protection",
            "missing-native-312": "Verify native Windows junction protection",
            "skipped-build": "Build package",
        }[defect]
        candidates = jobs
        if defect.startswith("missing-native"):
            version = "3.12" if defect.endswith("312") else "3.11"
            candidates = [job for job in jobs if job["name"] == f"Test (Python {version}, windows-latest)"]
        step = next(step for job in candidates for step in job["steps"] if step["name"] == wanted)
        assert step["status"] == "completed" and step["conclusion"] == "success"
        step["conclusion"] = "skipped"
    api = Mock(wraps=client_for(run, jobs))
    result = policy.assess(repo, base, head, "Zts0hg/codexspec", api)
    assert api.call_args_list == [
        call(runs_query(base)),
        call("/repos/Zts0hg/codexspec/actions/runs/123/jobs?filter=latest&page=1&per_page=100"),
    ]
    assert_full_fallback(result, error=TypeError if defect == "malformed" else None)


@pytest.mark.parametrize(
    "payload", ['{"plugins": [], "plugins": []}', '{"plugins": NaN}', '{"plugins": 1e999}', "{", '{"plugins": []}']
)
def test_bad_marketplace_blocks_reference(release_repo, payload):
    repo, base, _, _ = release_repo
    (repo / policy.MARKETPLACE).write_text(payload)
    head = commit(repo)
    with pytest.raises(policy.PolicyError):
        policy.validate_reference(repo, head, "Zts0hg/codexspec")
    result = policy.assess(repo, base, head, "Zts0hg/codexspec", lambda _: None)
    assert_full_fallback(result, error=json.JSONDecodeError if payload == "{" else policy.PolicyError)


@pytest.mark.parametrize("defect", ["command", "hook", "helper", "resource", "version", "repo", "ref", "tag-moved"])
def test_reference_contract_rejects_invalid_target(release_repo, defect):
    repo, base, head, version = release_repo
    if defect == "tag-moved":
        git(repo, "tag", "-f", "v" + version, head)
    else:
        data = json.loads((repo / policy.MARKETPLACE).read_text())
        entry = data["plugins"][0]
        if defect == "command":
            entry["commands"].append("./.claude/commands/codexspec/release.md")
        elif defect == "repo":
            entry["source"]["repo"] = "evil/repo"
        elif defect == "ref":
            entry["source"]["ref"] = "main"
        elif defect == "version":
            entry["version"] = "999.0.0"
        else:
            path = {
                "hook": ".claude/commands/codexspec/hooks/hooks.json",
                "helper": ".claude/commands/codexspec/commit-staged-helper.py",
                "resource": "templates/review-code/index.md",
            }[defect]
            git(repo, "rm", path)
            broken = commit(repo)
            git(repo, "tag", "-f", "v" + version, broken)
        (repo / policy.MARKETPLACE).write_text(json.dumps(data))
        head = (
            commit(repo)
            if defect in {"command", "repo", "ref", "version"}
            else git(repo, "rev-parse", "HEAD").stdout.strip()
        )
    with pytest.raises(policy.PolicyError):
        policy.validate_reference(repo, head, "Zts0hg/codexspec")


@pytest.mark.parametrize("error", [OSError, http.client.IncompleteRead, RuntimeError])
def test_api_unavailable_is_full_not_pass(release_repo, error):
    repo, base, head, _ = release_repo

    unavailable = Mock(side_effect=error(b"API unavailable"))
    result = policy.assess(repo, base, head, "Zts0hg/codexspec", unavailable)
    unavailable.assert_called_once_with(runs_query(base))
    assert_full_fallback(result, error=error)


def test_pagination_must_complete():
    calls = []

    def pages(path):
        calls.append(path)
        return {"total_count": 101, "jobs": [{}] * (100 if "page=1&" in path else 1)}

    assert len(policy.pages(pages, "/jobs", "jobs")) == 101
    assert len(calls) == 2
    with pytest.raises(policy.PolicyError):
        policy.pages(lambda _: {"total_count": 2, "jobs": []}, "/jobs", "jobs")


@pytest.mark.parametrize("mode", ["full", "marketplace"])
def test_aggregate_gate_accepts_only_complete_expected_profile(mode):
    results = {
        "assess": {"result": "success", "outputs": {"mode": mode, "marketplace_changed": "true"}},
        "reference": {"result": "success"},
        **{name: {"result": "success" if mode == "full" else "skipped"} for name in ("lint", "test", "build")},
        "marketplace": {"result": "success" if mode == "marketplace" else "skipped"},
    }
    if mode == "marketplace":
        results["assess"]["outputs"]["tag_commit"] = "a" * 40
        results["reference"]["outputs"] = {"tag_commit": "a" * 40}
    policy.verify_gate(results)
    for job in results:
        for outcome in ("failure", "cancelled", "skipped"):
            if outcome == results[job]["result"]:
                continue
            broken = copy.deepcopy(results)
            broken[job]["result"] = outcome
            with pytest.raises(policy.PolicyError):
                policy.verify_gate(broken)
    for mode in ("", "unknown"):
        results["assess"]["outputs"]["mode"] = mode
        with pytest.raises(policy.PolicyError):
            policy.verify_gate(results)


def test_workflow_retains_platform_native_and_archive_obligations():
    import yaml

    data = yaml.safe_load((ROOT / ".github/workflows/ci.yml").read_text())
    jobs = data["jobs"]
    assert "assess" in jobs and "gate" in jobs and "reference" in jobs and "marketplace" in jobs
    assert jobs["test"]["strategy"]["matrix"] == {
        "os": ["ubuntu-latest", "macos-latest", "windows-latest"],
        "python-version": ["3.11", "3.12"],
    }
    steps = {step["name"]: step for step in jobs["test"]["steps"]}
    assert "-n 2" in steps["Run tests with coverage"]["run"]
    assert "--junitxml=" in steps["Run tests with coverage"]["run"]
    assert "--cov=codexspec" in steps["Run tests with coverage"]["run"]
    assert "cases.Count -ne 3" in steps["Verify native Windows junction protection"]["run"]
    assert "unsuccessful.Count -ne 0" in steps["Verify native Windows junction protection"]["run"]
    assert any(step.get("env", {}).get("CODEXSPEC_DIST_DIR") == "dist" for step in jobs["build"]["steps"])
    assert "pre-commit run --all-files" in next(
        s["run"] for s in jobs["lint"]["steps"] if s["name"] == "Run pre-commit"
    )
    assert jobs["gate"]["if"] == "always()"
    assert set(jobs["gate"]["needs"]) == {"assess", "reference", "lint", "test", "build", "marketplace"}
    assert data["concurrency"]["cancel-in-progress"] == "${{ github.event_name == 'pull_request' }}"
    triggers = data.get("on", data.get(True))
    for event in ("push", "pull_request"):
        assert {
            "internal/ci_policy.py",
            "internal/pre_push.py",
            ".codexspec/scripts/**",
            ".codexspec/review-code/**",
            ".codexspec/installation.json",
            "uv.lock",
        } <= set(triggers[event]["paths"])


@pytest.mark.parametrize("defect", ["source", "mode", "other-field", "json-type", "unmerged", "tag-race"])
def test_equivalence_requires_all_inputs_and_stable_ancestor(release_repo, defect, monkeypatch):
    repo, base, head, version = release_repo
    run, jobs = evidence(base)
    get = client_for(run, jobs)
    if defect in {"source", "mode"}:
        git(repo, "reset", "--hard", base)
        if defect == "source":
            (repo / "README.md").write_text("unverified change")
        else:
            git(repo, "update-index", "--chmod=+x", "README.md")
        # Base already contains an unverified change, so the final diff alone is insufficient.
        if defect == "mode":
            git(repo, "commit", "-m", "test: executable mode")
            base = git(repo, "rev-parse", "HEAD").stdout.strip()
            git(repo, "config", "core.filemode", "false")
        else:
            base = commit(repo)
        data = json.loads((repo / policy.MARKETPLACE).read_text())
        data["plugins"][0]["version"] = version
        data["plugins"][0]["source"]["ref"] = "v" + version
        (repo / policy.MARKETPLACE).write_text(json.dumps(data))
        head = commit(repo)
        assert git(repo, "diff", "--name-only", base, head).stdout.splitlines() == [policy.MARKETPLACE]
    elif defect in {"other-field", "json-type"}:
        if defect == "json-type":
            git(repo, "reset", "--hard", base)
            data = json.loads((repo / policy.MARKETPLACE).read_text())
            data["number"] = 1
            (repo / policy.MARKETPLACE).write_text(json.dumps(data))
            base = commit(repo)
        data = json.loads((repo / policy.MARKETPLACE).read_text())
        data["plugins"][0]["version"] = version
        data["plugins"][0]["source"]["ref"] = "v" + version
        if defect == "other-field":
            data["owner"]["name"] = "changed"
        else:
            data["number"] = True
        (repo / policy.MARKETPLACE).write_text(json.dumps(data))
        head = commit(repo)
    elif defect == "unmerged":
        git(repo, "checkout", "--detach", base)
        (repo / "README.md").write_text("other history")
        other = commit(repo)
        git(repo, "tag", "-f", "v" + version, other)
        git(repo, "checkout", "main")
        with pytest.raises(policy.PolicyError):
            policy.validate_reference(repo, head, "Zts0hg/codexspec")
    else:
        original = get

        def get(path):
            git(repo, "tag", "-f", "v" + version, head)
            return original(path)

    lookup = Mock(wraps=policy.reference)
    monkeypatch.setattr(policy, "reference", lookup)
    api = Mock(wraps=get)
    result = policy.assess(repo, base, head, "Zts0hg/codexspec", api)
    if defect == "tag-race":
        assert api.call_args_list == [
            call(runs_query(base)),
            call("/repos/Zts0hg/codexspec/actions/runs/123/jobs?filter=latest&page=1&per_page=100"),
        ]
        assert lookup.call_count == 2
        assert_full_fallback(result, error=policy.PolicyError)
    else:
        api.assert_not_called()
        if defect in {"other-field", "json-type"}:
            lookup.assert_not_called()
        else:
            lookup.assert_called_once()
        assert_full_fallback(result, error=subprocess.CalledProcessError if defect == "unmerged" else None)


def test_full_reference_checks_immutable_tag_not_unreleased_resources(release_repo):
    repo, base, head, _ = release_repo
    (repo / "templates/review-code/future.md").write_text("unreleased resource")
    head = commit(repo)
    assert policy.validate_reference(repo, head, "Zts0hg/codexspec")["tag_commit"] == base
    assert_changed_scope(repo, base, head)


@pytest.mark.parametrize(
    "name",
    [
        "Lint (Pre-commit)",
        "Build Package",
        "Test (Python 3.11, ubuntu-latest)",
        "Test (Python 3.12, ubuntu-latest)",
        "Test (Python 3.11, macos-latest)",
        "Test (Python 3.12, macos-latest)",
        "Test (Python 3.11, windows-latest)",
        "Test (Python 3.12, windows-latest)",
    ],
)
def test_each_existing_full_job_is_mandatory(name):
    sha = "a" * 40
    run, jobs = evidence(sha)
    assert len([job for job in jobs if job["name"] == name]) == 1
    jobs = [job for job in jobs if job["name"] != name]
    assert policy.full_proof(client_for(run, jobs), "Zts0hg/codexspec", sha) is None


def test_decimal_precision_change_outside_ref_never_reuses(release_repo):
    repo, tag_source, _, version = release_repo
    git(repo, "reset", "--hard", tag_source)
    data = json.loads((repo / policy.MARKETPLACE).read_text())
    data["extra"] = "NUMBER_PLACEHOLDER"
    raw = json.dumps(data).replace('"NUMBER_PLACEHOLDER"', "1.0000000000000001")
    (repo / policy.MARKETPLACE).write_text(raw)
    base = commit(repo)
    data["plugins"][0]["source"]["ref"] = "v" + version
    data["plugins"][0]["version"] = version
    data["extra"] = 1.0
    (repo / policy.MARKETPLACE).write_text(json.dumps(data))
    head = commit(repo)
    api = Mock()
    result = policy.assess(repo, base, head, "Zts0hg/codexspec", api)
    api.assert_not_called()
    assert_full_fallback(result, reason="unsupported-metadata-number")


@pytest.mark.parametrize(
    "defect",
    [
        "missing-inner",
        "empty-inner",
        "wrong-inner-type",
        "nonexistent-command",
        "no-guidance-args",
        "no-op-alias",
        "restricted-matcher",
        "missing-guidance",
        "extra-shell-command",
    ],
)
def test_bad_tag_hook_blocks_full_fallback(release_repo, defect):
    repo, base, _, version = release_repo
    git(repo, "checkout", "--detach", base)
    hook_path = repo / ".claude/commands/codexspec/hooks/hooks.json"
    original = hook_path.read_bytes()
    data = json.loads(original)
    event = data["hooks"]["SessionStart"][0]
    handler = event["hooks"][0]
    if defect == "missing-inner":
        event.pop("hooks")
    elif defect == "empty-inner":
        event["hooks"] = []
    elif defect == "wrong-inner-type":
        handler["type"] = "prompt"
    elif defect == "nonexistent-command":
        handler["command"] = "codexspec-nonexistent-startup-command"
    elif defect == "no-guidance-args":
        handler["args"] = ["--version"]
    elif defect == "no-op-alias":
        handler["args"][1] = "alias.codexspec-commit-guidance=!true"
    elif defect == "restricted-matcher":
        event["matcher"] = "startup"
    elif defect == "missing-guidance":
        handler["args"][1] = "alias.codexspec-commit-guidance=!printf '%s\\n' " + shlex.quote("missing guidance")
    elif defect == "extra-shell-command":
        handler["args"][1] += " ; exit 0"
    hook_path.write_text(json.dumps(data))
    broken = commit(repo)
    git(repo, "tag", "-f", "v" + version, broken)
    # Full current-source verification sees the restored handler, not this tag.
    hook_path.write_bytes(original)
    marketplace = repo / policy.MARKETPLACE
    entry = json.loads(marketplace.read_text())
    entry["plugins"][0]["version"] = version
    entry["plugins"][0]["source"]["ref"] = "v" + version
    marketplace.write_text(json.dumps(entry))
    head = commit(repo)
    assert_changed_scope(repo, broken, head)
    with pytest.raises(policy.PolicyError, match="hook"):
        policy.validate_reference(repo, head, "Zts0hg/codexspec")


def test_valid_tag_hook_does_not_depend_on_current_hook(release_repo):
    repo, base, _, _ = release_repo
    (repo / ".claude/commands/codexspec/hooks/hooks.json").write_text('{"hooks":{}}')
    head = commit(repo)
    # The current source is separately checked by full CI. Tag validation must
    # retain the released tag's own contract rather than compare current bytes.
    assert policy.validate_reference(repo, head, "Zts0hg/codexspec")["tag_commit"] == base


def test_version_preparation_keeps_previous_marketplace_pointer(tmp_path, monkeypatch):
    source, _, _, _ = make_release_repo(tmp_path)
    run, jobs = evidence("pending")
    project = source / "pyproject.toml"
    current = tomllib.loads(project.read_text(encoding="utf-8"))["project"]["version"]
    major, minor, patch = current.split(".")
    prepared = f"{major}.{minor}.{int(patch) + 1}"
    for path, prefix in ((project, "version"), (source / "src/codexspec/__init__.py", "__version__")):
        text = path.read_text(encoding="utf-8")
        old = f'{prefix} = "{current}"'
        assert text.count(old) == 1
        path.write_text(text.replace(old, f'{prefix} = "{prepared}"'), encoding="utf-8", newline="\n")
    # Release ordering deliberately keeps the published pointer unchanged while
    # the next version is prepared and its source is verified before publication.
    assert json.loads((source / policy.MARKETPLACE).read_text(encoding="utf-8"))["plugins"][0]["version"] != prepared
    monkeypatch.setattr(sys.modules[__name__], "ROOT", source)
    next_root = tmp_path / "version-preparation"
    next_root.mkdir()
    repo, base, head, _ = make_release_repo(next_root)
    run["head_sha"] = base
    result = policy.assess(repo, base, head, "Zts0hg/codexspec", client_for(run, jobs))
    assert result["mode"] == "marketplace"
    assert result["tag"] == "v" + prepared


@pytest.mark.parametrize(
    "defect", ["later-assignment", "docstring", "syntax-error", "definition", "import-alias", "exception-name"]
)
def test_bad_tag_cli_version_blocks_full_fallback(release_repo, defect):
    repo, base, _, version = release_repo
    git(repo, "checkout", "--detach", base)
    cli = repo / "src/codexspec/__init__.py"
    original = cli.read_text(encoding="utf-8")
    declaration = f'__version__ = "{version}"'
    if defect == "later-assignment":
        broken_source = original + '\n__version__ = "9.9.9"\n'
    elif defect == "docstring":
        broken_source = original.replace(declaration, '\n"""\n' + declaration + '\n"""\n')
    elif defect == "definition":
        broken_source = original + "\ndef __version__():\n    pass\n"
    elif defect == "import-alias":
        broken_source = original + "\nfrom enum import Enum as __version__\n"
    elif defect == "exception-name":
        broken_source = original + "\ntry:\n    raise ValueError()\nexcept ValueError as __version__:\n    pass\n"
    else:
        broken_source = original + "\ndef invalid(:\n"
    cli.write_text(broken_source, encoding="utf-8")
    broken = commit(repo)
    git(repo, "tag", "-f", "v" + version, broken)
    cli.write_text(original, encoding="utf-8")
    marketplace = repo / policy.MARKETPLACE
    data = json.loads(marketplace.read_text(encoding="utf-8"))
    data["plugins"][0]["version"] = version
    data["plugins"][0]["source"]["ref"] = "v" + version
    marketplace.write_text(json.dumps(data), encoding="utf-8")
    head = commit(repo)
    assert_changed_scope(repo, broken, head)
    with pytest.raises(policy.PolicyError, match="CLI version"):
        policy.validate_reference(repo, head, "Zts0hg/codexspec")


def test_tag_cli_version_is_independent_of_current_source(release_repo):
    repo, base, _, version = release_repo
    cli = repo / "src/codexspec/__init__.py"
    cli.write_text(
        cli.read_text(encoding="utf-8").replace(f'__version__ = "{version}"', '__version__ = "9.9.9"'), encoding="utf-8"
    )
    head = commit(repo)
    assert policy.validate_reference(repo, head, "Zts0hg/codexspec")["tag_commit"] == base


def _source_bound_results(commit_id):
    return {
        "assess": {
            "result": "success",
            "outputs": {"mode": "marketplace", "marketplace_changed": "true", "tag_commit": commit_id},
        },
        "reference": {"result": "success", "outputs": {"tag_commit": commit_id}},
        "marketplace": {"result": "success"},
        **{name: {"result": "skipped"} for name in ("lint", "test", "build")},
    }


@pytest.mark.parametrize(
    "defect", ["missing-proof", "missing-reference", "different", "short", "uppercase", "wrong-type"]
)
def test_source_binding_rejects_unbound_reference(defect):
    results = _source_bound_results("a" * 40)
    if defect == "missing-proof":
        results["assess"]["outputs"].pop("tag_commit")
    elif defect == "missing-reference":
        results["reference"].pop("outputs")
    elif defect == "different":
        results["reference"]["outputs"]["tag_commit"] = "b" * 40
    elif defect == "short":
        results["assess"]["outputs"]["tag_commit"] = "a" * 39
    elif defect == "uppercase":
        results["assess"]["outputs"]["tag_commit"] = "A" * 40
        results["reference"]["outputs"]["tag_commit"] = "A" * 40
    else:
        results["reference"]["outputs"] = None
    with pytest.raises(policy.PolicyError, match="source"):
        policy.verify_gate(results)


@pytest.mark.parametrize("length", [40, 64])
def test_source_binding_accepts_identical_object_ids(length):
    policy.verify_gate(_source_bound_results("a" * length))


def test_source_binding_rejects_tag_moved_between_jobs(release_repo):
    repo, base, _, version = release_repo
    git(repo, "checkout", "--detach", base)
    source = repo / "src/codexspec/commit_runtime.py"
    helper = repo / ".claude/commands/codexspec/commit-staged-helper.py"
    original = source.read_bytes()
    needle = b"if path.resolve() != path.absolute():"
    assert original.count(needle) == 1
    altered = original.replace(needle, b"if False:  # controlled source without directory redirect denial")
    source.write_bytes(altered)
    helper.write_bytes(altered)
    unproved = commit(repo)
    source.write_bytes(original)
    helper.write_bytes(original)
    proved = commit(repo)
    git(repo, "tag", "-f", "v" + version, proved)
    metadata = repo / policy.MARKETPLACE
    data = json.loads(metadata.read_text())
    data["plugins"][0]["source"]["ref"] = "v" + version
    data["plugins"][0]["version"] = version
    metadata.write_text(json.dumps(data))
    head = commit(repo)
    run, jobs = evidence(proved)
    decision = policy.assess(repo, proved, head, "Zts0hg/codexspec", client_for(run, jobs))
    assert decision["mode"] == "marketplace" and decision["tag_commit"] == proved
    git(repo, "tag", "-f", "v" + version, unproved)
    actual = policy.validate_reference(repo, head, "Zts0hg/codexspec")
    assert actual["tag_commit"] == unproved != proved
    results = _source_bound_results(proved)
    results["reference"]["outputs"]["tag_commit"] = actual["tag_commit"]
    with pytest.raises(policy.PolicyError, match="source"):
        policy.verify_gate(results)


def test_source_binding_reference_cli_exports_validated_commit(release_repo, tmp_path, monkeypatch, capsys):
    repo, base, head, _ = release_repo
    output = tmp_path / "reference-output"
    monkeypatch.setenv("GITHUB_OUTPUT", str(output))
    assert policy.main(["reference", "--root", str(repo), "--head", head, "--repository", "Zts0hg/codexspec"]) == 0
    assert json.loads(capsys.readouterr().out)["tag_commit"] == base
    assert output.read_text().splitlines() == ["tag_commit=" + base]


@pytest.mark.parametrize("mode", ["full", "marketplace"])
def test_source_binding_assessment_cli_exports_proof_commit(tmp_path, monkeypatch, mode):
    output = tmp_path / "assessment-output"
    source = "a" * 40
    decision = {"mode": mode, "marketplace_changed": True, "reason": "test-control"}
    if mode == "marketplace":
        decision["tag_commit"] = source
    monkeypatch.setattr(policy, "assess", lambda *args, **kwargs: decision)
    monkeypatch.setenv("GITHUB_OUTPUT", str(output))
    assert policy.main(["assess", "--base", source, "--head", "b" * 40, "--repository", "Zts0hg/codexspec"]) == 0
    assert "tag_commit=" + (source if mode == "marketplace" else "") in output.read_text().splitlines()


def test_source_binding_workflow_propagates_both_commits():
    import yaml

    jobs = yaml.safe_load((ROOT / ".github/workflows/ci.yml").read_text())["jobs"]
    assert jobs["assess"]["outputs"]["tag_commit"] == "${{ steps.policy.outputs.tag_commit }}"
    assert jobs["reference"]["outputs"]["tag_commit"] == "${{ steps.reference.outputs.tag_commit }}"
    step = next(s for s in jobs["reference"]["steps"] if s["name"] == "Verify tag and exposed resources")
    assert step["id"] == "reference"
    assert {"assess", "reference"} <= set(jobs["gate"]["needs"])


@pytest.mark.parametrize(
    "resource,suffix",
    [("helper", b"\ndef broken(:\n"), ("helper", b"\nreturn 1\n"), ("cli", b"\nreturn 1\n")],
)
def test_tagged_python_format_blocks_full_fallback(release_repo, resource, suffix):
    repo, base, _, version = release_repo
    git(repo, "checkout", "--detach", base)
    names = (
        ["src/codexspec/commit_runtime.py", ".claude/commands/codexspec/commit-staged-helper.py"]
        if resource == "helper"
        else ["src/codexspec/__init__.py"]
    )
    originals = {name: (repo / name).read_bytes() for name in names}
    for name, content in originals.items():
        (repo / name).write_bytes(content + suffix)
    broken = commit(repo)
    git(repo, "tag", "-f", "v" + version, broken)
    for name, content in originals.items():
        (repo / name).write_bytes(content)
    metadata = repo / policy.MARKETPLACE
    data = json.loads(metadata.read_text())
    data["plugins"][0]["source"]["ref"] = "v" + version
    data["plugins"][0]["version"] = version
    metadata.write_text(json.dumps(data))
    head = commit(repo)
    assert_changed_scope(repo, broken, head)
    with pytest.raises(policy.PolicyError, match="Python|CLI version"):
        policy.validate_reference(repo, head, "Zts0hg/codexspec")


def test_tagged_python_format_check_does_not_execute_code(release_repo, tmp_path):
    repo, base, _, version = release_repo
    git(repo, "checkout", "--detach", base)
    sentinel = tmp_path / "tag-owned-code-executed"
    names = ["src/codexspec/commit_runtime.py", ".claude/commands/codexspec/commit-staged-helper.py"]
    originals = {name: (repo / name).read_bytes() for name in names}
    payload = ("\nfrom pathlib import Path\nPath(" + repr(str(sentinel)) + ").write_text('executed')\n").encode()
    for name, content in originals.items():
        (repo / name).write_bytes(content + payload)
    tagged = commit(repo)
    git(repo, "tag", "-f", "v" + version, tagged)
    for name, content in originals.items():
        (repo / name).write_bytes(content)
    metadata = repo / policy.MARKETPLACE
    data = json.loads(metadata.read_text())
    data["plugins"][0]["source"]["ref"] = "v" + version
    data["plugins"][0]["version"] = version
    metadata.write_text(json.dumps(data))
    head = commit(repo)
    assert policy.validate_reference(repo, head, "Zts0hg/codexspec")["tag_commit"] == tagged
    assert not sentinel.exists()


def _prospective_commands(repo):
    names = {p.name for p in (repo / "templates/commands").glob("*.md")}
    return [
        "./.claude/commands/codexspec/" + name
        for name in sorted(names | {"review-python-code.md", "review-react-code.md"})
    ]


def test_s16a_previous_tag_and_current_bundle_do_not_share_a_menu(tmp_path):
    from internal.release import ReleaseError, check_marketplace

    repo, base, head, version = make_release_repo(tmp_path)
    git(repo, "checkout", "--detach", base)
    for name in (
        "templates/commands/cleanup.md",
        ".claude/commands/codexspec/cleanup.md",
        "src/codexspec/cleanup_runtime.py",
        ".claude/commands/codexspec/cleanup-helper.py",
    ):
        git(repo, "rm", name)
    previous = commit(repo)
    git(repo, "tag", "-f", "v" + version, previous)
    git(repo, "checkout", head, "--", "templates", ".claude", "src", policy.MARKETPLACE)
    marketplace = repo / policy.MARKETPLACE
    current = json.loads(marketplace.read_bytes())
    previous_entry = copy.deepcopy(current)
    previous_entry["plugins"][0]["commands"].remove("./.claude/commands/codexspec/cleanup.md")
    marketplace.write_text(json.dumps(previous_entry))
    ahead = commit(repo)
    check_marketplace(repo)
    assert policy.validate_reference(repo, ahead, "Zts0hg/codexspec")["tag_commit"] == previous
    marketplace.write_text(json.dumps(current))
    with pytest.raises(ReleaseError):
        check_marketplace(repo)
    invalid = commit(repo)
    with pytest.raises(policy.PolicyError):
        policy.validate_reference(repo, invalid, "Zts0hg/codexspec")


@pytest.mark.parametrize("defect", ["missing", "stale", "syntax"])
def test_s16b_broken_cleanup_helper_cannot_ship_or_be_selected(release_repo, defect):
    from internal.release import ReleaseError, check_marketplace

    repo, base, head, version = release_repo
    path = ".claude/commands/codexspec/cleanup-helper.py"
    if defect == "missing":
        (repo / path).unlink()
    elif defect == "stale":
        (repo / path).write_bytes(b"pass\n")
    else:
        for name in (path, "src/codexspec/cleanup_runtime.py"):
            (repo / name).write_bytes(b"return 3\n")
    with pytest.raises(ReleaseError):
        check_marketplace(repo)
    git(repo, "checkout", base, "--", policy.MARKETPLACE)
    broken = commit(repo)
    git(repo, "tag", "-f", "v" + version, broken)
    git(repo, "checkout", head, "--", policy.MARKETPLACE)
    restored = commit(repo)
    with pytest.raises(policy.PolicyError, match="cleanup|Python"):
        policy.validate_reference(repo, restored, "Zts0hg/codexspec")


def test_s16a_adding_to_the_menu_requires_full_ci(release_repo):
    repo, base, head, version = release_repo
    data = json.loads((repo / policy.MARKETPLACE).read_bytes())
    old = copy.deepcopy(data)
    old["plugins"][0]["commands"].remove("./.claude/commands/codexspec/cleanup.md")
    old["plugins"][0]["version"] = "0.7.0"
    old["plugins"][0]["source"]["ref"] = "v0.7.0"
    (repo / policy.MARKETPLACE).write_text(json.dumps(old))
    source = commit(repo)
    git(repo, "tag", "-f", "v" + version, source)
    git(repo, "checkout", head, "--", policy.MARKETPLACE)
    new = commit(repo)
    assert policy.validate_reference(repo, new, "Zts0hg/codexspec")["tag_commit"] == source
    api = Mock()
    result = policy.assess(repo, source, new, "Zts0hg/codexspec", api)
    api.assert_not_called()
    assert_full_fallback(result)
