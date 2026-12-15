### P-2026-1214-0053m7-12: Repository path reuse can replay approvals

- claim: A stable store key derived from the Git common directory path can outlive the repository that authorized an operation.
- type: pitfall
- scope/when: binding mutable operations to earlier observations in a store shared across Git worktrees
- root-cause: Replacing a repository at the same location leaves its lexical cache key and the external payload unchanged. An approval derived only from those two values can still match. Even if the approval carries the directory identity, a fresh inspection by the new occupant can adopt old resources if their original ownership record identifies only a location.
- workaround: Bind the inspected common directory's filesystem identity to both the original authenticated reservation and the approval. Leave records without verifiable ownership intact. Recompute it from the current caller during locked reinspection. Keep the path key for locating the shared store and avoid tying authorization to a particular linked checkout.
- lesson: Verify both the acting repository and the selected resource before reusing a grant.
- evidence.facts: Moving the original repository aside and creating another at the same location left five grants valid for held or released copies and historical results. Tests in `tests/test_cleanup_runtime.py` reproduced these removals and verified that a genuine linked caller can still use the grant.
- evidence.state: All five replacement cases were refused after the check was added. The five linked controls passed in the same 88-case selection. `test_s3_s4a_s8_new_grant_requires_the_original_round_owner` then exposed fresh access to active, held, released and partly removed rounds after path reuse. These four failures and four linked controls passed in the 140-case runtime suite after binding the original owner.
- provenance: automatic distill during verification of 2026-1214-0053m7-feature-cleanup, 2026-12-15, derivation: inferred, confidence: high
- status: candidate
