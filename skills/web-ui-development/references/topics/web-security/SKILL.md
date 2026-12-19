---
name: web-security
description: Secure browser-facing applications and APIs against input, session, authorization, dependency and data-exposure risks. Use for security-sensitive web features or reviews.
---

# Web Application Security

Identify trust boundaries and protect data at the layer that can actually enforce the rule. A frontend check is never a substitute for server-side authorization.

## Workflow
1. Map assets, sensitive data, actors, trust boundaries and privileged operations.
2. Trace untrusted input from URL, form, storage, API, third-party content and uploaded files to its use.
3. Validate input by schema and encode output for its exact context. Prefer safe framework APIs; avoid unsafe HTML injection.
4. Enforce authentication, authorization and ownership on the server for every protected operation.
5. Protect sessions, cookies, tokens, secrets, transport and cross-origin behavior according to the actual deployment.
6. Review dependency exposure, error handling, logging and abuse cases.
7. Test relevant negative cases: unauthenticated, unauthorized, cross-user, malformed input, replay/CSRF where applicable, and unexpected content.

## Decision principles
- Treat browser storage and client-side state as user-controlled.
- Never embed private API keys or server secrets in frontend bundles.
- Use parameterized database operations and context-aware output encoding.
- Apply CSRF protections when the authentication model and request flow require them.
- Configure security headers and content policies for the real deployment; do not paste restrictive policies blindly.
- Minimize sensitive data collection, retention and logging.
- Do not invent a security guarantee from a static code inspection or a passing scanner.

## Quality gate
Confirm server-side authorization, secret handling, input/output handling and relevant abuse-case tests. Record what was inspected and what remains outside scope.

## Boundaries
Use Software Engineering for backend/API changes and Systems & Automation for deployment/infrastructure controls. This guide does not authorize external testing, credential access, deployment or destructive actions.

## Selective references
- `references/fundamentals.md` — trust boundaries and common web threat classes.
