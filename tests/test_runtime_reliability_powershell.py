"""Native PowerShell parity for the source-targeted inventory regressions."""

import json
import os
import shutil
import subprocess
import unittest

from tests import test_runtime_reliability_review_context as fixtures

ROOT = fixtures.ROOT


@unittest.skipUnless(shutil.which("pwsh"), "PowerShell runtime is unavailable")
@unittest.skipIf(
    os.name == "nt", "POSIX filename/failure-injection fixtures; Windows contracts live in tests/scripts/powershell"
)
class PowerShellInventoryTests(fixtures.ReviewContextTests):
    def resolve(self, *args, env=None):
        result = subprocess.run(
            ["pwsh", "-NoProfile", "-File", str(ROOT / "scripts/powershell/review-context.ps1"), *args],
            cwd=self.repo,
            env=env or self.env,
            capture_output=True,
            text=True,
            timeout=30,
        )
        return result, json.loads(result.stdout)

    @unittest.skip("Bash-only temporary-file transport")
    def test_s606_missing_temp_directory_is_an_explicit_error(self):
        pass

    def test_s614_documented_entry_is_executable(self):
        result, data = self.resolve("--uncommitted")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(data["status"], "ok")

    @unittest.skip("Bash-only grep failure injection; PowerShell reads use .NET file IO")
    def test_failed_current_content_read_is_structured(self):
        pass
