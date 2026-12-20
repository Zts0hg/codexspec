# Design for clear first questions

[Specification](spec.md) · [Confirmed requirements](requirements.md) · 2026-12-20

## Context

A visible question can omit the distinction that motivated the investigation. The agent needs to check the actual words that reach the reader. Synchronization alone cannot establish clarity.

## Architecture & Components

### D1 — Shared Expression Standard

Covers: REQ-001, REQ-002, REQ-003, REQ-004, NFR-001

The existing English fragment at `internal/command_templates/fragments/expression-standard.md` keeps its general output guidance. Within it, instructions for decisions and confirmations cover grounding, plain causal explanations, comparable choices, a reader check before sending and faithful summaries. The command still controls whether interaction is permitted or required. The visible request includes any structured question and options.

### D2 — Distribution and verification

Covers: REQ-001, REQ-002, REQ-003, REQ-004, NFR-001

All 28 command sources already include the fragment. The existing renderer produces complete templates. The local installer produces Claude commands, Codex skills and the installation manifest. Template tests protect the instructions and inclusion across commands. The existing distribution check and an isolated installation check validate propagation.

### D3 — Reusable examples

Covers: REQ-001, REQ-002, REQ-003, REQ-004, REQ-005

Two Markdown files in `internal/references/` pair scenario inputs with separate reviewer criteria by stable case ID. Additional cases can be appended to both. A feature-local comparison records earlier and revised wording with a reason for each judgment. Inputs contain only de-identified facts and the task. Maintainers can reuse them without loading the answer key or older outputs.

## Key Design Decisions

### Apply the guidance at the existing point of use

Covers: REQ-001, REQ-002, REQ-003, REQ-004, NFR-001

The same problem arises during discovery and later decisions. A single conditional instruction reaches both hosts and avoids per-command drift. Additional prompt text costs context in every command, so keep examples and review instructions outside the fragment and leave short questions short.

### Separate evidence of delivery from evidence of meaning

Covers: REQ-003, REQ-004, REQ-005, NFR-001

Automatic tests can detect missing instructions or stale outputs. A reviewer must still identify what a reader can infer from a first question or summary. Keeping the evidence as prose permits alternative valid wording without an automated scoring service. Case results describe those examples only.

## Requirements Coverage

| Requirement | Design | Evidence |
| --- | --- | --- |
| REQ-001 | D1, D3 | Check goal, facts, dependencies and authorization |
| REQ-002 | D1, D3 | Trace the reason for asking in plain words |
| REQ-003 | D1, D3 | Test the same situation under each choice before sending |
| REQ-004 | D1, D3 | Check confirmation wording in isolation |
| REQ-005 | D3 | Keep prompts separate from criteria and results |
| NFR-001 | D1, D2 | Maintain the shared instructions and preserve command behavior |
