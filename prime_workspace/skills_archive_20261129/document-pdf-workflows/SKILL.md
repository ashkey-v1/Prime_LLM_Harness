---
name: document-pdf-workflows
description: "Read, extract, create and validate PDFs and office documents while preserving structure, layout and source fidelity. Triggers on: PDF reports, Word documents, forms, document conversion and structured extraction."
---

# Document and PDF Workflows

Preserve content and verify the generated artifact, not merely successful file creation.

## When to activate

PDF reports, Word documents, forms, document conversion and structured extraction.

## Operating procedure

1. Identify format, source quality, pages, tables, images and OCR needs
2. Extract text with page references and inspect scans
3. Preserve headings, tables, links and reading order
4. Generate using appropriate document libraries and styles
5. Reopen output and inspect page breaks, fonts and assets.

## Decision principles

- Prefer the smallest reliable approach that satisfies the task.
- Preserve existing project conventions, user data and working behavior.
- Separate observed facts, assumptions, recommendations and unknowns.
- Use tools only through PRIME's existing permission and approval system.
- Load supporting references selectively; never scan the entire skill folder.

## Quality gate

- [ ] No pages are omitted
- [ ] Tables and reading order remain clear
- [ ] Output opens and renders
- [ ] OCR uncertainty is identified.

## Common failure modes

- Extracted PDF text may omit figures
- Do not rebuild from snippets when full content is needed
- Do not claim visual fidelity without inspection.

## Reference routing

- Read references/fundamentals.md for concepts and decision criteria.
- Read references/failure-modes.md when diagnosing edge cases or unsafe assumptions.
- Read workflows/task-workflow.md for a repeatable execution sequence.
- Use examples/worked-example.md as learning material, not a finished deliverable.
- Use tests/validation-checklist.md to verify results.

## Safety and boundaries

This skill provides knowledge, not permissions. It cannot authorize filesystem changes, network transfers, package installation, messages, purchases, system configuration changes or destructive actions. Follow PRIME's existing policy and approval flow.
