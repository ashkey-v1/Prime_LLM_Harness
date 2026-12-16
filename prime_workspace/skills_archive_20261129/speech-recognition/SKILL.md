---
name: speech-recognition
description: "Build and evaluate speech-to-text workflows with microphone handling, decoding, language and latency trade-offs. Triggers on: Voice assistants, dictation, transcription and offline STT."
---

# Speech Recognition

Optimize for accurate user intent and responsive interaction in the actual environment.

## When to activate

Voice assistants, dictation, transcription and offline STT.

## Operating procedure

1. Define language, noise and latency needs
2. Choose model size and runtime
3. Handle audio capture, sample rate and segmentation
4. Measure word error and end-to-end delay
5. Test accents, noise and interruption.

## Decision principles

- Preserve existing project conventions, user data and working behavior.
- Separate observed facts, assumptions, recommendations and unknowns.
- Prefer the smallest reliable approach that satisfies the task.
- Use tools only through PRIME's existing permission and approval system.
- Load supporting references selectively; never scan the entire skill folder.

## Quality gate

- [ ] Audio format is correct
- [ ] Latency and accuracy are measured
- [ ] Uncertainty is surfaced
- [ ] Audio retention is controlled.

## Common failure modes

- Do not assume sample rates
- Avoid storing recordings unnecessarily
- Do not hide low-confidence transcription.

## Reference routing

- Read references/fundamentals.md for core concepts and decision criteria.
- Read references/failure-modes.md for diagnosis and recovery.
- Read workflows/task-workflow.md for the task sequence.
- Use examples/worked-example.md as a learning example, not a finished deliverable.
- Use tests/validation-checklist.md to verify the result.

## Safety and boundaries

This skill provides knowledge, not permissions. It cannot authorize filesystem changes, network transfers, package installation, messages, purchases, system configuration changes or destructive actions. Follow PRIME's existing policy and approval flow.
