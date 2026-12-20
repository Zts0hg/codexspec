### P-2026-1220-0337u0-1: Git batches can fetch past an earlier rejection

- claim: A read-only check can write to a partial clone when a batch requests objects beyond the first failing path.
- type: pitfall
- scope/when: combining ordered Git object reads in a preflight, cleanup or CI check that can stop early
- root-cause: Git can fetch missing blobs from a promisor remote while processing `cat-file --batch`. By the time the caller checks the first response, later requests may already have added packs to the repository.
- workaround: Use `GIT_NO_LAZY_FETCH=1` and `GIT_ALLOW_PROTOCOL=""` for speculative reads only. Discard a failed batch. If individual reads were allowed, perform them in the original order and stop at the first rejection. Require a successful individual read for a missing object before trusting its contents. Test with a local `file://` clone made with `--filter=blob:none --no-checkout` and compare the object store as well as the result.
- lesson: Validate side effects on early exits when replacing a sequence of reads with a batch.
- evidence.facts: With the first file edited and a later blob absent, single reads left the clone unchanged. An unrestricted batch reported the same first edit but added three files on Apple Git 2.39.5 and four on Git 2.56.1. Local-only batching with ordered fallback added none. When the first file was clean, both implementations reached the missing object and accepted the clean project.
- evidence.state: Reproduced in disposable local partial clones during CI optimization on macOS, 2026-12-20. The local-only batch failed on one Git version and emitted a missing record on the other.
- provenance: automatic distill during Git query equivalence checks, 2026-12-20, derivation: inferred, confidence: high
- status: candidate
