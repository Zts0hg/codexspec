### P-2026-1211-0244vb-7: Native path strings use platform separators

- claim: Filename-keyed snapshots and serialized reports must use one declared path representation on both sides of a comparison.
- type: pitfall
- scope/when: comparing Windows and POSIX report paths or deriving expected filesystem snapshot dictionaries
- root-cause: str(Path(...)) uses the native separator. A literal slash-separated key differs from a Windows snapshot key even when both identify the same relative file.
- workaround: Choose a portable representation such as relative_path.as_posix() at a serialization boundary, or construct native keys consistently. Preserve raw data and reject collisions, traversal and absolute paths when normalizing external report keys. For a whole-directory immutability check, take the complete baseline snapshot after the intended user mutation and compare the complete result directly.
- lesson: Keep path rendering, filesystem identity and snapshot ownership explicit when moving evidence between platforms.
- evidence.facts: The first source-aware coverage comparator rejected Windows backslash keys before producing a comparison; separator normalization with collision/absolute/traversal denial controls preserved every unchanged covered line. CI run 48692809735 passes four Unix matrix jobs but both Windows jobs fail the added GC test at before.pop('.codexspec/scripts/common.sh'). A real-Git control with Windows-formatted snapshot keys reproduces that KeyError. Taking the complete snapshot after the file deletion passes the same control and all 49 upgrade cases in 15.59 seconds.
- evidence.state: Feature 2026-1211-0244vb; local real-Git and Windows-key-format controls pass. The key-format model is supplemental; fresh native Windows verification of the corrected test remains required.
- provenance: automatic distill during CI investigation, 2026-12-11; derivation: inferred; confidence: high
- status: candidate
