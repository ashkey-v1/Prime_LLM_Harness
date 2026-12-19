# System Observability Fundamentals

## Logs
Use structured events with timestamp, severity, component and correlation ID. Avoid logging full private payloads or secrets.

## Metrics
Measure user-facing availability, latency distributions, error rates and saturation. Define units, aggregation windows and label cardinality.

## Traces
Use traces to connect work across services when correlation is useful. Propagate trace context without exposing sensitive identifiers.

## Health signals
Liveness indicates whether a process should be restarted; readiness indicates whether it can accept work; dependency health identifies upstream failures.

## Alert quality
Alert on actionable user-impacting conditions with clear owner and response. Avoid noisy alerts and unbounded high-cardinality metrics.

## Validation
Test log rotation/retention, dashboards, alert delivery, redaction and detection of known failure scenarios.
