# Confirmed Requirements: CI/CD Efficiency

**Feature ID**: `2026-1211-0244vb`
**Status**: Confirmed
**Last Confirmed**: 2026-12-11

## Authority

Only confirmed entries bind downstream work. The user confirmed the complete combined stage summary on 2026-12-11.
All entries below marked confirmed are authoritative; automatic downstream
continuation is authorized under workflow.auto_next.

## Needs

### NEED-001: Audit the existing delivery checks and implement confirmed optimizations

- **Status**: confirmed
- **Statement**: Investigate the actual checks and execution flow used locally,
  before PR merge, after merge and during release. Establish redundant work and
  repeated workflow execution from evidence, then implement the optimizations
  confirmed through this requirements process.
- **User Evidence**: Initial request to analyze CI/CD contents and repeated flows;
  selected “完成证据审计，并落实经确认的优化（推荐）”.
- **Confirmed At**: 2026-12-11

### NEED-002: Produce an evidence-based inventory and timing baseline

- **Status**: confirmed
- **Statement**: Produce a reproducible inventory and timing baseline for local
  checks, commit hooks, PR validation, post-merge validation, documentation,
  packaging and release. Distinguish actual execution, queueing, retries and
  carried successful results. Establish which checks are equivalent, overlap,
  or satisfy distinct verification obligations.
- **User Evidence**: Final stage summary, NEED-002, explicitly confirmed.

### NEED-003: Remove proven duplicate execution and triggering

- **Status**: confirmed
- **Statement**: Eliminate evidence-backed redundant execution and repeated flow
  triggering. Select verification according to actual change impact, while
  retaining every applicable obligation under CON-001 and DEC-001.
- **User Evidence**: Final stage summary, NEED-003, explicitly confirmed.

### NEED-004: Profile and optimize expensive verification paths

- **Status**: confirmed
- **Statement**: Collect accurate test, fixture and subprocess timings and optimize
  expensive paths such as Windows verification. Diagnose intermittent failures
  without weakening existing assertions or replacing genuine integration behavior
  with merely simulated success.
- **User Evidence**: Final stage summary, NEED-004, explicitly confirmed.

### NEED-005: Bind reuse to equivalent verification inputs

- **Status**: confirmed
- **Statement**: Reuse must bind the relevant source, dependencies, configuration,
  commands, environment and verified scope. Changed inputs, missing evidence or
  unproven equivalence require complete applicable verification. Unpassed,
  cancelled, incomplete or untrusted results cannot count as successful evidence.
- **User Evidence**: Final stage summary, NEED-005, explicitly confirmed; CON-001.

### NEED-006: Demonstrate improvement without coverage or quality loss

- **Status**: confirmed
- **Statement**: Provide before/after comparisons for representative behavioral,
  documentation, version-update, marketplace-update and merge flows. Compare
  actual execution counts and controllable execution time; report external queue
  time separately. Demonstrate preserved verification coverage and quality.
- **User Evidence**: Final stage summary, NEED-006 and acceptance terms, explicitly
  confirmed. No absolute completion-time promise dependent on hosted queue capacity.

## Constraints

### CON-001: Verification coverage and quality must not decrease

- **Status**: confirmed
- **Statement**: Do not sacrifice verification coverage or verification quality
  for speed. Preserve the currently supported platform/Python coverage and the
  safety, packaging and installation obligations. An optimization must explain
  how the existing verification obligation continues to be satisfied.
- **User Evidence**: “保持验证覆盖，允许有依据地选择检查和复用结果（推荐）”;
  “不可以牺牲验证覆盖度和验证质量来换取速度”.

## Decisions

### DEC-001: Permit justified check selection and equivalent-input result reuse

- **Status**: confirmed
- **Decision**: Check selection may follow the actual impact of a change, and a
  successful result may be reused when the relevant inputs are proven equivalent,
  subject to CON-001. Unproven equivalence does not authorize omitting verification.
- **Alternatives Rejected**: Reducing platform or Python coverage to gain speed.
- **User Evidence**: Selected the coverage-preserving check-selection/reuse option,
  then explicitly prohibited reducing coverage or quality.

### DEC-002: Continue automatic recovery from confirmed external failures

- **Status**: confirmed
- **Decision**: For confirmed external failures such as unavailable hosted runners,
  keep waiting and retrying automatically until required verification succeeds.
  Preserve recovery state and successful evidence; unpassed verification remains
  blocking. This decision does not authorize repeatedly retrying an unresolved
  code/test defect instead of investigating and repairing it.
- **Alternatives Rejected**: Stop automatic recovery after one retry and require
  a later manual resumption.
- **User Evidence**: “持续自动等待和重试，直到所需验证成功”.

## Applicable Confirmed Background

- Project constitution, Remote Push Gate: applicable local checks before each push;
  observe required remote checks for the exact target; no failed/pending required
  result is a success and no force-merge bypass is permitted.
- `2026-1130-1037dt-internal-release/requirements.md`, NEED-006: release merged main,
  preserve observable verification, publish packages before tags and tags before
  marketplace references; verify online hashes and actual installation.
- `2026-1130-1529r2-tool-runtime-reliability/requirements.md`: required native Windows
  junction cases execute and pass; collection or skips do not establish coverage.
- `2026-0713-2221gs-review-code-reliability/requirements.md`, DEC-012: verification
  follows project requirements and actual risk; a full suite is not universally
  mandatory for every type of change.
- Profile constraint `C-2026-0902-054178-1`: validate maintainer distribution changes
  before user installation; retain the user/maintainer packaging boundary.

## Out of Scope

### OUT-001: Keep the optimization within existing delivery resources and scope

- **Status**: confirmed
- **Statement**: Retain the existing supported platform/Python scope. Do not
  default to purchasing paid runner capacity or adding external services. Unrelated
  product features are outside this work. Required checks must still all pass.
- **User Evidence**: Final combined scope and acceptance summary explicitly confirmed.

## Open Questions

None. OPEN-001 was resolved by final stage confirmation.

## Confirmation Log

### 2026-12-11 — Audit and implementation scope

- **Summary Presented**: Evidence audit plus implementation of confirmed
  optimizations, or an audit-only delivery.
- **User Confirmation**: “完成证据审计，并落实经确认的优化（推荐）”.
- **Entries Confirmed**: NEED-001.
- **Final Stage Confirmation**: Pending.

### 2026-12-11 — Coverage-preserving optimization

- **Summary Presented**: Preserve current platform, Python, safety, packaging and
  installation verification; permit impact-based selection and proven-equivalent
  result reuse, or reduce coverage for additional speed.
- **User Confirmation**: “保持验证覆盖，允许有依据地选择检查和复用结果（推荐）”;
  “不可以牺牲验证覆盖度和验证质量来换取速度”.
- **Entries Confirmed**: CON-001, DEC-001.
- **Final Stage Confirmation**: Pending.

### 2026-12-11 — External infrastructure recovery

- **Summary Presented**: Bounded automatic retry followed by a blocked report,
  or continued automatic waiting/retry for confirmed external runner failures;
  both preserve failure blocking and recovery state.
- **User Confirmation**: “持续自动等待和重试，直到所需验证成功”.
- **Entries Confirmed**: DEC-002.
- **Final Stage Confirmation**: Pending.

### 2026-12-11 — Final combined stage confirmation

- **Summary Presented**: NEED-001 through NEED-006; the non-negotiable coverage
  and quality constraint; justified impact-based check selection and equivalent
  input reuse; continued automatic recovery from confirmed external failures;
  existing support/resources and no unrelated product features; before/after
  execution and controllable-time comparisons with queue time reported separately.
- **User Confirmation**: “确认最终需求，按 auto_next 继续（推荐）”.
- **Entries Confirmed**: NEED-001..006, CON-001, DEC-001..002, OUT-001.
- **Open Items**: None.
- **Final Stage Confirmation**: Confirmed; automatic downstream continuation authorized.
