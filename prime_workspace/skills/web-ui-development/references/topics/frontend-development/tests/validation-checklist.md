# Frontend Validation Checklist

## Saved-file integrity
- [ ] Reopened every changed file from its saved path.
- [ ] No truncation, malformed markup/configuration, broken imports or unintended duplicate content.
- [ ] Diff/change list contains only intended files.

## Static and project checks
- [ ] Ran relevant formatter/linter/type checker where configured.
- [ ] Ran relevant tests and production build using existing project scripts.
- [ ] No new unexplained build, console or network errors remain.

## Browser behavior
- [ ] Actual route/page renders successfully.
- [ ] Narrow and wide viewport layouts remain usable.
- [ ] Navigation, links, forms and important controls work.
- [ ] Loading, empty, error, success and disabled states behave correctly where applicable.
- [ ] Keyboard operation and visible focus are usable.
- [ ] Images/fonts/assets load and do not cause avoidable layout shifts.
- [ ] Reduced-motion and fallback behavior are respected where relevant.

## Result
- Status: PASS / FAIL / PARTIAL / NOT RUN
- Evidence and commands:
- Checks not run and why:
- Remaining limitations:
