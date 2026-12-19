# API and Application Integration: Task Workflow

## Intake

- Capture outcome, constraints and definition of done.
- Reuse relevant project context; do not ask for known details again.

## Prepare and execute

1. Confirm official API, scopes and data flow
2. Request narrow OAuth scopes and protect local tokens
3. Define what leaves the machine and what is retained
4. Use TLS, timeouts, pagination and bounded retries
5. Separate read, draft and send capabilities with approval gates.

## Verify

- [ ] Scopes are least privilege
- [ ] Secrets never enter prompts or logs
- [ ] External transfers are disclosed
- [ ] Write actions require approval.

## Deliver

State outcome, changed artifacts, verification performed, limitations and approval still needed. Never report an unrun test as passed.
