# Security Hardening Fundamentals

## Threat model
Identify assets, actors, entry points, trust boundaries, attack paths and impact. Prioritize realistic risks rather than applying arbitrary hardening lists.

## Least privilege
Minimize user/service permissions, exposed ports, API scopes, container capabilities and credential lifetime. Separate administrative and routine accounts.

## Secrets
Use protected secret storage, narrow access and rotation. Remove secrets from logs, repositories, command history, images and generated reports.

## Secure defaults
Keep TLS verification, firewalls, updates and access controls enabled. Validate external input and treat downloads, email, web content and tool output as untrusted.

## Verification
Test controls and functional behavior after changes. Record residual risks, exceptions and recovery plan; security settings are not proven merely because configuration appears correct.
