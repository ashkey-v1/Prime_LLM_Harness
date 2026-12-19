---
name: database-design
description: Model relational data, write safe SQL and evolve schemas with integrity, transaction and recovery discipline.
---

# Database Design and SQL

Protect data integrity first. Schema and query decisions should follow domain rules and real access patterns, with migrations that preserve existing records and can be recovered.

## Workflow
1. Identify entities, relationships, lifecycle rules, uniqueness and deletion semantics.
2. Choose primary/foreign keys and constraints that enforce domain invariants in the database.
3. Design indexes from measured or expected query patterns; consider write and storage cost.
4. Use parameterized queries, explicit transactions and clear isolation assumptions.
5. Define migration steps, backup, compatibility window and rollback/recovery plan before changing persisted structure.
6. Test valid/invalid records, uniqueness, foreign keys, concurrent updates, transaction rollback and upgrade from a representative old database.
7. Reopen changed schema/code files and inspect them. Test migrations against disposable copies, never the only live database.

## Decision principles
- Normalize to protect consistency; denormalize only for a measured access/performance need.
- Use transactions for multi-step invariants.
- Make nullability, defaults and delete/update behavior explicit.
- Avoid indexes without understanding query plans and write overhead.
- Treat migrations as production code; preserve data and support recovery.
- Never run destructive migrations, resets or data deletion without explicit approval and a verified backup.

## Diagnostics
Inspect query plans, indexes, transaction boundaries, lock contention and actual schema version. Do not assume a query is slow from SQL appearance alone.

## Selective references
- `references/fundamentals.md` — relational modeling and integrity.
