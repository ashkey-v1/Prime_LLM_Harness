# Virtualization and Virtual Machines

Allocate guest resources within host limits and treat snapshots as short-term rollback, not backup.

## Workflow
1. Identify hypervisor, host OS/hardware, firmware virtualization support and licensing constraints.
2. Define guest purpose, OS, CPU/RAM/disk/network requirements and isolation level.
3. Check host capacity and leave headroom for host workloads and memory pressure.
4. Choose virtual disk allocation, firmware, device passthrough and network mode deliberately.
5. Limit shared folders, clipboard, USB passthrough and bridged exposure to what is needed.
6. Snapshot before risky guest changes when appropriate; maintain independent backups for durable data.
7. Install guest tools and verify clock, storage, network and resource behavior.
8. Test restore/clone, host reboot, guest shutdown and network isolation.

## Rules
- Do not overallocate RAM/CPU or assume snapshots are backups.
- Do not expose guest services to LAN/internet unintentionally.
- Treat shared folders and clipboard as host-guest trust bridges.
- Obtain approval before changing host firmware, hypervisor networking or system security.

## Quality gate
Host retains capacity; guest isolation understood; persistent data backed up; networking scoped; restore and shutdown tested.
