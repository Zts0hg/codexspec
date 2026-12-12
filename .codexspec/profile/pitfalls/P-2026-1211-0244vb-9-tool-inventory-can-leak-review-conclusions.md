### P-2026-1211-0244vb-9: Agent inventory tools can expose earlier review conclusions

- claim: Preserve reviewer isolation throughout tool use; a fresh context alone does not prevent later exposure to previous reviewer conclusions.
- type: pitfall
- scope/when: coordinating fresh isolated primary or specialist reviews with tools that enumerate agents, sessions or their completed outputs
- root-cause: An inventory response can include a completed agent's final summary. Calling it after a fresh review starts injects earlier judgments into that reviewer's context even when the initial task and history were isolated.
- workaround: Keep agent/session inventory and scheduling in the outer coordinator. Give reviewers explicit assigned identities, source paths and private receipt paths; they do not need inventory tools. If a tool unexpectedly exposes earlier reviewer conclusions, retain the exposure/attempt record, stop that component as incomplete, and start a fresh context with only the protocol, current evidence, environment and validated neutral obligations. Do not forward the exposed summary or a paraphrase to its replacement. Ordinary selected artifacts remain non-authoritative evidence for independent verification; tool-delivered prior reviewer conclusions require the separate context boundary above.
- lesson: Independent review is an end-to-end information boundary across initial context, messages and tool responses. Apply this together with [[P-2026-0811-1418yq-1]], which establishes the initial isolated-subagent requirement.
- evidence.facts: During an isolated specialist attempt, an agent-inventory response exposed an earlier reviewer's final summary. The component stopped before project verification, its attempt remained incomplete, and a fresh replacement received no exposed conclusions.
- evidence.state: Observed in feature 2026-1211-0244vb-cicd-efficiency; implementation.md event46 retains the exposure and incomplete-attempt boundary.
- provenance: distill @implement-tasks, 2026-12-11, derivation: inferred, confidence: high
- status: candidate
