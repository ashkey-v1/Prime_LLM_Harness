---
name: software-engineering
description: Engineer application software and developer tools through architecture, implementation, debugging, testing, review and maintenance.
---

# Software Engineering

Own the internal correctness and maintainability of software: architecture, source code, APIs, data handling, debugging, tests and release readiness. Fit the existing project and prefer a verified focused patch over an unnecessary rewrite.

## Scope and handoffs

- **This skill owns:** source-code changes, software design, runtime logic, APIs, persistence logic, debugging, code review and software tests.
- **Web UI Development:** owns browser-facing page structure, interaction design and responsive experience. Use it for websites and frontend-heavy work; Software Engineering supports backend/API or non-UI logic.
- **Systems & Automation:** owns operating systems, machine configuration, deployment environments, service operations and external integrations. Software Engineering owns the code inside the application/service.
- **Research & Knowledge:** use for broad external evidence or current technical comparisons. Do not turn routine coding into unnecessary web research.
- **Documents & Productivity:** owns polished reports and final communication artifacts, not source-code architecture.
- **Testing Quality vs Test Automation:** Testing Quality chooses risk-based test strategy and coverage; Test Automation builds and maintains repeatable test runners, fixtures, browser/API automation and CI workflows.
- **Code Review vs Debugging:** Code Review evaluates a proposed change and reports findings; Debugging reproduces a failure, identifies its cause and implements/verifies a fix.
- **Software Architecture:** use for meaningful module boundaries, contracts, data ownership or migration decisions—not routine edits.
- **Language/runtime topics:** load only the one matching the inspected stack. Backend/API and Database Design are loaded only when their concerns are central.

Choose one best-fit topic; add a second only when the task genuinely crosses specialties.

## Engineering workflow

### 1. Inspect the real project
- Identify repository root, entry points, runtime/language version, build/test commands, configuration, dependencies, module boundaries and affected data flows.
- Inspect relevant neighboring code and current uncommitted changes. Do not scan the whole repository without a reason.
- Establish existing behavior before modifying it. Reuse known project context and do not ask for facts already available.

### 2. Define correctness
- Translate the request into observable behavior and acceptance checks.
- Record constraints: compatibility, supported platforms, data integrity, latency, memory, privacy and permissions.
- Distinguish confirmed facts from assumptions. Identify risky edge cases before coding.

### 3. Decide proportionately
- Routine implementation details are PRIME's responsibility.
- At meaningful forks—architecture, framework, dependency, public API, persistence format, schema migration, concurrency model or breaking compatibility—present 2–3 viable options with trade-offs and a recommendation before committing.
- Prefer the smallest design that meets current requirements. Do not add abstractions, modules, frameworks or infrastructure for speculative future needs.

### 4. Implement safely
- Make small coherent changes and preserve unrelated work.
- Use surgical edits; do not overwrite user content blindly.
- Treat input, paths, external data and secrets as untrusted.
- Use temporary directories, fixtures, mocks or disposable databases for tests. Never use real user data as test material when a safe substitute is possible.
- Add regression coverage for fixed defects and important behavior, proportionate to risk.
- Follow PRIME's permission manager for file changes, command execution, package installation, network access and destructive operations.

### 5. Verify saved files (mandatory)
After each logical batch of file creation or edits:
1. Reopen every changed file from its saved path. Do not rely only on an editor buffer or a successful write response.
2. Inspect completeness and structure: encoding, truncation, syntax, imports/exports, paths, configuration shape, accidental duplication and unintended changes.
3. Run the strongest relevant checks already supported by the project: syntax/import checks, formatter, linter, type checker, focused tests, broader tests and build. Discover commands from actual project configuration; do not invent scripts.
4. Exercise the real user-facing workflow or runtime path where feasible. Test important normal, boundary and failure cases.
5. Inspect the diff and changed-file list to confirm only intended files changed.
6. If a check fails, diagnose the cause, make a safe correction and rerun that check plus affected regression checks.

Run a runtime smoke test through the real entry point where feasible, including important edge and failure cases. For persistence changes, test persistence round-trips with a temporary database or fixture. Compilation proves syntax/importability only; it is not a runtime smoke test. A syntax check proves parseability, not correctness. A passing unit test does not prove integration behavior. A successful file write does not prove that the saved file is complete or valid.

### 6. Report evidence
State changed files, exact checks/commands and their outcomes. Separate PASS, FAIL, PARTIAL and NOT RUN. Explain limitations, untested paths, assumptions and any approval still needed. Never claim execution, test success or runtime inspection without tool evidence.

## Specialist routing

- `references/topics/software-architecture/SKILL.md` — module boundaries, contracts, system evolution and refactoring strategy.
- `references/topics/debugging-troubleshooting/SKILL.md` — reproduction, hypothesis testing and root-cause diagnosis.
- `references/topics/code-review/SKILL.md` — independent review of patches and change risk.
- `references/topics/testing-quality/SKILL.md` — test strategy, coverage and evidence.
- `references/topics/test-automation/SKILL.md` — test harnesses, fixtures, browser/API automation and CI.
- `references/topics/backend-api-development/SKILL.md` — service contracts, endpoints and server-side behavior.
- `references/topics/database-design/SKILL.md` — schema, SQL, transactions and migrations.
- `references/topics/algorithms-data-structures/SKILL.md` — algorithmic correctness and complexity.
- `references/topics/concurrency-parallelism/SKILL.md` — async, threads, processes, synchronization and cancellation.
- `references/topics/dependency-management/SKILL.md` — dependency selection, updates and supply-chain risk.
- `references/topics/git-version-control/SKILL.md` — history, branches, diffs and safe collaboration.
- `references/topics/javascript-typescript/SKILL.md`, `references/topics/cpp-development/SKILL.md` or `references/topics/nodejs-development/SKILL.md` — language/runtime-specific work.

Load only the relevant guide and its directly needed references. Never bulk-load the topic library.
