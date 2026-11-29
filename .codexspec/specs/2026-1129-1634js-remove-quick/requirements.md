# Confirmed Requirements: Remove the standalone Quick command

**Feature ID**: `2026-1129-1634js`
**Status**: Confirmed
**Last Confirmed**: 2026-11-29

## Authority

Only confirmed entries bind downstream work. The user confirmed the proposed final
summary except for the wording of NEED-002, then explicitly supplied the required
final-state editorial direction. That correction is incorporated below; the rejected
redirection wording was never confirmed.

## Relevant Background

- [Original Quick design](../2026-0408-1129cx-quick-command/spec.md) describes a small-change
  entry orchestrating existing stages. It is a legacy specification without a separate
  authoritative requirements record.
- [Automatic advancement](../2026-0629-22061u-auto-next-command/requirements.md), NEED-001/002
  and CON-003/004, establishes the configurable standard chain and its opt-in default.
- [First-class design](../2026-0812-2114vj-spec-to-design/requirements.md), NEED-001/004,
  establishes the design artifact and output proportionate to feature complexity.
- [Planning command rename](../2026-1009-2352qc-design-to-plan/requirements.md) supplies an
  existing command-retirement precedent, not automatic authorization for this removal.
- [Installation upgrades](../2026-1017-0958co-project-installations/requirements.md),
  CON-002/003 and DEC-003, protects affected local modifications and uncertain states.
  DEC-002 below replaces its NEED-003 compatibility promise for installations created
  before installation metadata existed; its no-prerequisite-CLI-update guarantee remains.
- [Evidence-based discovery](../2026-1127-11329b-specify-contextual-discovery/requirements.md)
  defines current specify behavior. This feature does not redesign that behavior.
- At baseline `cd61c9f712e6f01c57ce288bbc048b77d5c58d28`, the Quick source has its own
  compact confirmation and orchestration. The standard auto_next chain already advances
  from specify through implementation. Existing init cleanup explicitly handles the
  retired planning name; scan upgrades also retire previously recorded managed files.
  Deleting the Quick template alone does not cover every older installation.
- Repository governance requires authored sources, generated distribution consistency,
  and preservation of the user/maintainer packaging boundary. See the project
  constitution and repository-layout guide. The existing profile records on command
  registration/count synchronization and derived-form regeneration are relevant
  implementation cautions, not permission to expand product scope.

## Needs

### NEED-001: Remove the standalone command

- **Status**: confirmed
- **Statement**: Remove the Quick command, its registration and distribution template,
  and its generated Claude command and Codex skill entry points.
- **User Evidence**: The user answered “不需要” when asked whether a separate one-run
  automatic entry was needed, then confirmed the removal summary with “其他确认”.

### NEED-002: Present the supported product as a coherent final state

- **Status**: confirmed
- **Statement**: Synchronize current documentation, translations, command lists, workflow
  instructions, and tests so they accurately and consistently describe the supported
  functions and workflows. Current product-facing content must stand on its own:
  remove references to the retired command without adding removal announcements,
  replacement directions, comparisons, justifications, or defensive explanations
  about it. Do not add a special small-change instruction solely to explain its absence.
- **User Evidence**: “我希望的是一个良好设计的最终成稿状态，所以如果我们移除quick，就应该当作quick没有存在过，就不应该在内容中提及与quick相关的内容或者防御quick的内容”.
- **Boundary**: OUT-001 preserves historical specifications and existing historical
  release records. NEED-003 still requires internal identification of old installed
  files, focused verification, and actionable reports when safe cleanup is impossible.
  Those operational references do not become product documentation explaining the
  retired workflow.

### NEED-003: Safely retire existing installed entries

- **Status**: confirmed
- **Statement**: Installation updates and upgrades must handle existing Quick files.
  Protect user modifications. If safe cleanup cannot be established, preserve the
  affected content and explicitly report the reason rather than silently deleting it
  or claiming complete cleanup. Cover both Claude and Codex installation forms.
- **User Evidence**: “其他确认” accepts NEED-003 in the final summary.
- **Existing boundary**: The scan upgrade's affected-path checks and whole-project
  skip-on-uncertainty behavior remain applicable. Preserve unrelated custom content.

## Decisions

### DEC-001: No replacement shortcut

- **Status**: confirmed
- **Decision**: Retain neither an alias nor a forwarding entry for Quick. Do not add
  a one-run automatic-execution option elsewhere.
- **Alternatives Rejected**: Keeping a standalone shortcut for users who normally
  disable auto_next; retaining a compatibility entry.
- **User Evidence**: “不需要”; “其他确认”.

### DEC-002: Support installations created with managed-file metadata

- **Status**: confirmed
- **Decision**: Design on the assumption that users began using CodexSpec after
  installation metadata was introduced. Supported existing installations originate
  with a managed-file list. Do not implement migration for installations that never
  had such a list. Use the recorded inventory to identify previously managed files.
- **Failure boundary**: Missing or invalid metadata in an existing installation is
  an abnormal state. Report the problem and preserve existing content rather than
  guessing ownership or claiming a complete upgrade. Fresh installation still creates
  its initial metadata automatically after content verification.
- **Compatibility**: For supported installations, retain scan --upgrade without a
  prerequisite local CLI update or separate init migration. Preserve local-change
  protection, integration selection, unrelated files, and truthful completion reports.
- **Supersedes**: The no-metadata legacy migration scope of project-installations
  NEED-003. That feature's preservation rules and DEC-001 remain applicable.
- **Rationale**: The user reports a small current user base and considers the
  post-metadata installation assumption representative of supported users.
- **User Evidence**: “基本确认可以按照‘用户都是在我们加入了安装清单之后才使用我们的codexspec项目’的假设来设计”.

## Constraints

### CON-001: Preserve the supported workflow behavior

- **Status**: confirmed
- **Statement**: Keep specify, auto_next, and the standard pipeline's existing behavior
  and configuration defaults. Removal does not enable automation for existing users.
- **User Evidence**: “其他确认” accepts CON-001.

### CON-002: Use a general installation-update mechanism

- **Status**: confirmed
- **Statement**: Handle command retirement through a reusable installation-update
  mechanism. Removing another command must not require adding command-specific
  deletion conditions or extending a manually maintained list of retired command
  names. Apply ownership determination and preservation checks consistently.
  Missing installation metadata must be addressed as a general installation concern.
- **User Evidence**: “对，不应该每移除一个命令就不断追加特定的判断”.
- **Effect**: The current design's named-path retirement rules are not an acceptable
  implementation. NEED-003 and the existing upgrade compatibility requirements
  continue to apply.

## Out of Scope

### OUT-001: Keep the change bounded

- **Status**: confirmed
- **Statement**: Do not redesign a lightweight workflow, alter historical specifications
  or existing historical release records, or remove unrelated functions merely because
  their names contain “quick”, including `constitution quick` and Quick Start content.
- **User Evidence**: “其他确认” accepts OUT-001.
- **Delivery boundary**: This feature does not itself request a release, remote push,
  pull request, or merge to main.

## Open Questions

None. OPEN-001 is resolved by DEC-002: a previously installed CLI can compute
removals from its recorded file list and the target release's existing files-only
response. No new deletion protocol or prerequisite CLI update is required for this
command removal in the supported installation population.

## Superseded Entries

DEC-002 supersedes the historical promise to migrate installations that predate
managed-file metadata. The historical requirements file remains unchanged; this newer
explicit decision controls the same compatibility matter. OPEN-001 is resolved by
that scope change, not by a claim that the earlier implementation passed review.

The proposal to add “small changes go to specify” guidance was corrected before
confirmation and never became a binding entry.

## Confirmation Log

### 2026-11-29 — Independent shortcut

- **Question**: Is an entry that runs only the current requirement automatically,
  without changing project configuration, needed?
- **User Confirmation**: “不需要”.
- **Effect**: Confirms that preserving this shortcut capability is unnecessary.

### 2026-11-29 — Final baseline with editorial correction

- **Summary Presented**: NEED-001/002/003, DEC-001, CON-001, and OUT-001 cover command
  removal, synchronized supported surfaces, safe old-file cleanup, no alias or one-run
  replacement option, unchanged standard workflow/defaults, and historical/unrelated
  content preservation.
- **User Confirmation**: “其他确认”, followed by the explicit final-state writing
  requirement quoted under NEED-002.
- **Entries Confirmed**: NEED-001, NEED-002 as corrected, NEED-003, DEC-001, CON-001, OUT-001.
- **Stage**: Final. Discovery is complete; no blocking open questions remain.

### 2026-11-29 — General installation updates

- **User Confirmation**: “对，不应该每移除一个命令就不断追加特定的判断”.
- **Entries Confirmed**: CON-002.
- **Effect**: Reopen installation design and implementation verification. The prior
  command-specific implementation and its checks do not establish compliance with
  this constraint. Previously confirmed removal and editorial requirements remain.
- **Stage**: Installation architecture requires revision; OPEN-001 remains unresolved.

### 2026-11-29 — Supported installation population

- **User Confirmation**: “我们项目目前在github中并不知名，目前只有少数人使用。基本确认可以按照‘用户都是在我们加入了安装清单之后才使用我们的codexspec项目’的假设来设计。”
- **Entries Confirmed**: DEC-002; CON-002 remains binding.
- **Effect**: Resolve OPEN-001 and replace the historical no-metadata migration scope.
  General inventory-based removal and the supported-caller compatibility guarantee
  remain required. The previous command-specific implementation still needs revision
  and fresh verification; this decision does not turn the recorded review FAIL into PASS.
- **Stage**: The compatibility decision is resolved; downstream installation artifacts
  and implementation must be reconciled with this confirmed baseline.
