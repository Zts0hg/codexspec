### P-2026-1211-0244vb-4: Python bindings extend beyond Name nodes

- claim: Counting `ast.Name` assignment nodes alone does not establish that a Python name has one declaration.
- type: pitfall
- scope/when: static source validation that treats a single literal assignment as proof of an immutable version or other policy value
- root-cause: Function/class definitions, import aliases, exception targets and pattern captures store binding names directly in node fields. They can replace or remove a value without another `Name(Store)` occurrence. A wildcard import also leaves the bound names unknown.
- workaround: Enumerate the relevant syntactic binding forms, including assignment/deletion Name nodes and definition/import/exception/pattern fields. Reject unknown wildcard binding sets when the proof requires uniqueness. Test against an independently committed source while restoring the current checkout, so current-source success cannot mask a different referenced source. Keep this declaration check separate from executing or claiming general runtime safety of arbitrary Python code.
- lesson: An AST is a syntax model, and one node kind is not a complete semantic binding inventory. Establish the proof's scope and account for every applicable binding form.
- evidence.facts: In the CI policy reference validator, real Git tags appended a function definition, import alias or exception target named `__version__`, while current source was restored. All three cases failed with DID NOT RAISE against the first AST repair at 9ada4d5. The expanded declaration validator then passed all 145 policy/environment/report/network controls, including the three regressions, in 47.88 seconds.
- evidence.state: Feature `2026-1211-0244vb-cicd-efficiency`, 2026-12-11. At capture, the focused outcome was verified; full native verification and independent review were pending for the amended source. No invalid tag was published or executed.
- provenance: distill @implement-tasks, 2026-12-11, source feature 2026-1211-0244vb, derivation: inferred, confidence: high
- status: candidate
- consolidation: candidate; cluster: python-static-validation
