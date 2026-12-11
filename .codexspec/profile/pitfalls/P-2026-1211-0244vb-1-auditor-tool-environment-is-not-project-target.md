### P-2026-1211-0244vb-1: An isolated auditor tool does not automatically audit the project

- claim: Verify the dependency target before treating an isolated auditor's success as project dependency coverage.
- type: pitfall
- scope/when: invoking environment-inspecting tools such as pip-audit through uv tool run or uvx during development, CI or release checks
- root-cause: uv tool run installs and executes the tool in an environment isolated from the project. An auditor's default pip inspection can therefore enumerate the tool environment instead of the active project's dependencies.
- workaround: Use an auditor installed in the verified project environment, or explicitly export the intended locked dependency set and audit that export. The observed diagnostic used uv export --locked --extra dev --extra docs --no-emit-project --no-hashes, then pip-audit --requirement <export> --no-deps --disable-pip with the repository's existing exception policy. Distinguish project, tool, locked and floated targets; preserve reported advisories rather than equating a successful tool-environment check with project safety. Tool isolation is documented at https://docs.astral.sh/uv/concepts/tools/.
- lesson: Successful execution establishes only the scope actually inspected; a tool's installation environment and its verification target are separate inputs.
- evidence.facts: The configured hook printed "No known vulnerabilities found" and warned that "your local environment will not be audited". A separate locked dev+docs export audit reported advisories in ten existing packages. The retained evidence/dependency-audit.json proves every affected version was unchanged by the CI efficiency feature.
- evidence.state: Observed with uv 0.11.2 at feature 2026-1211-0244vb, business commit f010c8ffb859f33371668f8685a4edcb61e2163f. The existing hook-target gap remains disclosed; no dependency upgrade is inferred.
- provenance: automatic distill after commit-staged, 2026-12-11; source feature 2026-1211-0244vb; derivation: inferred; confidence: high
- status: candidate
