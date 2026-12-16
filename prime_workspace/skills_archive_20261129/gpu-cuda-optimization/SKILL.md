---
name: gpu-cuda-optimization
description: "Diagnose GPU utilization, memory transfers, kernel selection and CUDA build/runtime compatibility. Triggers on: CUDA workloads, llama.cpp offload, PyTorch performance and GPU bottlenecks."
---

# GPU and CUDA Optimization

Confirm the actual bottleneck and verify GPU execution end to end.

## When to activate

CUDA workloads, llama.cpp offload, PyTorch performance and GPU bottlenecks.

## Operating procedure

1. Record GPU, driver, toolkit and framework versions
2. Confirm device visibility and kernel execution
3. Measure utilization, VRAM and transfer overhead
4. Tune batch, precision and concurrency incrementally
5. Compare against CPU or baseline implementation.

## Decision principles

- Preserve existing project conventions, user data and working behavior.
- Separate observed facts, assumptions, recommendations and unknowns.
- Prefer the smallest reliable approach that satisfies the task.
- Use tools only through PRIME's existing permission and approval system.
- Load supporting references selectively; never scan the entire skill folder.

## Quality gate

- [ ] GPU execution is confirmed
- [ ] Memory use fits
- [ ] Versions are compatible
- [ ] Measured speedup justifies complexity.

## Common failure modes

- Do not infer acceleration from device detection alone
- Avoid oversubscribing VRAM
- Do not mix incompatible CUDA builds.

## Reference routing

- Read references/fundamentals.md for core concepts and decision criteria.
- Read references/failure-modes.md for diagnosis and recovery.
- Read workflows/task-workflow.md for the task sequence.
- Use examples/worked-example.md as a learning example, not a finished deliverable.
- Use tests/validation-checklist.md to verify the result.

## Safety and boundaries

This skill provides knowledge, not permissions. It cannot authorize filesystem changes, network transfers, package installation, messages, purchases, system configuration changes or destructive actions. Follow PRIME's existing policy and approval flow.
