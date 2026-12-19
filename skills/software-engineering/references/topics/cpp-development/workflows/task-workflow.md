# C++ Development: Task Workflow

## Intake

- Capture outcome, constraints and definition of done.
- Reuse relevant project context; do not ask for known details again.

## Prepare and execute

1. Inspect compiler, language standard, build system and target platforms
2. Define ownership, object lifetime, error behavior and API boundaries
3. Prefer RAII, standard containers, algorithms and smart pointers
4. Build with useful warnings and add tests or sanitizers
5. Profile before optimizing and document platform assumptions.

## Verify

- [ ] Resources are released deterministically
- [ ] Pointers and references do not outlive objects
- [ ] Build standard and flags are explicit
- [ ] Warnings and tests are investigated.

## Deliver

State outcome, changed artifacts, verification performed, limitations and approval still needed. Never report an unrun test as passed.
