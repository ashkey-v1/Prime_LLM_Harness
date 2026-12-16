# Frontend Development Workflow

1. Inspect the project entry points, framework/version, routes, styles, assets, package scripts and current errors.
2. Reproduce the requested behavior and identify the smallest set of files to change.
3. Plan component structure, layout strategy, state transitions and responsive behavior.
4. Implement semantic markup, scoped styles and complete interaction/async states.
5. Reopen every changed file from disk; inspect saved contents, imports, markup, styles and configuration for truncation or malformed structure.
6. Run existing formatter/linter/type/test/build scripts that apply. Start the app and inspect the actual route at narrow and wide sizes.
7. Exercise navigation, forms, controls and keyboard behavior; inspect console/network errors and missing assets.
8. Fix defects, rerun affected checks and inspect the final diff.
9. Report changed files, checks and evidence, plus anything not verified.
