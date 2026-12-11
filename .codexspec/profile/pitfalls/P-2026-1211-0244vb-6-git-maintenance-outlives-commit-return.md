### P-2026-1211-0244vb-6: Git maintenance can outlive a successful commit

- claim: A successful Git commit does not establish that detached repository maintenance has finished writing metadata.
- type: pitfall
- scope/when: comparing complete temporary-repository snapshots or cleaning repositories immediately after real Git writes
- root-cause: Automatic maintenance can detach and continue after its initiating command returns; transient locks and object files can change during a subsequent read-only operation.
- workaround: For fixtures requiring a stable complete repository snapshot, set repository-local maintenance.autoDetach=false and gc.autoDetach=false before the first write. Keep automatic maintenance enabled, retain all metadata assertions and exercise real forced maintenance. When a regression requires GC specifically, enable maintenance.gc.enabled explicitly and assert actual task execution; a low gc.auto threshold alone does not choose the task. Cleanup callbacks must still tolerate already-removed transient files as described in [[P-2026-1003-204985-4]].
- lesson: Synchronize the writer lifecycle when asserting immutability; filtering metadata or accepting a rerun hides the cause.
- evidence.facts: Run 48674014542 macOS/Python 3.11 reports a snapshot losing '.git/objects/maintenance.lock'. A native Git 2.39.5 probe records ten descendant events after commit exit with detachment and zero with both detachment settings false. The added real-Git regression first fails because '.git/gc.pid' still exists; all 49 installation-upgrade tests pass after synchronous fixture maintenance.
- evidence.state: Synchronous fixture maintenance passes the full local 3,116-case gate at 72ec94e. Its new GC-specific regression fails on CI Git 2.56.1 because the default geometric strategy does not enable GC. Explicit task enablement retains the detached negative control and full-snapshot positive control; all 49 module cases pass in 11.22 seconds. Refreshed supported-platform validation and independent review remain pending.
- evidence.reference: Git 2.56.1 builtin/gc.c initialize_task_config selects geometric_strategy by default and honors per-task enabled overrides: https://raw.githubusercontent.com/git/git/v2.56.1/builtin/gc.c
- provenance: automatic distill during CI investigation, 2026-12-11; derivation: inferred; confidence: high
- status: candidate
- consolidation: candidate; cluster: git-background-lifecycle
