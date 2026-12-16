---
name: database-design
description: "Model structured data and write safe, efficient queries with integrity constraints and migration discipline. Triggers on: SQLite or SQL databases, schema design, query optimization and persistence bugs."
---

# Database Design and SQL

Protect data integrity and make schema evolution recoverable.

## When to activate

SQLite or SQL databases, schema design, query optimization and persistence bugs.

## Operating procedure

1. Identify entities, relationships and lifecycle rules
2. Choose keys, constraints and indexes from access patterns
3. Write parameterized queries and explicit transactions
4. Plan migrations with backup, rollback and compatibility
5. Test constraints, concurrent updates and recovery.

## Decision principles

- Prefer the smallest reliable approach that satisfies the task.
- Preserve existing project conventions, user data and working behavior.
- Separate observed facts, assumptions, recommendations and unknowns.
- Use tools only through PRIME's existing permission and approval system.
- Load supporting references selectively; never scan the entire skill folder.

## Quality gate

- [ ] Constraints reflect domain rules
- [ ] Queries are parameterized
- [ ] Transactions cover atomic changes
- [ ] Migrations preserve records and are recoverable.

## Common failure modes

- Do not concatenate untrusted input into SQL
- Do not add indexes without considering writes
- Never run destructive migrations without backup and approval.

## Reference routing

- Read references/fundamentals.md for concepts and decision criteria.
- Read references/failure-modes.md when diagnosing edge cases or unsafe assumptions.
- Read workflows/task-workflow.md for a repeatable execution sequence.
- Use examples/worked-example.md as learning material, not a finished deliverable.
- Use tests/validation-checklist.md to verify results.

## Safety and boundaries

This skill provides knowledge, not permissions. It cannot authorize filesystem changes, network transfers, package installation, messages, purchases, system configuration changes or destructive actions. Follow PRIME's existing policy and approval flow.
