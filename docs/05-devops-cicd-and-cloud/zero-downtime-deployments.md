# Zero-Downtime Deployment Strategies

> **Difficulty**: Intermediate to Advanced  
> **Estimated Study Time**: 25 minutes  
> **Prerequisites**: [Docker & Multi-Stage Production Containerization](./docker-and-containerization.md)  
> **Target Outcome**: Understand how modern teams ship new versions of an app while users are actively using it—without dropping requests or causing "502 Bad Gateway" errors.

---

## Why This Matters (Plain-English Introduction)

In early projects, deploying an update often means stopping the server, uploading new code, and starting it again—leaving users staring at a broken page for 30 seconds.

**Zero-downtime deployment** ensures there is always a healthy version of your app answering requests while the new version boots up, passes health checks, and smoothly takes over traffic. If the new version has a bug, traffic can be switched back in seconds.

---

## Visual Walkthrough

![Zero-Downtime Canary and Blue-Green Deployment](../assets/visuals/05-canary-bluegreen-deploy.gif)

## Core Vocabulary (Beginner Glossary)

| Term | Plain-English Meaning |
| :--- | :--- |
| **Load Balancer** | A traffic cop sitting in front of your servers that distributes incoming user requests across healthy instances. |
| **Rolling Deployment** | Updating servers one or two at a time instead of all at once, so healthy servers always handle traffic. |
| **Blue-Green Deployment** | Running two full environments—live **Blue** (old) and fresh **Green** (new)—then flipping the router switch once Green is verified. |
| **Canary Deployment** | Sending a tiny slice of real users (e.g., 5%) to the new version first to catch errors early before rolling out to 100%. |
| **Liveness Probe (`/livez`)** | A health check asking: *"Is the app still alive, or is it frozen and needs a restart?"* |
| **Readiness Probe (`/readyz`)** | A health check asking: *"Is the app connected to its database and ready to receive user traffic?"* |

---

## Deployment Strategies

### 1. Rolling Deployments
Progressively replaces instances in a service pool behind a reverse proxy or load balancer.
- Resource footprint: Low.
- Considerations: Coexistence of heterogeneous software versions during rollout window.

### 2. Blue-Green Deployments
Provisions a parallel environment (Green) alongside current production (Blue). Upon health validation, traffic is switched at the routing tier.
- Resource footprint: High during rollout.
- Advantage: Instant rollback via router switch.

### 3. Canary Deployments
Routes a fractional subset of traffic (e.g. 5%) to the new release while monitoring error rates and P99 latencies before full rollout.

```mermaid
graph LR
    User[Incoming Traffic] --> LB[Load Balancer]
    LB -->|95% Traffic| Old[Stable v1.4.0 (Blue)]
    LB -->|5% Canary| New[New Release v1.5.0 (Green)]
```

---

## Health Check Endpoint Standards

Health checks must distinguish process survival from request serving capability:

- **Liveness (`/livez`)**: Assesses process health. If failing, container runtime triggers restart.
- **Readiness (`/readyz`)**: Assesses dependency connectivity (database pools, cache nodes). If failing, router removes instance from traffic distribution.

---

## Common Mistakes & Troubleshooting

| Mistake | Why It Happens | How to Fix It |
| :--- | :--- | :--- |
| **Using `/livez` to check if the database is down** | If the DB hiccups for 5 seconds, Kubernetes restarts every app pod—making recovery worse! | `/livez` should only check that the app process itself is not deadlocked; put DB/Redis checks in `/readyz`. |
| **Dropping active requests during shutdown** | Killing the server immediately (`SIGKILL`) cuts off in-flight HTTP responses. | Handle `SIGTERM` gracefully: stop accepting new connections, finish in-flight requests (e.g., 10s drain), then exit. |
| **Breaking database migrations during Rolling Deployments** | Old v1.4 code and new v1.5 code run side-by-side for a few minutes. | Make DB migrations backward-compatible (e.g., add new columns first; only drop old columns in a later deploy). |

---

## Study Check & Practice Exercises

### Self-Test Questions

1. **What is the difference between a Liveness (`/livez`) and Readiness (`/readyz`) probe?**
   <details>
   <summary>Reveal Answer</summary>
   Liveness checks if the process is alive (failing = restart container). Readiness checks if the app is ready for traffic (failing = temporarily remove from load balancer without restarting).
   </details>

2. **Which deployment strategy uses the least extra server capacity?**
   <details>
   <summary>Reveal Answer</summary>
   Rolling Deployment, because it replaces instances gradually rather than spinning up a full duplicate environment like Blue-Green.
   </details>

3. **Why is a Canary deployment safer for risky changes?**
   <details>
   <summary>Reveal Answer</summary>
   Only a small percentage of users (e.g., 5%) hit the new version first, limiting the blast radius if an unexpected bug slips past tests.
   </details>

### Hands-On Mini-Exercise (10 Minutes)
Add a `/livez` and `/readyz` endpoint to a small Express/Fastify/FastAPI server:
- `/livez` returns `200 { status: 'ok' }`.
- `/readyz` checks a boolean `isDbConnected` and returns `503 Service Unavailable` if false, or `200` if true.

---

## References & Next Steps

- [Kubernetes Docs: Configure Liveness, Readiness and Startup Probes](https://kubernetes.io/docs/tasks/configure-pod-container/configure-liveness-readiness-startup-probes/)
- **Next Track**: [Track 06: Observability, Security & Reliability](../06-observability-security-reliability/README.md)

---

## Contributor Challenges
- [ ] ArgoCD / Flux GitOps continuous deployment guide.
- [ ] NGINX / Envoy zero-downtime configuration reload patterns.
