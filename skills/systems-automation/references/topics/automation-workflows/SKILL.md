# Automation Workflow Design

Automate a bounded outcome, not an uncontrolled chain of actions.

## Workflow
1. Define trigger, owner, inputs, outputs, frequency and failure impact.
2. Map the smallest useful sequence; label read-only, local-write and external-write steps.
3. Validate inputs and preconditions before side effects.
4. Make steps idempotent; use checkpoints or deduplication for at-least-once triggers.
5. Set timeouts, bounded retries/backoff, concurrency limits and cancellation behavior.
6. Persist only necessary state; record progress and sanitized errors.
7. Add approval gates before sensitive or external actions; retries must not bypass them.
8. Test duplicate triggers, partial completion, expired credentials, unavailable dependencies, timeout and recovery.
9. Reconcile state after uncertain outcomes.

## Rules
- Prefer event-driven triggers over tight polling; bound polling and use backoff.
- Distinguish retryable from permanent failures.
- Do not retry an external write blindly when its result is ambiguous; query/reconcile first.
- Include a kill switch and safe stop state.
- Never store credentials in scripts or workflow logs.

## Quality gate
Scope clear; duplicate execution safe; failure/cancellation bounded; approval enforced; side effects observable.
