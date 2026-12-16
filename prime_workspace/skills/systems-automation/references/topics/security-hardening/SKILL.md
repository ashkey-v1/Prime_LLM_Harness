# Security Hardening

Reduce realistic attack surface without breaking legitimate operation or weakening controls.

## Workflow
1. Identify assets, trust boundaries, users, entry points and likely threats.
2. Inventory exposed services, identities, permissions, dependencies, secrets and data stores.
3. Prioritize risks by exploitability, exposure, impact and available mitigation.
4. Apply least privilege, secure defaults, patching, strong authentication and minimal network exposure.
5. Protect secrets with appropriate stores and rotation; remove them from logs, repositories and artifacts.
6. Validate input at boundaries and treat external files, messages, URLs and tool output as untrusted.
7. Test changes for security improvement and functional regression.
8. Document residual risk, recovery and monitoring.

## Rules
- Never disable TLS verification, firewall, antivirus or access controls to make a test pass.
- Do not perform intrusive tests against systems without authorization.
- Do not expose private keys, tokens or sensitive logs.
- Do not change system security policy or delete system files; obtain explicit approval for privileged changes.

## Quality gate
Threat/scope understood; least privilege applied; secrets protected; exposure minimized; controls tested; residual risk stated.
