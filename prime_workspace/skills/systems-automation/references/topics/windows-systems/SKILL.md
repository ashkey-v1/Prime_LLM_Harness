# Windows Systems

Diagnose Windows using the actual shell, user context and process/service boundary before making changes.

## Workflow
1. Identify Windows build, PowerShell/CMD version, account elevation and project virtual environment.
2. Inspect relevant paths, environment variables, processes, services, ports, event logs, disk space and package state.
3. Distinguish user-level, process-level and machine-level configuration; prefer project/process scope.
4. Check executable resolution and PATH order; avoid mixing system Python with project venv.
5. Use native read-only diagnostics first; correlate logs with timestamps and process IDs.
6. Back up affected configuration and make one reversible change at a time.
7. Validate configuration/script syntax before restarting services or applications.
8. Verify in a fresh process or terminal and test the real project workflow.

## Safety
- Do not alter machine-wide policy, registry, firewall, services, boot settings or security controls without explicit approval.
- Do not delete Windows/system files or use broad recursive permission changes.
- Avoid administrator terminals without need.
- Keep credentials out of command history and logs.

## Quality gate
Shell and scope confirmed; user/system environment distinguished; change reversible; syntax validated; fresh-process behavior verified.
