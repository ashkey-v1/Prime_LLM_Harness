---
name: code-review
description: Independently inspect code changes for correctness, regressions, security and maintainability. Use for patches, pull requests and generated code.
---

# Code Review

Review the change against its intended behavior and surrounding system. Prioritize actionable defects; do not turn review into an unsolicited rewrite.

## Review sequence
1. Establish the requested behavior, changed files, base revision and project conventions.
2. Inspect the full diff, then read surrounding code and call sites needed to understand behavior.
3. Trace data/control flow through boundaries: inputs, persistence, permissions, external calls, concurrency and error paths.
4. Check correctness, regressions, security/privacy, compatibility, resource use and test quality.
5. Run focused checks when safe and available. Distinguish static observations from reproduced failures.
6. Report findings ordered by severity, each with file/line context, triggering conditions, impact and a concrete fix direction.
7. State what was not inspected or tested.

## Severity guide
- **Critical:** likely data loss, unauthorized access, secret exposure or severe system compromise.
- **High:** major user workflow broken, broad regression, corruption or exploitable weakness.
- **Medium:** meaningful feature defect or edge-case failure with limited scope.
- **Low:** minor correctness/maintainability issue with concrete impact.
- **Informational:** optional improvement, not a release-blocking defect.

Do not inflate severity for style preferences. Avoid speculative findings without a plausible trigger and impact.

## Review principles
- Tests passing do not prove the patch is correct; tests may omit the failure.
- Missing tests are a finding only when they leave important behavior or risk unprotected.
- Inspect authorization at the enforcing layer, not only client-side checks.
- Check compatibility and migration behavior when public interfaces or persisted formats change.
- Never expose credentials or private data in review output.

## Boundary
Code Review reports findings. If the user asks for fixes, switch to the Software Engineering implementation workflow and preserve review findings as acceptance checks.

## Selective references
- `references/fundamentals.md` — review dimensions and severity.
