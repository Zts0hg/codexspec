### Con-2026-1214-0053m7-1: Validate published and upcoming plugin commands separately

- claim: When changing the public command set, check the development bundle independently and keep the live marketplace selection valid for its published tag until the release step updates both.
- type: convention
- scope/when: adding, retiring or renaming distributed commands, or changing a plugin helper that those commands require
- evidence.facts: “同意。分别检查已发布菜单与下一版命令，保留现有发布顺序，不发布新版本。” At v0.7.33, the tag lacks cleanup.md. The reference job in `internal/ci_policy.py` reads the tagged command inventory. A local comparison only against current templates would require a menu entry the referenced tag cannot serve.
- evidence.state: The release order in `internal/references/release.md` and tag inventory were checked against baseline b5bd0e8. The feature checkout passed the distribution gate against the unchanged v0.7.33 selection while checking the new command and both helper copies separately. Targeted tests rejected a mismatched published menu and an incomplete development bundle. This is local verification only.
- provenance: automatic distill during design and local distribution verification for 2026-1214-0053m7-feature-cleanup, 2026-12-14, derivation: explicit, confidence: high
- status: candidate
