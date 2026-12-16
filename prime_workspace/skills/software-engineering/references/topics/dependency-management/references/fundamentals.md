# Dependency Management Fundamentals

## Evaluation
Assess direct and transitive dependencies for necessity, maintenance, license, supported runtimes/platforms, security history, package provenance, size and native build requirements.

## Reproducibility
Use the project's lockfile and package manager consistently. Pin direct dependencies according to project policy and preserve transitive resolution. Verify clean installation in a disposable environment.

## Upgrades
Read release notes and breaking-change guides. Upgrade in bounded groups, run tests after each meaningful group and inspect lockfile churn. Keep rollback versions or a known-good commit.

## Supply chain
Treat package install scripts, plugins and native extensions as executable code. Avoid typosquatted/unverified packages, unexpected registry changes and exposing credentials to untrusted scripts.
