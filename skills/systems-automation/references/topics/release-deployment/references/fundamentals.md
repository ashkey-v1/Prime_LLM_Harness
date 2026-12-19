# Release and Deployment Fundamentals

## Artifact provenance
Tie every release to a source revision, build environment, dependency lock, artifact checksum and configuration version.

## Environment separation
Keep development, staging and production credentials/data separate. Validate configuration and secrets before deployment.

## Rollout
Prefer staging/canary and gradual rollout where feasible. Define health signals and stop thresholds before rollout begins.

## Data migrations
Use backward-compatible expand/contract migrations when possible. Application rollback may not reverse a schema/data migration; plan both separately.

## Recovery
Preserve a known-good artifact and configuration. Define rollback triggers and verify rollback procedure before high-risk release.

## Post-deploy verification
Check readiness, logs, metrics, ports, dependencies and a real user workflow. Process startup alone is not success.
