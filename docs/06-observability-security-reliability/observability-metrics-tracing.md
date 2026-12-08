# Observability: Structured Logging, Metrics & OpenTelemetry

> **Difficulty**: Intermediate  
> **Estimated Study Time**: 30 minutes  
> **Prerequisites**: [Production API Design Standards](../04-fullstack-and-api-engineering/backend-and-api-design.md)  
> **Target Outcome**: Understand the three pillars of observability (Logs, Metrics, Traces) and learn how OpenTelemetry connects them so you can debug live systems in seconds.

---

## Why This Matters (Plain-English Introduction)

Using `console.log("something broke")` works when you are the only user on your laptop. In production with 10,000 users and 5 microservices, plain text logs are impossible to search—and when a single checkout request is slow, how do you know whether the slowness was in the API gateway, the billing service, or a SQL query?

**Observability** gives your software X-ray vision using three tools:
1. **Metrics** (numbers over time, like "CPU is 92%" or "5xx errors spiked").
2. **Logs** (searchable JSON event records with context like `userId` and `traceId`).
3. **Traces** (a waterfall timeline showing how long each step of one user request took across services).

---

## Visual Walkthrough

![OpenTelemetry Distributed Trace Waterfall](../assets/visuals/06-observability-otel-trace.gif)

## Core Vocabulary (Beginner Glossary)

| Term | Plain-English Meaning |
| :--- | :--- |
| **Structured Logging** | Printing logs as machine-readable JSON (`{"level":"error","userId":"123"}`) instead of plain sentences so tools can filter them instantly. |
| **Four Golden Signals** | The 4 vital signs of any service: **Latency** (speed), **Traffic** (volume), **Errors** (failure rate), and **Saturation** (how full CPU/RAM is). |
| **P99 Latency** | The 99th percentile response time—meaning 99% of users are faster than this number, catching the slowest 1% tail experiences. |
| **Trace & Span** | A **Trace** tracks one entire user request from start to finish; each **Span** is one step inside it (e.g., an HTTP call or SQL query). |
| **OpenTelemetry (OTel)** | An open, vendor-neutral standard for collecting metrics, logs, and traces without locking yourself into one paid monitoring vendor. |

---

## Technical Architecture: OpenTelemetry Distributed Ingestion Pipeline

Distributed systems maintain visibility across service boundaries using standardized telemetry protocols:

```mermaid
graph TD
    UserClient[Web Browser / Mobile Client: W3C TraceContext Injected] --> APIGateway[API Gateway / Edge Envoy Proxy]
    
    APIGateway -->|Propagate traceparent Header| MicroserviceA[Service A: Node.js / Express]
    MicroserviceA -->|Propagate Context| MicroserviceB[Service B: Go / gRPC]
    MicroserviceB -->|SQL Span| Database[(PostgreSQL Engine)]
    
    subgraph OpenTelemetry Telemetry Collection
        MicroserviceA -.->|OTLP / gRPC| OTelCollector[OpenTelemetry Collector Daemon]
        MicroserviceB -.->|OTLP / gRPC| OTelCollector
        Database -.->|Query Metrics| OTelCollector
    end
    
    subgraph Unified Observability Backends
        OTelCollector --> MetricsStorage[Time-Series Metrics: Prometheus / VictoriaMetrics]
        OTelCollector --> TraceStorage[Distributed Traces: Jaeger / Tempo]
        OTelCollector --> LogStorage[Structured Logs: Loki / ClickHouse]
    end
    
    MetricsStorage & TraceStorage & LogStorage --> Dashboard[Unified Engineering Dashboard: Grafana]
```

---

## 1. Structured JSON Logging

Emit structured JSON with trace correlation IDs rather than unstructured text logs:

```json
{
  "timestamp": "2026-08-15T06:30:12.451Z",
  "level": "error",
  "message": "Payment processing failed",
  "service": "billing-service",
  "traceId": "4bf92f3577b34da6a3ce929d0e0e4736",
  "spanId": "00f067aa0ba902b7",
  "userId": "usr_9981",
  "error": {
    "code": "CARD_DECLINED",
    "details": "Insufficient funds"
  }
}
```

---

## 2. The Four Golden Signals

Site Reliability Engineering establishes four critical signals:

1. **Latency**: Time required to service requests (measure P50, P95, P99).
2. **Traffic**: Demand on the system (requests per second).
3. **Errors**: Failure rate of requests (HTTP 5xx, uncaught exceptions).
4. **Saturation**: Utilization of constrained resources (CPU, RAM, connection pools).

---

## 3. Distributed Tracing with OpenTelemetry

OpenTelemetry establishes standard context propagation across service boundaries:

```typescript
import { trace } from '@opentelemetry/api';

const tracer = trace.getTracer('checkout-service');

export async function processOrder(orderId: string) {
  return tracer.startActiveSpan('processOrder', async (span) => {
    try {
      span.setAttribute('order.id', orderId);
      // Execution logic here
      span.setStatus({ code: 1 }); // OK
    } catch (err: any) {
      span.recordException(err);
      span.setStatus({ code: 2, message: err.message }); // Error
      throw err;
    } finally {
      span.end();
    }
  });
}
```

---

## Common Mistakes & Troubleshooting

| Mistake | Why It Happens | How to Fix It |
| :--- | :--- | :--- |
| **Logging sensitive user data (passwords, tokens, PII)** | Dumping entire `req.body` or `user` objects into logs. | Redact sensitive fields (`password`, `token`, `authorization`) before logging. |
| **Unstructured string logs (`console.log('Err for ' + id)`)** | Hard to parse, aggregate, or correlate across services. | Use a structured JSON logger (e.g., `pino` or `winston`) and attach `traceId` to every log line. |
| **Only tracking average latency instead of P95/P99** | Averages hide terrible experiences for 5% of users (e.g., 10s timeouts). | Track P95 and P99 percentiles to catch tail latency spikes. |

---

## Study Check & Practice Exercises

### Self-Test Questions

1. **What are the "Four Golden Signals" of observability?**
   <details>
   <summary>Reveal Answer</summary>
   Latency, Traffic, Errors, and Saturation.
   </details>

2. **Why is attaching a `traceId` to every JSON log line so helpful?**
   <details>
   <summary>Reveal Answer</summary>
   It lets you filter all logs across multiple microservices for one single user request in one click.
   </details>

3. **Why is P99 latency better than average latency for monitoring user experience?**
   <details>
   <summary>Reveal Answer</summary>
   Averages can look healthy even when 1%–5% of users are waiting 10+ seconds or timing out. P99 exposes those worst-case experiences.
   </details>

### Hands-On Mini-Exercise (10 Minutes)
Replace a `console.log("User login failed for " + email)` in a sample script with a JSON log helper:
`console.log(JSON.stringify({ timestamp: new Date().toISOString(), level: 'error', event: 'login_failed', traceId: 'req_123' }))`.

---

## References & Next Steps

- [OpenTelemetry Official Documentation](https://opentelemetry.io/docs/)
- [Google SRE Book: Monitoring Distributed Systems](https://sre.google/sre-book/monitoring-distributed-systems/)
- **Next Guide**: [Performance Profiling & Memory Leak Diagnostics](./performance-profiling.md)

---

## Contributor Challenges
- [ ] Prometheus alerting rules for SLO degradation.
- [ ] Production Grafana dashboard template for backend runtimes.
