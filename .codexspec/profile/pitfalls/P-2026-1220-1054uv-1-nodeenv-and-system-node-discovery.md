### P-2026-1220-1054uv-1: Node discovery during Markdown hook setup

- claim: A working node and npm in the shell can still cause pre-commit to download a different Node version for markdownlint.
- type: pitfall
- scope/when: A commit fails while setting up markdownlint and nodeenv reports a version parsing error.
- root-cause: On this Mac, pre-commit 4.5.1 excludes executables found under the home directory from system tool detection. With the home-managed Node first on PATH it chose the default download. The available prerelease version contained a nonnumeric component that nodeenv could not parse.
- workaround: Inspect the installed pre-commit interpreter's Node language selection and the resolved node and npm paths. If a supported system pair is already available, put its directory ahead of the home-managed pair for the guarded operation only. Keep the project Python environment first. Check that pre-commit selects system and revalidate the staged snapshot before retrying.
- lesson: Verify the hook manager's runtime choice before changing a dependency or a repository check.
- evidence.facts: During the 1054uv hook adjustment the default installer chose 27.0.0-alpha.0.4.0 and raised `ValueError: invalid literal for int() with base 10: '0-alpha'`. With the existing Homebrew executables first, get_default_version() returned system and the same staged tree progressed past markdownlint into pytest.
- evidence.state: Verified on macOS with pre-commit 4.5.1. Recheck runtime selection on other versions and platforms.
- provenance: automatic distill @commit-staged, 2026-12-22, feature 2026-1220-1054uv, derivation: inferred, confidence: high
- status: candidate
