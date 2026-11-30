### Con-2026-1017-0958co-1: Preserve the current release series by default

- claim: By default preserve the current major and minor version and increment the patch; an explicitly requested version takes precedence. See `internal/references/release.md`.
- type: convention
- scope/when: selecting a new CodexSpec release version
- supersession: The 2026-11-30 confirmed NEED-003 in `2026-1130-1037dt-internal-release/requirements.md` replaces the fixed 0.7.x default with the current-major/minor rule. The earlier evidence below records the historical decision, not a permanent series constraint.
- evidence.facts: "不对，保持0.7.x的版本号才对"
- evidence.state: The maintainer rejected the proposed 0.8.0 release during publication preparation on 2026-10-17; the release target was corrected to 0.7.25 before any upload or tag publication.
- provenance: distill during release preparation for feature 2026-1017-0958co, 2026-10-17; derivation: explicit; confidence: high
- status: candidate
