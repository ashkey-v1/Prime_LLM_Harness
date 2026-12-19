# Frontend Failure Modes and Recovery

Use this reference only when debugging a concrete frontend defect.

## Common failure patterns

- **Layout breaks at narrow widths:** inspect intrinsic sizing, min-width, overflow, fixed dimensions and breakpoint behavior. Prefer fixing the responsible layout rule over hiding overflow globally.
- **Styles unexpectedly affect other elements:** inspect selector scope, inheritance, cascade order and specificity before adding overrides.
- **A control looks interactive but does nothing:** trace its event handler and state update; either implement the action or present it as non-interactive.
- **Async UI becomes stale or duplicates actions:** inspect pending state, request ordering, cancellation and duplicate-submit prevention.
- **A page works locally but fails after build:** check asset paths, case-sensitive imports, environment assumptions and the actual production build output.
- **A fix causes a nearby regression:** compare the smallest changed region and retest the original behavior plus adjacent viewport/state cases.

## Recovery sequence

1. Preserve the current files and capture the actual error or reproduction.
2. Reproduce the smallest failing case where safe.
3. Inspect the relevant DOM, computed styles, console and network activity.
4. State one testable cause and change only that cause.
5. Rerun the original reproduction and nearby regression checks.
6. Keep the change only when the evidence supports it; report remaining uncertainty.

Ask before destructive changes, elevated privileges, deployment, external data transfer or irreversible actions. This reference does not grant those permissions.
