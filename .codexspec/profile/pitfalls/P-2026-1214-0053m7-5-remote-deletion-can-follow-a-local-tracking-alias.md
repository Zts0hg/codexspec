### P-2026-1214-0053m7-5: Remote deletion can follow a local tracking alias

- claim: An exact lease for a remote branch does not constrain the local tracking update that follows a named push.
- type: pitfall
- scope/when: authorizing operations on particular remote refs while protecting unrelated local refs
- root-cause: Git can update the local tracking ref through a symbolic reference and remove its target as part of a successful remote deletion.
- workaround: Check the effective fetch mapping and tracking ref identity before observation and execution. Retain symbolic or ambiguous destinations. Use a local bare fixture and compare all local refs and tags before and after the operation.
- lesson: Check both repositories for side effects of a named push.
- evidence.facts: A disposable repository mapped its feature tracking ref to an unrelated local branch via a symbolic ref. The leased deletion succeeded at the bare destination and removed that unrelated local branch.
- evidence.state: Reproduced with Apple Git 2.39.5 in isolated repositories for feature 2026-1214-0053m7.
- provenance: automatic distill during verification of 2026-1214-0053m7-feature-cleanup, 2026-12-14, derivation: inferred, confidence: high
- status: candidate
- consolidation: candidate; cluster: git-symbolic-ref-dependencies
