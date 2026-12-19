# Linux Systems Fundamentals

## Scope identification
Determine distro, release, kernel, init system, user/session, shell, container/VM boundary and privilege level before selecting commands.

## Diagnostics
Inspect process/service state, logs, mounts, disk and inode capacity, memory pressure, ports, package state and network routes. Correlate by time and process ID.

## Configuration
Prefer distro-native configuration and package manager. Back up the affected file, validate syntax, apply one scoped change and understand reload versus restart effects.

## Permissions
Use least privilege and narrow file/service permissions. Avoid recursive ownership or mode changes unless the exact target set is verified.

## Recovery
Keep rollback configuration and package/version information. Verify service status, logs, listening sockets and actual client behavior after changes.
