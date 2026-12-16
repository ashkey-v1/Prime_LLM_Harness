# PowerShell Automation Fundamentals

## Object pipeline
PowerShell pipelines pass objects, not just text. Filter/select properties before formatting; formatted output is for display, not reliable machine parsing.

## Error semantics
Terminating and non-terminating errors behave differently. Set error preferences deliberately, use try/catch where appropriate and inspect native process exit codes.

## Paths and providers
Resolve paths with provider-aware APIs. Handle spaces, Unicode, wildcard characters and non-filesystem providers explicitly.

## Safe mutation
Use ShouldProcess/WhatIf for mutating functions. Preview targets and validate scope before file, service or account changes.

## Process execution
Pass argument arrays instead of interpolated command strings. Avoid Invoke-Expression, especially with external input.

## Validation
Use the PowerShell parser and static analysis where available. Test in a disposable directory and verify resulting state from a fresh process.
