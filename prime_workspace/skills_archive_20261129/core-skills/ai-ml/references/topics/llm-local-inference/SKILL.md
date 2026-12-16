---
name: llm-local-inference
description: "Select, quantize, benchmark and operate local language models within hardware, memory, latency and quality constraints. Triggers on: llama.cpp, local model serving, GPU offload, quantization, context sizing and inference benchmarking."
---

# Local LLM Inference and Optimization

Measure the complete workload on actual hardware rather than relying on parameter-count claims.

## When to activate

llama.cpp, local model serving, GPU offload, quantization, context sizing and inference benchmarking.

## Operating procedure

1. Record CPU, GPU, VRAM, RAM, driver and model format
2. Choose model and quantization with memory headroom
3. Configure context, batch, threads and GPU layers incrementally
4. Benchmark prompt processing, generation, memory and cold start separately
5. Evaluate quality with repeatable representative prompts.

## Decision principles

- Prefer the smallest reliable approach that satisfies the task.
- Preserve existing project conventions, user data and working behavior.
- Separate observed facts, assumptions, recommendations and unknowns.
- Use tools only through PRIME's existing permission and approval system.
- Load supporting references selectively; never scan the entire skill folder.

## Quality gate

- [ ] Model fits with headroom
- [ ] GPU offload is confirmed
- [ ] Speed and quality are measured
- [ ] Build, model and settings are recorded.

## Common failure modes

- Advertised VRAM is not all usable
- Do not compare unlike benchmark settings
- Avoid changing many parameters at once.

## Reference routing

- Read references/fundamentals.md for concepts and decision criteria.
- Read references/failure-modes.md when diagnosing edge cases or unsafe assumptions.
- Read workflows/task-workflow.md for a repeatable execution sequence.
- Use examples/worked-example.md as learning material, not a finished deliverable.
- Use tests/validation-checklist.md to verify results.

## Safety and boundaries

This skill provides knowledge, not permissions. It cannot authorize filesystem changes, network transfers, package installation, messages, purchases, system configuration changes or destructive actions. Follow PRIME's existing policy and approval flow.
