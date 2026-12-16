---
name: speech-synthesis
description: "Create responsive TTS output with natural prosody, voice consistency, streaming and interruption behavior. Triggers on: Voice assistants, spoken notifications and offline TTS."
---

# Speech Synthesis and Voice Output

Balance intelligibility, latency and naturalness on target hardware.

## When to activate

Voice assistants, spoken notifications and offline TTS.

## Operating procedure

1. Choose voice and runtime for target language
2. Measure first-audio latency and total duration
3. Segment text at natural boundaries
4. Handle cancellation and playback queue
5. Test pronunciation, long text and concurrent requests.

## Decision principles

- Preserve existing project conventions, user data and working behavior.
- Separate observed facts, assumptions, recommendations and unknowns.
- Prefer the smallest reliable approach that satisfies the task.
- Use tools only through PRIME's existing permission and approval system.
- Load supporting references selectively; never scan the entire skill folder.

## Quality gate

- [ ] First-audio delay is measured
- [ ] Playback can be interrupted
- [ ] Pronunciation is acceptable
- [ ] No duplicate or stale speech plays.

## Common failure modes

- Do not stream arbitrary fragments that sound unnatural
- Avoid blocking the assistant loop
- Respect user voice and recording preferences.

## Reference routing

- Read references/fundamentals.md for core concepts and decision criteria.
- Read references/failure-modes.md for diagnosis and recovery.
- Read workflows/task-workflow.md for the task sequence.
- Use examples/worked-example.md as a learning example, not a finished deliverable.
- Use tests/validation-checklist.md to verify the result.

## Safety and boundaries

This skill provides knowledge, not permissions. It cannot authorize filesystem changes, network transfers, package installation, messages, purchases, system configuration changes or destructive actions. Follow PRIME's existing policy and approval flow.
