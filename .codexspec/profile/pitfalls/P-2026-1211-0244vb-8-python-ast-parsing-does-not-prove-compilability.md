### P-2026-1211-0244vb-8: Python AST parsing does not prove compilability

- claim: A successfully constructed Python AST does not establish that the program can compile.
- type: pitfall
- scope/when: validating tag-owned or other untrusted Python source without executing it, including static version-provider checks
- root-cause: AST construction omits compiler checks such as rejecting a module-level return. Matching program bytes proves consistency only; equal copies can both be invalid Python.
- workaround: Compile the source or parsed AST with compile(value, filename, "exec", dont_inherit=True) using the supported minimum Python runtime, and reject compilation errors. Never execute or import that source for validation. Retain independent identity/equality and declaration checks; compilation does not establish arbitrary runtime behavior. Keep a positive control that would create a temporary sentinel if the checked code executed. Related binding-inventory limits remain in [[P-2026-1211-0244vb-4]].
- lesson: Separate byte identity, language-format validity, static declaration meaning and executed behavior; each establishes a different property.
- evidence.facts: Source a8e1c1c accepts a canonical ancestral tag whose equal standalone helper/runtime contain invalid syntax after current files are restored and full execution is selected. Independent actual reference/aggregate CLIs accept that fixture while Python compilation rejects it. New real-Git controls cover malformed helper syntax and AST-accepted module-level returns in both helper and CLI source; all three rejection controls fail before the repair. The compile-only guards pass them while the sentinel positive control stays absent. The complete 17-control source/format group passes in 109.70 seconds.
- evidence.state: Feature 2026-1211-0244vb-cicd-efficiency, 2026-12-11. No live tag was published or changed, and no tag-owned program was executed. The local source/format repair is verified; full native, exact-head and fresh review gates remain pending at capture. Compilation is a format check and does not certify general safety or behavior.
- provenance: automatic distill @implement-tasks, 2026-12-11, source feature 2026-1211-0244vb; derivation: inferred; confidence: high
- status: candidate
- consolidation: candidate; cluster: python-static-validation
