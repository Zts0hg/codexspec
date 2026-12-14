### P-2026-1214-0053m7-8: Packed and loose Git refs can share storage

- claim: Two directly enumerated Git refs can be affected by a deletion authorized for just one name.
- type: pitfall
- scope/when: checking ancestry, deleting or renaming refs when different names may identify the same file
- root-cause: Git keeps a packed entry under its original spelling. A second spelling can later be written as a loose ref. On a case-insensitive volume Git can enumerate both names, yet resolve the first through the second one's loose file. Removing the packed name can unlink that file as well.
- workaround: Inspect other names and the actual loose ref and reflog identities on every affected filesystem, including the client tracking update described in [[P-2026-1214-0053m7-5]]. Verify both ancestry operands against Git's actual lookups. Refuse ambiguous storage. With only a remote advertisement, check competing direct names and symbolic targets because the client cannot inspect the receiver's filesystem. In a disposable repository, pack the first name, create the second at equal and different tips and compare both the enumerated values and actual name lookups before and after the operation.
- lesson: A lease or an expected object ID alone cannot show which physical entries an operation will affect. Keep distinct files on case-sensitive storage independent.
- evidence.facts: After `git pack-refs --all --prune`, creating an upper-case loose variant allowed Git to list both names. With equal object IDs a deletion removed both local branch names, both client tracking names or both receiving branch names. The client tracking update removed both names even with different object IDs. A packed default branch contained a feature while its effective lookup through a loose spelling lacked that commit. The same-ID deletion of both receiving names was also reproduced from the client using only protocol v2 advertisements.
- evidence.state: Reproduced in disposable Git 2.39.5 repositories on a case-insensitive macOS volume during feature 2026-1214-0053m7. The receiver used local file transport.
- provenance: automatic distill during verification of 2026-1214-0053m7-feature-cleanup, 2026-12-14, derivation: inferred, confidence: high
- status: candidate
