---
name: algorithms-data-structures
description: Select, reason about and implement algorithms/data structures using invariants, workload and complexity. Use for algorithmic problems or measured performance bottlenecks.
---

# Algorithms and Data Structures

Choose a representation from the operations and constraints the program actually needs.

## Workflow
1. Define input bounds, operation mix, ordering requirements, mutation patterns and memory limits.
2. State the correctness invariant and expected output before choosing an algorithm.
3. Compare suitable approaches by time, space, implementation complexity and worst-case behavior.
4. Implement the clearest correct method with explicit boundary and overflow handling.
5. Test empty, singleton, duplicate, sorted, reverse-sorted, extreme and adversarial inputs as relevant.
6. Benchmark representative workloads before claiming an optimization.

## Decision guide
- Frequent membership checks: consider set/hash lookup; account for memory and collision/worst-case behavior.
- Ordered/range queries: consider sorted arrays, balanced trees or database indexes.
- Repeated min/max extraction: consider heaps.
- Frequent append and indexed access: arrays/vectors; frequent insertion/deletion in the middle may need another representation.
- Graph problems: choose adjacency list/matrix based on density and operations.
- Streaming/large data: consider one-pass algorithms and bounded memory.

## Quality rules
Explain complexity assumptions, not just Big-O labels. Include constant factors, allocation, cache locality and input distribution when they matter. Avoid clever algorithms when a simpler method is fast enough.

## Selective references
- `references/fundamentals.md` — invariants, complexity and data structure selection.
