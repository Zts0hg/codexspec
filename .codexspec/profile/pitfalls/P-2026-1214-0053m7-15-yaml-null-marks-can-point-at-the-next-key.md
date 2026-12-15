### P-2026-1214-0053m7-15: A YAML null mark can point at the next key

- claim: A scalar's parser span can be an unsafe insertion point for an implicit null.
- type: pitfall
- scope/when: editing individual YAML values in project configuration or Markdown frontmatter while retaining surrounding text
- root-cause: For a block key such as `? description` without a value indicator, PyYAML may report a zero-width value at the next token. Inserting text there can merge it with the following key.
- workaround: Verify that an empty span belongs to a real value indicator before splicing. Leave key-only entries alone during a translation refresh. When a configuration setter must supply a value, use scanner tokens to identify the key and introduce the missing indicator in the correct context, as in `src/codexspec/worktrees.py`.
- lesson: Reparse the edited text and check the following field, comments and body, including when another translated field still needs updating.
- evidence.facts: A refresh after a key-only description or argument hint damaged the following tool restriction or produced invalid YAML. Plain and explicit keys with a colon remained valid.
- evidence.state: In `test_s15b_language_respects_a_key_without_a_value_indicator`, 32 of 56 direct and CLI cases exposed the issue. All passed with LF and CRLF inputs in a 111-case translation selection.
- provenance: automatic distill during verification of 2026-1214-0053m7-feature-cleanup, 2026-12-15, derivation: inferred, confidence: high
- status: candidate
