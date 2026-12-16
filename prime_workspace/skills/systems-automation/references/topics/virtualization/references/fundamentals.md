# Virtualization Fundamentals

## Resource sizing
Allocate CPU, RAM and storage based on workload while leaving host headroom. Overcommitment can cause unpredictable latency and swapping.

## Disk models
Understand thin versus fixed allocation, snapshots, differencing disks and host free-space requirements. Snapshot chains can grow and affect performance.

## Network modes
NAT limits inbound reachability; bridged networking exposes the guest to the LAN; host-only isolates to host/guests. Verify actual firewall and routing behavior.

## Isolation bridges
Shared folders, clipboard, USB passthrough and device passthrough cross host/guest boundaries. Enable only when needed.

## Recovery
Snapshots are short-term rollback points, not independent backups. Test guest backup/restore and keep important data outside ephemeral VM state.
