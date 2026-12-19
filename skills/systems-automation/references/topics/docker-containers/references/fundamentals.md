# Docker and Container Fundamentals

## Image construction
Use trusted maintained base images, pin versions/digests where appropriate, minimize layers and use multi-stage builds to exclude build tools and secrets.

## Runtime isolation
Run non-root, drop capabilities, use read-only root filesystem and resource limits where feasible. Avoid privileged mode and host socket mounts.

## Data boundaries
Container layers are ephemeral; persistent volumes are separate. Make mounts, ownership, backup and migration behavior explicit.

## Network boundaries
Expose only required ports; prefer internal networks and explicit service names. Understand host networking, bridge mode and published ports.

## Supply chain
Inspect image provenance, signatures and vulnerabilities. Avoid untrusted images and never embed secrets in build arguments or layers.

## Verification
Build from a known context, inspect effective user/ports/mounts, test health and persistence, graceful shutdown, restart and rollback.
