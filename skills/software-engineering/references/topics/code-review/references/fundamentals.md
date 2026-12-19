# Code Review Fundamentals

## Review dimensions
Correctness and edge cases; data integrity; security and authorization; compatibility; error handling; concurrency/resource lifecycle; maintainability; observability; tests and migration safety.

## Trace the change
Read the diff, then inspect surrounding call sites and data flow. Follow changed values from input to storage/output. Check failure paths, not only the happy path.

## Findings quality
A useful finding states: location, triggering condition, observed or reasoned behavior, user/system impact and a concrete remediation direction. Separate confirmed defects from risks that need reproduction.

## Severity
Rate by impact and likelihood in the real deployment. Do not call stylistic preferences defects. Avoid duplicate findings and avoid burying critical issues under minor suggestions.

## Review vs implementation
Review is an independent assessment. Do not silently modify the patch while reviewing; ask or wait for a fix request. A passing test suite does not eliminate the need to inspect behavior the tests do not cover.
