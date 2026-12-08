# Observability, OpenTelemetry, PromQL, and Structured Logging Reference

> **Track 06 Reference Manual** — A complete, plain-English reference for building observable production systems using the Three Pillars, Four Golden Signals, Structured JSON Logging with PII redaction, OpenTelemetry tracing, and Prometheus/PromQL metrics.

---

## Table of Contents

1. [The Three Pillars of Observability](#1-the-three-pillars-of-observability)
2. [The Four Golden Signals](#2-the-four-golden-signals)
3. [Structured JSON Logging & PII Redaction](#3-structured-json-logging--pii-redaction)
4. [OpenTelemetry Core Concepts & W3C Trace Context](#4-opentelemetry-core-concepts--w3c-trace-context)
5. [Prometheus Metric Types](#5-prometheus-metric-types)
6. [Practical PromQL Cheat Sheet](#6-practical-promql-cheat-sheet)
7. [Related Aura Guides](#7-related-aura-guides)

---

## 1. The Three Pillars of Observability

**Monitoring** tells you *when* something is broken ("CPU is 95%"). **Observability** lets you ask *why* it is broken—even for failure modes you never predicted—by correlating three complementary telemetry signals:

| Pillar | What It Is | Best Used For | Example Question Answered |
| :--- | :--- | :--- | :--- |
| **Logs** | Immutable, timestamped event records (JSON lines) | Exact error context, audit trails, specific request payloads | "Which user ID and SQL query triggered the 500 error at 14:03:11?" |
| **Metrics** | Compact numerical time-series aggregated over intervals | Dashboards, alerting, capacity planning, SLO tracking | "Did p99 checkout latency jump after the 14:00 deploy?" |
| **Traces** | End-to-end causal tree of spans across microservices | Pinpointing bottlenecks across network/service hops | "Why did `POST /orders` take 1.8s? Was it Auth, Inventory, or Postgres?" |

**How They Connect**: Every structured log line should embed `trace_id` and `span_id`, and Prometheus histograms can attach **Exemplars** (a sample `trace_id` for a slow bucket). This lets you jump directly from a spike on a Grafana metric graph -> to a slow OpenTelemetry trace -> to the exact JSON error logs for that request.

---

## 2. The Four Golden Signals

Defined by the Google SRE handbook, the **Four Golden Signals** are the minimum metrics every user-facing service must measure and alert on:

| Signal | Plain-English Definition | How to Measure | Alerting Example |
| :--- | :--- | :--- | :--- |
| **Latency** | How long it takes to serve a request. Always separate **successful** latency from **failed** latency (fast 500s skew averages). | Histograms (`p50`, `p95`, `p99`) in seconds or milliseconds | `p99 > 500ms` for 5 minutes |
| **Traffic** | How much demand is hitting the system right now. | Requests per second (RPS), messages/sec, active WebSocket connections | Sudden 50% drop (broken DNS/LB) or 3x spike |
| **Errors** | Rate of requests that fail—either explicitly (`5xx`) or implicitly (`200 OK` with wrong/empty payload). | `5xx` responses / total responses (error ratio) | Error rate `> 1%` for 5 minutes |
| **Saturation** | How "full" your constrained resources are before performance degrades non-linearly. | CPU %, memory %, DB connection pool utilization, disk queue depth | DB connection pool `> 85%` full |

---

## 3. Structured JSON Logging & PII Redaction

Never write unstructured string logs like `console.log("User 42 failed payment")` in production—they cannot be reliably filtered or parsed by log aggregators (Loki, Datadog, CloudWatch, Elasticsearch).

### Canonical Structured Log Schema

Emit **one single-line JSON object per event** to `stdout` (let the container runtime/agent ship it):

```json
{
  "timestamp": "2026-12-08T10:15:32.418Z",
  "level": "error",
  "service": "orders-api",
  "env": "production",
  "version": "1.14.2",
  "trace_id": "4bf92f3577b34da6a3ce929d0e0e4736",
  "span_id": "00f067aa0ba902b7",
  "event": "payment.charge.failed",
  "http.method": "POST",
  "http.route": "/api/v1/orders",
  "http.status_code": 502,
  "duration_ms": 412,
  "error.type": "UpstreamTimeoutError",
  "error.message": "Stripe gateway timed out after 400ms"
}
```

### Standard Log Levels

| Level | When to Use |
| :--- | :--- |
| `debug` | Verbose developer diagnostics (disabled in production by default). |
| `info` | Normal business/lifecycle events (`server.started`, `order.completed`). |
| `warn` | Recoverable anomalies (`rate_limit.approaching`, `retry.attempted`). |
| `error` | Request or job failed and requires attention (`db.query.failed`). |
| `fatal` | Process cannot continue and is exiting (`config.missing_secret`). |

### PII & Secret Redaction Rules

Logs are often retained for 30-90 days and readable by engineers and third-party SaaS vendors. **Never log**:
- Passwords, password hashes, API keys, JWTs, `Authorization` headers, or session cookies.
- Raw credit card numbers (PAN), CVVs, government IDs (SSN, Aadhaar, Passport).
- Unmasked email addresses, phone numbers, or street addresses unless strictly required and encrypted/access-controlled.

**Implementation Example (Pino Logger in Node.js / TypeScript)**:

```typescript
import pino from 'pino';

export const logger = pino({
  level: process.env.LOG_LEVEL ?? 'info',
  base: {
    service: 'orders-api',
    env: process.env.NODE_ENV,
  },
  // Built-in fast redaction using JSON path wildcards
  redact: {
    paths: [
      'req.headers.authorization',
      'req.headers.cookie',
      'req.body.password',
      'req.body.cardNumber',
      '*.token',
      '*.secret',
    ],
    censor: '[REDACTED]',
  },
});
```

---

## 4. OpenTelemetry Core Concepts & W3C Trace Context

**OpenTelemetry (OTel)** is the vendor-neutral CNCF standard for generating and exporting traces, metrics, and logs without locking your code into a specific vendor.

### Core Concepts

| Concept | Plain-English Meaning | Example |
| :--- | :--- | :--- |
| **`Resource`** | Immutable metadata describing *what* produced the telemetry. | `service.name="orders-api"`, `service.version="1.4.0"`, `deployment.environment="prod"` |
| **`Tracer`** | Factory object acquired from the SDK to create spans for a specific library/module. | `trace.getTracer('orders-service', '1.4.0')` |
| **`Span`** | A single timed unit of work (an HTTP call, SQL query, or function). Has a `name`, `startTime`, `endTime`, `parentSpanId`, `status`, and `events`. | `HTTP POST /checkout` (parent) -> `SELECT * FROM inventory` (child) |
| **`Attributes`** | Key-value metadata attached to a Span or Resource for filtering and grouping. | `http.method="POST"`, `db.system="postgresql"`, `order.currency="USD"` |
| **`OTLP`** | **OpenTelemetry Protocol** — the standard wire format used to send telemetry to an OTel Collector. | gRPC on port `4317`, HTTP/Protobuf or HTTP/JSON on port `4318` |

### W3C `traceparent` Header

When Service A calls Service B over HTTP, it passes the current trace context in the standard W3C `traceparent` header so Service B's spans attach to the same trace tree:

```text
traceparent: 00-4bf92f3577b34da6a3ce929d0e0e4736-00f067aa0ba902b7-01
             ^^ ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^ ^^^^^^^^^^^^^^^^ ^^
             |  |                                |                |
       version  trace-id (32 hex chars)   parent-id (16 hex)  trace-flags
       (00)     (same across all hops)    (caller's span_id)  (01 = sampled)
```

### Creating a Manual Span (TypeScript)

```typescript
import { trace, SpanStatusCode } from '@opentelemetry/api';

const tracer = trace.getTracer('orders-service');

export async function reserveInventory(orderId: string, sku: string) {
  return tracer.startActiveSpan('inventory.reserve', async (span) => {
    try {
      span.setAttributes({ 'order.id': orderId, 'item.sku': sku });
      const result = await db.reserve(sku);
      span.setStatus({ code: SpanStatusCode.OK });
      return result;
    } catch (err) {
      span.recordException(err as Error);
      span.setStatus({ code: SpanStatusCode.ERROR, message: (err as Error).message });
      throw err;
    } finally {
      span.end(); // Always end spans in finally!
    }
  });
}
```

---

## 5. Prometheus Metric Types

Prometheus scrapes `/metrics` endpoints over HTTP and stores time-series as **Metric Name + Label Set + Float64 Value + Timestamp**. There are four core metric types:

| Type | Behavior | Common Use Cases | Naming Convention |
| :--- | :--- | :--- | :--- |
| **`Counter`** | Monotonically **increases** (only resets to `0` on process restart). | Total HTTP requests, total errors, bytes sent | Suffix `_total` (e.g., `http_requests_total`) |
| **`Gauge`** | Can go **up and down** arbitrarily. | Current memory usage, active connections, queue depth | Current unit (e.g., `active_connections`, `memory_bytes`) |
| **`Histogram`** | Counts observations into configurable **buckets** (`le`), plus `_sum` and `_count`. Aggregable across pods! | Request latency, response payload sizes | Unit suffix (`_seconds`, `_bytes`) |
| **`Summary`** | Computes quantiles (`0.5`, `0.99`) **on the client** over a sliding window. Cannot be aggregated across instances. | Single-instance local percentiles (prefer `Histogram` in distributed systems) | Unit suffix (`_seconds`) |

### Prometheus Text Exposition Example

```text
# HELP http_requests_total Total number of HTTP requests processed
# TYPE http_requests_total counter
http_requests_total{method="POST",route="/orders",status="201"} 1420
http_requests_total{method="POST",route="/orders",status="500"} 3

# HELP http_request_duration_seconds Request latency histogram
# TYPE http_request_duration_seconds histogram
http_request_duration_seconds_bucket{route="/orders",le="0.05"} 900
http_request_duration_seconds_bucket{route="/orders",le="0.2"} 1380
http_request_duration_seconds_bucket{route="/orders",le="+Inf"} 1423
http_request_duration_seconds_sum{route="/orders"} 68.42
http_request_duration_seconds_count{route="/orders"} 1423
```

> **Cardinality Warning**: Never put unbounded values (like `user_id`, `email`, `order_id`, or raw URLs with IDs) in Prometheus labels. Every unique label combination creates a new time-series in RAM and can crash your Prometheus server (cardinality explosion).

---

## 6. Practical PromQL Cheat Sheet

### Essential Functions & Aggregations

| Query | What It Does |
| :--- | :--- |
| `rate(http_requests_total[5m])` | Per-second average rate of increase over the last 5 minutes (handles counter resets). |
| `irate(http_requests_total[5m])` | Instant rate using only the last two data points (good for spiky graphs, bad for alerts). |
| `increase(http_requests_total[1h])` | Total number of requests in the last 1 hour. |
| `sum by (route) (rate(http_requests_total[5m]))` | Requests per second grouped by `route`, discarding other labels like `instance`. |
| `sum without (instance, pod) (...)` | Sum across all pods/instances while keeping all other labels. |
| `topk(5, sum by (route) (rate(http_requests_total[5m])))` | Top 5 busiest routes right now. |

### Golden Signal PromQL Recipes

```promql
# 1. Traffic: Total Requests Per Second (RPS) by service
sum by (service) (
  rate(http_requests_total[5m])
)

# 2. Errors: 5xx Error Percentage (0 to 100%)
100 * (
  sum(rate(http_requests_total{status=~"5.."}[5m]))
  /
  sum(rate(http_requests_total[5m]))
)

# 3. Latency: p99 Request Duration in Seconds across all pods
histogram_quantile(
  0.99,
  sum by (le, route) (
    rate(http_request_duration_seconds_bucket[5m])
  )
)

# 4. Saturation: Memory Utilization Percentage per Pod
100 * (
  container_memory_working_set_bytes
  /
  container_spec_memory_limit_bytes
)
```

### Common PromQL Pitfalls

1. **Forgetting `rate()` on a Counter**: Graphing `http_requests_total` directly shows a jagged sawtooth that only goes up until a pod restarts. Always wrap Counters in `rate()` or `increase()`.
2. **Using `rate()` inside `sum()` vs. `sum()` inside `rate()`**: Always compute `rate()` **first**, then `sum()` (`sum(rate(metric[5m]))`). Taking `rate(sum(metric)[5m])` breaks when pods restart.
3. **Averaging Quantiles**: Never average `p99` across pods (`avg(p99)` is mathematically invalid). Always sum the raw `_bucket` counters first and pass the result to `histogram_quantile()`.

---

## 7. Related Aura Guides

- [Observability: Structured Logging, Metrics, and OpenTelemetry](../../06-observability-security-reliability/observability-metrics-tracing.md)
- [Incident Management & Blameless Postmortems](../../06-observability-security-reliability/incident-response-and-postmortems.md)
- [Production API Design Standards & Error Envelopes](../../04-fullstack-and-api-engineering/backend-and-api-design.md)
