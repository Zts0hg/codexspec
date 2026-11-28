### P-2026-1128-1127lt-2: Windows junctions bypass symlink-only path guards

- claim: When redirected paths are forbidden, validate resolved filesystem identity and containment for payloads and temporary metadata instead of relying only on Path.is_symlink().
- type: pitfall
- scope/when: Python helpers that must reject directory redirects outside an explicitly selected workspace or operation-owned temporary directory on supported Windows versions
- root-cause: A Windows directory junction can redirect lookup without being classified as a symbolic link by Python 3.11. A lexical child path and an is_symlink-only ancestry check can therefore admit writes into another directory; guarding only the main payload leaves checkpoint or index metadata exposed.
- workaround: Canonicalize trusted workspace and temporary roots once, then enforce the applicable resolved identity and real containment policy at each payload, index and metadata admission/write/cleanup boundary. If aliases are forbidden, reject a submitted absolute path whose resolved identity differs. Exercise redirected metadata with two genuine checkpoints and assert the other checkpoint remains unchanged. Resolve macOS fixture roots as described in [[P-2026-1001-2205zz-2]].
- lesson: Filesystem boundary checks must cover control metadata as carefully as payload files, and must account for redirects beyond symbolic links.
- evidence.facts: tests/test_distill_commits.py::test_resolved_profile_boundary_rejects_directory_redirect and test_redirected_transaction_cannot_modify_another_capture reproduced redirected IO before correction; the latter covers preparation, save and cleanup using genuine sibling checkpoints. The corrected common guard rejects the redirect and preserves the sibling's bytes.
- evidence.state: Outcome-verified in feature 2026-1128-1127lt on macOS with modeled Windows junction classification and real redirected fixture IO; Python platform behavior was checked against primary CPython sources. This is not native Windows execution.
- provenance: distill @implement-tasks, 2026-11-28, derivation: inferred, confidence: high
- status: candidate
