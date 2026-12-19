# Windows Systems: Task Workflow

## Intake

- Capture outcome, constraints and definition of done.
- Reuse relevant project context; do not ask for known details again.

## Prepare and execute

1. Identify Windows version, shell and project environment
2. Inspect paths, process state, services, logs and variables
3. Prefer scoped PowerShell commands and project-local configuration
4. Back up files before modifications
5. Verify results in a fresh process or terminal.

## Verify

- [ ] Commands match actual shell
- [ ] Project venv and system Python are not confused
- [ ] Changes are scoped and reversible
- [ ] Prohibited system changes are not attempted.

## Deliver

State outcome, changed artifacts, verification performed, limitations and approval still needed. Never report an unrun test as passed.
