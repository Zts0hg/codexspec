# Confirmed requirements for clear questions and confirmations

**Feature ID**: `2026-1220-0214o4`
**Status**: Confirmed
**Last Confirmed**: 2026-12-20

Only confirmed entries bind downstream work. A proposal, an example or a request for an explanation does not establish user intent.

## Needs

### NEED-001 — A reader can answer the first question

- **Status**: confirmed
- **Statement**: A reader without the agent's working context should be able to tell why this question arises now, what they need to decide and how the answer changes the outcome. Minimize avoidable follow-up requests for explanation. The standard acts before sending the first question.
- **User Evidence**: “尽可能在问询一开始就能够把内容说清楚”. The user reports that agents can usually supply the missing explanation when asked.

### NEED-002 — Ask for a genuine decision

- **Status**: confirmed
- **Statement**: Before asking, verify retrievable facts and the assumptions behind the options. Check relevance to the user's goal and earlier decisions. Resolve factual matters independently where possible. Surface unresolved facts as such. Ask for the choice that belongs to the user. Separate independent choices and resolve prerequisites first. Preserve mandatory requests for authorization and confirmation.

### NEED-003 — Make the wording and reasoning easy to follow

- **Status**: confirmed
- **Statement**: Put the necessary background and current context in the question the user sees. Identify who acts, on what, when and with what consequence. Connect the situation to the choice without leaving the reader to supply the missing reason. Use plain, accurate, consistent words. Explain necessary specialized terms and their role on first use.
- **User Evidence**: “表达逻辑不够连贯，用词不够准确清晰，背景信息缺失，上下文不足”.

### NEED-004 — Compare outcomes and check before sending

- **Status**: confirmed
- **Statement**: Ask simple questions directly. When distinctions are easy to miss, compare the outcomes in the same concrete situation. Make material costs, restrictions, easily confused common conditions and the reason for a recommendation clear. Read the proposed question from the recipient's perspective before sending it. Rewrite any part whose meaning or consequences they would have to guess.

### NEED-005 — Make confirmation summaries independently understandable

- **Status**: confirmed
- **Statement**: Preserve each item's applicable conditions, object, behavior, exceptions and consequences. Distinguish settled points, pending decisions and assumptions. Identifiers and shorthand cannot stand in for the explanation.

## Constraints

### CON-001 — Keep existing obligations and vary detail with need

- **Status**: confirmed
- **Statement**: Preserve existing expression requirements for other outputs, command permissions, confirmation duties and automation rules. Do not require a fixed format or length.
- **Basis**: [Current discovery rules](../2026-1127-11329b-specify-contextual-discovery/requirements.md) preserve factual preparation and user authority. [Decision recall](../2026-1011-1611mh-specs-context-recall/requirements.md) preserves applicable decisions. This feature changes the shared expression standard without moving command-specific workflows.

## Decisions

### DEC-001 — Improve the shared Expression Standard directly

- **Status**: confirmed
- **Decision**: Apply the improvement in all 28 distributed commands whenever they discuss requirements, ask for a decision or seek confirmation, including questions raised during design and implementation. Keep one standard.
- **Reason**: The same problem recurs beyond initial discovery even with the existing standard loaded.
- **Basis**: [Shared command sections](../2026-0902-054178-shared-command-sections/requirements.md) and [C-2026-0902-054178-1](../../profile/constraints/C-2026-0902-054178-1-maintainer-validation-before-user-install.md) require complete synchronized distribution artifacts and pre-distribution checks.

### DEC-002 — Retain reusable cases and record this comparison

- **Status**: confirmed
- **Decision**: Keep an extensible collection of de-identified cases in maintainer materials, separate from distributed commands. Separate scenario inputs from reviewer criteria. For this iteration compare earlier wording with first questions and confirmation summaries written under the revision. Record the specific evidence for each judgment and verify command synchronization.
- **User Evidence**: “案例最好可以累积并且之后如果再优化可以反复使用”.

## Out of scope

### OUT-001 — No new workflow or instrumentation

- **Status**: confirmed
- **Statement**: No parallel standard, dedicated recovery flow after a misunderstanding, runtime scoring, session collection or new configuration. The objective is preventive. Reusable examples serve maintainers.

## Open questions

None. No blocking issues or assumptions remain.

## Superseded entries

None.

## Confirmation log

### 2026-12-20 — Final summary

- **Summary Presented**: Make the first question answerable through relevant, grounded decisions, explicit context, connected reasoning, precise words, comparable outcomes and faithful confirmation summaries. Improve the existing shared standard across commands, retain reusable cases and record this comparison. Preserve current workflows and exclude new remediation and instrumentation.
- **User Confirmation**: “确认全部，按项目现有配置继续。”
- **Entries Confirmed**: NEED-001, NEED-002, NEED-003, NEED-004, NEED-005, CON-001, DEC-001, DEC-002, OUT-001.
- **Stage**: Final. Automatic advancement enabled.
