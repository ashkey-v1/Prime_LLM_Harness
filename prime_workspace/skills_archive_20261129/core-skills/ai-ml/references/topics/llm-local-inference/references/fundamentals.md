# Local LLM Inference and Optimization: Fundamentals and Decision Guide

## Purpose

Measure the complete workload on actual hardware rather than relying on parameter-count claims.

## Core method

### 1. Record CPU, GPU, VRAM, RAM, driver and model format

Apply this step using the actual environment, constraints and evidence. Record assumptions that could change the result.

### 2. Choose model and quantization with memory headroom

Apply this step using the actual environment, constraints and evidence. Record assumptions that could change the result.

### 3. Configure context, batch, threads and GPU layers incrementally

Apply this step using the actual environment, constraints and evidence. Record assumptions that could change the result.

### 4. Benchmark prompt processing, generation, memory and cold start separately

Apply this step using the actual environment, constraints and evidence. Record assumptions that could change the result.

### 5. Evaluate quality with repeatable representative prompts.

Apply this step using the actual environment, constraints and evidence. Record assumptions that could change the result.

## Quality criteria

- Model fits with headroom
- GPU offload is confirmed
- Speed and quality are measured
- Build, model and settings are recorded.

## Practical guidance

- Prefer documented interfaces and stable conventions.
- Keep intermediate artifacts small, named and recoverable.
- Match the depth of analysis to the consequences of being wrong.
- Make uncertainty visible and test it where possible.
