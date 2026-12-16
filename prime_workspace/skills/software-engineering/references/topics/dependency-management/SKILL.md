---
name: dependency-management
description: Select, add, pin, update and audit dependencies with compatibility, reproducibility and supply-chain discipline.
---

# Dependency Management

A dependency adds code, licensing, update and supply-chain risk. Add or update one only when its benefit is concrete and the existing stack cannot meet the need cleanly.

## Workflow
1. Inspect manifests, lockfiles, runtime/toolchain versions and current dependency tree.
2. Define the capability needed and compare standard library, existing packages and candidate dependencies.
3. Check maintenance activity, compatibility, license, transitive footprint, security advisories and platform support.
4. Discuss meaningful additions or major upgrades before changing project policy.
5. Use the project's package manager; update manifest and lockfile consistently.
6. Run clean/reproducible installation in a safe environment, then relevant tests/build and runtime smoke checks.
7. Reopen manifests/lockfiles and inspect the diff for unrelated version churn.
8. Record purpose, version constraints, license considerations and rollback path.

## Rules
- Avoid floating/unbounded versions for reproducible production builds.
- Do not install arbitrary packages from untrusted sources.
- Avoid dependency updates unrelated to the task.
- Do not bypass lockfiles or silently change package managers.
- Treat install scripts and native extensions as code execution; follow approval policy.

## Selective references
- `references/fundamentals.md` — dependency evaluation and versioning.
