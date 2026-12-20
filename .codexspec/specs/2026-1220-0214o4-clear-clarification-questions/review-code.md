# Code review record for clear first questions

## Current review status

**[Round 5](#round-5) passed the complete feature review** at `sha256:7e605fbba66ed56c085b23c3cc2d4d16089156b0f75ccab74accf3b9addfa92c`. All defect and maintenance follow-ups are verified. The archive and cross-links were checked separately. See [implementation and delivery](implementation.md).

## Review rounds

<a id="round-1"></a>

### Round 1 — Interrupted complete review

The complete feature review selected 101 entries at HEAD and merge base `008f06da2f3f4154271d0568a28ccb5880f044b4` against `origin/main` at `4b5c33fa252214bd018703ab004b8d02068b4480`. The resolver and per-entry digests established `sha256:5560a30660562a28258c60fde9fc4ab6967efd1cf384df8c4395a5c1a3969351` for [implementation 1](implementation.md#implementation-1).

The coordinator was interrupted. No formal result or earlier loop ledger was available on resumption. The selection evidence survived. There was no verdict to carry forward. The coordinator reconstructed the review scope from the confirmed requirements, task scenarios and unchanged target, then requested [a fresh complete review](#round-2).

<a id="round-2"></a>

### Round 2 — Interrupted complete review

The service restarted during the independent review of [implementation 1](implementation.md#implementation-1). The full selection and all 99 retained digests matched [round 1](#round-1). No result or new obligation was available. [Round 3](#round-3) repeats the complete review.

<a id="round-3"></a>

### Round 3 — Complete review

The isolated primary reviewer assessed [implementation 1](implementation.md#implementation-1) at `sha256:5560a30660562a28258c60fde9fc4ab6967efd1cf384df8c4395a5c1a3969351`. The defect result and maintenance companion were validated for that target.

#### Verdict

**FAIL** — The new fresh-install test rejects complete Windows output because it compares a multiline LF fragment to files with native CRLF line endings.

#### Scope

- Complete default review of `/Users/xiaoming/code/codexspec-codexspec-worktrees/2026-1220-0214o4-clear-clarification-questions`, branch `2026-1220-0214o4-clear-clarification-questions`. HEAD and merge base are `008f06da2f3f4154271d0568a28ccb5880f044b4`. Base `origin/main` points to `4b5c33fa252214bd018703ab004b8d02068b4480`. No single commit, parent or focus override was selected. Explicit feature `.codexspec/specs/2026-1220-0214o4-clear-clarification-questions`. Decision mode `reviewer`.
- Of 101 entries, 0 are committed changes, 0 staged, 86 unstaged and 15 untracked. I reviewed 14 directly and verified 85 through the generators and content checks. I excluded two separately validated process records from the verdict, `.codexspec/specs/2026-1220-0214o4-clear-clarification-questions/implementation.md` and `.codexspec/specs/2026-1220-0214o4-clear-clarification-questions/review-code.md`. The `codexspec-process-records-v1` projection preserves the other 99 entries and recomputes their counts. The reproduced fingerprint is `sha256:5560a30660562a28258c60fde9fc4ab6967efd1cf384df8c4395a5c1a3969351`.
- The isolated primary reviewer completed all five passes, four contracts and four partitions covering interaction, cases, delivery and regression checks. No high-impact boundary changed or required a specialist. There were no incoming obligations. The review records are at `/Users/xiaoming/.cache/codexspec/review/797fd308835574ea54a57974956066b8573c8b3d70922981ed7081842e60bc75/results/sha256-5560a30660562a28258c60fde9fc4ab6967efd1cf384df8c4395a5c1a3969351`.
- Public command compatibility applies to all 28 commands. Build and distribution behavior applies to shared inclusion and installer output. Parsing and configuration apply to installation hashes and native text handling. Existing command permissions and non-interactive rules remain in force. No new action, network access, authorization mechanism or destructive file operation was introduced.
- COMMON and CHANGE govern the full review. LOG and BUS cover ordering, visible choices and approval conditions. SEC covers de-identification and exclusion of internal exercises. ROB and LANG-PYTHON cover missing content, return values, hashes and newline conversion. MAI covers Q06 and shared-source reuse. All applicable checks are complete. CON is inapplicable because tests use independent fixtures with no new shared state. PER is inapplicable because the change adds static instructions and bounded fixture checks without a consequential runtime operation. See `standards.json` for individual sections, evidence and digests.

#### Findings

**[F-001][P2] tests/test_expression_standard.py:61 — Valid Windows installations fail the new regression test**

The fragment comes from the LF checkout required by `.gitattributes`. The new assertion counts its raw bytes across 17 line breaks. Windows writes native CRLF through `src/codexspec/commands/installer.py:509` and `src/codexspec/integrations/codex.py:111`. Cleanup also honors native line endings at `src/codexspec/installations/upgrade.py:340–341`. Both Windows jobs in `.github/workflows/ci.yml:168–222` run the test. It fails before checking the exclusion of case materials.

The isolated CRLF probe in `06-native-newlines.json` invoked the actual test and reproduced the assertion at line 61. Both hosts had zero raw matches and exactly one after newline normalization. Compare fresh Markdown as UTF-8 text with universal newlines, keeping the exact count. The RC-001 search found no other affected assertion. Tracked copies and manifest hashes at lines 41–48 correctly require exact bytes. The distribution checker at `internal/command_template_fragments.py:646–647,694–695` already normalizes only newly generated files.

##### Maintenance Suggestions

**[M-001] internal/references/expression-cases.md:29 — Give Q06 fictional identifiers for the selected report and partner**

`internal/references/expression-checks.md:29` asks whether the request names the report and recipient. The input supplies neither name. The reconstruction at `.codexspec/specs/2026-1220-0214o4-clear-clarification-questions/expression-comparison.md:55` can only refer to the earlier selections. Supply a fictional title and partner label in the case, then use both in the reconstruction and its assessment. This lets a reviewer identify the exact export and recipient from the visible question. Retain Q06, the internal notes, explicit approval, de-identification and the separation from public commands.

#### Requirements Coverage

**Complete.** NEED-001 through NEED-005 map to the decision, explanation, comparison, pre-send and summary instructions. CON-001 and DEC-001 preserve proportional detail, independent approvals, automated paths and general writing rules across all 28 commands. DEC-002 is covered by eight paired inputs, separate criteria and labeled reconstructions. OUT-001 is preserved. The examples demonstrate individual distinctions without measuring future model adherence. F-001 concerns the portability of the TS-08 verification for NFR-001.

#### Verification Summary

The coordinator supplied the validated default resolver manifest with `--feature /Users/xiaoming/code/codexspec-codexspec-worktrees/2026-1220-0214o4-clear-clarification-questions/.codexspec/specs/2026-1220-0214o4-clear-clarification-questions`. I verified the projection and used a private detached Git clone with the selected non-record working state and copied dependencies. Every check below ran in `/Users/xiaoming/.cache/codexspec/review/797fd308835574ea54a57974956066b8573c8b3d70922981ed7081842e60bc75/rounds/112485ecbb12ebe4583f0a66bf3f9745/work/primary/repo` with external fixture and cache roots. All nine probe commands exited 0, including the probe that required reproduction of the test failure. The selected checkout and the mirror retained identical tracked-content and non-record status digests before and after each command.

- `python -B -` in 01 verified Python 3.11.13, pytest, Typer, Ruff and package provenance, plus fixture isolation.
- `python -B internal/command_template_fragments.py --check-distribution` in 02 passed. `ruff check --no-cache src tests/test_expression_standard.py` in 03 and `ruff format --check --no-cache tests/test_expression_standard.py` in 04 passed.
- `python -B -m pytest -p no:cacheprovider --basetemp <private fixtures> -q` in 05 ran the expression, fragment, workflow, design, review, integration, automation, blueprint, distill and PR suites. 382 tests passed and one case-collision fixture skipped. The `-rs tests/test_command_template_fragments.py` rerun in 09 confirmed the case-insensitive filesystem skip, with 119 passed and one skipped.
- `python -B -` in 06 simulated native Windows Markdown writes on macOS and reproduced F-001. The same launcher in 07 verified 28 single includes, 84 exact block substitutions and only 56 hash changes. Probe 08 verified eight matching cases, comparison links, distribution exclusions and rejection of the prior standard. The numbered logs retain exact commands, inputs and outcomes.
- No mandatory feature check was omitted. Native Windows CI was not run locally. The failure follows from the native writers and the byte assertion, and the controlled CRLF probe confirms it.

#### Coverage Gaps

None.

#### Follow-up

<a id="round-3-f-001"></a>

- [F-001 treatment](implementation.md#repair-1). [Round 4](#round-4) verified U-001 for both native line endings, missing or repeated instructions and separate protection for tracked artifacts.

<a id="round-3-m-001"></a>

- [M-001 treatment](implementation.md#repair-1). [Round 4](#round-4) verified that the request identifies the export and recipient.

[P2]: implementation.md#repair-1

<a id="round-4"></a>

### Round 4 — Incremental review

The review of [repair 1](implementation.md#repair-1) starts from [round 3](#round-3), `sha256:5560a30660562a28258c60fde9fc4ab6967efd1cf384df8c4395a5c1a3969351`. The four changed files reach all four earlier review partitions. The reviewer received the obligations for [F-001](#round-3-f-001) and [M-001](#round-3-m-001) separately.

#### Verdict

**PASS** — All four affected contracts passed the incremental review with no merge-blocking defect. Final acceptance still requires an independent complete review.

#### Scope

- The default selector covers `/Users/xiaoming/code/codexspec-codexspec-worktrees/2026-1220-0214o4-clear-clarification-questions` on branch `2026-1220-0214o4-clear-clarification-questions`. HEAD and merge base are `008f06da2f3f4154271d0568a28ccb5880f044b4`. Base `origin/main` resolves to `4b5c33fa252214bd018703ab004b8d02068b4480`. No single commit or parent was selected.
- Explicit feature `.codexspec/specs/2026-1220-0214o4-clear-clarification-questions` supplies complete requirements context. No extra focus was requested. The target is `sha256:47eaf462b0d07c8ff13a7a314cc16b82691383cc28ce4fed8132120dc5f99fee`. This incremental round starts from `sha256:5560a30660562a28258c60fde9fc4ab6967efd1cf384df8c4395a5c1a3969351`. Its four changed files affected all four partitions. All 99 retained paths were examined afresh. Nothing was carried forward.
- The full inventory has 101 paths, with 0 committed, 0 staged, 86 unstaged and 15 untracked. I reviewed 14 directly, verified 85 with tools or generators and excluded two separately validated process records under `codexspec-process-records-v1`. Their contents remain outside this verdict and digest. They are `.codexspec/specs/2026-1220-0214o4-clear-clarification-questions/implementation.md` and `.codexspec/specs/2026-1220-0214o4-clear-clarification-questions/review-code.md`.
- One isolated primary reviewer completed the five stages in reviewer decision mode. Four contracts cover decision wording, confirmation summaries, reusable examples and delivery. The risk checks covered approval language, filesystem paths for both installations, parsing and native line endings, persisted hashes, command compatibility and distribution. No executable authority or high-impact boundary changed. No specialist was required.
- The project index, COMMON and CHANGE governed the review. LOG and BUS covered sequence, scope and exceptions. SEC covered consent and case separation. ROB and LANG-PYTHON covered the installer, newline conversion and failure detection. MAI covered case reuse and test structure. All applicable checks completed. CON and PER do not apply because the revision introduces no shared mutable lifecycle or consequential runtime work.
- Records are in `/Users/xiaoming/.cache/codexspec/review/797fd308835574ea54a57974956066b8573c8b3d70922981ed7081842e60bc75/results/sha256-47eaf462b0d07c8ff13a7a314cc16b82691383cc28ce4fed8132120dc5f99fee`.

#### Findings

None.

##### Maintenance Suggestions

- [M-002] `.codexspec/specs/2026-1220-0214o4-clear-clarification-questions/expression-comparison.md:39` — The Q04 comparison puts address entry in settings. The input in `internal/references/expression-cases.md:21` establishes only that users leave sign-in. The earlier example also mentions settings, so reusing it as a fact makes the revision harder to reproduce from the input alone. In this comparison file, describe the fallback as leaving sign-in to configure the address. Keep model discovery separate and preserve the recommendation, case identity and public commands.

#### Requirements Coverage

Complete. REQ-001 through REQ-003 cover verified premises, visible reasons, option consequences and the reader check. The shared fragment leaves interaction timing to each command. Q01–Q06 demonstrate guaranteed saving, the desktop update constraint, branch policy, independent choices, an illustration requiring no question and explicit export approval. REQ-004 preserves the creation exception and separates retry policy, notification choice and unknown desktop settings. REQ-005 keeps eight fictional inputs separate from the checks and the labeled reconstructions. NFR-001 preserves command behavior and delivery in both hosts. No new configuration, collection or scoring was introduced.

Incoming maintenance M-001 is verified separately. Q06 supplies the May Summary report, Cedar Studio, internal notes and lack of approval. The first visible request names all three and asks for permission to send. The distribution checks found no example material in the commands.

#### Verification Summary

All checks exited 0 in an independent macOS mirror under the assigned disposable directory. Copied dependencies and Python 3.11.13 resolved inside the mirror. Git status, index and content fingerprints matched before and after each check. Logs, scripts and exact commands are retained in the records directory.

- `python -B - < provenance.py` verified interpreter, package, CLI, lint and template locations.
- `python -B internal/command_template_fragments.py --check-distribution` verified source rendering and both installed formats.
- `python -B -m pytest -p no:cacheprovider --basetemp=/Users/xiaoming/.cache/codexspec/review/797fd308835574ea54a57974956066b8573c8b3d70922981ed7081842e60bc75/rounds/662702da5445a601a022eae75bb216a7/work/primary/fixtures/tests -q -r s tests/test_expression_standard.py tests/test_command_template_fragments.py tests/test_codex_integration.py tests/test_sdd_workflow_templates.py tests/test_spec_to_design_templates.py tests/test_review_code_templates.py` ran 321 tests. 320 passed. The existing case-collision test requires a case-sensitive filesystem and skipped on this host.
- `ruff check --no-cache tests/test_expression_standard.py`, `ruff format --check --no-cache tests/test_expression_standard.py` and `git diff --check HEAD` with both record paths excluded passed.
- `python -B - < integrity.py` verified TS-01, TS-02 and TS-07. All 84 command files differ from HEAD by exactly the shared fragment. Only 56 corresponding hashes changed. The prior wording, missing, duplicate, stale and CRLF-only tracked content and incorrect digests were rejected. The eight case IDs, links and package boundaries were checked.
- `python -B - < newlines.py` verified TS-08 and incoming U-001. Ten real fresh installations covered LF and forced CRLF writes. Clean outputs passed on each setting. After successful installation, missing and duplicate content injected into each host's read separately failed at the expected path. All 56 command files per installation were present and the case files were absent. This exercised Windows line endings on macOS.
- TS-03 through TS-06 were assessed against the first visible responses and the command rules. The comparisons are worked examples. They do not measure agent compliance rates. No mandatory check was omitted.

#### Coverage Gaps

None.

#### Follow-up to the incremental review

U-001 and M-001 were independently verified against [repair 1](implementation.md#repair-1).

<a id="round-4-m-002"></a>

- [M-002 treatment](implementation.md#repair-2). [Round 5](#round-5) verified that the fallback location in Q04 is supported by the input.

<a id="round-5"></a>

### Round 5 — Complete review

After the [incremental PASS](#round-4), a fresh isolated reviewer received the complete feature at `sha256:7e605fbba66ed56c085b23c3cc2d4d16089156b0f75ccab74accf3b9addfa92c` and the neutral verification request for [repair 2](implementation.md#repair-2).

#### Verdict

**PASS** — All 28 commands carry the revised standard, their interaction and approval rules remain intact, and the eight worked examples preserve the decisions readers need to make.

#### Scope

- The default selector covers the complete feature on `2026-1220-0214o4-clear-clarification-questions` at `/Users/xiaoming/code/codexspec-codexspec-worktrees/2026-1220-0214o4-clear-clarification-questions`. The explicit feature directory is `.codexspec/specs/2026-1220-0214o4-clear-clarification-questions`. HEAD and the merge base are `008f06da2f3f4154271d0568a28ccb5880f044b4`. The base is `origin/main` at `4b5c33fa252214bd018703ab004b8d02068b4480`. No commit or parent selector or additional focus applies.
- The 101 paths comprise 0 committed, 0 staged, 86 unstaged and 15 untracked entries. I reviewed 14 directly and verified 85 by tools and generators. Two records are excluded with explicit justification. No path is uninspectable.
- The `codexspec-process-records-v1` projection omits only `.codexspec/specs/2026-1220-0214o4-clear-clarification-questions/implementation.md` and `.codexspec/specs/2026-1220-0214o4-clear-clarification-questions/review-code.md`. The caller validates those process records separately. The 99 retained paths reproduce `sha256:7e605fbba66ed56c085b23c3cc2d4d16089156b0f75ccab74accf3b9addfa92c`.
- This complete review used one isolated primary reviewer and decision mode `reviewer`. All five passes, four contracts and four partitions are complete. The partitions cover wording and workflow, distribution, examples and traceability. Records are in `/Users/xiaoming/.cache/codexspec/review/797fd308835574ea54a57974956066b8573c8b3d70922981ed7081842e60bc75/results/sha256-7e605fbba66ed56c085b23c3cc2d4d16089156b0f75ccab74accf3b9addfa92c`.
- The public API and CLI compatibility profile applies because shared wording reaches both hosts. Build and dependency behavior applies because project tooling distributes rendered commands. The updates change no execution, privileged operation or destructive filesystem boundary. No independent high-risk specialist was required.
- The project index, common discipline and change review rules governed all passes. Logic and business checks covered ordering, approval and outcomes. Security checks covered de-identification and permission language. Robustness and Python checks covered stale output, byte conversion, manifest lookups and installation results. Maintainability checks covered shared authorship and example clarity. All applicable checks are complete. Concurrency and performance are inapplicable because this fixed text introduces no concurrent work or consequential new processing. Exact sections and resource hashes are in `standards.json`.

#### Findings

None.

##### Maintenance Suggestions

None.

#### Requirements Coverage

**Complete.** REQ-001 through REQ-004 preserve factual preparation, independent choices, visible reasons, outcome comparison and standalone confirmation details. In Q01 through Q03 the reader can distinguish storage from reuse, the app from downloaded files, and original commits from integrated changes. Q05 keeps an illustration optional. Q06 requests permission for the named report, internal notes and recipient. S01 distinguishes creation from editing. S02 bounds the retry and separates the open decision from unknown settings.

REQ-005 and NFR-001 are covered by the paired inputs and criteria, the labeled reconstructions, the installation checks and exact replacement comparisons. The examples establish what the wording communicates in these cases. They make no claim about the frequency of future clarification requests. The change adds no runtime instrumentation or new configuration.

**Incoming maintenance verification.** M-002 is verified independently. The scenario at `internal/references/expression-cases.md:21` says people currently leave sign-in to enter an unlisted address. The proposal permits entry there. That screen change alone explains the recommendation at `.codexspec/specs/2026-1220-0214o4-clear-clarification-questions/expression-comparison.md:39`. The question leaves model discovery undecided under either answer, as the check on line 41 says. The reader criterion at `internal/references/expression-checks.md:21` and the comparison remain separate from the scenario and outside installed commands.

#### Verification Summary

The coordinator supplied the validated resolver manifest. I checked the refs, recalculated the projected fingerprint and created an independent checkout at `/Users/xiaoming/.cache/codexspec/review/797fd308835574ea54a57974956066b8573c8b3d70922981ed7081842e60bc75/rounds/222977b9e7287a192c586280fcd6f6fb/work/primary/repo`. The copied environment resolves imports there. The original and mirror retained the same status, 1,403 tracked file fingerprints and selected content. Each command below ran serially in the mirror and exited 0. The corresponding logs include arguments and before and after hashes.

- `python -B -c [check interpreter and dependencies]` confirmed Python 3.11.13, local package imports and tool paths.
- `.venv/bin/python internal/command_template_fragments.py --check-distribution` verified the renderer and installed host forms.
- `.venv/bin/python -m pytest -q -p no:cacheprovider --basetemp /Users/xiaoming/.cache/codexspec/review/797fd308835574ea54a57974956066b8573c8b3d70922981ed7081842e60bc75/rounds/222977b9e7287a192c586280fcd6f6fb/work/primary/fixtures/pytest tests/test_expression_standard.py tests/test_command_template_fragments.py tests/test_sdd_workflow_templates.py tests/test_auto_dev_template.py tests/test_review_code_templates.py` passed 281 tests, including the fresh two-host installation. One filesystem fixture skipped.
- `.venv/bin/python -m pytest -rs -q -p no:cacheprovider --basetemp /Users/xiaoming/.cache/codexspec/review/797fd308835574ea54a57974956066b8573c8b3d70922981ed7081842e60bc75/rounds/222977b9e7287a192c586280fcd6f6fb/work/primary/fixtures/case tests/test_command_template_fragments.py::test_render_sources_rejects_case_colliding_source_basenames` confirmed that this filesystem cannot create two source names differing only by case. This unchanged fixture does not exercise a changed naming path.
- `.venv/bin/ruff check --no-cache tests/test_expression_standard.py` and `.venv/bin/ruff format --check --no-cache tests/test_expression_standard.py` passed lint and format checks.
- `markdownlint --config .markdownlint.json [all 97 retained Markdown paths]` and `git diff --check HEAD -- [86 tracked paths]` passed.
- `python -c [verify exact replacement, managed hashes, fresh installation, case IDs and links, negative control]` confirmed 84 exact fragment replacements, 56 changed hashes and 108 consistent managed entries in each installation. All eight case IDs and links matched. The previous fragment failed the new instruction assertion as expected and the current fragment passed.

All mandatory checks ran. Targeted tests and exact comparisons covered every changed shared boundary.

#### Coverage Gaps

None.
