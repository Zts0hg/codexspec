# Confirmed requirements for concise implementation and review records

**Feature ID**: 2026-1212-123798
**Status**: Confirmed
**Last confirmed**: 2026-12-12

Only confirmed entries govern downstream work.

## Background

The [continuous history requirements](../2026-1210-143463-implementation-records/requirements.md)
require self-contained records, meaningful repairs, actual reports, continuous identifiers,
separate delivery and review verdicts, and isolated review. Those decisions still apply.
The [review convergence requirements](../2026-1008-1952ti-review-convergence/requirements.md)
also retain fresh complete acceptance after incremental reviews.

At baseline `852342c`, the [CI/CD implementation record](../2026-1211-0244vb-cicd-efficiency/implementation.md)
has 68 event, repair and implementation headings under unresolved matters.
The [review record](../2026-1211-0244vb-cicd-efficiency/review-code.md) still includes
full inventories and command attestations alongside reports and validated results.
The implementation instructions and review template require inline JSON. Extra inventories
are discretionary copies. Delivery checks cover fidelity and links but lack a whole-document
editing pass. These observations motivate the changes below.

## Needs

### NEED-001 — Define the purpose of each record before writing

- **Status**: confirmed
- **Statement**: Guide authors to write an orderly, clear and necessary account.
  In `implementation.md`, explain significant changes, technical reasons, repairs,
  independent verification, results and remaining risks. In `review-code.md`,
  preserve each formal report, its findings, evidence and verdict. Use stable links
  in both directions while keeping treatment and outcome readable in context.

### NEED-002 — Capture progress quickly and resume safely

- **Status**: confirmed
- **Statement**: Allow quick additions during execution. Preserve significant failures,
  interruptions, unresolved obligations and recovery information. Resume the same
  history without duplicating events. A stop must leave truthful, usable progress.

### NEED-003 — Edit both documents in full before completion

- **Status**: confirmed
- **Statement**: Require implement-tasks to read both records in full, organize
  sections and chronology, reconcile summaries, consolidate repetition and remove
  unrelated operations, transient paths, stale status and routine narration.
  Preserve decision-relevant history, actual past verdicts and supporting facts.
- **User evidence**: “可以在过程中快速叠加累计，但是在完成后应该有一个完整审阅和整理的环节来确保内容的质量。”

### NEED-004 — Recheck the finished records against the evidence

- **Status**: confirmed
- **Statement**: Check accuracy, completeness, necessity, readability, structure
  and navigation after editing. Correct defects and recheck before declaring delivery.
  Verify the guidance using positive and negative cases including multiple rounds,
  resumption, missing cache and complete but unedited logs.

## Decision

### DEC-001 — Preserve formal reports and keep machine records external

- **Status**: confirmed
- **Decision**: Retain the human-readable formal report for every round. Add only
  necessary facts unique to machine or component results and verifiable provenance.
  Do not stack duplicate primary or specialist reports. Keep complete JSON in
  external review storage. The documents must explain the work even after cache loss.
- **Effect**: Replaces mandatory inline JSON in the previous implementation instructions
  and template. Existing validation of the original results remains mandatory.
- **User evidence**: “完整 JSON 留在外部评审存储，缓存清理后仍能读懂过程”.

## Constraint

### CON-001 — Preserve verification quality and separate outcomes

- **Status**: confirmed
- **Statement**: Retain verification coverage, strict result validation, independent
  review and fresh complete final review. Unresolved record defects prevent delivery,
  including auto-dev completion, without changing the actual code verdict. Judge
  documents by their substance and organization, without a size cutoff.

## Exclusions

### OUT-001 — Keep the existing workflow and historical boundaries

- **Status**: confirmed
- **Statement**: Apply the rules to new and resumed work. No bulk editing of
  completed features, cache-policy change or new runtime checker. Use implement-tasks,
  the document templates, delivery checks and regression verification.

## Open questions

None. No unresolved assumptions or superseded entries in this feature.

## Confirmation log

### 2026-12-12 — Final discovery confirmation

The user selected retention of each formal human report with external machine results,
then confirmed NEED-001 through NEED-004, DEC-001, CON-001 and OUT-001 including
full editorial review and recheck by implement-tasks within the existing workflow.
Final confirmation authorizes the configured automatic progression.
