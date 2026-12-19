---
name: debugging-troubleshooting
description: Diagnose software failures through reproduction, evidence, hypothesis testing and verified root-cause fixes. Use for errors, regressions and inconsistent behavior.
---

# Debugging and Troubleshooting

Find the cause rather than masking symptoms. Treat every fix as a hypothesis that must survive the original reproduction and relevant regression checks.

## Workflow
1. Capture exact expected vs actual behavior, full error/trace, inputs, environment and recent changes. Redact secrets from logs.
2. Reproduce with the smallest reliable case. If intermittent, record frequency and conditions rather than claiming it is unreproducible.
3. Establish a baseline and rank hypotheses by evidence and explanatory power.
4. Choose the cheapest observation that distinguishes the leading hypotheses: logs, debugger, trace, network capture, state inspection or a minimal experiment.
5. Change one causal variable at a time. Preserve evidence and user data before resets or cleanup.
6. Fix the root cause, not just the visible symptom. Add a regression test or a repeatable manual check.
7. Re-run the original reproduction, nearby edge cases and affected integration path.

## Diagnostic patterns
- Failure after restart: inspect persistence, initialization order, paths and environment/config drift.
- Works locally but not elsewhere: compare runtime versions, dependencies, permissions, paths, locale and network assumptions.
- Intermittent behavior: inspect races, timeouts, retries, stale state and resource cleanup.
- Incorrect output: trace input transformations, units, encoding, rounding and state mutation.
- Resource growth: measure allocations, handles, threads, queues and retained references over time.

## Rules
Do not randomly change several settings, suppress exceptions, add arbitrary sleeps or delete caches/data as a first response. A workaround is not a root-cause fix unless its limits are explicit.

## Verification
Reopen changed files, run syntax/lint/type checks and relevant tests, then exercise the failing workflow. Correct and rerun failures. Report whether the issue was reproduced, the evidence for the cause and what remains uncertain.

## Selective references
- `references/fundamentals.md` — hypothesis-driven diagnosis.
