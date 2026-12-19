# Backup and Recovery

Design recovery around acceptable data loss and downtime. A backup is not proven until restoration succeeds.

## Workflow
1. Identify critical data, dependencies, owners and corruption/ransomware risks.
2. Define recovery point objective (RPO) and recovery time objective (RTO).
3. Choose frequency, retention, versioning and off-device/offsite separation.
4. Protect backups with encryption, access controls and isolated credentials.
5. Back up databases using consistent snapshots or native dump mechanisms; do not copy live files blindly.
6. Verify integrity with checksums/manifests and monitor freshness/failures.
7. Restore to an isolated alternate location; never overwrite the only source during testing.
8. Validate restored content, permissions, application consistency and recovery order.
9. Record restore time, missing items, limitations and next test date.

## Rules
- Sync and RAID are not backups.
- Keep a recovery copy isolated from the primary failure domain.
- Test restore after format/schema/tool changes and periodically.
- Protect encryption keys separately but recoverably.
- Obtain explicit approval before destructive recovery or overwrite.

## Quality gate
RPO/RTO defined; backup separated and protected; integrity checked; restore tested; procedure reproducible.
