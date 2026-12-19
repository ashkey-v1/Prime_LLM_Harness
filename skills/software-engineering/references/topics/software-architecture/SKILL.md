---
name: software-architecture
description: Design maintainable module boundaries, interfaces, ownership and evolution paths. Use for system design, substantial refactors and integration boundaries.
---

# Software Architecture

Choose the smallest architecture that satisfies real requirements and preserves a clear path for likely change. Architecture is a decision about boundaries and dependencies, not a diagram-first exercise.

## Workflow
1. Define system goals, users, quality attributes and hard constraints (runtime, deployment, data, privacy, latency, team/maintenance).
2. Map the current modules, entry points, data flows, dependencies and failure boundaries.
3. Identify the actual pressure causing change: coupling, duplicated policy, unclear ownership, scaling, reliability, testability or deployment.
4. Compare only plausible alternatives. Evaluate complexity, operational cost, reliability, privacy, migration risk and reversibility.
5. Define responsibilities, interfaces, data ownership, dependency direction, error contracts and configuration boundaries.
6. Plan an incremental migration with compatibility, backup/rollback and observable acceptance checks.
7. Validate the design against real use cases and failure scenarios before implementing broad restructuring.

## Decision principles
- Prefer a modular monolith or simple layered design until independent deployment/scaling is a demonstrated need.
- Split modules around cohesive responsibilities and change boundaries, not arbitrary file size.
- Keep dependency direction explicit; avoid circular imports and shared mutable global state.
- Separate policy from mechanism and domain behavior from I/O when that reduces coupling.
- Add queues, caches, databases, services and abstraction layers only to solve a concrete constraint.
- Prefer reversible migration steps over all-at-once rewrites.

## Architecture review
Can each component explain its responsibility? Is ownership of data and state clear? Can failures be isolated and recovered? Are dependencies understandable? Can the design be tested without live external systems? Does the design reduce today's complexity rather than move it elsewhere?

## Handoff
Produce a compact decision record: context, constraints, options, trade-offs, recommendation, boundaries, migration sequence and validation criteria. Discuss material architectural choices before committing.

## Selective references
- `references/fundamentals.md` — boundaries, cohesion, coupling and dependency direction.
