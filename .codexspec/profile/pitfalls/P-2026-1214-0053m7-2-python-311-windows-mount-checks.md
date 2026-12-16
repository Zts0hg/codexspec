### P-2026-1214-0053m7-2: Python 3.11 lacks a working WindowsPath.is_mount

- claim: Use `os.path.ismount` for a mount check that must run on both Windows and POSIX with Python 3.11. Keep separate checks for redirects and same-device bind mounts.
- type: pitfall
- scope/when: checking directory boundaries in portable Python helpers that support Python 3.11
- root-cause: `pathlib.WindowsPath.is_mount` exists in the supported Python 3.11 runtime but raises `NotImplementedError`. Attribute detection alone leaves the code path unusable.
- workaround: Pass the checked path to `os.path.ismount`. Preserve reparse point detection and any required native mount table checks. Exercise the code with `Path.is_mount` unavailable.
- lesson: Check the implementation of the minimum supported Python version when a platform method exists but may be unsupported.
- evidence.facts: Local Python 3.11.13 source for `WindowsPath.is_mount` reads `raise NotImplementedError("Path.is_mount() is unsupported on this system")`. The simulated unavailable method first stopped the tree check in `test_s14a_review_tree_and_ledgers_on_python311_windows`. Tree and ledger checks passed after using the portable API.
- evidence.state: Verified from the Python 3.11 standard library and a local regression in feature 2026-1214-0053m7. This does not establish a native Windows test result.
- provenance: automatic distill during implementation verification for 2026-1214-0053m7-feature-cleanup, 2026-12-14, derivation: inferred, confidence: high
- status: candidate
