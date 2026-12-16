# System Observability

Collect signals that explain user-visible behavior while minimizing sensitive data and operational noise.

## Workflow
1. Identify critical user journeys and service-level indicators: availability, latency, errors and saturation.
2. Use structured logs with timestamps, severity and correlation IDs.
3. Measure meaningful rates, distributions and resource saturation; use histograms for latency where appropriate.
4. Separate liveness, readiness and dependency health.
5. Trace cross-service requests only where correlation adds diagnostic value.
6. Redact secrets, tokens, personal content and unnecessary payloads before logging.
7. Set alerts on actionable symptoms and sustained thresholds, not every transient event.
8. Test alert delivery, dashboard queries, log rotation, retention and failure visibility.

## Principles
- Process-up is not service-ready.
- Metrics reveal trends; logs explain events; traces connect distributed work.
- Avoid high-cardinality labels and excessive payload logging.
- Define retention, access and cost limits.

## Quality gate
Signals map to user impact; timestamps/correlation work; sensitive fields absent; alerts actionable; dashboards show actual health.
