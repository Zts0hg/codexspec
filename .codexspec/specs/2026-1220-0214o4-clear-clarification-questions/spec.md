# Feature specification for clear first questions

## Context and goals

The shared Expression Standard already calls for defined terms and real choices. Readers can still be left guessing why a choice arises or whether the alternatives change more than one thing. A person deciding a requirement, including during design or implementation, should be able to answer from the first message they receive.

## Added requirements and acceptance criteria

### REQ-001 — Decide what warrants a question

Sources: NEED-001, NEED-002, CON-001

Before asking, verify relevant accessible facts and option premises against the goal and prior decisions. Resolve what the agent can establish. Keep remaining uncertainty explicit. Preserve user decisions and required approvals. Separate independent choices and handle dependencies first.

**Acceptance**. Given an illustrative workflow, do not turn the illustration into a requested feature. If a prerequisite is unknown, investigate or identify the gap before offering dependent options. If an action requires approval, a clear recommendation cannot authorize it.

### REQ-002 — Supply the missing connection

Sources: NEED-001, NEED-003

Include the necessary background and current step in the visible request. Identify the actor, action, affected object, condition and consequence that explain why a decision is needed now. Use accurate, ordinary, consistent language. Explain any necessary unfamiliar term by what it does here.

**Acceptance**. When a local program updates a project's files, identify which component performs the update, why its limitation matters and what the user would need to do. A reader must not have to infer these from the agent's investigation.

### REQ-003 — Make the difference observable before sending

Sources: NEED-001, NEED-004, CON-001

Ask directly where simple. For a confusing choice, compare viable outcomes in one concrete situation. Explain material costs, limits, easily confused constants and the recommendation's rationale. Before sending, check from the reader's perspective and rewrite anything that requires guessing the purpose, decision or outcome.

**Acceptance**. If both answers save an image, a reader can tell that saving is guaranteed and whether the other post automatically gets the same image. A recommendation alone fails this check.

### REQ-004 — Preserve meaning in confirmation summaries

Sources: NEED-003, NEED-005

Present each item with its applicable conditions, object, behavior, exceptions and consequences. Label agreed facts or decisions, pending choices and assumptions distinctly. Use identifiers alongside descriptive wording.

**Acceptance**. A reader can tell whether protecting a directory during creation also prevents edits to an existing feature. An ambiguous reference to existing requirements fails.

### REQ-005 — Support repeatable maintainer comparisons

Sources: DEC-002, NEED-001, NEED-005

Keep extensible, de-identified scenario inputs separate from reviewer criteria outside the distributed commands. Record this iteration's earlier and revised first questions and summaries with evidence for each judgment.

**Acceptance**. A maintainer can reuse a scenario without seeing the answer key, then assess the first wording alone against specific facts a reader needs. Flag omitted or distorted distinctions even if all templates match.

### NFR-001 — Preserve compatibility across commands

Sources: DEC-001, DEC-002, CON-001

Improve the existing Expression Standard wherever distributed commands discuss requirements, seek decisions or request confirmation. Retain other output rules, language choices, permissions, approval requirements and automation behavior. Do not prescribe a fixed format or length.

**Acceptance**. Verify the same revision in all 28 command templates and their installed Claude and Codex forms. A missing or stale copy fails verification. Simple requests remain direct. No extra prompt is introduced into non-interactive work.

## Out of scope

OUT-001 excludes a parallel standard, a new recovery procedure, runtime scoring, session collection and new configuration.

## Open questions

None.

## Requirements traceability

| Confirmed entry | Coverage | Check |
| --- | --- | --- |
| NEED-001 | REQ-001, REQ-003 | Answer from the first visible prompt |
| NEED-002 | REQ-001 | Verify, filter, sequence and preserve authority |
| NEED-003 | REQ-002 | Context, causal connection and terms |
| NEED-004 | REQ-003 | Comparable outcomes and pre-send check |
| NEED-005 | REQ-004 | Each confirmation item stands on its own |
| CON-001 | NFR-001 | Existing obligations and proportionate detail |
| DEC-001 | NFR-001 | One shared standard across commands |
| DEC-002 | REQ-005, NFR-001 | Reusable material, recorded comparison and synchronization |
| OUT-001 | Out of scope | No new workflow or runtime mechanism |
