---
name: cpp-development
description: Build and maintain modern C++ with explicit ownership, lifetime, error handling, portability and measured performance.
---

# C++ Development

Prefer clear ownership, defined behavior and portable standard facilities before low-level optimization.

## Workflow
1. Inspect compiler/toolchain, C++ standard, build system, target platforms and existing warnings.
2. Define API contracts, ownership, lifetime, error behavior and threading assumptions.
3. Prefer RAII, standard containers/algorithms, value semantics and smart pointers for ownership.
4. Use references/pointers only with clear lifetime and nullability rules. Avoid owning raw pointers unless a documented constraint requires them.
5. Make errors explicit using the project's established approach (exceptions, error codes or expected-like results).
6. Build with useful warnings; add focused tests and sanitizers when available.
7. Profile before optimizing; verify the same behavior across supported compilers/platforms.

## Correctness checklist
- No use-after-free, dangling references, double delete or invalidated iterators.
- No unchecked arithmetic overflow or undefined behavior.
- Resource acquisition/release is exception-safe.
- Move/copy semantics match ownership intent.
- Thread access and synchronization are explicit.
- Build flags and language standard are not silently raised.

## Performance
Measure allocations, cache behavior, hot loops and I/O. Avoid premature custom allocators, manual memory management or clever templates without evidence.

## Selective references
- `references/fundamentals.md` — ownership, lifetime and modern C++.
