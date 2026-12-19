# TLS and Certificate Operations: Task Workflow

## Intake

- Capture outcome, constraints and definition of done.
- Reuse relevant project context.

## Prepare and execute

1. Inspect hostname, certificate chain and expiry
2. Check trust store and intermediate certificates
3. Verify SAN and hostname matching
4. Renew or configure correct chain
5. Test clients with validation enabled.

## Verify

- [ ] Hostname and chain validate
- [ ] Private keys remain protected
- [ ] Renewal is monitored
- [ ] Client validation stays enabled.

## Deliver

State outcome, changed artifacts, verification performed, limitations and approvals still needed. Never report an unrun test as passed.
