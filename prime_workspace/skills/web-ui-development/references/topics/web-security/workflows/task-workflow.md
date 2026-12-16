# Web Security Workflow

1. Define scope, assets, sensitive data, actors and trust boundaries. Obtain approval for external or intrusive testing.
2. Trace untrusted input and sensitive data through browser, API, server and storage layers.
3. Identify where authentication, authorization, validation, encoding and session protections are enforced.
4. Review relevant threats: injection/XSS, access control, CSRF, token exposure, uploads, dependencies and unsafe errors/logging.
5. Test safe negative cases using non-production or approved test data.
6. Reopen changed files and inspect saved content; run relevant tests/build and security checks available in the project.
7. Fix confirmed issues at the enforcing layer and retest the original abuse case plus regressions.
8. Report findings with impact, evidence, scope, fixes and untested areas. Never imply a full penetration test from a code review.
