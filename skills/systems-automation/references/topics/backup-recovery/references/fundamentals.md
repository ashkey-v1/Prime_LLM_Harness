# Backup and Recovery Fundamentals

## Recovery objectives
RPO defines acceptable data loss; RTO defines acceptable restoration time. Choose frequency and recovery design from business/user impact, not arbitrary defaults.

## Failure domains
Keep at least one copy separate from the source device/account or primary credentials. Offline/immutable copies reduce ransomware and accidental deletion risk.

## Consistency
Use application-aware snapshots or database-native backups for live databases. A file copy of a changing database may be inconsistent.

## Integrity and encryption
Verify checksums/manifests and backup freshness. Encrypt sensitive backups and protect recovery keys independently but accessibly.

## Restore validation
Restore to an isolated target, verify content and application behavior, measure restore time, document missing dependencies and update the runbook. A backup without a tested restore is unproven.
