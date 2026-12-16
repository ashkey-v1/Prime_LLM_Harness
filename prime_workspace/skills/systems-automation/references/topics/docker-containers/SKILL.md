# Docker and Containers

Use containers for reproducibility and isolation while treating images and runtime configuration as security-sensitive.

## Workflow
1. Inspect application runtime, host OS/architecture and persistence/network requirements.
2. Choose a trusted maintained base image; pin versions or digests where reproducibility matters.
3. Build minimal multi-stage images; exclude secrets, caches and unnecessary build tools.
4. Run as non-root; drop capabilities, use read-only filesystem and resource limits where feasible.
5. Define explicit volumes, ports, networks, health checks and restart policy.
6. Keep secrets outside image layers and source control.
7. Scan dependencies/images and inspect provenance before running untrusted images.
8. Test build, startup, health, persistence, graceful shutdown, upgrade and rollback.
9. Inspect final image metadata, effective user, exposed ports, mounts and runtime logs.

## Rules
- Avoid privileged mode and host socket mounts by default.
- A container is not a complete security boundary.
- Never bake credentials into build args/layers.
- Distinguish ephemeral container filesystem from persistent volumes.

## Quality gate
Reproducible build; least privilege; explicit data/network boundaries; secrets externalized; health and recovery verified.
