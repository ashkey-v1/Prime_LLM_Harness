# Networking Fundamentals

Diagnose connectivity layer by layer; do not change firewall or routing state before locating the fault.

## Workflow
1. Define source, destination, protocol, port, direction and expected path.
2. Check interface/link, address assignment, subnet, route and DNS separately.
3. Test name resolution, TCP reachability, TLS handshake and application response as distinct layers.
4. Inspect listening sockets, bind address, firewall rules, proxy and NAT only as relevant.
5. Compare loopback, LAN and remote access to identify the boundary.
6. Capture packet traces only when needed; minimize captured payload and protect private data.
7. Change one scoped rule/configuration at a time with rollback.
8. Verify from the actual client and confirm no unintended ports/services are exposed.

## Rules
- Ping failure does not prove a service is unreachable; ICMP may be blocked.
- DNS success does not prove TCP/TLS/application health.
- Bind to loopback for local-only services; expose externally only by explicit need.
- Do not disable firewalls or TLS validation as a diagnostic shortcut.

## Quality gate
Fault localized to a layer; path/exposure understood; minimal fix applied; end-to-end client test passes.
