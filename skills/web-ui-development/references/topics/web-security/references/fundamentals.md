# Web Security Fundamentals

## Trust boundaries
Treat URL parameters, form fields, browser storage, uploaded files, API responses, third-party scripts and client-side state as untrusted. Identify which server, service or user can access each resource and where authorization is enforced.

## Common risk classes
- **Injection / XSS:** validate input and encode output for the exact HTML, attribute, URL, CSS or JavaScript context. Avoid unsafe HTML insertion.
- **Broken access control:** enforce permissions and record ownership on the server for every protected operation.
- **CSRF:** assess whether ambient credentials (such as cookies) can cause unwanted state-changing requests; apply suitable token, cookie and origin protections.
- **Session/token exposure:** protect secrets, use appropriate secure cookie attributes and avoid putting credentials in URLs or frontend bundles.
- **File upload abuse:** validate type and size, treat filenames/content as untrusted, store safely and avoid executing uploaded content.
- **Dependency and supply-chain risk:** minimize dependencies, pin/lock versions appropriately and review vulnerable or unmaintained packages.

## Defense in depth
Use schema validation, context-aware encoding, least privilege, secure defaults, rate/abuse controls where appropriate, safe error handling and careful logging. Client-side validation improves usability but does not enforce security.

## Review method
Trace sensitive data and privileged actions end-to-end. Test unauthorized, cross-user, malformed and unexpected-input cases. Record what was tested, the environment and any areas requiring a dedicated security assessment.
