### S-2026-1211-0244vb-1: Keep the checkout stable while mutating gates run

- claim: Serialize source and staging edits with formatting or whole-tree mutation-detecting gates.
- type: strategy
- scope: self
- scope/when: preparing commits or running pre-commit and similar gates while implementation or other formatting commands are active
- trigger: A gate is still running when another task would modify tracked files or staging, or a read-only hook unexpectedly reports that files were modified.
- action: Finish the mutating gate before editing or restaging. Inspect actual changes, accept only intended corrections, and reanalyze the prepared tree before a guarded commit. Parallelize checks only when their writes and observed inputs cannot interfere. Do not bypass hooks or attribute another task's edits to the current hook.
- evidence.facts: Concurrent source edits caused shellcheck and pip-audit to report "files were modified by this hook" despite the dependency check printing "No known vulnerabilities found". The installed pre_commit.commands.run compares the whole Git diff before and after each hook. A stable subsequent manual-stage pass succeeded.
- evidence.state: Observed at feature 2026-1211-0244vb, business commit f010c8ffb859f33371668f8685a4edcb61e2163f; static.log/static-new.log and static-final.log retain the contrasting attempts. This is distinct from a formatter's own legitimate first-pass corrections.
- provenance: automatic distill after commit-staged, 2026-12-11; source feature 2026-1211-0244vb; derivation: inferred; confidence: high
- status: candidate
