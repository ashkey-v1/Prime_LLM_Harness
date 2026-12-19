# Logical Reasoning: Failure Modes and Recovery

## Common mistakes

### 1. motivated reasoning and confirmation bias.

Avoid motivated reasoning and confirmation bias. Stop, preserve the current state and gather evidence before trying a different approach.

### 2. treat plausible explanations as proven facts.

Do not treat plausible explanations as proven facts. Stop, preserve the current state and gather evidence before trying a different approach.

### 3. overcomplicate simple questions with unnecessary formalism.

Do not overcomplicate simple questions with unnecessary formalism. Stop, preserve the current state and gather evidence before trying a different approach.

## Recovery sequence

1. Stop the operation if it may be damaging data, hardware or an external service.
2. Preserve the error message, logs, inputs and current state.
3. Reproduce the smallest failure case where safe.
4. Test one hypothesis at a time and avoid unrelated changes.
5. Apply the narrowest reversible correction.
6. Re-run the relevant checks and record anything still uncertain.

## Escalation

Ask the user before proceeding when recovery requires destructive changes, elevated privileges, external data transfer, new credentials, paid services or an irreversible action.
