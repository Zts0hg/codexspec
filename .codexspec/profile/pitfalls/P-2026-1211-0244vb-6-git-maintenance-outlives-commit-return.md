### P-2026-1211-0244vb-6: Git maintenance can outlive a successful commit

- claim: A successful Git commit does not establish that detached repository maintenance has finished writing metadata.
- type: pitfall
- scope/when: comparing complete temporary-repository snapshots or cleaning repositories immediately after real Git writes
- root-cause: Automatic maintenance can detach and continue after its initiating command returns; transient locks and object files can change during a subsequent read-only operation.
- workaround: For fixtures requiring a stable complete repository snapshot, set repository-local maintenance.autoDetach=false and gc.autoDetach=false before the first write. Keep automatic maintenance enabled, retain all metadata assertions and exercise real forced maintenance. Cleanup callbacks must still tolerate already-removed transient files as described in [[P-2026-1003-204985-4]].
- lesson: Synchronize the writer lifecycle when asserting immutability; filtering metadata or accepting a rerun hides the cause.
- evidence.facts: Run 48674014542 macOS/Python 3.11 reports a snapshot losing '.git/objects/maintenance.lock'. A native Git 2.39.5 probe records ten descendant events after commit exit with detachment and zero with both detachment settings false. The added real-Git regression first fails because '.git/gc.pid' still exists; all 49 installation-upgrade tests pass after synchronous fixture maintenance.
- evidence.state: Focused correction verified in feature 2026-1211-0244vb; supported-platform full validation and independent review remain pending at capture.
- provenance: automatic distill during CI investigation, 2026-12-11; derivation: inferred; confidence: high
- status: candidate
- consolidation: candidate; cluster: git-background-lifecycle
