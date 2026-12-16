### P-2026-1214-0053m7-3: Ignored files can be lost during integration

- claim: A clean checkout can still lose ignored files in either direction of local integration.
- type: pitfall
- scope/when: advancing a branch or preparing a divergent merge in a checkout that might contain local assets
- root-cause: The ordinary status view hides ignored files. A merge can replace an ignored destination with incoming tracked content. On Apple Git 2.39.5 even `--no-overwrite-ignore` allowed this in a divergent `--no-commit --no-ff` merge.
- workaround: Check actual destination files and the incoming write set, including ancestors, renames and conflict paths. Stop on an unresolved collision. Preserve the file independently or obtain its specific disposition, recheck, then use the additional Git guard.
- lesson: Verify both merge directions against real filesystem contents before the first write.
- evidence.facts: Disposable checkouts with empty porcelain status each held a unique ignored image. Both ordinary merges replaced it. The additional option protected the fast-forward only. Both directions preserved the independently transferred image in `test_s9_receiving_checkout_can_be_clean_but_hide_an_incoming_collision`.
- evidence.state: Reproduced with Apple Git 2.39.5 in isolated repositories for feature 2026-1214-0053m7.
- provenance: automatic distill during verification of 2026-1214-0053m7-feature-cleanup, 2026-12-14, derivation: inferred, confidence: high
- status: candidate
