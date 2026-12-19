# Database Design Fundamentals

## Relational modeling
Represent entities, relationships and domain invariants explicitly. Use primary keys for identity, foreign keys for relationships, unique constraints for uniqueness and check constraints for enforceable value rules.

## Normalization and denormalization
Normalize to reduce update anomalies and conflicting copies. Denormalize only for a measured read-performance or query-shape need, and define how derived copies stay consistent.

## Query and index design
Parameterize all values. Index columns used by selective filters, joins and ordering based on actual query plans and workload. Every index costs storage and write work; avoid indexing every column.

## Transactions
Group writes that must succeed or fail together. Understand transaction boundaries, isolation and lock behavior for the chosen database. Handle rollback and concurrent updates explicitly.

## Migrations and recovery
Treat schema changes as code. Test upgrades from a copy of a representative existing database, preserve records, maintain compatibility where needed and prepare a verified backup/rollback path before risky changes.

## Diagnostics
Use schema inspection and query plans to investigate. Distinguish application bugs from locking, connection lifetime, transaction scope and migration-version drift.
