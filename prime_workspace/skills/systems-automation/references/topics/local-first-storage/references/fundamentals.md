# Local-First Storage Fundamentals

## Storage selection
Choose plain files for portable human-readable state, SQLite for structured local data and transactions, and a server database only when concurrency, scale or multi-user access justifies it.

## Durability
Use atomic replacement for file updates and transactions for multi-record database changes. Consider crash consistency, fsync behavior and backup strategy for important state.

## Concurrency
Define one writer or a locking/transaction strategy. Handle busy/locked states and avoid concurrent mutation of shared files without coordination.

## Migrations
Version schemas and make migrations repeatable. Back up before irreversible schema changes and test migration from a realistic prior version.

## Privacy and sync
Local storage is not automatically encrypted or backed up. Define retention, access, encryption and conflict rules before syncing to another device/service.

## Validation
Test restart recovery, interrupted writes, corruption handling, restore, migration and data integrity.
