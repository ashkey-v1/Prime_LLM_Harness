# React Validation Checklist

## Saved-file integrity
- [ ] Reopened every changed file from disk.
- [ ] Imports, exports, JSX/TSX and configuration are structurally valid.
- [ ] No unintended files or unrelated changes.

## Static and build checks
- [ ] Existing lint and typecheck scripts pass.
- [ ] Relevant unit/component tests pass.
- [ ] Production build completes without new unexplained warnings/errors.

## Runtime behavior
- [ ] Actual route renders and primary interactions work.
- [ ] State updates and derived values remain correct.
- [ ] Async loading, error, empty and success states behave correctly.
- [ ] Effects clean up subscriptions/observers and do not loop.
- [ ] Lists use stable identity keys where needed.
- [ ] No new console errors or stale-response regressions.

## Result
- Status: PASS / FAIL / PARTIAL / NOT RUN
- Evidence and commands:
- Checks not run and why:
- Remaining limitations:
