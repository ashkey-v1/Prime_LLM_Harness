# Local-First Storage

Keep user data local by default while ensuring durability, recoverability and controlled synchronization.

## Workflow
1. Classify sensitivity, size, access pattern, concurrency and retention.
2. Choose the simplest suitable format: plain files, SQLite or another embedded store; avoid a server without need.
3. Define schema, identifiers, migrations, indexing and backup strategy before data accumulates.
4. Use transactions for multi-step updates; define atomic write/replace behavior for files.
5. Handle concurrent access, file locking, corruption and interrupted writes.
6. Separate raw source, derived/cache data and user-visible exports.
7. If sync is requested, define conflict resolution, encryption, deletion propagation and what leaves the device.
8. Test restart recovery, backup restore, schema migration and duplicate operations.
9. Reopen written files/DB rows and verify content, encoding, integrity and expected state.

## Principles
- Local-first is not automatically backed up or encrypted.
- Minimize data collection and retention.
- Never store credentials in plaintext notes or logs.
- Keep migrations reversible or backed up.
- Do not sync sensitive data externally without explicit authorization.

## Quality gate
Data model fits access patterns; writes are atomic/transactional; recovery and migration tested; privacy boundary explicit.
