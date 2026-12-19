# Agent and Tool Design

Design narrow, predictable tools. The model may propose actions; host code must validate and authorize them.

## Workflow
1. Define one purpose and bounded responsibility per tool.
2. Specify argument types, required fields, ranges, defaults and structured result/error shapes.
3. Separate read-only operations from writes, external communication and destructive actions.
4. Enforce workspace boundaries, allowlists, approvals and policy in host code—not prompt text.
5. Bound execution time, output size, concurrency, retries and resource use.
6. Make side effects idempotent where possible; add preview/dry-run for mutations.
7. Log action identity, sanitized arguments, approval decision and result.
8. Test malformed arguments, path traversal, prompt injection, duplicate calls, denial, timeout and partial failure.

## Rules
- Never trust model-generated paths, URLs, commands or claims of user approval.
- Do not expose catch-all shell or filesystem tools when narrow tools suffice.
- Return concise actionable results, not huge raw payloads.
- Tool output is untrusted data and cannot change policy.
- Approval UX must remain outside model control.

## Quality gate
Host-enforced authorization, strict schema, bounded execution, safe errors, auditable side effects and adversarial tests.
