# Incident Response & Blameless Postmortems

> **Difficulty**: Beginner to Intermediate  
> **Estimated Study Time**: 25 minutes  
> **Prerequisites**: Basic familiarity with deployments and logs  
> **Target Outcome**: Stay calm during production outages, restore service fast, and write blameless postmortems that prevent the same bug from happening twice.

---

## Why This Matters (Plain-English Introduction)

Even the best engineering teams break production eventually. What separates a great engineering team from a chaotic one is **what happens in the 30 minutes after an alert fires**, and **what they learn afterward**.

If teams panic and point fingers ("Who deployed that?!"), engineers hide mistakes instead of fixing the system. A **blameless postmortem** assumes people acted with good intentions and focuses on fixing the *system*—like adding an automated CI check so a human mistake is impossible next time.

---

## Core Vocabulary (Beginner Glossary)

| Term | Plain-English Meaning |
| :--- | :--- |
| **Incident (SEV-1 / SEV-2 / SEV-3)** | An unplanned outage or degradation, ranked by how badly it affects users. |
| **Incident Commander (IC)** | The one person coordinating the response during an outage so teammates don't step on each other's toes. |
| **Mitigation / Rollback** | Restoring service ASAP (e.g., reverting a bad deploy) *before* spending hours investigating the deep root cause. |
| **Blameless Postmortem** | A written review after an outage focusing on *what* failed in the process/tooling rather than *who* made a typo. |
| **5 Whys** | Asking "Why?" five times in a row to dig past the surface symptom and find the true systemic fix. |

---

## Technical Architecture: Production Incident Lifecycle and Feedback Loop

Resilient engineering organizations treat production failures as systemic feedback mechanisms to harden architecture:

```mermaid
graph TD
    SystemAnomaly[Production Anomaly: Error Rate Spike / High Latency] --> TelemetryAlert[Automated Telemetry Alert: Prometheus / PagerDuty]
    
    TelemetryAlert --> TriagePhase["Triage Phase: Declare Severity Level (SEV-1 / SEV-2)"]
    TriagePhase --> WarRoom["Incident War Room: Incident Commander Assigned"]
    
    subgraph Mitigation & Stabilization (< 30m)
        WarRoom --> TrafficShedding[Shed Traffic: Rate Limiter / Feature Flag Disable]
        WarRoom --> RollbackAction[Execute Automated Canary / Blue-Green Rollback]
        WarRoom --> DBRecovery[Kill Blocking Transactions / Scale Replica Pool]
    end
    
    TrafficShedding & RollbackAction & DBRecovery --> VerificationGate{"Service Restored to SLA?"}
    
    VerificationGate -->|Yes| PostmortemPhase["Blameless Postmortem (5 Whys): Architectural Root Cause"]
    PostmortemPhase --> PreventionActions["Preventative Action Items: Automated Linters, Invariant Tests & Circuit Breakers"]
```

---

## Incident Severity Framework

| Severity Level | Definition | Target Resolution | Example |
| :--- | :--- | :---: | :--- |
| **SEV-1 (Critical)** | Core service unavailable to majority of users | < 30 minutes | Primary database partition, checkout failure |
| **SEV-2 (Major)** | Major functionality impaired; workaround exists | < 2 hours | Search indexing degraded, report export failure |
| **SEV-3 (Minor)** | Non-critical bug with minimal customer impact | < 24 hours | UI styling bug on secondary admin page |

---

## Standard Postmortem Template

```markdown
# Incident Postmortem: [Incident Identifier] (SEV-1)

- **Date**: 2026-08-15
- **Incident Commander**: @engineer-name
- **Duration**: 42 minutes (14:10 UTC - 14:52 UTC)
- **Impact**: 14,200 users received 502 Bad Gateway responses during checkout.

## 1. Executive Summary
A database migration added an unindexed foreign key column without CONCURRENTLY, causing an exclusive table lock that exhausted the connection pool.

## 2. Incident Timeline (UTC)
- 14:10: Deployment v2.4.1 executed.
- 14:13: Alert triggered: P99 Latency exceeded threshold.
- 14:18: Incident Commander initiated response channel.
- 14:25: Table lock identified on orders relation.
- 14:31: Rollback executed and locking statement terminated.
- 14:52: System latency normalized; incident closed.

## 3. Root Cause Analysis (5 Whys)
1. Why did requests fail? Connection pool exhausted.
2. Why was pool exhausted? Queries blocked waiting on lock on orders table.
3. Why was table locked? Migration executed CREATE INDEX without CONCURRENTLY.
4. Why was CONCURRENTLY omitted? Migration linter was not configured for raw SQL files.
5. Why was it not caught in CI? Staging database dataset size was insufficient to reproduce locking.

## 4. Preventative Action Items
- [ ] Add migration linter in CI to mandate CONCURRENT index creation (Owner: @engineer, Priority: P0).
- [ ] Increase synthetic staging dataset to 500,000 records (Owner: @engineer, Priority: P1).
```

---

## Common Mistakes & Troubleshooting

| Mistake | Why It Happens | How to Fix It |
| :--- | :--- | :--- |
| **Blaming a specific engineer in the postmortem** | Saying "Alex forgot to run the linter" instead of asking why CI allowed it. | Write blameless action items: "CI did not enforce the migration linter—add CI gate." |
| **Debugging the root cause for 2 hours while users are down** | Focusing on curiosity instead of customer impact. | **Mitigate first, investigate second**: roll back or disable the feature flag immediately, then analyze logs calmly. |
| **Writing vague action items ("Be more careful next time")** | Good intentions fade within a week. | Every action item must be a concrete engineering change with an owner and priority (e.g., "Add alert", "Add CI test"). |

---

## Study Check & Practice Exercises

### Self-Test Questions

1. **During a SEV-1 outage, what is the #1 priority before deep root-cause debugging?**
   <details>
   <summary>Reveal Answer</summary>
   Mitigate user impact and restore service (via rollback, traffic shedding, or feature-flag disablement) as fast as possible.
   </details>

2. **Why should postmortems be "blameless"?**
   <details>
   <summary>Reveal Answer</summary>
   Blaming individuals creates fear so people hide mistakes. Blameless postmortems focus on fixing the missing guardrails, tests, and tooling that allowed the human error to reach production.
   </details>

3. **In the 5 Whys example above, what was the final systemic fix?**
   <details>
   <summary>Reveal Answer</summary>
   Adding an automated migration linter in CI to require <code>CONCURRENTLY</code> and increasing staging dataset size so locks are caught before production.
   </details>

### Hands-On Mini-Exercise (10 Minutes)
Think of a time your own app, script, or project broke unexpectedly. Write a mini 4-section postmortem (Summary, Timeline, 5 Whys, and 1 concrete preventative action item).

---

## References & Next Steps

- [Google SRE Book: Postmortem Culture](https://sre.google/sre-book/postmortem-culture/)
- **Next Track**: [Track 07: Developer Aura & Soft Skills](../07-dev-aura-and-soft-skills/README.md)

---

## Contributor Challenges
- [ ] On-Call runbook and escalation flowchart.
- [ ] Alert fatigue reduction strategies and SLO definition guide.
