"""In-place creation must never reuse or overwrite a feature identity."""

import os
import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path

SCRIPT = Path(__file__).resolve().parents[1] / "scripts/bash/create-new-feature.sh"


@unittest.skipIf(os.name == "nt", "Bash executable fixtures require POSIX")
class FeatureCreationTests(unittest.TestCase):
    identity = "2026-1129-2000aa-fixture"

    def setUp(self):
        self.temp = tempfile.TemporaryDirectory(prefix="feature-creation-")
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.repo = self.root / "repo"
        self.repo.mkdir()
        (self.repo / ".codexspec/specs").mkdir(parents=True)
        self.bin = self.root / "bin"
        self.bin.mkdir()
        self.real_git = shutil.which("git")
        self.env = {k: v for k, v in os.environ.items() if not k.startswith("GIT_")}
        self.env["PATH"] = str(self.bin) + os.pathsep + self.env["PATH"]
        self.wrapper("codexspec", "#!/bin/sh\nprintf '%s\\n' '{\"enabled\": false}'\n")
        self.wrapper("date", "#!/bin/sh\nprintf 2026-1129-2000\n")
        self.wrapper("tr", '#!/bin/sh\nif [ "$1" = "-dc" ]; then printf aa; else exec /usr/bin/tr "$@"; fi\n')
        self.git("init", "-b", "main")
        self.git("config", "user.name", "Feature fixture")
        self.git("config", "user.email", "fixture@example.invalid")
        self.git("config", "commit.gpgsign", "false")
        hooks = self.root / "hooks"
        hooks.mkdir()
        self.git("config", "core.hooksPath", str(hooks))
        (self.repo / "base.txt").write_text("baseline")
        self.git("add", "base.txt")
        self.git("commit", "--no-gpg-sign", "-m", "fixture")
        self.destination = self.repo / ".codexspec/specs" / self.identity

    def wrapper(self, name, body):
        path = self.bin / name
        path.write_text(body)
        path.chmod(0o755)

    def git(self, *args):
        return subprocess.run([self.real_git, *args], cwd=self.repo, env=self.env, capture_output=True, check=True)

    def create(self):
        return subprocess.run(
            ["/bin/bash", str(SCRIPT), "--name", "fixture"],
            cwd=self.repo,
            env=self.env,
            capture_output=True,
            text=True,
            timeout=15,
        )

    def test_existing_identity_preserves_confirmed_requirements(self):
        self.destination.mkdir()
        record = self.destination / "requirements.md"
        record.write_text("confirmed record")
        result = self.create()
        self.assertNotEqual(result.returncode, 0, result.stdout)
        self.assertEqual(record.read_text(), "confirmed record")
        self.assertEqual(self.git("branch", "--show-current").stdout.strip(), b"main")

    def test_existing_branch_without_directory_is_rejected_before_writes(self):
        self.git("branch", self.identity)
        result = self.create()
        self.assertNotEqual(result.returncode, 0, result.stdout)
        self.assertFalse(self.destination.exists())
        self.assertEqual(self.git("branch", "--show-current").stdout.strip(), b"main")

    def test_linked_feature_directory_does_not_write_outside(self):
        outside = self.root / "outside"
        outside.mkdir()
        record = outside / "requirements.md"
        record.write_text("keep")
        self.destination.symlink_to(outside, target_is_directory=True)
        self.assertNotEqual(self.create().returncode, 0)
        self.assertEqual(record.read_text(), "keep")

    def test_linked_specs_parent_is_rejected(self):
        specs = self.repo / ".codexspec/specs"
        specs.rmdir()
        outside = self.root / "outside"
        outside.mkdir()
        specs.symlink_to(outside, target_is_directory=True)
        self.assertNotEqual(self.create().returncode, 0)
        self.assertEqual(list(outside.iterdir()), [])

    def test_failed_branch_creation_cannot_report_success_or_write_requirements(self):
        self.wrapper(
            "git",
            '#!/usr/bin/env python3\nimport os,sys\nif sys.argv[1:3]==["checkout","-b"]:sys.exit(128)\nos.execv('
            + repr(self.real_git)
            + ", ["
            + repr(self.real_git)
            + ",*sys.argv[1:]])\n",
        )
        result = self.create()
        self.assertNotEqual(result.returncode, 0, result.stdout)
        self.assertFalse((self.destination / "requirements.md").exists())
        self.assertEqual(self.git("branch", "--show-current").stdout.strip(), b"main")

    def test_new_identity_creates_requirements_and_branch(self):
        result = self.create()
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertIn("Discovery", (self.destination / "requirements.md").read_text())
        self.assertEqual(self.git("branch", "--show-current").stdout.strip().decode(), self.identity)

    def test_documented_prerequisite_entry_resolves_json(self):
        self.git("checkout", "-b", self.identity)
        self.destination.mkdir()
        for name in ("requirements.md", "spec.md", "design.md", "plan.md", "tasks.md"):
            (self.destination / name).write_text("fixture")
        script = SCRIPT.with_name("check-prerequisites.sh")
        result = subprocess.run(
            [str(script), "--json", "--require-tasks", "--include-tasks"],
            cwd=self.repo,
            env=self.env,
            capture_output=True,
            text=True,
            timeout=15,
        )
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        import json

        data = json.loads(result.stdout)
        self.assertEqual(Path(data["FEATURE_DIR"]).resolve(), self.destination.resolve())
        self.assertIn("tasks.md", data["AVAILABLE_DOCS"])

    def test_existing_empty_directory_is_still_a_conflict(self):
        self.destination.mkdir()
        result = self.create()
        self.assertNotEqual(result.returncode, 0)
        self.assertEqual(list(self.destination.iterdir()), [])
        self.assertEqual(self.git("branch", "--show-current").stdout.strip(), b"main")

    def test_concurrent_same_identity_has_one_owner(self):
        command = ["/bin/bash", str(SCRIPT), "--name", "fixture"]
        processes = [
            subprocess.Popen(command, cwd=self.repo, env=self.env, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
            for _ in range(2)
        ]
        outcomes = []
        for process in processes:
            process.communicate(timeout=30)
            outcomes.append(process.returncode)
        self.assertEqual(sorted(outcomes), [0, 1])
        self.assertIn("Discovery", (self.destination / "requirements.md").read_text())

    def test_same_short_name_with_distinct_generated_id(self):
        self.assertEqual(self.create().returncode, 0)
        self.wrapper("tr", '#!/bin/sh\nif [ "$1" = "-dc" ]; then printf bb; else exec /usr/bin/tr "$@"; fi\n')
        result = self.create()
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertEqual(len(list((self.repo / ".codexspec/specs").iterdir())), 2)
