"""Scoped review storage across real, independently removable checkouts."""

import json
import shutil
from pathlib import Path

import pytest

from tests import test_cleanup_runtime
from tests.cleanup_support import FEATURE, OTHER, approval, git, inspect, invoke, link, workspace
from tests.test_cleanup_runtime import cache_root, complete, review_result

_projects = test_cleanup_runtime._projects
project_root = test_cleanup_runtime.project_root
repo = test_cleanup_runtime.repo
windows_cache_root = test_cleanup_runtime.windows_cache_root


def reserve(repo, name=FEATURE, uses=()):
    return invoke(repo, "begin", {"uses": list(uses), **({"feature": name} if name else {})})


def review_key(folder):
    return json.loads((folder / "envelope.json").read_text())["target"]["fingerprint"]


def publish(repo, job, result):
    return invoke(
        repo,
        "bind-result",
        {"round": job["round"], "token": job["token"], "fingerprint": review_key(result)},
    )


def scoped_result(repo, job, name=FEATURE):
    source = review_result(repo, name)
    target = Path(job["work"]).parent
    for item in source.iterdir():
        item.rename(target / item.name)
    source.rmdir()
    return target


def add_manifest(repo, checkout, result, name=FEATURE):
    path = checkout / ".codexspec/specs" / name
    path.mkdir(parents=True, exist_ok=True)
    head = git(repo, "rev-parse", "HEAD").stdout.strip()
    data = {
        "schema_version": "1",
        "status": "ok",
        "mode": "defect",
        "selector": "default",
        "repository": {"root": str(checkout), "head_sha": head, "current_branch": name},
        "feature": {"path": str(path), "source": "explicit", "status": "resolved"},
        "target": {"base_ref": "main", "merge_base_sha": head, "commit_sha": None, "parent_sha": None},
    }
    (result / "manifest.json").write_text(json.dumps(data))
    return path


def test_scoped_and_standalone_rounds(repo):
    other, _ = workspace(repo)
    jobs = [reserve(repo), reserve(other), reserve(repo, None)]
    for job, scope in zip(jobs, [Path("features") / FEATURE] * 2 + [Path("standalone")], strict=True):
        base = cache_root(repo) / scope
        assert Path(job["scope"]) == base
        assert Path(job["work"]) == base / "rounds" / job["round"] / "work"
        assert job["token"] not in (Path(job["work"]).parent / "owner.json").read_text()
    assert len({j["round"] for j in jobs}) == 3
    for job in jobs:
        invoke(other, "finish", complete(job))


def test_bind_result_validates_owner_and_survives_removal(repo):
    other, _ = workspace(repo)
    job = reserve(other)
    path = scoped_result(repo, job)
    add_manifest(repo, other, path)
    invoke(
        other,
        "bind-result",
        {"round": job["round"], "token": "a" * 64, "fingerprint": review_key(path)},
        error="ownership",
    )
    assert publish(other, job, path)["status"] == "bound"
    invoke(other, "finish", complete(job))
    git(repo, "worktree", "remove", str(other))
    git(repo, "branch", "-d", FEATURE)
    (row,) = inspect(repo, feature=FEATURE)
    assert row["operation"] == "remove-result"
    assert Path(row["path"]) == path
    invoke(repo, "apply", approval(row, delete_result=row["fingerprint"]))
    assert not path.exists()


def test_scoped_redirect_and_ambiguous_owner(repo):
    root = cache_root(repo)
    root.mkdir(parents=True)
    outside = repo.parent / "outside"
    outside.mkdir()
    link(outside, root / "features")
    invoke(repo, "begin", {"feature": FEATURE, "uses": []}, error="unsafe")
    assert not list(outside.iterdir())
    (root / "features").unlink()
    job = reserve(repo)
    other = root / "standalone/rounds" / job["round"]
    other.mkdir(parents=True)
    invoke(repo, "finish", complete(job), error="round")
    assert Path(job["work"]).is_dir()


def ledger(path, fingerprints, *, feature=FEATURE, status="complete", repository=None):
    data = {
        "status": status,
        "feature": feature,
        "rounds": [
            {"fingerprint": key, "verdict": "PASS", "review_scope": {"kind": "complete", "since": None}}
            for key in fingerprints
        ],
        "pending": [],
        "obligations": [],
        "pending_maintenance": [],
    }
    if repository:
        data["repository"] = repository
    path.parent.mkdir(exist_ok=True)
    path.write_text(json.dumps(data))
    return path


def test_legacy_missing_checkout_and_ledger(repo):
    original, _ = workspace(repo)
    first = review_result(repo)
    add_manifest(repo, original, first)
    second = first.with_name("sha256-" + "b" * 64)
    shutil.copytree(first, second)
    report = second / "envelope.json"
    report.write_text(report.read_text().replace("a" * 64, "b" * 64))
    keys = [p.name.replace("-", ":") for p in (first, second)]
    loop = cache_root(repo) / "loops" / (FEATURE[:16] + ".json")
    loop.parent.mkdir()
    # Older ledgers such as PR #98 recorded a reservation ID even though
    # the persisted result was stored only under its fingerprint.
    loop.write_text(
        json.dumps(
            {"rounds": [{"round": f"{i:032x}", "fingerprint": key, "verdict": "PASS"} for i, key in enumerate(keys)]}
        )
    )
    git(repo, "worktree", "remove", str(original))
    git(repo, "branch", "-d", FEATURE)
    rows = inspect(repo, feature=FEATURE)
    assert {Path(row["path"]) for row in rows} == {first, second, loop}
    assert {Path(row["path"]): row["operation"] for row in rows} == {
        first: "remove-result",
        second: "remove-result",
        loop: "remove-ledger",
    }
    assert all(row["feature"] == FEATURE and row["merged"] is True for row in rows)
    assert {row.get("fingerprint") for row in rows} == {None, *keys}
    assert inspect(repo, feature=OTHER) == []
    assert not (cache_root(repo) / "features").exists()


@pytest.mark.parametrize("conflict", ["feature", "root"])
def test_foreign_or_inconsistent_legacy_claim(repo, conflict):
    other, _ = workspace(repo)
    path = review_result(repo)
    spec = add_manifest(repo, other, path)
    meta = path / "manifest.json"
    data = json.loads(meta.read_text())
    if conflict == "feature":
        data["feature"]["path"] = str(spec.with_name(OTHER))
    else:
        data["repository"]["root"] = str(repo.parent / "another")
    meta.write_text(json.dumps(data))
    git(repo, "worktree", "remove", str(other))
    assert inspect(repo, feature=FEATURE) == []
    assert inspect(repo)[0]["operation"] is None


@pytest.mark.parametrize("difference", ["same", "report", "evidence", "unsafe"])
def test_matching_fingerprint_across_layouts(repo, difference):
    job = reserve(repo)
    newer = scoped_result(repo, job)
    publish(repo, job, newer)
    invoke(repo, "finish", complete(job))
    older = review_result(repo)
    if difference == "unsafe":
        external = (older / "report.md").rename(repo.parent / "external-report.md")
        link(external, older / "report.md")
    elif difference != "same":
        (older / ("report.md" if difference == "report" else "verification.log")).write_text("changed")
    rows = inspect(repo)
    assert len(rows) == 2
    results = {Path(row["path"]): row for row in rows}
    assert results[newer]["operation"] == "remove-result" and results[newer]["merged"] is True
    assert all("comparison" not in row for row in rows)
    if difference == "unsafe":
        assert not results[older]["operation"]
    else:
        assert results[older]["operation"] == "remove-result" and results[older]["merged"] is True
    grant = approval(results[newer], delete_result=review_key(newer))
    (older / "verification.log").write_text("replaced")
    invoke(repo, "apply", grant)
    assert not newer.exists() and (older / "verification.log").read_text() == "replaced"
    if difference == "unsafe":
        assert (older / "report.md").is_symlink() and external.read_text() == "report"


def finished(repo):
    job = reserve(repo)
    path = scoped_result(repo, job)
    key = review_key(path)
    publish(repo, job, path)
    invoke(repo, "finish", complete(job))
    loop = ledger(Path(job["scope"]) / "loop.json", [key], repository=job["repository"])
    return path, loop, key


def by_kind(repo):
    return {r["kind"]: r for r in inspect(repo, feature=FEATURE)}


def test_merged_grants_survive_new_consumers(repo):
    result, loop, key = finished(repo)
    rows = by_kind(repo)
    grant = approval(rows["result"], delete_result=key)
    ledger_grant = approval(rows["ledger"], delete_ledger=rows["ledger"]["id"])
    readers = [reserve(repo, name, [key]) for name in (FEATURE, OTHER, None)]
    pending = cache_root(repo) / "loops" / "pending.json"
    pending.parent.mkdir()
    paths = [result, result / "report.md", Path(readers[0]["work"]), loop]
    pending.write_text(json.dumps({"status": "pending", "paths": list(map(str, paths)), "fingerprint": key}))
    current = {Path(row["path"]): row for row in inspect(repo, feature=FEATURE)}
    assert current[result]["operation"] == "remove-result"
    assert current[loop]["operation"] == "remove-ledger"
    assert current[Path(readers[0]["work"]).parent]["operation"] == "remove-copy"
    del grant["dependencies_clear"], ledger_grant["dependencies_clear"]
    invoke(repo, "apply", grant)
    invoke(repo, "apply", ledger_grant)
    assert not result.exists() and not loop.exists() and pending.is_file()
    for job in readers:
        assert Path(job["work"]).is_dir()
        invoke(repo, "finish", complete(job))


@pytest.mark.parametrize(
    "change", ["pending", "obligations", "pending_maintenance", "active", "hold", "old", "foreign", "missing"]
)
def test_merged_ledger_requires_ownership_but_not_completion(repo, change):
    result, loop, key = finished(repo)
    data = json.loads(loop.read_text())
    if change in ("pending", "obligations", "pending_maintenance"):
        data[change] = [{"fingerprint": key, "id": "unresolved"}]
    elif change == "active":
        data["status"] = "active"
    elif change == "hold":
        data["hold"] = "requested"
    elif change == "old":
        data.pop("status")
    elif change == "foreign":
        data["repository"] = "0" * 64
    else:
        data.pop("pending_maintenance")
    loop.write_text(json.dumps(data))
    rows = {Path(row["path"]): row for row in inspect(repo)}
    assert rows[result]["operation"] == "remove-result"
    assert rows[loop]["operation"] == (None if change == "foreign" else "remove-ledger")
    assert result.is_dir() and loop.read_text() == json.dumps(data)


@pytest.mark.parametrize("neighbor", [True, False])
def test_selected_results_then_ledger(repo, neighbor):
    result, loop, key = finished(repo)
    unknown = loop.parent / "keep-me"
    if neighbor:
        unknown.write_text("user")
    rows = by_kind(repo)
    invoke(repo, "apply", approval(rows["ledger"]), error="approval")
    invoke(repo, "apply", approval(rows["result"], delete_result=key))
    assert loop.exists() and not result.exists()
    row = rows["ledger"]
    invoke(repo, "apply", approval(row, delete_ledger=row["id"]))
    assert not loop.exists()
    if neighbor:
        assert unknown.read_text() == "user"
    else:
        assert not loop.parent.exists()
    assert cache_root(repo).exists()


def test_ledger_rechecks_content_but_ignores_new_readers(repo):
    result, loop, key = finished(repo)
    row = by_kind(repo)["ledger"]
    grant = approval(row, delete_ledger=row["id"])
    loop.write_text(loop.read_text() + " ")
    invoke(repo, "apply", grant, error="changed")
    row = by_kind(repo)["ledger"]
    active = reserve(repo, FEATURE, [key])
    invoke(repo, "apply", approval(row, delete_ledger=row["id"]))
    assert not loop.exists() and result.is_dir() and Path(active["work"]).is_dir()
    invoke(repo, "finish", complete(active))


def test_missing_peer_envelope_preserves_selected_approval(repo):
    path, _, key = finished(repo)
    row = by_kind(repo)["result"]
    older = review_result(repo)
    (older / "envelope.json").unlink()
    rows = {Path(r["path"]): r for r in inspect(repo)}
    assert not rows[older]["operation"] and rows[path]["operation"] == "remove-result"
    invoke(repo, "apply", approval(row, delete_result=key))
    assert not path.exists() and older.is_dir()


def test_unbound_scoped_result_is_visible_but_not_disposable(repo):
    job = reserve(repo)
    result = scoped_result(repo, job)
    invoke(repo, "finish", complete(job))
    (row,) = inspect(repo, feature=FEATURE)
    assert Path(row["path"]) == result and not row["operation"]
    assert "publication" in row["reason"]


def test_active_legacy_ledger_without_outputs_leaves_known_items_eligible(repo):
    result, loop, _ = finished(repo)
    legacy = ledger(cache_root(repo) / "loops" / (FEATURE[:16] + ".json"), [], status="active")
    rows = {Path(row["path"]): row for row in inspect(repo)}
    assert rows[result]["operation"] == "remove-result"
    assert rows[loop]["operation"] == "remove-ledger"
    assert legacy.is_file() and result.is_dir()


def test_mismatched_scope_protects_only_the_misplaced_result(repo):
    job = reserve(repo)
    newer = scoped_result(repo, job)
    publish(repo, job, newer)
    invoke(repo, "finish", complete(job))
    other = cache_root(repo) / "features" / OTHER / "rounds" / newer.name
    other.parent.mkdir(parents=True)
    newer.rename(other)
    older = review_result(repo)
    rows = {Path(row["path"]): row for row in inspect(repo)}
    assert not rows[other]["operation"] and rows[older]["operation"] == "remove-result"
    invoke(repo, "apply", approval(rows[older], delete_result=review_key(older)))
    assert not older.exists() and other.is_dir()


def test_case_alias_reader(repo):
    result, _, key = finished(repo)
    other = cache_root(repo) / "features" / OTHER / "Rounds"
    other.mkdir(parents=True)
    if not (other.parent / "rounds").exists():
        pytest.skip("distinct case")
    reader = reserve(repo, OTHER, [key])
    row = by_kind(repo)["result"]
    assert row["operation"] == "remove-result"
    invoke(repo, "apply", approval(row, delete_result=key))
    assert not result.exists() and Path(reader["work"]).is_dir()


def test_new_unknown_peer_survives_selected_removal(repo):
    result, _, key = finished(repo)
    grant = approval(by_kind(repo)["result"], delete_result=key)
    neighbor = cache_root(repo) / "results" / key.replace(":", "-")
    neighbor.write_text("incomplete")
    invoke(repo, "apply", grant)
    assert not result.exists() and neighbor.read_text() == "incomplete"


def test_retained_legacy_round_is_a_separately_selectable_item(repo):
    result, loop, key = finished(repo)
    job = invoke(repo, "begin", {"feature": FEATURE})
    invoke(repo, "finish", {"round": job["round"], "token": job["token"], "hold": "reproduction"})
    rows = {Path(row["path"]): row for row in inspect(repo, feature=FEATURE)}
    assert rows[result]["operation"] == "remove-result"
    assert rows[loop]["operation"] == "remove-ledger"
    work = Path(job["work"])
    assert rows[work.parent]["operation"] == "release-hold"
    invoke(repo, "apply", approval(rows[result], delete_result=key))
    assert not result.exists() and work.is_dir() and loop.is_file()


def test_missing_registered(repo):
    other, _ = workspace(repo)
    result = review_result(repo)
    add_manifest(repo, other, result)
    other.rename(repo.parent / "offsite")
    (row,) = inspect(repo, feature=FEATURE)
    assert Path(row["path"]) == result and row["operation"] is None


def test_bound_unreachable(repo):
    other, _ = workspace(repo)
    git(other, "commit", "--allow-empty", "-m", "local")
    job = reserve(other)
    result = scoped_result(repo, job)
    e = result / "envelope.json"
    data = json.loads(e.read_text())
    head = git(other, "rev-parse", "HEAD").stdout.strip()
    data["target"]["merge_base_sha"] = head
    data["target"]["base_ref"] = FEATURE
    e.write_text(json.dumps(data))
    publish(other, job, result)
    invoke(repo, "finish", complete(job))
    git(repo, "worktree", "remove", str(other))
    git(repo, "branch", "-D", FEATURE)
    (row,) = inspect(repo, feature=FEATURE)
    assert row["merged"] is True and row["operation"] == "remove-result"
    invoke(repo, "apply", approval(row, delete_result=review_key(result)))
    assert not result.exists()


def test_active_old_loop_without_feature_uses_verified_legacy_output(repo):
    result, loop, _ = finished(repo)
    peer = review_result(repo)
    report = peer / "envelope.json"
    report.write_text(report.read_text().replace("a" * 64, "b" * 64))
    peer = peer.rename(peer.with_name("sha256-" + "b" * 64))
    legacy = cache_root(repo) / "loops" / (FEATURE[:16] + ".json")
    legacy.parent.mkdir()
    legacy.write_text(json.dumps({"rounds": [{"fingerprint": review_key(peer)}], "status": "active"}))
    rows = {Path(r["path"]): r["operation"] for r in inspect(repo, feature=FEATURE)}
    assert rows == {result: "remove-result", loop: "remove-ledger", peer: "remove-result", legacy: "remove-ledger"}
    assert loop.is_file() and peer.is_dir() and result.is_dir()


def test_unreadable_ledger_only_protects_itself(repo):
    result, loop, _ = finished(repo)
    bad = loop.parent.parent / OTHER / "loop.json"
    bad.parent.mkdir()
    bad.write_text("{")
    rows = {Path(row["path"]): row for row in inspect(repo)}
    assert rows[bad]["operation"] is None
    assert rows[loop]["operation"] == "remove-ledger" and rows[result]["operation"] == "remove-result"


@pytest.mark.parametrize("invalid", ["target", "override", "maintenance", "source"])
def test_historical_evidence_rejects_conflicts_and_malformed_records(repo, invalid):
    other, _ = workspace(repo)
    path = review_result(repo)
    spec = add_manifest(repo, other, path)
    meta = path / "manifest.json"
    data = json.loads(meta.read_text())
    if invalid == "target":
        data["target"] = None
    elif invalid == "override":
        data["arguments"] = {"feature_override": str(spec.with_name(OTHER))}
    elif invalid == "source":
        data["feature"]["source"] = "none"
    else:
        (path / "maintenance.json").write_text(
            json.dumps({"schema_version": "1", "target_fingerprint": "sha256:" + "e" * 64})
        )
    meta.write_text(json.dumps(data))
    git(repo, "worktree", "remove", str(other))
    assert not inspect(repo, feature=FEATURE)
    assert inspect(repo)[0]["operation"] is None


def test_incomplete_review_visible_while_checkout_exists(repo):
    job = reserve(repo)
    result = scoped_result(repo, job)
    report = result / "envelope.json"
    data = json.loads(report.read_text())
    data.update(verdict="INCONCLUSIVE", verification={"status": "incomplete"})
    report.write_text(json.dumps(data))
    publish(repo, job, result)
    invoke(repo, "finish", complete(job))
    row = by_kind(repo)["result"]
    assert row["operation"] == "remove-result" and row["feature"] == FEATURE
    invoke(repo, "apply", approval(row, delete_result=review_key(result)))
    assert not result.exists()


@pytest.mark.parametrize("slot", ["feature", "loop.json", "rounds", "standalone"])
def test_cache_alias_consumer_visibility(repo, slot):
    result, loop, key = finished(repo)
    if slot == "standalone":
        folder = cache_root(repo) / "standalone" / "Rounds"
        folder.mkdir(parents=True)
        alternate = folder.with_name("rounds")
        if not alternate.exists():
            pytest.skip("distinct case")
        reserve(repo, None, [key])
    else:
        current = {"feature": loop.parent, "loop.json": loop, "rounds": result.parent}[slot]
        renamed = current.with_name(current.name.upper())
        current.rename(renamed)
        if not current.exists():
            pytest.skip("distinct case")
        if slot == "loop.json":
            data = json.loads(loop.read_text())
            data["status"] = "active"
            loop.write_text(json.dumps(data))
        elif slot == "feature":
            reserve(repo)
    assert by_kind(repo)["result"]["operation"] == "remove-result"


def test_hidden_old_results(repo):
    result, loop, key = finished(repo)
    grant = approval(by_kind(repo)["result"], delete_result=key)
    old = review_result(repo)
    (old / "report.md").write_text("changed")
    external = repo.parent / "moved-results"
    folder = old.parent
    folder.rename(external)
    link(external, folder)
    assert by_kind(repo)["result"]["operation"] == "remove-result"
    invoke(repo, "apply", grant)
    assert not result.exists() and (external / old.name / "report.md").read_text() == "changed"


def test_locked_checkout(repo):
    other, _ = workspace(repo)
    result = review_result(repo)
    add_manifest(repo, other, result)
    git(repo, "worktree", "lock", str(other))
    other.rename(repo.parent / "offsite")
    rows = inspect(repo, feature=FEATURE)
    assert len(rows) == 1 and rows[0]["operation"] is None


@pytest.mark.parametrize("named", [True, False])
def test_active_legacy_alias(repo, named):
    result, loop, key = finished(repo)
    peer = review_result(repo)
    report = peer / "envelope.json"
    report.write_text(report.read_text().replace("a" * 64, "b" * 64))
    peer = peer.rename(peer.with_name("sha256-" + "b" * 64))
    legacy = cache_root(repo) / "loops" / (FEATURE[:16] + ".json")
    legacy.parent.mkdir()
    legacy.write_text(
        json.dumps({"rounds": [{"fingerprint": key}], "status": "active", **({"feature": FEATURE} if named else {})})
    )
    legacy.rename(legacy.with_name(legacy.name.upper()))
    if not legacy.exists():
        pytest.skip("distinct case")
    rows = {Path(row["path"]): row for row in inspect(repo, feature=FEATURE)}
    assert rows[peer]["operation"] == rows[result]["operation"] == "remove-result"
    assert rows[loop]["operation"] == "remove-ledger"


@pytest.mark.parametrize("wrong", ["coverage", "base", "segments"])
def test_historical_conflict(repo, wrong):
    other, _ = workspace(repo)
    path = review_result(repo)
    add_manifest(repo, other, path)
    meta = path / "manifest.json"
    data = json.loads(meta.read_text())
    if wrong == "coverage":
        e = path / "envelope.json"
        v = json.loads(e.read_text())
        v["requirements_coverage"]["status"] = "not_evaluated"
        e.write_text(json.dumps(v))
    if wrong == "base":
        data["arguments"] = {"base_override": "foreign"}
    if wrong == "segments":
        data["target"]["segments"] = [{"name": "staged", "from": "a" * 40, "to": "index"}]
    meta.write_text(json.dumps(data))
    git(repo, "worktree", "remove", str(other))
    assert not inspect(repo, feature=FEATURE)


def test_moved_ledger(repo):
    result, loop, _ = finished(repo)
    other = loop.parent.parent / OTHER / "loop.json"
    other.parent.mkdir()
    loop.rename(other)
    assert not inspect(repo, feature=OTHER)
    rows = {Path(row["path"]): row for row in inspect(repo)}
    assert rows[other]["operation"] is None and rows[result]["operation"] == "remove-result"


@pytest.mark.parametrize("layout", ["legacy-unnamed", "legacy-named", "unbound"])
def test_no_manifest(repo, layout):
    other, _ = workspace(repo)
    job = reserve(other) if layout == "unbound" else None
    path = scoped_result(repo, job) if job else review_result(repo)
    spec = other / ".codexspec/specs" / FEATURE
    e = path / "envelope.json"
    v = json.loads(e.read_text())
    v["requirements_coverage"]["feature"] = str(spec)
    e.write_text(json.dumps(v))
    if job:
        invoke(other, "finish", complete(job))
    loop = ledger(cache_root(repo) / "loops" / (FEATURE[:16] + ".json"), [v["target"]["fingerprint"]])
    if layout == "legacy-unnamed":
        data = json.loads(loop.read_text())
        del data["feature"]
        loop.write_text(json.dumps(data))
    git(repo, "worktree", "remove", str(other))
    rows = {Path(row["path"]): row for row in inspect(repo, feature=FEATURE)}
    assert set(rows) == {path, loop} and rows[path]["operation"] is None
    item = rows[loop]
    assert item["merged"] is True and item["operation"] == "remove-ledger"
    invoke(repo, "apply", approval(item, delete_ledger=item["id"]))
    assert not loop.exists() and (path / "report.md").read_text() == "report"
    (remaining,) = inspect(repo, feature=FEATURE)
    assert Path(remaining["path"]) == path and remaining["operation"] is None


def test_conflicting_consumer(repo):
    result, loop, _ = finished(repo)
    bad = ledger(loop.parent.parent / OTHER / "loop.json", ["sha256:" + "f" * 64], feature=FEATURE, status="active")
    rows = {Path(row["path"]): row for row in inspect(repo)}
    assert rows[bad]["operation"] is None
    assert rows[result]["operation"] == "remove-result" and rows[loop]["operation"] == "remove-ledger"


@pytest.mark.parametrize("detached", [True, False])
def test_merged_mirror_with_active_ledger(repo, detached):
    other, _ = workspace(repo)
    path = cache_root(repo) / "mirrors/old"
    path.parent.mkdir(parents=True)
    git(repo, "clone", "--no-local", "--branch", FEATURE, str(other), str(path))
    if detached:
        git(path, "switch", "--detach")
    (row,) = inspect(repo, feature=FEATURE)
    assert row["operation"] == "remove-copy" and row["merged"] is True
    assert "disposable contents" in row["reason"] and "inactivity" not in row["reason"]
    legacy = ledger(cache_root(repo) / "loops" / (FEATURE[:16] + ".json"), [], status="active")
    output = review_result(repo)
    pending = legacy.with_name("pending.json")
    pending.write_text(json.dumps({"status": "pending", "paths": [str(path), str(output)]}))
    rows = {Path(row["path"]): row for row in inspect(repo, feature=FEATURE)}
    assert rows[path]["operation"] == "remove-copy"
    invoke(repo, "apply", approval(row))
    assert not path.exists() and legacy.is_file() and other.is_dir()
    assert output.is_dir() and pending.is_file()


def test_nested_volume(repo, monkeypatch):
    import os

    from codexspec import cleanup_runtime as rt

    first, loop, key = finished(repo)
    second = review_result(repo)
    (second / "logs").mkdir()
    (second / "logs/x").write_text("keep")
    monkeypatch.chdir(repo)
    original = os.path.ismount
    monkeypatch.setattr(rt, "mounts", lambda: set())
    monkeypatch.setattr(os.path, "ismount", lambda path: Path(path) == second / "logs" or original(path))
    rows = {Path(r["path"]): r for r in rt.cache_inventory(rt.Repository(), FEATURE)}
    assert rows[first]["operation"] == "remove-result" and not rows[second]["operation"]


def test_detached_explicit_checkout(repo):
    other, _ = workspace(repo)
    path = review_result(repo)
    spec = add_manifest(repo, other, path)
    meta = path / "manifest.json"
    data = json.loads(meta.read_text())
    data["repository"]["current_branch"] = None
    data["arguments"] = {"feature_override": str(spec)}
    meta.write_text(json.dumps(data))
    git(repo, "worktree", "remove", str(other))
    (row,) = inspect(repo, feature=FEATURE)
    assert row["operation"] is None


def test_origin_name_alias_keeps_independent_results_visible(repo):
    first, loop, key = finished(repo)
    review_result(repo)
    control = first / "review-origin.json"
    control.rename(control.with_name(control.name.upper()))
    if not control.exists():
        pytest.skip("distinct case")
    rows = [row for row in inspect(repo, feature=FEATURE) if row["kind"] == "result"]
    assert len(rows) == 2 and all(row["operation"] == "remove-result" for row in rows)


def test_filtered_size_skips_unrelated_work(repo, monkeypatch):
    from codexspec import cleanup_runtime as rt

    reserve(repo, OTHER)
    review_result(repo)
    monkeypatch.chdir(repo)
    original = rt.tree

    def selective(path, **kwargs):
        assert OTHER not in path.parts
        return original(path, **kwargs)

    monkeypatch.setattr(rt, "tree", selective)
    assert len(rt.cache_inventory(rt.Repository(), FEATURE)) == 1


@pytest.mark.parametrize("removed", ["target", "context"])
def test_separate_explicit(repo, removed):
    other, _ = workspace(repo)
    first = review_result(repo)
    origin, context = (other, repo) if removed == "target" else (repo, other)
    spec = add_manifest(repo, context, first)
    meta = first / "manifest.json"
    data = json.loads(meta.read_text())
    data["repository"]["root"] = str(origin)
    data["repository"]["current_branch"] = git(origin, "branch", "--show-current").stdout.strip()
    data["arguments"] = {"feature_override": str(spec)}
    meta.write_text(json.dumps(data))
    assert inspect(repo, feature=FEATURE)[0]["operation"] == "remove-result"
    git(repo, "worktree", "remove", str(other))
    rows = inspect(repo, feature=FEATURE)
    assert len(rows) == 1 and rows[0]["operation"] is None


def test_contradictory_history(repo):
    old = git(repo, "rev-parse", "HEAD").stdout.strip()
    git(repo, "commit", "--allow-empty", "-m", "subject")
    head = git(repo, "rev-parse", "HEAD").stdout.strip()
    other, _ = workspace(repo)
    first = review_result(repo)
    spec = add_manifest(repo, other, first)
    meta = first / "manifest.json"
    data = json.loads(meta.read_text())
    env = first / "envelope.json"
    r = json.loads(env.read_text())
    target = dict(base_ref=None, merge_base_sha=None, commit_sha=head, parent_sha=old)
    r["target"].update(selector="commit", **target)
    env.write_text(json.dumps(r))
    data.update(selector="commit", arguments=dict(parent=2, commit=head, feature_override=str(spec)))
    data["target"].update(parent_number=1, **target)
    meta.write_text(json.dumps(data))
    assert not inspect(repo, feature=FEATURE)
    git(repo, "worktree", "remove", str(other))
    assert not inspect(repo, feature=FEATURE)


@pytest.mark.parametrize("version", ["legacy", "current"])
def test_own_scope_conflict(repo, version):
    first, loop, key = finished(repo)
    other = review_result(repo)
    report = other / "envelope.json"
    report.write_text(report.read_text().replace("a" * 64, "b" * 64))
    other = other.rename(other.with_name("sha256-" + "b" * 64))
    if version == "legacy":
        target = cache_root(repo) / "loops" / (OTHER[:16] + ".json")
    else:
        target = loop.parent.parent / OTHER / "loop.json"
    ledger(target, [key], feature=OTHER, status="active")
    rows = {Path(row["path"]): row for row in inspect(repo)}
    assert rows[target]["operation"] is None
    assert rows[first]["operation"] == rows[other]["operation"] == "remove-result"
    assert rows[loop]["operation"] == "remove-ledger"


@pytest.mark.parametrize("replacement", [[], ["sha256:" + "b" * 64]])
def test_active_mutation(repo, replacement):
    result, loop, key = finished(repo)
    grant = approval(by_kind(repo)["result"], delete_result=key)
    job = reserve(repo, OTHER, [key])
    owner = Path(job["work"]).parent / "owner.json"
    data = json.loads(owner.read_text())
    data.update(uses=replacement)
    owner.write_text(json.dumps(data))
    rows = {Path(row["path"]): row for row in inspect(repo)}
    assert rows[owner.parent]["operation"] is None and rows[result]["operation"] == "remove-result"
    invoke(repo, "apply", grant)
    assert not result.exists() and owner.is_file() and loop.is_file()


def test_hidden_scoped(repo):
    first = review_result(repo)
    scope = cache_root(repo) / "features" / OTHER
    scope.mkdir(parents=True)
    link(first.parent, scope / "results")
    (row,) = inspect(repo, feature=FEATURE)
    assert Path(row["path"]) == first and row["operation"] == "remove-result"
    assert not inspect(repo, feature=OTHER)
    invoke(repo, "apply", approval(row, delete_result=review_key(first)))
    assert not first.exists() and (scope / "results").is_symlink()


def test_missing_unreachable(repo):
    other, _ = workspace(repo)
    parent = git(repo, "rev-parse", "HEAD").stdout.strip()
    git(other, "commit", "--allow-empty", "-m", "subject")
    head = git(other, "rev-parse", "HEAD").stdout.strip()
    first = review_result(repo)
    spec = other / ".codexspec/specs" / FEATURE
    e = first / "envelope.json"
    data = json.loads(e.read_text())
    data["target"].update(selector="commit", base_ref=None, merge_base_sha=None, commit_sha=head, parent_sha=parent)
    data["requirements_coverage"]["feature"] = str(spec)
    e.write_text(json.dumps(data))
    loop_path = ledger(cache_root(repo) / "loops" / (FEATURE[:16] + ".json"), [data["target"]["fingerprint"]])
    record = json.loads(loop_path.read_text())
    del record["feature"]
    loop_path.write_text(json.dumps(record))
    git(repo, "worktree", "remove", str(other))
    git(repo, "branch", "-D", FEATURE)
    rows = inspect(repo, feature=FEATURE)
    assert {Path(row["path"]) for row in rows} == {first, loop_path}
    assert all(row["merged"] is True and row["operation"] is None for row in rows)
    # With unreachable history the ledger is the only corroboration for this output.
    loop_path.rename(repo.parent / "saved-ledger.json")
    assert not inspect(repo, feature=FEATURE) and (first / "report.md").is_file()


@pytest.mark.parametrize("new_revision", [False, True], ids=["unchanged", "new-commit"])
def test_round_results_preserve_distinct_reviews_of_same_content(repo, new_revision):
    paths = []
    for verdict in ("PASS", "FAIL"):
        if paths and new_revision:
            (repo / "revision.txt").write_text("new version")
            git(repo, "add", "revision.txt")
            git(repo, "commit", "-m", "Another revision")
        job = reserve(repo)
        folder = scoped_result(repo, job)
        report = folder / "envelope.json"
        data = json.loads(report.read_text())
        data["verdict"] = verdict
        if paths and new_revision:
            data["target"]["fingerprint"] = "sha256:" + "c" * 64
        report.write_text(json.dumps(data))
        (folder / "report.md").write_text(verdict)
        publish(repo, job, folder)
        invoke(repo, "finish", complete(job))
        assert not Path(job["work"]).exists()
        assert (folder / "report.md").read_text() == verdict
        paths.append(folder)
    targets = [json.loads((path / "envelope.json").read_text())["target"] for path in paths]
    assert (targets[0]["merge_base_sha"] != targets[1]["merge_base_sha"]) == new_revision
    assert (targets[0]["fingerprint"] != targets[1]["fingerprint"]) == new_revision
    assert not (Path(job["scope"]) / "results").exists()
    rows = inspect(repo, feature=FEATURE)
    assert {Path(r["path"]) for r in rows} == set(paths)
    assert all(r["operation"] == "remove-result" for r in rows)
    first = rows[0]
    invoke(repo, "apply", approval(first, delete_result=first["fingerprint"]))
    assert sum(p.is_dir() for p in paths) == 1


def test_standalone_publication_keeps_evidence_after_release_hold(repo):
    job = reserve(repo, None)
    result = scoped_result(repo, job, None)
    publish(repo, job, result)
    invoke(repo, "finish", {"round": job["round"], "token": job["token"], "hold": "reproduction"})
    (row,) = inspect(repo)
    assert row["feature"] is None and row["operation"] == "release-hold"
    invoke(repo, "apply", approval(row), error="hold")
    invoke(repo, "apply", approval(row, release_hold=job["round"]))
    assert not Path(job["work"]).exists()
    assert (result / "report.md").is_file()
    assert inspect(repo)[0]["operation"] == "remove-result"


def test_ledger_refresh_avoids_unrelated_payloads(repo, monkeypatch):
    from codexspec import cleanup_runtime as rt

    first, _, _ = finished(repo)
    second = review_result(repo)
    grant = by_kind(repo)["ledger"]
    monkeypatch.chdir(repo)
    original = rt.tree

    def selective(path, **kwargs):
        assert path not in (first, second)
        return original(path, **kwargs)

    monkeypatch.setattr(rt, "tree", selective)
    assert rt.apply(rt.Repository(), approval(grant, delete_ledger=grant["id"]))["status"] == "removed"


def test_round_publication_preserves_unknown_evidence(repo):
    folder, _, key = finished(repo)
    grant = approval(by_kind(repo)["result"], delete_result=key)
    note = folder / "unrelated.txt"
    note.write_bytes(b"keep")
    invoke(repo, "apply", grant, error="changed")
    assert by_kind(repo)["result"]["operation"] is None
    assert note.read_bytes() == b"keep"


@pytest.mark.parametrize("component", ["features", "scope", "rounds"])
def test_hidden_reader_namespace_keeps_unrelated_visible_results(repo, component):
    first = review_result(repo)
    grant = approval(inspect(repo)[0], delete_result=review_key(first))
    job = reserve(repo, OTHER, [review_key(first)])
    scope = Path(job["scope"])
    path = {"features": scope.parent, "scope": scope, "rounds": scope / "rounds"}[component]
    old = path.rename(repo.parent / "original")
    link(old, path)
    (row,) = inspect(repo, feature=FEATURE)
    assert Path(row["path"]) == first and row["operation"] == "remove-result"
    invoke(repo, "apply", grant)
    assert not first.exists() and path.is_symlink()
    assert (old / Path(job["work"]).relative_to(path)).is_dir()


def test_distinct_feature_ledger_inputs_do_not_claim_output_ownership(repo):
    folder, _, key = finished(repo)
    second = review_result(repo)
    report = second / "envelope.json"
    report.write_text(report.read_text().replace("a" * 64, "b" * 64))
    second = second.rename(second.with_name("sha256-" + "b" * 64))
    target = cache_root(repo) / "features" / OTHER / "loop.json"
    ledger(target, [], feature=OTHER, status="active")
    data = json.loads(target.read_text())
    data["uses"] = [key]
    target.write_text(json.dumps(data))
    rows = {Path(row["path"]): row for row in inspect(repo, feature=FEATURE)}
    assert rows[folder]["operation"] == rows[second]["operation"] == "remove-result"
    invoke(repo, "apply", approval(rows[folder], delete_result=key))
    assert second.is_dir() and not folder.exists() and target.is_file()


@pytest.mark.parametrize("record_round", [True, False], ids=["round", "fingerprint-only"])
def test_other_active_ledger_does_not_affect_independent_grants(repo, record_round):
    _commit_delivery(repo, OTHER)
    first, loop, key = finished(repo)
    original = json.loads(loop.read_text())
    original["rounds"][0]["round"] = first.name
    loop.write_text(json.dumps(original))
    job = reserve(repo, OTHER)
    other = scoped_result(repo, job, OTHER)
    assert review_key(other) == key
    publish(repo, job, other)
    invoke(repo, "finish", complete(job))
    (idle,) = inspect(repo, feature=OTHER)
    assert idle["operation"] == "remove-result"
    grant = approval(by_kind(repo)["result"], delete_result=key)
    active = ledger(
        Path(job["scope"]) / "loop.json", [key], feature=OTHER, status="active", repository=job["repository"]
    )
    data = json.loads(active.read_text())
    if record_round:
        data["rounds"][0]["round"] = other.name
    data.update(
        last_complete_fingerprint=key, obligations=[{"fingerprint": key}], pending_maintenance=[{"fingerprint": key}]
    )
    active.write_text(json.dumps(data))
    selected = {Path(row["path"]): row for row in inspect(repo, feature=OTHER)}
    assert set(selected) == {active, other}
    assert selected[active]["operation"] == "remove-ledger"
    assert selected[other]["operation"] == "remove-result"
    rows = by_kind(repo)
    assert rows["result"]["operation"] == "remove-result"
    assert rows["ledger"]["operation"] == "remove-ledger"
    invoke(repo, "apply", grant)
    assert not first.exists() and loop.is_file() and other.is_dir() and active.is_file()
    invoke(repo, "apply", approval(selected[other], delete_result=key))
    invoke(repo, "apply", approval(selected[active], delete_ledger=selected[active]["id"]))
    assert not other.exists() and not active.exists() and loop.is_file()


def test_ledger_round_selects_specific_output(repo):
    path, loop, key = finished(repo)
    job = reserve(repo, OTHER)
    other = scoped_result(repo, job, OTHER)
    publish(repo, job, other)
    invoke(repo, "finish", complete(job))
    data = json.loads(loop.read_text())
    data["rounds"][-1]["round"] = path.name
    loop.write_text(json.dumps(data))
    grant = by_kind(repo)["ledger"]
    assert grant["operation"] == "remove-ledger"
    data["rounds"][-1]["round"] = other.name
    loop.write_text(json.dumps(data))
    rows = {Path(row["path"]): row for row in inspect(repo)}
    assert rows[loop]["operation"] is None and rows[path]["operation"] == "remove-result"
    invoke(repo, "apply", approval(grant, delete_ledger=grant["id"]), error="changed")


def set_publication_state(repo, job, state, monkeypatch):
    from codexspec import cleanup_runtime as rt

    if state == "retained":
        invoke(repo, "finish", {"round": job["round"], "token": job["token"], "hold": "requested"})
    elif state == "released":
        # Simulate an interrupted handoff after recording release but before removing work.
        def blocked(*args, **kwargs):
            raise rt.BlockedError("busy")

        with monkeypatch.context() as patch:
            patch.chdir(repo)
            patch.setattr(rt, "remove_tree", blocked)
            with pytest.raises(rt.BlockedError, match="busy"):
                rt.finish(rt.Repository(), complete(job))
    else:
        assert state == "active"
    assert Path(job["work"]).is_dir()


def test_standalone_bound_round_requires_explicit_result_approval_on_retry(repo, monkeypatch):
    job = reserve(repo, None)
    folder = scoped_result(repo, job, None)
    publish(repo, job, folder)
    set_publication_state(repo, job, "released", monkeypatch)
    (retry,) = inspect(repo)
    assert retry["operation"] == "remove-copy"
    invoke(repo, "apply", approval(retry))
    assert not Path(job["work"]).exists() and (folder / "report.md").exists()
    (row,) = inspect(repo)
    assert row["operation"] == "remove-result"
    invoke(repo, "apply", approval(row), error="explicit result approval")


@pytest.mark.parametrize("state", ["active", "retained", "released"])
def test_bound_identity_before_work_release(repo, state, monkeypatch):
    result, loop, _ = finished(repo)
    job = reserve(repo, OTHER)
    output = scoped_result(repo, job, OTHER)
    env = output / "envelope.json"
    env.write_text(env.read_text().replace("a" * 64, "b" * 64))
    publish(repo, job, output)
    set_publication_state(repo, job, state, monkeypatch)
    (item,) = inspect(repo, feature=OTHER)
    assert item["fingerprint"] == review_key(output)
    assert item["merged"] is not True and item["operation"] is None
    other = ledger(
        Path(job["scope"]) / "loop.json",
        [review_key(output)],
        status="active",
        feature=OTHER,
        repository=job["repository"],
    )
    obj = json.loads(other.read_text())
    obj["rounds"][0]["round"] = job["round"]
    other.write_text(json.dumps(obj))
    rows = {Path(row["path"]): row for row in inspect(repo)}
    assert rows[other]["operation"] is None and rows[output]["operation"] is None
    assert rows[result]["operation"] == "remove-result"
    assert rows[loop]["operation"] == "remove-ledger"


@pytest.mark.parametrize("state", ["active", "retained", "released"])
def test_merged_publication_includes_private_work(repo, state, monkeypatch):
    job = reserve(repo)
    work = Path(job["work"])
    private = work / "draft"
    private.write_bytes(b"x" * 4096)
    (before,) = inspect(repo, feature=FEATURE)
    assert before["operation"] == "remove-copy"
    output = scoped_result(repo, job)
    publish(repo, job, output)
    set_publication_state(repo, job, state, monkeypatch)
    (row,) = inspect(repo, feature=FEATURE)
    assert row["merged"] is True and row["operation"] == "remove-result"
    assert Path(row["path"]) == output and row["fingerprint"] == review_key(output)
    assert row["includes_work"] is True and row["state"] == state
    assert row["bytes"] >= private.stat().st_size + (output / "report.md").stat().st_size
    invoke(repo, "apply", approval(before), error="changed")
    invoke(repo, "apply", approval(row), error="explicit result approval")
    assert private.is_file() and (output / "report.md").is_file()
    grant = approval(row, delete_result=review_key(output))
    private.write_bytes(b"y" * 4096)
    invoke(repo, "apply", grant, error="changed")
    (fresh,) = inspect(repo, feature=FEATURE)
    outcome = invoke(repo, "apply", approval(fresh, delete_result=review_key(output)))
    assert outcome["bytes_before"] == fresh["bytes"] and outcome["bytes_after"] == 0
    assert not output.exists()


def test_merged_publication_retry_after_private_work_is_removed(repo, monkeypatch):
    from codexspec import cleanup_runtime as rt

    job = reserve(repo)
    output = scoped_result(repo, job)
    publish(repo, job, output)
    (initial,) = inspect(repo, feature=FEATURE)
    key = review_key(output)
    grant = approval(initial, delete_result=key)
    remove = rt.remove_tree

    def block_result(path, *args, **kwargs):
        if path == output:
            raise rt.BlockedError("busy report")
        return remove(path, *args, **kwargs)

    with monkeypatch.context() as patch:
        patch.chdir(repo)
        patch.setattr(rt, "remove_tree", block_result)
        with pytest.raises(rt.BlockedError, match="busy report"):
            rt.apply(rt.Repository(), grant)
    assert (output / "report.md").is_file() and not Path(job["work"]).exists()
    (retry,) = inspect(repo, feature=FEATURE)
    assert retry["operation"] == "remove-result" and retry["includes_work"] is False
    invoke(repo, "apply", grant, error="changed")
    invoke(repo, "apply", approval(retry, delete_result=key))
    assert not output.exists()


@pytest.mark.parametrize("state", ["active", "retained", "complete", "incomplete"])
def test_standalone_status_is_independent_of_merged_features(repo, state, monkeypatch):
    result, loop, key = finished(repo)
    grant = approval(by_kind(repo)["result"], delete_result=key)
    job = reserve(repo, None, [key])
    standalone = scoped_result(repo, job, None)
    if state == "incomplete":
        envelope = standalone / "envelope.json"
        data = json.loads(envelope.read_text())
        data.update(verdict="INCONCLUSIVE", verification={"status": "incomplete"})
        envelope.write_text(json.dumps(data))
    assert review_key(standalone) == key
    publish(repo, job, standalone)
    if state in ("active", "retained"):
        set_publication_state(repo, job, state, monkeypatch)
    else:
        invoke(repo, "finish", complete(job))
    feature_rows = {Path(row["path"]): row for row in inspect(repo, feature=FEATURE)}
    assert set(feature_rows) == {result, loop}
    assert feature_rows[result]["operation"] == "remove-result"
    assert feature_rows[loop]["operation"] == "remove-ledger"
    (item,) = [row for row in inspect(repo) if row["feature"] is None]
    assert Path(item["path"]) == standalone
    assert item["operation"] == {"retained": "release-hold", "complete": "remove-result"}.get(state)
    invoke(repo, "apply", grant)
    assert not result.exists() and loop.is_file() and (standalone / "report.md").is_file()
    if state == "complete":
        invoke(repo, "apply", approval(item, delete_result=key))
        assert not standalone.exists()


def completed_audit(repo, *logs):
    job = reserve(repo, None)
    work = Path(job["work"])
    folder = work.parent
    files = {"report.md": "Quality assessment", **dict.fromkeys(logs, "checks passed")}
    for name, content in files.items():
        (folder / name).write_text(content)
    invoke(repo, "finish", complete(job) | {"audit_files": list(files)})
    assert not work.exists() and not (folder / "envelope.json").exists()
    assert {name: (folder / name).read_text() for name in files} == files
    receipt = json.loads((folder / "owner.json").read_text())["audit"]
    assert set(receipt) == set(files)
    (row,) = inspect(repo)
    assert Path(row["path"]) == folder and row["feature"] is None
    assert row["operation"] == "remove-result" and row["fingerprint"]
    return folder, row


@pytest.mark.parametrize("logs", [("checks.log", "notes.txt"), ("PowerShell.log", "CI.txt")])
def test_standalone_audit_requires_explicit_approval_and_idle_use(repo, logs):
    folder, row = completed_audit(repo, *logs)
    assert inspect(repo, feature=FEATURE) == []
    invoke(repo, "apply", approval(row), error="explicit result approval")
    grant = approval(row, delete_result=row["fingerprint"])
    invoke(repo, "apply", grant | {"dependencies_clear": False}, error="dependenc")
    active = reserve(repo, None)
    (blocked,) = [item for item in inspect(repo) if item["id"] == row["id"]]
    assert blocked["operation"] is None
    invoke(repo, "apply", grant, error="changed")
    assert (folder / "report.md").read_text() == "Quality assessment"
    invoke(repo, "finish", complete(active))
    assert invoke(repo, "apply", grant)["status"] == "removed" and not folder.exists()


@pytest.mark.parametrize("changed", ["report.md", "unknown.log", "powershell.log"])
def test_standalone_audit_does_not_extend_a_grant(repo, changed):
    if changed == "powershell.log":
        folder, row = completed_audit(repo, "PowerShell.log")
        (folder / "PowerShell.log").rename(folder / "temp").rename(folder / changed)
    else:
        folder, row = completed_audit(repo)
        (folder / changed).write_text("keep")
    expected = (folder / changed).read_bytes()
    invoke(repo, "apply", approval(row, delete_result=row["fingerprint"]), error="changed")
    assert (folder / changed).read_bytes() == expected and (folder / "report.md").is_file()
    if changed != "report.md":
        assert inspect(repo)[0]["operation"] is None


def test_standalone_audit_needs_an_explicit_handoff(repo):
    job = reserve(repo, None)
    report = Path(job["work"]).parent / "report.md"
    report.write_text("Quality assessment")
    invoke(repo, "finish", complete(job))
    (row,) = inspect(repo)
    assert row["operation"] is None and report.read_text() == "Quality assessment"


@pytest.mark.parametrize(
    "case", ["feature", "reader", "hold", "defect", "extra", "missing", "escape", "private", "alias"]
)
def test_standalone_audit_rejects_invalid_handoff(repo, monkeypatch, case):
    from codexspec import cleanup_runtime as rt

    job = reserve(repo, FEATURE if case == "feature" else None, ["sha256:" + "a" * 64] if case == "reader" else [])
    work = Path(job["work"])
    folder = work.parent
    files = ["report.md"]
    request = complete(job)
    if case == "hold":
        request = {"round": job["round"], "token": job["token"], "hold": "requested"}
    if case == "defect":
        scoped_result(repo, job, None)
        files.append("verification.log")
    elif case == "missing":
        files = ["checks.log"]
        (folder / "checks.log").write_text("checks passed")
    else:
        (folder / "report.md").write_text("Quality assessment")
    if case == "extra":
        (folder / "other.log").write_text("not selected")
    if case == "alias":
        (folder / "PowerShell.log").write_text("case sensitive receipt")
        files.append("powershell.log")
    if case in {"escape", "private"}:
        files.append("../outside.log" if case == "escape" else "work/private.log")
        (folder / files[-1]).write_text("keep")
    before = {p: p.read_bytes() for p in folder.parent.rglob("*") if p.is_file()}
    monkeypatch.chdir(repo)
    with pytest.raises(rt.BlockedError):
        rt.finish(rt.Repository(), request | {"audit_files": files})
    assert work.is_dir() and {p: p.read_bytes() for p in folder.parent.rglob("*") if p.is_file()} == before


def test_audit_leaves_independent_feature_eligible(repo):
    folder, _, key = finished(repo)
    assert by_kind(repo)["result"]["operation"] == "remove-result"
    job = reserve(repo, None)
    (Path(job["work"]).parent / "report.md").write_text("Quality assessment")
    invoke(repo, "finish", complete(job))
    assert by_kind(repo)["result"]["operation"] == "remove-result"


def test_intrinsically_invalid_without_history(repo):
    other, _ = workspace(repo)
    parent = git(repo, "rev-parse", "HEAD").stdout.strip()
    git(other, "commit", "--allow-empty", "-m", "subject")
    head = git(other, "rev-parse", "HEAD").stdout.strip()
    path = review_result(repo)
    spec = add_manifest(repo, other, path)
    target = {"commit_sha": head, "parent_sha": parent, "base_ref": None, "merge_base_sha": None}
    for filename in ["manifest.json", "envelope.json"]:
        f = path / filename
        data = json.loads(f.read_text())
        data["target"].update(target)
        if filename == "manifest.json":
            data.update(selector="commit")
            data["target"]["parent_number"] = 0
            data["repository"]["head_sha"] = head
        else:
            data["target"].update(selector="commit")
        f.write_text(json.dumps(data))
    assert not inspect(repo, feature=FEATURE)
    if not any(spec.iterdir()):
        spec.rmdir()
    git(repo, "worktree", "remove", str(other))
    git(repo, "branch", "-D", FEATURE)
    assert not inspect(repo, feature=FEATURE)


@pytest.mark.parametrize("guard", ["active", "pending"])
def test_detached_copy_without_feature_keeps_standalone_activity_checks(repo, guard):
    output = review_result(repo)
    path = cache_root(repo) / "mirrors/old"
    path.parent.mkdir(parents=True)
    git(repo, "clone", "--no-local", str(repo), str(path))
    git(path, "switch", "--detach")
    (copy,) = [r for r in inspect(repo) if r["kind"] == "legacy"]
    assert copy["feature"] is None and copy["operation"] == "remove-copy"
    assert "inactivity" in copy["reason"]
    if guard == "active":
        retained = Path(reserve(repo, None, [review_key(output)])["work"])
    else:
        retained = cache_root(repo) / "loops" / "pending.json"
        retained.parent.mkdir()
        retained.write_text(json.dumps({"status": "pending", "paths": [str(output), str(path)]}))
    rows = {Path(row["path"]): row for row in inspect(repo)}
    assert rows[output]["operation"] == "remove-result"
    assert rows[path]["operation"] is None
    invoke(repo, "apply", approval(copy), error="changed")
    assert output.is_dir() and path.is_dir() and retained.exists()


# Historical integration fixtures


@pytest.fixture
def bare_cache_repo(tmp_path, monkeypatch, windows_cache_root):
    """Start with an ordinary default branch and no feature delivery evidence."""
    import tempfile

    from tests.cleanup_support import setup_repo

    if windows_cache_root is not None:
        tmp_path = Path(tempfile.mkdtemp(dir=windows_cache_root, prefix=""))
    return setup_repo(tmp_path, monkeypatch)


def _commit_delivery(checkout, feature=FEATURE):
    docs = checkout / ".codexspec/specs" / feature
    docs.mkdir(parents=True, exist_ok=True)
    for name in ("requirements.md", "implementation.md", "review-code.md"):
        (docs / name).write_text(f"# {feature}\n", encoding="utf-8")
    git(checkout, "add", "--", str(docs))
    git(checkout, "commit", "-m", f"Deliver {feature}")


def _historical_delivery(repo):
    # The original reviews both preceded the first feature commit. Testing
    # ancestry of either reviewed HEAD would incorrectly pass before the merge.
    checkout, registration = workspace(repo)
    first = review_result(repo)
    add_manifest(repo, checkout, first)
    second = first.with_name("sha256-" + "b" * 64)
    shutil.copytree(first, second)
    envelope = second / "envelope.json"
    envelope.write_text(envelope.read_text().replace("a" * 64, "b" * 64))
    (second / "report.md").write_text("another review")
    loop = cache_root(repo) / "loops" / (FEATURE[:16] + ".json")
    loop.parent.mkdir()
    records = [
        {
            "round": f"{i:032x}",
            "fingerprint": review_key(folder),
            "scope": {"kind": "complete", "since": None},
            "verdict": "PASS",
        }
        for i, folder in enumerate((first, second), start=1)
    ]
    loop.write_text(
        json.dumps(
            {
                "rounds": records,
                "last_complete": review_key(second),
                "auto_maintenance": True,
                "pending": [],
                "obligations": [],
                "unfinished_maintenance": [],
            }
        )
    )
    _commit_delivery(checkout)
    git(repo, "merge", "--no-ff", "-m", "Integrate feature", FEATURE)
    before = inspect(repo, feature=FEATURE)
    git(repo, "worktree", "remove", str(checkout))
    git(repo, "branch", "-d", FEATURE)
    registration.unlink()
    return (first, second, loop), before


def test_historical_integration_single_proposal_after_retirement(bare_cache_repo):
    repo = bare_cache_repo
    locations, before = _historical_delivery(repo)
    after = inspect(repo, feature=FEATURE)
    for rows in (before, after):
        assert len(rows) == len(locations)
        assert {Path(r["path"]) for r in rows} == set(locations)
        assert all(r["merged"] is True and r["merge_evidence"] for r in rows)
        assert all(r["feature"] == FEATURE and r["bytes"] > 0 for r in rows)
    by_path = {Path(row["path"]): row for row in after}
    first, second, ledger_path = (by_path[p] for p in locations)
    grants = [
        approval(first, delete_result=first["fingerprint"]),
        approval(second, delete_result=second["fingerprint"]),
        approval(ledger_path, delete_ledger=ledger_path["id"]),
    ]
    for path, grant in zip(locations, grants, strict=True):
        outcome = invoke(repo, "apply", grant)
        assert outcome["status"] == "removed" and not path.exists()
        assert outcome["bytes_before"] == by_path[path]["bytes"] and outcome["bytes_after"] == 0
    assert inspect(repo, feature=FEATURE) == []
    assert (repo / ".codexspec/specs" / FEATURE / "review-code.md").is_file()


@pytest.mark.parametrize("state", ["initial", "unmerged", "retired"])
def test_historical_integration_needs_evidence_beyond_reviewed_head(bare_cache_repo, state):
    repo = bare_cache_repo
    checkout, registration = workspace(repo)
    result = review_result(repo)
    add_manifest(repo, checkout, result)
    if state != "initial":
        _commit_delivery(checkout)
    if state == "retired":
        git(repo, "worktree", "remove", str(checkout))
        git(repo, "branch", "-D", FEATURE)
        registration.unlink()
    (row,) = inspect(repo, feature=FEATURE)
    assert row["feature"] == FEATURE and row["merged"] is not True
    assert row["operation"] is None and row["merge_evidence"]
    if state == "unmerged":
        assert row["merged"] is False


@pytest.mark.parametrize("change", ["unmerged", "active", "pending", "same-timestamp"])
def test_historical_integration_rechecks_legacy_grants(bare_cache_repo, change):
    repo = bare_cache_repo
    locations, _ = _historical_delivery(repo)
    first, _, loop = locations
    rows = {Path(row["path"]): row for row in inspect(repo, feature=FEATURE)}
    result_grant = approval(rows[first], delete_result=review_key(first))
    ledger_grant = approval(rows[loop], delete_ledger=rows[loop]["id"])
    if change == "unmerged":
        checkout, _ = workspace(repo)
        git(checkout, "commit", "--allow-empty", "-m", "Unmerged work")
    elif change == "same-timestamp":
        _commit_delivery(repo, FEATURE[:16] + "-different")
    else:
        data = json.loads(loop.read_text())
        if change == "active":
            data["status"] = "active"
        else:
            data["unfinished_maintenance"] = [{"id": "M-001"}]
        loop.write_text(json.dumps(data))
    changed = {Path(row["path"]): row for row in inspect(repo)}
    invoke(repo, "apply", ledger_grant, error="changed")
    if change in ("active", "pending"):
        assert changed[first]["operation"] == "remove-result"
        assert changed[loop]["operation"] == "remove-ledger"
        invoke(repo, "apply", result_grant)
        invoke(repo, "apply", approval(changed[loop], delete_ledger=changed[loop]["id"]))
        assert not first.exists() and not loop.exists() and locations[1].is_dir()
    else:
        assert changed[loop]["operation"] is None
        if change == "unmerged":
            assert changed[first]["merged"] is False and changed[first]["operation"] is None
        invoke(repo, "apply", result_grant, error="changed")
        assert all(path.exists() for path in locations)


def test_legacy_numbered_round_does_not_block_another_feature(repo):
    result, loop, key = finished(repo)
    other = cache_root(repo) / "loops" / (OTHER[:16] + ".json")
    other.parent.mkdir()
    record = {"round": 1, "reservation": "b" * 32, "fingerprint": "sha256:" + "c" * 64}
    data = {"status": "active", "feature": OTHER, "rounds": [record]}
    other.write_text(json.dumps(data))
    rows = by_kind(repo)
    assert rows["result"]["operation"] == "remove-result"
    assert rows["ledger"]["operation"] == "remove-ledger"
    data["uses"] = [key]
    other.write_text(json.dumps(data))
    assert by_kind(repo)["result"]["operation"] == "remove-result"
    invoke(repo, "apply", approval(rows["result"], delete_result=key))
    assert not result.exists() and loop.exists() and other.is_file()


def test_legacy_selection_leaves_other_results_eligible(bare_cache_repo):
    repo = bare_cache_repo
    locations, _ = _historical_delivery(repo)
    first, second, loop = locations
    proposal = {Path(row["path"]): row for row in inspect(repo, feature=FEATURE)}
    invoke(repo, "apply", approval(proposal[first], delete_result=review_key(first)))
    invoke(repo, "apply", approval(proposal[loop], delete_ledger=proposal[loop]["id"]))
    (remaining,) = inspect(repo, feature=FEATURE)
    assert Path(remaining["path"]) == second and remaining["operation"] == "remove-result"
    assert not first.exists() and not loop.exists()


@pytest.mark.parametrize("layout", ["legacy", "current"])
@pytest.mark.parametrize("held", [False, True])
def test_merge_controls_work_only_removal(bare_cache_repo, layout, held):
    repo = bare_cache_repo
    checkout, _ = workspace(repo)
    job = reserve(repo) if layout == "current" else invoke(repo, "begin", {"feature": FEATURE})
    work = Path(job["work"])
    (work / "review.txt").write_text("private work")
    if held:
        invoke(repo, "finish", {"round": job["round"], "token": job["token"], "hold": "requested"})
    (unknown,) = inspect(repo, feature=FEATURE)
    assert unknown["merged"] is None and unknown["operation"] is None
    _commit_delivery(checkout)
    (before,) = inspect(repo, feature=FEATURE)
    assert before["merged"] is False and before["operation"] is None
    assert work.is_dir()
    git(repo, "merge", "--no-ff", "-m", "Integrate feature", FEATURE)
    (after,) = inspect(repo, feature=FEATURE)
    assert after["merged"] is True and after["state"] == ("retained" if held else "active")
    assert after["operation"] == ("release-hold" if held else "remove-copy")
    if held:
        invoke(repo, "apply", approval(after), error="hold")
    options = {"release_hold": job["round"]} if held else {}
    grant = approval(after, **options)
    del grant["dependencies_clear"]
    result = invoke(repo, "apply", grant)
    assert result["status"] == "removed" and not work.parent.exists()


def test_direct_review_after_merge_without_workflow_records(bare_cache_repo):
    repo = bare_cache_repo
    checkout, registration = workspace(repo)
    docs = checkout / ".codexspec/specs" / FEATURE
    docs.mkdir(parents=True)
    (docs / "requirements.md").write_text("# Direct review feature")
    (checkout / "revision.txt").write_text("version two")
    git(checkout, "add", "--", str(docs), "revision.txt")
    git(checkout, "commit", "-m", "Deliver directly reviewed change")
    job = reserve(checkout)
    output = scoped_result(repo, job)
    publish(checkout, job, output)
    invoke(checkout, "finish", complete(job))
    (before,) = inspect(repo, feature=FEATURE)
    assert before["merged"] is False and before["operation"] is None
    git(repo, "merge", "--no-ff", "-m", "Integrate feature", FEATURE)
    (after,) = inspect(repo, feature=FEATURE)
    assert after["merged"] is True and after["operation"] == "remove-result"
    git(repo, "worktree", "remove", str(checkout))
    git(repo, "branch", "-d", FEATURE)
    registration.unlink()
    (retired,) = inspect(repo, feature=FEATURE)
    assert retired["merged"] is True and retired["operation"] == "remove-result"
    invoke(repo, "apply", approval(retired, delete_result=review_key(output)))
    assert not output.exists() and (repo / "revision.txt").read_text() == "version two"


def test_active_unbound_round_only_releases_work_and_keeps_evidence_visible(repo):
    job = reserve(repo)
    work = Path(job["work"])
    output = scoped_result(repo, job)
    note = output / "unknown.txt"
    note.write_text("retained")
    (row,) = inspect(repo, feature=FEATURE)
    assert row["merged"] is True and row["operation"] == "remove-copy"
    outcome = invoke(repo, "apply", approval(row))
    assert outcome["evidence_retained"] is True and not work.exists()
    assert (output / "report.md").read_text() == "report" and note.read_text() == "retained"
    (remaining,) = inspect(repo, feature=FEATURE)
    assert Path(remaining["path"]) == output and remaining["operation"] is None


@pytest.mark.parametrize("attempt", ["legacy-held", "current-inconclusive"])
def test_unpublished_attempt_keeps_other_merged_grants_eligible(repo, attempt):
    _commit_delivery(repo, OTHER)
    result, loop, key = finished(repo)
    original = by_kind(repo)
    if attempt == "legacy-held":
        job = invoke(repo, "begin", {"feature": OTHER})
        output = review_result(repo, OTHER)
        invoke(repo, "finish", {"round": job["round"], "token": job["token"], "hold": "reproduction"})
        record = ledger(
            cache_root(repo) / "loops" / (OTHER[:16] + ".json"), [review_key(output)], feature=OTHER, status="active"
        )
        data = json.loads(record.read_text())
        data["rounds"][0]["round"] = job["round"]
    else:
        job = reserve(repo, OTHER)
        record = ledger(
            Path(job["scope"]) / "loop.json", [], feature=OTHER, repository=job["repository"], status="active"
        )
        data = json.loads(record.read_text())
        data["rounds"] = [{"round": job["round"], "verdict": "INCONCLUSIVE", "fingerprint": None}]
    record.write_text(json.dumps(data))
    rows = {Path(row["path"]): row for row in inspect(repo)}
    assert rows[result]["operation"] == "remove-result" and rows[loop]["operation"] == "remove-ledger"
    assert rows[record]["feature"] == OTHER and rows[record]["operation"] == "remove-ledger"
    work = Path(job["work"])
    assert rows[work.parent]["operation"] == ("release-hold" if attempt == "legacy-held" else "remove-copy")
    invoke(repo, "apply", approval(original["result"], delete_result=key))
    invoke(repo, "apply", approval(original["ledger"], delete_ledger=original["ledger"]["id"]))
    assert not result.exists() and not loop.exists() and record.is_file() and work.is_dir()
    if attempt == "legacy-held":
        assert output.is_dir() and rows[output]["operation"] == "remove-result"


@pytest.mark.parametrize("switch_back", [False, True], ids=["other-branch", "source-returned"])
def test_detached_mirror_of_unmerged_work_does_not_belong_to_merged_feature(repo, switch_back):
    checkout, _ = workspace(repo)
    git(checkout, "switch", "-c", OTHER)
    _commit_delivery(checkout, OTHER)
    mirror = cache_root(repo) / "mirrors/old"
    mirror.parent.mkdir(parents=True)
    git(repo, "clone", "--no-local", "--branch", OTHER, str(checkout), str(mirror))
    git(mirror, "switch", "--detach")
    if switch_back:
        git(checkout, "switch", FEATURE)

    # The mirror still contains OTHER's own commit, even after the source switches back.
    tip = git(mirror, "rev-parse", "HEAD").stdout.strip()
    assert git(repo, "rev-list", f"{FEATURE}..{OTHER}").stdout.splitlines() == [tip]
    (row,) = inspect(repo)
    assert Path(row["path"]) == mirror and row["operation"] is None
    assert inspect(repo, feature=FEATURE) == []


def test_detached_mirror_grant_expires_when_source_switches_branch(repo):
    checkout, _ = workspace(repo)
    mirror = cache_root(repo) / "mirrors/old"
    mirror.parent.mkdir(parents=True)
    git(repo, "clone", "--no-local", "--branch", FEATURE, str(checkout), str(mirror))
    git(mirror, "switch", "--detach")
    (row,) = inspect(repo, feature=FEATURE)
    assert Path(row["path"]) == mirror and row["operation"] == "remove-copy"
    grant = approval(row)
    grant.pop("dependencies_clear")

    # Keep the approved feature tip and mirror unchanged. Only the source branch changes.
    git(checkout, "switch", "-c", OTHER)
    invoke(repo, "apply", grant, error="changed")
    assert (mirror / ".git/HEAD").is_file()


@pytest.mark.parametrize("from_linked", [False, True], ids=["primary-to-linked", "linked-to-primary"])
def test_uncommitted_relative_feature_override(repo, from_linked):
    import os

    linked, _ = workspace(repo)
    source, context = (linked, repo) if from_linked else (repo, linked)
    job = reserve(source)
    folder = scoped_result(repo, job)
    spec = add_manifest(repo, context, folder)
    override = Path(os.path.relpath(spec, source))
    assert override.parts[0] == ".." and (source / override).samefile(spec)

    envelope = folder / "envelope.json"
    result = json.loads(envelope.read_bytes())
    result["target"].update(selector="uncommitted", base_ref=None, merge_base_sha=None, complete_feature=False)
    result["requirements_coverage"]["status"] = "partial"
    envelope.write_text(json.dumps(result))

    manifest = folder / "manifest.json"
    data = json.loads(manifest.read_bytes())
    data["selector"] = "uncommitted"
    data["target"].update(base_ref=None, base_sha=None, merge_base_sha=None, complete_feature=False)
    data["repository"].update(root=str(source), current_branch=git(source, "branch", "--show-current").stdout.strip())
    request = {"round": job["round"], "token": job["token"], "fingerprint": review_key(folder)}

    # A detour back through the feature directory and a different checkout with
    # the same feature name must both fail before the canonical argument binds.
    for invalid in (override / ".." / FEATURE, Path(".codexspec/specs") / FEATURE):
        data["arguments"] = {"feature_override": str(invalid)}
        manifest.write_text(json.dumps(data))
        invoke(source, "bind-result", request, error="feature")
        assert not (folder / "review-origin.json").exists()

    data["arguments"] = {"feature_override": str(override)}
    manifest.write_text(json.dumps(data))
    assert publish(source, job, folder)["status"] == "bound"
    invoke(source, "finish", complete(job))
    git(repo, "worktree", "remove", str(linked))
    (row,) = inspect(repo, feature=FEATURE)
    assert Path(row["path"]) == folder and row["operation"] == "remove-result"
    invoke(repo, "apply", approval(row, delete_result=review_key(folder)))
    assert not folder.exists()


@pytest.mark.parametrize("first_review", [True, False], ids=["before-first-commit", "ancestor"])
def test_detached_mirror_at_shared_commit_preserves_branch_identity(repo, first_review):
    checkout, _ = workspace(repo)
    shared = git(repo, "rev-parse", "HEAD").stdout.strip()
    git(checkout, "switch", "-c", OTHER)
    if not first_review:
        _commit_delivery(checkout, OTHER)
    mirror = cache_root(repo) / "mirrors/old"
    mirror.parent.mkdir(parents=True)
    git(repo, "clone", "--local", "--no-hardlinks", "--no-checkout", str(checkout), str(mirror))
    git(mirror, "switch", "--detach", shared)
    assert git(mirror, "for-each-ref", "--format=%(refname:short)", "refs/heads").stdout.strip() == OTHER
    if first_review:
        _commit_delivery(checkout, OTHER)
    git(checkout, "switch", FEATURE)

    # Both branches contain the selected commit. Only OTHER created the copy.
    assert git(repo, "merge-base", "--is-ancestor", OTHER, "main", check=False).returncode == 1
    (row,) = inspect(repo)
    assert Path(row["path"]) == mirror and row["operation"] is None
    assert inspect(repo, feature=FEATURE) == []


@pytest.mark.parametrize("linked", [False, True], ids=["primary", "custom-worktree"])
def test_detached_feature_mirror_outside_managed_workspaces(bare_cache_repo, linked):
    repo = bare_cache_repo
    source = repo
    if linked:
        source = repo.parent / "custom"
        git(repo, "switch", "--detach")  # Leave main available to the linked checkout.
        git(repo, "worktree", "add", "-b", FEATURE, str(source), "main")
    else:
        git(source, "switch", "-c", FEATURE)
    _commit_delivery(source)
    mirror = cache_root(repo) / "mirrors/old"
    mirror.parent.mkdir(parents=True)
    git(repo, "clone", "--local", "--no-hardlinks", "--no-checkout", str(source), str(mirror))
    git(mirror, "switch", "--detach", "HEAD")
    if linked:
        git(mirror, "pack-refs", "--all", "--prune")
        assert not (mirror / ".git/refs/heads" / FEATURE).exists()
    assert git(mirror, "branch", "--show-current").stdout.strip() == ""
    assert git(mirror, "for-each-ref", "--format=%(refname:short)", "refs/heads").stdout.strip() == FEATURE
    assert git(repo, "merge-base", "--is-ancestor", FEATURE, "main", check=False).returncode == 1

    (row,) = inspect(repo)
    assert Path(row["path"]) == mirror and row["feature"] == FEATURE
    assert row["merged"] is False and row["operation"] is None
    assert inspect(repo, feature=FEATURE) == [row]
    assert inspect(repo, feature=OTHER) == []

    # Returning to main cannot convert the feature's private copy to an idle standalone review.
    git(source, "switch", "main")
    (switched,) = inspect(repo)
    assert Path(switched["path"]) == mirror and switched["operation"] is None
    git(source, "merge", "--ff-only", FEATURE)
    (merged,) = inspect(repo, feature=FEATURE)
    assert merged["merged"] is True and merged["operation"] == "remove-copy"
    grant = approval(merged)
    grant.pop("dependencies_clear")
    invoke(repo, "apply", {**grant, "authorized": False}, error="authorization")
    assert (mirror / ".git/HEAD").is_file()
    assert invoke(repo, "apply", grant)["status"] == "removed"
    assert not mirror.exists() and (source / ".codexspec/specs" / FEATURE / "requirements.md").is_file()
