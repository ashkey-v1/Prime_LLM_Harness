# Linux Systems

Diagnose actual host state before changing services, packages, permissions or networking.

## Workflow
1. Identify distro/version, kernel, init system, shell, user privileges and environment.
2. Inspect relevant processes, services, logs, mounts, disk/inodes, memory, CPU, ports and package state using read-only commands.
3. Trace the issue from symptom to dependency; distinguish host, container, user-session and application scope.
4. Prefer distro-native tools and documented configuration paths.
5. Back up affected configuration and make one scoped, reversible change at a time.
6. Validate syntax before reload/restart; understand service impact and rollback.
7. Verify service state, logs, listening sockets and actual client behavior.
8. Recheck after a fresh session/reboot only when necessary and authorized.

## Safety
- Do not run arbitrary scripts as root.
- Avoid changing firewall, SSH, users, bootloader, kernel or security policy without explicit approval.
- Do not delete system files or use broad recursive permission changes.
- Preserve package manager consistency; avoid mixing package sources casually.

## Quality gate
Host and scope identified; change reversible; config validated; service/client behavior confirmed; no unintended exposure.
