"""Regression checks for exact review inventory and failed Git reads."""

import json
import os
import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
RESOLVER = ROOT / "scripts/bash/review-context.sh"


@unittest.skipIf(os.name == "nt", "Bash and POSIX filename fixtures")
class ReviewContextTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory(prefix="review-context-")
        self.addCleanup(self.temp.cleanup)
        self.base = Path(self.temp.name)
        self.repo = self.base / "repo"
        self.repo.mkdir()
        self.env = {key: value for key, value in os.environ.items() if not key.startswith("GIT_")}
        self.env["TMPDIR"] = str(self.base)
        self.real_git = shutil.which("git")
        self.git("init", "-b", "main")
        self.git("config", "user.name", "Review fixture")
        self.git("config", "user.email", "review-fixture@example.invalid")
        self.git("config", "commit.gpgsign", "false")
        hooks = self.base / "hooks"
        hooks.mkdir()
        self.git("config", "core.hooksPath", str(hooks))
        (self.repo / "old name.txt").write_text("original\n")
        (self.repo / "tracked.txt").write_text("original\n")
        self.git("add", ".")
        self.git("commit", "--no-gpg-sign", "-m", "fixture")
        self.git("checkout", "-b", "feature")

    def git(self, *args):
        return subprocess.run([self.real_git, *args], cwd=self.repo, env=self.env, capture_output=True, check=True)

    def resolve(self, *args, env=None):
        result = subprocess.run(
            ["/bin/bash", str(RESOLVER), *args],
            cwd=self.repo,
            env=env or self.env,
            capture_output=True,
            text=True,
            timeout=15,
        )
        return result, json.loads(result.stdout)

    def assert_resolution_error(self, result, manifest):
        self.assertNotEqual(result.returncode, 0, result.stdout)
        self.assertEqual(manifest["status"], "error")
        self.assertNotIn("inventory", manifest)
        self.assertNotIn("target", manifest)

    def test_s601_exact_paths_rename_and_all_uncommitted_segments(self):
        renamed = "renamed space.txt"
        untracked = "new line\n\u4e2d\u6587.txt"
        self.git("mv", "old name.txt", renamed)
        (self.repo / "tracked.txt").write_text("modified\n")
        (self.repo / untracked).write_text("new\n")
        result, manifest = self.resolve("--uncommitted")
        self.assertEqual(result.returncode, 0, result.stderr)
        records = {item["path"]: item for item in manifest["inventory"]}
        self.assertEqual(set(records), {renamed, "tracked.txt", untracked})
        self.assertEqual(records[renamed]["old_path"], "old name.txt")
        self.assertEqual(records[renamed]["status"], "R")
        self.assertEqual(records[renamed]["segments"], ["staged"])
        self.assertEqual(records["tracked.txt"]["segments"], ["unstaged"])
        self.assertEqual(records[untracked]["segments"], ["untracked"])
        self.assertEqual(manifest["counts"]["total"], 3)

    def test_s602_corrupt_alternate_index_fails_closed(self):
        original_index = (self.repo / ".git/index").read_bytes()
        broken = self.base / "broken-index"
        broken.write_bytes(b"broken")
        env = dict(self.env, GIT_INDEX_FILE=str(broken))
        for selector in [("--uncommitted",), ("--base", "main"), ("--committed", "--base", "main")]:
            with self.subTest(selector=selector):
                result, manifest = self.resolve(*selector, env=env)
                self.assert_resolution_error(result, manifest)
        self.assertEqual((self.repo / ".git/index").read_bytes(), original_index)

    def failing_git_env(self, prefix):
        bin_dir = self.base / "bin"
        bin_dir.mkdir(exist_ok=True)
        wrapper = bin_dir / "git"
        wrapper.write_text(
            "#!/usr/bin/env python3\n"
            "import json, os, sys\n"
            "prefix = json.loads(os.environ['REVIEW_FAIL_PREFIX'])\n"
            "if sys.argv[1:1 + len(prefix)] == prefix:\n"
            "    sys.stdout.buffer.write(b'M\\0partial.txt\\0')\n"
            "    sys.stderr.write('fixture Git read failure\\n')\n"
            "    sys.exit(128)\n"
            "os.execv(os.environ['REVIEW_REAL_GIT'], "
            "[os.environ['REVIEW_REAL_GIT'], *sys.argv[1:]])\n"
        )
        wrapper.chmod(0o755)
        return dict(
            self.env,
            PATH=str(bin_dir) + os.pathsep + self.env["PATH"],
            REVIEW_REAL_GIT=self.real_git,
            REVIEW_FAIL_PREFIX=json.dumps(prefix),
        )

    def test_s603_every_inventory_producer_failure_is_rejected(self):
        cases = [
            (["diff", "--cached", "--name-status"], ["--uncommitted"]),
            (["diff", "--name-status"], ["--uncommitted"]),
            (["ls-files", "--others", "--exclude-standard", "-z"], ["--uncommitted"]),
            (["diff", "--name-status"], ["--committed", "--base", "main"]),
        ]
        for prefix, args in cases:
            with self.subTest(prefix=prefix, args=args):
                result, manifest = self.resolve(*args, env=self.failing_git_env(prefix))
                self.assert_resolution_error(result, manifest)
                self.assertFalse(list(self.base.glob("codexspec-review.*")))

    def test_s604_completeness_probe_failures_are_rejected(self):
        for prefix in [
            ["diff", "--quiet"],
            ["diff", "--cached", "--quiet"],
            ["ls-files", "--others", "--exclude-standard", "-z"],
        ]:
            with self.subTest(prefix=prefix):
                result, manifest = self.resolve("--committed", "--base", "main", env=self.failing_git_env(prefix))
                self.assert_resolution_error(result, manifest)

    def test_s605_clean_and_dirty_committed_completeness(self):
        result, manifest = self.resolve("--committed", "--base", "main")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertTrue(manifest["target"]["complete_feature"])
        self.assertTrue(manifest["target"]["empty"])
        (self.repo / "untracked.txt").write_text("new\n")
        result, manifest = self.resolve("--committed", "--base", "main")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertFalse(manifest["target"]["complete_feature"])

    def test_s606_missing_temp_directory_is_an_explicit_error(self):
        env = dict(self.env, TMPDIR=str(self.base / "missing"))
        result, manifest = self.resolve("--uncommitted", env=env)
        self.assert_resolution_error(result, manifest)

    def test_s607_all_json_control_characters_round_trip(self):
        names = {"control-" + chr(code) + ".txt" for code in range(1, 32)}
        for name in names:
            (self.repo / name).write_text("new\n")
        result, manifest = self.resolve("--uncommitted")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual({x["path"] for x in manifest["inventory"]}, names)

    def test_s608_commit_objects_ignore_excluded_current_state(self):
        link = self.repo / "selected-link"
        blob = self.repo / "selected-blob"
        link.symlink_to("tracked.txt")
        blob.write_bytes(b"\x00binary-data")
        self.git("add", ".")
        self.git("commit", "--no-gpg-sign", "-m", "selected objects")
        selected = self.git("rev-parse", "HEAD").stdout.decode().strip()
        link.unlink()
        link.write_text("regular now\n")
        blob.write_text("text now\n")
        self.git("add", ".")
        self.git("commit", "--no-gpg-sign", "-m", "newer objects")
        result, manifest = self.resolve("--commit", selected)
        self.assertEqual(result.returncode, 0, result.stderr)
        records = {x["path"]: x for x in manifest["inventory"]}
        self.assertEqual(
            (records["selected-link"]["object_mode"], records["selected-link"]["kind"]), ("120000", "symlink")
        )
        self.assertEqual(records["selected-blob"]["kind"], "binary")

        # Commit-limited HEAD must ignore a staged and worktree type replacement.
        link.unlink()
        link.symlink_to("tracked.txt")
        self.git("add", "selected-link")
        result, manifest = self.resolve("--committed", "--base", "main")
        self.assertEqual(result.returncode, 0, result.stderr)
        record = next(x for x in manifest["inventory"] if x["path"] == "selected-link")
        self.assertEqual((record["object_mode"], record["kind"]), ("100644", "file"))

    def test_s609_local_slash_baselines_preserve_committed_scope(self):
        (self.repo / "must-review.txt").write_text("committed change\n")
        self.git("add", ".")
        self.git("commit", "--no-gpg-sign", "-m", "reviewed change")
        for base in ["release/feature", "origin/feature"]:
            self.git("branch", base, "main")
            for spelling in [base, "refs/heads/" + base]:
                with self.subTest(base=spelling, context="feature"):
                    result, manifest = self.resolve("--base", spelling)
                    self.assertEqual(result.returncode, 0, result.stderr)
                    self.assertTrue(manifest["target"]["complete_feature"])
                    self.assertEqual({x["path"] for x in manifest["inventory"]}, {"must-review.txt"})
            self.git("checkout", base)
            (self.repo / "only-untracked.txt").write_text("new\n")
            with self.subTest(base=base, context="base"):
                result, manifest = self.resolve("--base", base)
                self.assertEqual(result.returncode, 0, result.stderr)
                self.assertFalse(manifest["target"]["complete_feature"])
                self.assertEqual({x["path"] for x in manifest["inventory"]}, {"only-untracked.txt"})
            (self.repo / "only-untracked.txt").unlink()
            self.git("checkout", "feature")

    def test_s610_empty_options_and_oversized_parent_are_structured_errors(self):
        (self.repo / "later.txt").write_text("non-root commit\n")
        self.git("add", ".")
        self.git("commit", "--no-gpg-sign", "-m", "later")
        selected = self.git("rev-parse", "HEAD").stdout.decode().strip()
        cases = [(option, "") for option in ["--base", "--parent", "--feature", "--focus", "--commit"]]
        cases.extend(
            [
                ("--uncommitted", "--parent", ""),
                ("--uncommitted", "--base", ""),
                ("--base", "", "--base", "main"),
                ("--commit", selected, "--parent", "9" * 60),
            ]
        )
        for args in cases:
            with self.subTest(args=args):
                result, manifest = self.resolve(*args)
                self.assert_resolution_error(result, manifest)

    def test_s611_configured_slash_remote_and_tracking_baselines(self):
        self.git("remote", "add", "team/origin", str(self.repo))
        (self.repo / "shared-base.txt").write_text("already in remote base\n")
        self.git("add", ".")
        self.git("commit", "--no-gpg-sign", "-m", "remote base")
        base = self.git("rev-parse", "HEAD").stdout.decode().strip()
        self.git("update-ref", "refs/remotes/team/origin/trunk", base)
        self.git("symbolic-ref", "refs/remotes/team/origin/HEAD", "refs/remotes/team/origin/trunk")
        (self.repo / "must-review.txt").write_text("reviewed change\n")
        self.git("add", ".")
        self.git("commit", "--no-gpg-sign", "-m", "topic")
        selected = self.git("rev-parse", "HEAD").stdout.decode().strip()
        self.git("update-ref", "refs/remotes/team/origin/topic", selected)
        self.git("branch", "--set-upstream-to=team/origin/topic", "feature")
        result, manifest = self.resolve()
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(manifest["target"]["base_sha"], base)
        self.assertEqual({x["path"] for x in manifest["inventory"]}, {"must-review.txt"})
        self.git("checkout", "-b", "trunk", base)
        for ref in ["team/origin/trunk", "refs/remotes/team/origin/trunk"]:
            with self.subTest(ref=ref):
                result, manifest = self.resolve("--base", ref)
                self.assertEqual(result.returncode, 0, result.stderr)
                self.assertFalse(manifest["target"]["complete_feature"])

    def test_s612_branch_baselines_are_not_shadowed_by_tags(self):
        base = self.git("rev-parse", "refs/heads/main").stdout.decode().strip()
        (self.repo / "must-review.txt").write_text("committed change\n")
        self.git("add", ".")
        self.git("commit", "--no-gpg-sign", "-m", "selected change")
        self.git("tag", "main")

        def check(args):
            with self.subTest(args=args):
                result, manifest = self.resolve(*args)
                self.assertEqual(result.returncode, 0, result.stderr)
                self.assertEqual(manifest["target"]["base_sha"], base)
                self.assertEqual({x["path"] for x in manifest["inventory"]}, {"must-review.txt"})

        for args in [(), ("--base", "main"), ("--committed", "--base", "main"), ("--base", "refs/heads/main")]:
            check(args)
        self.git("remote", "add", "origin", str(self.repo))
        self.git("update-ref", "refs/remotes/origin/main", base)
        self.git("symbolic-ref", "refs/remotes/origin/HEAD", "refs/remotes/origin/main")
        self.git("tag", "origin/main")
        self.git("tag", "origin/HEAD")
        for selector in [(), ("--committed",)]:
            for ref in ["origin/main", "origin/HEAD", "refs/remotes/origin/main"]:
                check((*selector, "--base", ref))
        check(())
        self.git("symbolic-ref", "--delete", "refs/remotes/origin/HEAD")
        check(())

    def test_s613_worktree_type_replacements_use_current_material(self):
        path = self.repo / "selected-link"
        path.symlink_to("tracked.txt")
        self.git("add", "selected-link")
        self.git("commit", "--no-gpg-sign", "-m", "selected symlink")
        for data, kind in [(b"ordinary text\n", "file"), (b"binary\x00payload", "binary")]:
            path.unlink()
            path.write_bytes(data)
            for args in [(), ("--uncommitted",)]:
                with self.subTest(kind=kind, args=args):
                    result, manifest = self.resolve(*args)
                    self.assertEqual(result.returncode, 0, result.stderr)
                    record = next(x for x in manifest["inventory"] if x["path"] == "selected-link")
                    self.assertEqual(record["kind"], kind)
        target = self.repo / "tracked.txt"
        target.unlink()
        target.symlink_to("old name.txt")
        for args in [(), ("--uncommitted",)]:
            result, manifest = self.resolve(*args)
            self.assertEqual(result.returncode, 0, result.stderr)
            record = next(x for x in manifest["inventory"] if x["path"] == "tracked.txt")
            self.assertEqual(record["kind"], "symlink")

    def test_s614_documented_entry_is_executable(self):
        result = subprocess.run(
            [str(RESOLVER), "--uncommitted"], cwd=self.repo, env=self.env, capture_output=True, text=True, timeout=15
        )
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(json.loads(result.stdout)["status"], "ok")

    def test_s615_submodule_ignore_cannot_hide_selected_changes(self):
        child = self.base / "child"
        child.mkdir()

        def child_git(*args, cwd=child):
            return subprocess.run([self.real_git, *args], cwd=cwd, env=self.env, capture_output=True, check=True)

        child_git("init", "-b", "main")
        child_git("config", "user.name", "Submodule fixture")
        child_git("config", "user.email", "fixture@example.invalid")
        child_git("config", "commit.gpgsign", "false")
        child_git("config", "core.hooksPath", str(self.base / "hooks"))
        (child / "file.txt").write_text("one")
        child_git("add", ".")
        child_git("commit", "--no-gpg-sign", "-m", "one")
        self.git("-c", "protocol.file.allow=always", "submodule", "add", str(child), "dependency")
        self.git("config", "-f", ".gitmodules", "submodule.dependency.ignore", "all")
        self.git("add", ".gitmodules", "dependency")
        self.git("commit", "--no-gpg-sign", "-m", "dependency")
        base = self.git("rev-parse", "HEAD").stdout.decode().strip()
        self.git("branch", "baseline", base)
        (child / "file.txt").write_text("two")
        child_git("add", ".")
        child_git("commit", "--no-gpg-sign", "-m", "two")
        child_git("-c", "protocol.file.allow=always", "fetch", "origin", cwd=self.repo / "dependency")
        child_git("checkout", "origin/main", cwd=self.repo / "dependency")
        self.git("config", "diff.ignoreSubmodules", "all")

        def selected(*args):
            result, manifest = self.resolve(*args)
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertIn("dependency", {e["path"] for e in manifest["inventory"]}, args)

        for args in [("--uncommitted",), ("--base", "baseline")]:
            selected(*args)
        # Explicitly stage the ignored submodule, including on newer Git versions.
        self.git("add", "--force", "dependency")
        staged = self.git("rev-parse", ":dependency").stdout.strip()
        self.assertEqual(staged, child_git("rev-parse", "HEAD").stdout.strip())
        self.assertNotEqual(staged, self.git("rev-parse", "HEAD:dependency").stdout.strip())
        for args in [("--uncommitted",), ("--base", "baseline")]:
            selected(*args)
        self.git(
            "-c",
            "diff.ignoreSubmodules=none",
            "-c",
            "submodule.dependency.ignore=none",
            "commit",
            "--no-gpg-sign",
            "-m",
            "advance dependency",
        )
        commit = self.git("rev-parse", "HEAD").stdout.decode().strip()
        for args in [("--base", "baseline"), ("--committed", "--base", "baseline"), ("--commit", commit)]:
            selected(*args)

    def test_required_selected_object_reads_fail_closed(self):
        (self.repo / "blob.bin").write_bytes(b"binary\x00payload")
        self.git("add", ".")
        self.git("commit", "-m", "selected binary")
        selected = self.git("rev-parse", "HEAD").stdout.decode().strip()
        for prefix in (["--literal-pathspecs", "ls-tree"], ["cat-file", "blob"], ["rev-list", "--parents"]):
            with self.subTest(prefix=prefix):
                result, manifest = self.resolve("--commit", selected, env=self.failing_git_env(prefix))
                self.assert_resolution_error(result, manifest)

    def test_failed_current_content_read_is_structured(self):
        (self.repo / "tracked.txt").write_text("changed\n")
        binary_dir = self.base / "bad-reader"
        binary_dir.mkdir()
        wrapper = binary_dir / "grep"
        wrapper.write_text("#!/bin/sh\nexit 2\n")
        wrapper.chmod(0o755)
        env = dict(self.env, PATH=str(binary_dir) + os.pathsep + self.env["PATH"])
        result, manifest = self.resolve("--uncommitted", env=env)
        self.assert_resolution_error(result, manifest)

    def test_current_gitlink_replacements_use_current_material(self):
        gitlink_sha = self.git("rev-parse", "HEAD").stdout.decode().strip()
        self.git("update-index", "--add", "--cacheinfo", f"160000,{gitlink_sha},dependency")
        self.git("commit", "--no-gpg-sign", "-m", "gitlink fixture")
        selected = self.git("rev-parse", "HEAD").stdout.decode().strip()
        path = self.repo / "dependency"
        replacements = [
            (b"ordinary text\n", "file"),
            (b"binary\x00payload", "binary"),
        ]
        for data, expected_kind in replacements:
            path.unlink(missing_ok=True)
            path.write_bytes(data)
            for args in [(), ("--uncommitted",)]:
                with self.subTest(expected_kind=expected_kind, args=args):
                    result, manifest = self.resolve(*args)
                    self.assertEqual(result.returncode, 0, result.stderr)
                    record = next(item for item in manifest["inventory"] if item["path"] == "dependency")
                    self.assertEqual(record["kind"], expected_kind)
            historical, manifest = self.resolve("--commit", selected)
            self.assertEqual(historical.returncode, 0, historical.stderr)
            record = next(item for item in manifest["inventory"] if item["path"] == "dependency")
            self.assertEqual(record["kind"], "submodule")

        path.unlink()
        path.symlink_to("tracked.txt")
        for args in [(), ("--uncommitted",)]:
            result, manifest = self.resolve(*args)
            self.assertEqual(result.returncode, 0, result.stderr)
            record = next(item for item in manifest["inventory"] if item["path"] == "dependency")
            self.assertEqual(record["kind"], "symlink")

    def test_required_branch_identity_reads_fail_closed(self):
        (self.repo / "feature.txt").write_text("feature\n")
        self.git("add", "feature.txt")
        self.git("commit", "--no-gpg-sign", "-m", "feature")
        self.git("tag", "main")
        for prefix, args in [
            (["branch", "--show-current"], ["--base", "main"]),
            (["show-ref", "--verify", "--quiet", "refs/heads/main"], ["--committed", "--base", "main"]),
        ]:
            with self.subTest(prefix=prefix):
                result, manifest = self.resolve(*args, env=self.failing_git_env(prefix))
                self.assert_resolution_error(result, manifest)


if __name__ == "__main__":
    unittest.main()
