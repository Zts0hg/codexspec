### P-2026-1214-0053m7-1: Local grafts can change Git ancestry decisions

- claim: When a decision requires the original commit graph, disable local grafts as well as replacement objects in the Git process that establishes ancestry.
- type: pitfall
- scope/when: using local Git objects to verify integration, history exposure or remote ancestry before a consequential action
- root-cause: `GIT_NO_REPLACE_OBJECTS=1` disables replacement refs. Git still reads parent overrides from `info/grafts`. An unchanged pair of commit IDs can therefore yield the wrong containment verdict.
- workaround: Run history queries with `GIT_NO_REPLACE_OBJECTS=1` and `GIT_GRAFT_FILE=os.devnull` in a sanitized subprocess environment. Keep the repository files untouched. Require real objects and independent tip verification. Check both directions with a disposable repository and a false local parent edge.
- lesson: Verify the history interpretation as well as the endpoint IDs that authorize an action.
- evidence.facts: With an unmerged feature and an unchanged bare remote, the temporary repository in `test_s12b_ancestry_must_not_use_local_grafts` reported `merged=true` when two local graft entries reversed the apparent ancestry. Directing graft reads to the null device restored the unmerged verdict locally and for the remote query. The remote ref stayed intact.
- evidence.state: Reproduced on Apple Git 2.39.5 in feature 2026-1214-0053m7. The regression and the ordinary positive leased-deletion case both passed with the corrected environment.
- provenance: automatic distill during implementation verification for 2026-1214-0053m7-feature-cleanup, 2026-12-14, derivation: inferred, confidence: high
- status: candidate
