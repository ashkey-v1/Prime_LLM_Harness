# MQTT Messaging: Task Workflow

## Intake

- Capture outcome, constraints and definition of done.
- Reuse relevant project context.

## Prepare and execute

1. Define topic hierarchy and payload schema
2. Choose QoS and retained behavior intentionally
3. Configure client identity and TLS
4. Handle reconnect and offline queues
5. Test duplicate delivery and stale retained state.

## Verify

- [ ] Topics have clear ownership
- [ ] Commands are authorized
- [ ] QoS matches delivery needs
- [ ] Retained messages cannot mislead clients.

## Deliver

State outcome, changed artifacts, verification performed, limitations and approvals still needed. Never report an unrun test as passed.
