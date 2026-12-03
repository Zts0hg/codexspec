"""Run with Python 3.11+: exact-index checks for both standalone helper copies."""

import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
HELPERS = [ROOT / "src/codexspec/commit_runtime.py"]


class CommitStagedHelperTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        if sys.version_info < (3, 11):
            raise RuntimeError("Standalone helper tests require Python 3.11+")

    def setUp(self):
        temp = tempfile.TemporaryDirectory(prefix="staged-helper-")
        self.addCleanup(temp.cleanup)
        self.base = Path(temp.name)
        self.repo = self.base / "repo"
        self.repo.mkdir()
        self.env = {k: v for k, v in os.environ.items() if not k.startswith("GIT_")}
        self.real_git = shutil.which("git")
        self.git("init", "-b", "main")
        self.git("config", "user.name", "Commit fixture")
        self.git("config", "user.email", "commit-fixture@example.invalid")
        self.git("config", "commit.gpgsign", "false")
        (self.base / "hooks").mkdir()
        self.git("config", "core.hooksPath", str(self.base / "hooks"))
        (self.repo / "seed").write_text("a\n")
        self.git("add", "seed")
        self.git("commit", "-m", "seed")
        self.first = self.git("rev-parse", "HEAD")
        (self.repo / "seed").write_text("b\n")
        self.git("add", "seed")
        self.git("commit", "-m", "second")
        self.second = self.git("rev-parse", "HEAD")
        (self.repo / ".gitmodules").write_text(
            '[submodule "module"]\n\tpath = module\n\turl = https://example.invalid/module\n'
        )
        self.git("add", ".gitmodules")
        self.git("update-index", "--add", "--cacheinfo", "160000," + self.first + ",module")
        self.git("commit", "-m", "gitlink baseline")
        self.head = self.git("rev-parse", "HEAD")

    def git(self, *args):
        return subprocess.run(
            [self.real_git, "-C", str(self.repo), *args],
            env=self.env,
            check=True,
            capture_output=True,
            text=True,
            timeout=20,
        ).stdout.strip()

    def helper(self, helper, action="snapshot", body=None, env=None):
        return subprocess.run(
            [sys.executable, "-I", "-S", str(helper), action],
            cwd=self.repo,
            env=env or self.env,
            input=None if body is None else json.dumps(body),
            capture_output=True,
            text=True,
            timeout=30,
        )

    def unset(self, *args):
        result = subprocess.run(
            [self.real_git, "-C", str(self.repo), "config", *args], env=self.env, capture_output=True, timeout=20
        )
        self.assertIn(result.returncode, (0, 5), result.stderr)

    def assert_snapshot(self, helper, env=None):
        result = self.helper(helper, env=env)
        self.assertEqual(result.returncode, 0, result.stderr)
        data = json.loads(result.stdout)
        self.assertNotIn("default_message", data)
        self.assertNotEqual(data["tree"], self.git("rev-parse", "HEAD^{tree}"))
        return data

    def test_gitlink_update_ignores_presentation_policies(self):
        self.git("update-index", "--cacheinfo", "160000," + self.second + ",module")
        for policy in ("diff", "local-submodule", "gitmodules"):
            self.unset("--unset-all", "diff.ignoreSubmodules")
            self.unset("--unset-all", "submodule.module.ignore")
            if policy == "diff":
                self.git("config", "diff.ignoreSubmodules", "all")
            elif policy == "local-submodule":
                self.git("config", "submodule.module.ignore", "all")
            else:
                self.git("config", "-f", ".gitmodules", "submodule.module.ignore", "all")
            for helper in HELPERS:
                with self.subTest(policy=policy, helper=str(helper.relative_to(ROOT))):
                    self.assert_snapshot(helper)

    def test_gitlink_addition_and_deletion_are_content(self):
        self.git("config", "diff.ignoreSubmodules", "all")
        for change in ("add", "delete"):
            self.git("read-tree", "HEAD")
            if change == "add":
                self.git("update-index", "--add", "--cacheinfo", "160000," + self.second + ",new-module")
            else:
                self.git("update-index", "--force-remove", "module")
            for helper in HELPERS:
                with self.subTest(change=change, helper=str(helper.relative_to(ROOT))):
                    self.assert_snapshot(helper)

    def test_contentful_merge_uses_analyzed_message_and_finishes(self):
        self.git("checkout", "-b", "topic")
        self.git("update-index", "--cacheinfo", "160000," + self.second + ",module")
        self.git("commit", "-m", "topic pointer")
        self.git("checkout", "main")
        self.git("commit", "--allow-empty", "-m", "main history")
        main = self.git("rev-parse", "HEAD")
        self.git("config", "diff.ignoreSubmodules", "all")
        for helper in HELPERS:
            with self.subTest(helper=str(helper.relative_to(ROOT))):
                self.git("reset", "--hard", main)
                self.git("merge", "--no-ff", "--no-commit", "topic")
                data = self.assert_snapshot(helper)
                self.assertEqual(len(data["merge_heads"]), 1)
                result = self.helper(helper, "commit", {"analysis": data, "message": "test: merge pointer"})
                self.assertEqual(result.returncode, 0, result.stderr)
                self.assertEqual(json.loads(result.stdout)["state"], "committed")
                self.assertEqual(self.git("rev-parse", "HEAD^{tree}"), data["tree"])
                self.assertEqual(len(self.git("show", "-s", "--format=%P", "HEAD").split()), 2)

    def test_history_only_merge_retains_default_message(self):
        self.git("checkout", "-b", "topic")
        self.git("commit", "--allow-empty", "-m", "topic history")
        self.git("checkout", "main")
        self.git("commit", "--allow-empty", "-m", "main history")
        main = self.git("rev-parse", "HEAD")
        self.git("config", "diff.ignoreSubmodules", "all")
        for helper in HELPERS:
            with self.subTest(helper=str(helper.relative_to(ROOT))):
                self.git("reset", "--hard", main)
                self.git("merge", "--no-ff", "--no-commit", "topic")
                result = self.helper(helper)
                self.assertEqual(result.returncode, 0, result.stderr)
                data = json.loads(result.stdout)
                self.assertIn("default_message", data)
                self.assertEqual(data["tree"], self.git("rev-parse", "HEAD^{tree}"))
                result = self.helper(helper, "commit", {"analysis": data, "message": None})
                self.assertEqual(result.returncode, 0, result.stderr)

    def test_empty_index_and_ordinary_file_keep_existing_semantics(self):
        self.git("config", "diff.ignoreSubmodules", "all")
        for helper in HELPERS:
            result = self.helper(helper)
            self.assertEqual(result.returncode, 1)
            self.assertIn("empty_staged_changes", result.stderr)
        (self.repo / "seed").write_text("changed\n")
        self.git("add", "seed")
        for helper in HELPERS:
            self.assert_snapshot(helper)

    def test_alternate_index_preserves_original_staging(self):
        original = self.repo / ".git/index"
        before = original.read_bytes()
        alternate = self.base / "alternate.index"
        shutil.copyfile(original, alternate)
        env = dict(self.env, GIT_INDEX_FILE=str(alternate))
        subprocess.run(
            [self.real_git, "-C", str(self.repo), "update-index", "--cacheinfo", "160000," + self.second + ",module"],
            env=env,
            check=True,
            capture_output=True,
            timeout=20,
        )
        self.git("config", "diff.ignoreSubmodules", "all")
        for helper in HELPERS:
            data = self.assert_snapshot(helper, env)
            self.assertEqual(data["index_file"], str(alternate.resolve()))
            self.assertEqual(original.read_bytes(), before)

    @unittest.skipIf(os.name == "nt", "POSIX executable failure-injection shim")
    def test_diff_read_failure_does_not_authorize_snapshot(self):
        binary_dir = self.base / "bin"
        binary_dir.mkdir()
        wrapper = binary_dir / "git"
        wrapper.write_text(
            "#!" + sys.executable + "\nimport os,sys\n"
            "if 'diff' in sys.argv and '--cached' in sys.argv and '--quiet' in sys.argv:\n"
            " sys.stderr.write('fixture diff read failed\\n');sys.exit(128)\n"
            "os.execv(os.environ['HELPER_REAL_GIT'],[os.environ['HELPER_REAL_GIT'],*sys.argv[1:]])\n"
        )
        wrapper.chmod(0o755)
        env = dict(self.env, PATH=str(binary_dir) + os.pathsep + self.env["PATH"], HELPER_REAL_GIT=self.real_git)
        for helper in HELPERS:
            with self.subTest(helper=str(helper.relative_to(ROOT))):
                result = self.helper(helper, env=env)
                self.assertEqual(result.returncode, 1)
                self.assertIn("git_command_failed", result.stderr)
                self.assertEqual(result.stdout, "")


if __name__ == "__main__":
    unittest.main()
