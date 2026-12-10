# Feature Specification: CI/CD Efficiency

## Context and Goals

The current delivery process runs full verification repeatedly across local
preparation, native commit hooks, PRs, merged main and release metadata updates.
The evidence in discovery-evidence.md identifies seven full-suite invocations in
one normal CI, a 33.27-minute PR #90 run followed by 27.93 minutes on an equal
merged source tree, and 53.83/64.13-minute release CI runs including recovery.
Windows testing and hosted macOS capacity are different sources of delay.

Improve the work we control while preserving every current verification
obligation and honest failure handling. Historical timings are evidence, not an
absolute future SLA. The confirmed requirements are the authority.

## ADDED Requirements

### REQ-001: Audit the complete delivery path

Sources: NEED-001, NEED-002.

Inventory each local/remote check, command, trigger, input, environment, output,
coverage obligation and dependency. Account for local preparation, Git hooks,
PR and main, documentation, packages and publication. Link observations to the
source revision and actual logs. Distinguish known facts from unmeasured claims.

#### S01 — A repeated record is not an executed retry

- WHEN Actions carries an earlier successful job into later attempt records,
- THEN count the actual execution once and disclose the provenance used.

### REQ-002: Preserve an explicit verification-obligation inventory

Sources: NEED-002, NEED-003, CON-001.

Map the existing checks to their distinct obligations before selecting, merging
or reusing them. Preserve current Python/platform combinations for affected
behavior, native Windows junction cases, launcher/Git isolation, security,
documentation, package contents and installed behavior. A similar name or command
is insufficient evidence of equivalence. Opt-in archive checks remain exercised.

#### S02 — An apparent duplicate has a distinct purpose

- WHEN an archive check is skipped by ordinary pytest but executes with built packages,
- THEN retain that archive obligation in the optimized flow.

### REQ-003: Eliminate proven duplicate local and lifecycle work

Sources: NEED-001, NEED-003, DEC-001, CON-001.

Successful equivalent verification must not be needlessly repeated by manual
preparation, a later commit hook or another delivery stage when one execution or
validated reuse satisfies the same obligation. Preserve native hooks, caller-index
safety and applicable pre-push checks. Changed or uncertain hook inputs still run
required verification. Do not suppress a check to make a failed operation pass.

#### S03 — An unchanged prepared change reaches its commit hook

- WHEN required full tests have already passed for equivalent inputs,
- THEN satisfy the hook's verification obligation once or validate reuse explicitly.
- WHEN those inputs change, THEN the earlier result cannot suppress verification.

### REQ-004: Choose checks from actual change impact

Sources: NEED-003, NEED-005, DEC-001, CON-001.

Cover behavioral, documentation, release-version, marketplace and mixed changes.
Run every affected obligation and provide a reason/evidence for an omitted
execution. Unknown impact uses complete applicable verification. Changes to
verification policy or its implementation must validate that policy itself.
Newly referenced release tags and archives require their own applicable checks.

#### S04 — Only marketplace ref/version changes

- WHEN the entry points to a new immutable tag,
- THEN validate the entry, tag, exposed commands, helper/hooks/resources and
  applicable release evidence before succeeding; do not silently trust the new ref.

#### S05 — A change also affects behavior or cannot be classified safely

- WHEN metadata changes accompany behavioral changes or evidence is incomplete,
- THEN retain the full affected behavior/platform verification.

### REQ-005: Reuse only successful, trusted, equivalent verification

Sources: NEED-005, DEC-001, CON-001.

Bind evidence to relevant source bytes/modes, dependencies, configuration,
commands, environment and verified scope. Record its origin, result and input
identity and validate applicability to the current target. Tree/SHA equality
alone is not a universal substitute for all relevant inputs. Missing, stale,
untrusted, incomplete, cancelled or unsuccessful evidence cannot authorize
reuse. Failure to establish equivalence falls back to full applicable execution.
Do not weaken exact-target remote observation or publication ordering.

#### S06 — A PR result is considered after merge

- WHEN every relevant verification input is proven equivalent and successful
  evidence is applicable to the merged target,
- THEN reuse may satisfy the covered obligations with a current-target record.
- OTHERWISE execute the required checks for the merged target.

#### S07 — Evidence is changed, absent, malformed or untrusted

- WHEN any required equivalence/provenance fact cannot be established,
- THEN no reuse is accepted and required checks execute or remain visibly blocking.

### REQ-006: Measure and optimize expensive tests

Sources: NEED-004, CON-001.

Collect actual case/fixture/process timing before choosing a test optimization.
Keep controllable setup/execution separate from hosted queueing and test-log
buffering. Preserve test discovery, assertion strength, real integration cases,
isolation and failure semantics. Optimizations must not hide race conditions,
turn failures into skips or substitute simulated outcomes for required native
Windows/Git verification. Intermittent failures require attributable diagnosis.

#### S08 — An expensive path is optimized

- WHEN test scheduling, setup or execution changes,
- THEN demonstrate equivalent executed coverage/results and preserve isolation and
  required native cases, including failure-path controls.

### REQ-007: Consolidate equivalent builds without losing artifact identity

Sources: NEED-003, NEED-005, CON-001.

Assess documentation and package builds as well as tests. Consolidate only when
all obligations and relevant inputs remain covered. A deployed/uploaded artifact
must be the verified artifact for the intended target. Preserve integrity checks,
package/tag/marketplace ordering and recoverability; failed or unverifiable
artifacts cannot be published or deployed as a success.

#### S09 — A verified artifact is reused for delivery

- WHEN artifact/source/configuration identity is established,
- THEN deliver those verified bytes; otherwise rebuild and validate the result.

### REQ-008: Preserve continuous external-failure recovery

Sources: DEC-002, NEED-005, CON-001.

For confirmed external failures such as unavailable runners, continue automatic
waiting/retry until required verification succeeds. Preserve selected target and
recovery state and retain applicable successful evidence. An unpassed check stays
blocking. Investigate and repair an actual code/test defect rather than blindly
retrying it as infrastructure. Do not introduce a bounded automatic-stop policy.

#### S10 — Hosted capacity is unavailable

- WHEN a required runner cannot be acquired,
- THEN record the external cause, preserve state, continue recovery and report no pass.

### REQ-009: Demonstrate improvement on representative flows

Sources: NEED-006, NEED-002, CON-001.

Provide reproducible before/after observations for behavior changes, docs-only
changes, version preparation, marketplace updates and PR/merge progression.
Report execution counts, controllable timing, environment and external wait/retry
separately. Show the verification obligations that remain satisfied and the
measured reduction in redundant work/controllable execution. Disclose unavailable
experiments rather than claiming unexecuted checks or guaranteed cloud latency.

#### S11 — Improvement evidence is delivered

- WHEN the optimization is reported complete,
- THEN the audit, coverage mapping, correctness controls and before/after evidence
  are available and no required obligation is dropped.

### REQ-010: Maintain existing scope and delivery safeguards

Sources: OUT-001, CON-001, NEED-001.

Use existing supported resources and platform/Python scope. Do not add unrelated
product features, default paid expansion or new external services. Keep
maintainer-only tooling out of user packages/init and preserve caller-owned state.

## Non-Functional Requirements

### NFR-001: Verification quality is non-negotiable

Sources: CON-001, NEED-005.

Verification coverage and quality must not decrease. Every eliminated execution
has an explicit equivalent obligation mapping; uncertain mappings retain complete
applicable verification. Required native cases execute and pass without skips.

### NFR-002: Observable and recoverable decisions

Sources: NEED-002, NEED-005, NEED-006, DEC-002.

Check selection, reuse, input invalidation, failures and recovery must produce
traceable current-target records. Profiling and optimization must preserve test
and filesystem/Git isolation. Reporting cannot turn pending/failed work into success.

## User-Visible Scenarios

Maintainers receive an evidence-backed audit and faster delivery for equivalent
work, while still observing complete current-target verification. Impactful code
changes retain the full affected platform/Python guarantees; metadata-only work
receives all obligations it actually affects. External capacity failures continue
recovering automatically without weakening acceptance.

## Open Questions and Assumptions

No blocking open questions or new product assumptions. Technical choices belong
to design and must satisfy the confirmed quality boundary.

## Out of Scope

Unrelated product capabilities, default paid runner expansion/new external
services, weaker gates, unverifiable cache-based passes and a hosted-queue SLA.

## Requirements Traceability

| Confirmed entry | Coverage |
| --- | --- |
| NEED-001 | REQ-001, REQ-003, REQ-010 |
| NEED-002 | REQ-001, REQ-002, REQ-009, NFR-002 |
| NEED-003 | REQ-002, REQ-003, REQ-004, REQ-007 |
| NEED-004 | REQ-006 |
| NEED-005 | REQ-004, REQ-005, REQ-007, REQ-008, NFR-001, NFR-002 |
| NEED-006 | REQ-009 |
| CON-001 | REQ-002..010, NFR-001, NFR-002 |
| DEC-001 | REQ-003, REQ-004, REQ-005 |
| DEC-002 | REQ-008, NFR-002 |
| OUT-001 | REQ-010 and Out of Scope |
