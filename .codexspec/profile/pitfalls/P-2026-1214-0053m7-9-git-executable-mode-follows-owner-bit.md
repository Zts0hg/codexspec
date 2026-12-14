### P-2026-1214-0053m7-9: Git executable mode follows the owner execute bit

- claim: A manual Git cleanliness check can miss a local executable change even when the file and index bytes match.
- type: pitfall
- scope/when: comparing a regular file with its index mode before overwriting it on POSIX filesystems
- root-cause: Git accepts several boolean spellings for `core.filemode` and defaults to tracking executable changes when the key is absent. It compares the owner's execute bit. Group and other execute bits can remain set when the owner bit is removed.
- workaround: Query Git's effective boolean with `git config --bool --default true --get core.filemode`. When enabled, compare `stat.S_IXUSR` with the tracked regular-file mode. Preserve ordinary permissions across replacement. Check staged state and the applicable byte conversion policy separately, as described in [[P-2026-1017-0958co-1]].
- lesson: Exercise both accepted configuration forms and changes that affect only some permission bits. Include a disabled-policy control.
- evidence.facts: Git reported local changes under `yes`, `on`, `True`, `1` and the default. It also reported a change from 0755 to 0655. A raw comparison with `true` and a mask of 0111 missed those changes. The control from 0644 to 0655 was clean.
- evidence.state: Reproduced with Apple Git 2.39.5 and POSIX modes. The nine cases in `tests/test_cleanup_workflow.py::test_s15b_helper_refresh_observes_effective_git_mode` passed after the correction.
- provenance: automatic distill during verification of 2026-1214-0053m7-feature-cleanup, 2026-12-14, derivation: inferred, confidence: high
- status: candidate
