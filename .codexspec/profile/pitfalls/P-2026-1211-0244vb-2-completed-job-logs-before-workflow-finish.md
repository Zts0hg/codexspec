### P-2026-1211-0244vb-2: Read completed job logs while the workflow continues

- claim: A completed Actions job can have readable logs even when gh run view refuses logs for its still-running workflow.
- type: pitfall
- scope/when: investigating a completed GitHub Actions job while another job in the same workflow is still running; observed with gh 2.86.0
- root-cause: The observed CLI log-availability check uses the workflow completion state, while the job-log API can return the already completed job's log independently.
- workaround: Confirm the job ID and completed status with the read-only jobs API, then read `gh api repos/OWNER/REPO/actions/jobs/JOB_ID/logs`. Save the output with its run/job/source identity. Preserve an actual API access or retention failure as unavailable evidence; do not infer a test failure or bypass a pending gate.
- lesson: Match the inspection endpoint to the completed unit of work before waiting for unrelated jobs or treating absent CLI output as absent execution evidence.
- evidence.facts: `gh run view 48646461313 --job 149509948595 --log` returned "run 48646461313 is still in progress; logs will be available when it is complete". The authorized job-log GET returned 933,024 bytes, including checkout and successful test results, while the Windows 3.12 job was still running.
- evidence.state: Outcome verified during feature 2026-1211-0244vb, run 48646461313; Linux 3.11 job completed before the read, workflow completed later. This is an observed CLI limitation, not a guarantee for every CLI/server version or inaccessible/expired logs.
- provenance: distill @implement-tasks, 2026-12-11, derivation: inferred, confidence: high
- status: candidate
