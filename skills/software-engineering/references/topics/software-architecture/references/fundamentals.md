# Software Architecture Fundamentals

## Boundaries
A useful module boundary groups behavior that changes for the same reason and hides details other modules should not depend on. Define what the module owns, what it exposes and what it deliberately does not know.

## Cohesion and coupling
- High cohesion: related behavior and data ownership live together.
- Low coupling: modules communicate through small, stable contracts rather than shared internals.
- Dependency direction: high-level policy should not be forced to depend on low-level implementation details when a small interface can isolate the change.

## Choosing an architecture
Start with the simplest structure that supports the actual deployment and team. A modular monolith is often easier to test and operate than distributed services. Separate processes/services only when independent scaling, deployment, fault isolation or ownership justifies the operational cost.

## Contracts and ownership
Make data ownership, lifecycle, error behavior, configuration and resource cleanup explicit. Avoid two modules being authoritative for the same mutable state.

## Evolution
Prefer incremental seams: introduce an interface, migrate one caller, verify behavior, then remove the old path. Preserve compatibility where needed and keep a rollback path for risky migrations.

## Decision test
What concrete pain does the proposed layer/service/library remove? What new failure mode and maintenance cost does it add? If the benefit cannot be stated and tested, defer it.
