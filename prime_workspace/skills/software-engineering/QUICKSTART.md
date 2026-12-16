# Quick Start — Software Engineering

- Use for software architecture, application code, APIs, debugging, code review, tests and maintenance.
- Inspect the real project first: entry points, runtime, configuration, data flow, dependencies, tests and affected files.
- Select one specialist topic for the concrete problem; do not load all 13 topics.
- Discuss meaningful choices involving architecture, persistence, APIs, compatibility, dependencies, security or migrations. Handle routine coding decisions independently.
- Make small, reversible changes and protect real user data. Use disposable fixtures/databases for tests.
- **After each edit batch, reopen every changed file from disk**, inspect the saved contents and run the relevant syntax, lint, type, test and build checks.
- Exercise the actual user workflow, fix discovered defects and rerun affected checks. A successful write or compile is not proof of correctness.
- Report exact files, commands, results and anything not verified.
