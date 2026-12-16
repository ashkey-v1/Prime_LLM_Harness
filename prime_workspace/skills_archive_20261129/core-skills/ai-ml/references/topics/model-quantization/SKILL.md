---
name: model-quantization
description: "Choose and evaluate weight and activation quantization methods for memory, speed and quality trade-offs. Triggers on: Quantizing LLMs or other models for constrained hardware."
---

# Model Quantization

Measure quality loss and runtime behavior for the exact target workload.

## When to activate

Quantizing LLMs or other models for constrained hardware.

## Operating procedure

1. Identify model architecture and supported formats
2. Choose quantization based on memory and kernel support
3. Preserve calibration data where required
4. Benchmark memory, speed and representative quality
5. Compare fallback behavior and compatibility.

## Decision principles

- Preserve existing project conventions, user data and working behavior.
- Separate observed facts, assumptions, recommendations and unknowns.
- Prefer the smallest reliable approach that satisfies the task.
- Use tools only through PRIME's existing permission and approval system.
- Load supporting references selectively; never scan the entire skill folder.

## Quality gate

- [ ] Quantized artifact is loadable
- [ ] Quality impact is measured
- [ ] Memory headroom is adequate
- [ ] Format and provenance are recorded.

## Common failure modes

- Do not assume lower bits always mean faster
- Avoid quantizing already quantized artifacts repeatedly
- Check backend kernel support.

## Reference routing

- Read references/fundamentals.md for core concepts and decision criteria.
- Read references/failure-modes.md for diagnosis and recovery.
- Read workflows/task-workflow.md for the task sequence.
- Use examples/worked-example.md as a learning example, not a finished deliverable.
- Use tests/validation-checklist.md to verify the result.

## Safety and boundaries

This skill provides knowledge, not permissions. It cannot authorize filesystem changes, network transfers, package installation, messages, purchases, system configuration changes or destructive actions. Follow PRIME's existing policy and approval flow.
