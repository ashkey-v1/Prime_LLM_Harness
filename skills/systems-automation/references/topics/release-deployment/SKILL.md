# Release and Deployment

Ship repeatable artifacts with a verified rollback path and clear runtime health checks.

## Workflow
1. Define target environment, release artifact, configuration, dependencies and acceptance criteria.
2. Inspect version-control state, tests, build metadata and secrets before packaging.
3. Build from a known revision with pinned dependencies and reproducible steps where feasible.
4. Validate artifact contents, checksums, versions, signatures/provenance and configuration.
5. Deploy to staging or a limited canary before broad rollout when practical.
6. Use health/readiness checks and monitor logs/metrics during rollout.
7. Keep migrations backward-compatible where possible; plan schema and data rollback separately.
8. Define stop/rollback thresholds and preserve previous known-good artifact.
9. Verify actual user-facing behavior, not just process startup.

## Rules
- Never deploy unreviewed local changes or secrets.
- A successful build does not prove the deployed service works.
- Avoid destructive migrations without backup and explicit approval.
- Record release ID, revision, config version and rollback procedure.

## Quality gate
Artifact traceable; tests pass; config/secrets safe; rollout monitored; rollback documented; end-to-end behavior verified.
