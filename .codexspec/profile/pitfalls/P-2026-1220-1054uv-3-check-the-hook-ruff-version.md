### P-2026-1220-1054uv-3: Check the pinned Ruff version for shared fixtures

- claim: An explicit pytest fixture re-export can pass a newer development Ruff and still trigger F811 in the repository hook.
- type: pitfall
- scope/when: Reusing fixtures across test modules, especially when local Ruff and the version pinned in .pre-commit-config.yaml differ.
- root-cause: Ruff 0.9.10 treated a fixture parameter as a redefinition of the unused same-name import even with an explicit re-export alias. Ruff 0.15.6 accepted the imports.
- workaround: Import the fixture module and bind its fixture objects to module-level names for pytest discovery. Verify the original node IDs and fixture dependencies, and run the pinned Ruff hook on the affected files before the long commit checks.
- lesson: Reproduce lint findings with the repository's selected tool version before changing behavior or lint rules.
- evidence.facts: The first product commit attempt reported 112 F811 diagnostics across test_feature_review_cache.py and test_review_cache_merge_policy.py. Both Ruff versions accepted module bindings. The same 229 tests were collected and function syntax trees were identical.
- evidence.state: Verified on 2026-1220-1054uv at 6deea45. Recheck this behavior when the hook version changes.
- provenance: automatic distill @commit-staged, 2026-12-22, feature 2026-1220-1054uv, derivation: inferred, confidence: high
- status: candidate
