# Technical Writing, ADRs & RFCs

> **Difficulty**: Beginner to Intermediate  
> **Estimated Study Time**: 25 minutes  
> **Prerequisites**: None  
> **Target Outcome**: Learn how to explain complex technical ideas clearly in writing—and propose big changes using lightweight RFCs and ADRs before writing thousands of lines of code.

---

## Why This Matters (Plain-English Introduction)

As you grow as a developer, you will realize that **writing is coding for humans**. If you spend two weeks building a brand-new architecture and only show your team at the end, they might point out a fatal flaw in 5 minutes—wasting two weeks of work.

Writing a short **RFC (Request for Comments)** first lets you align with your team in a 1-page document *before* you write code. And saving an **ADR (Architecture Decision Record)** means future teammates will understand *why* you chose PostgreSQL over MongoDB two years later.

---

## Core Vocabulary (Beginner Glossary)

| Term | Plain-English Meaning |
| :--- | :--- |
| **RFC (Request for Comments)** | A short proposal document describing a problem, a proposed solution, and alternatives—shared for team feedback *before* building. |
| **ADR (Architecture Decision Record)** | A short, permanent log entry recording an important technical decision and *why* it was made. |
| **Tradeoff** | What you gain vs. what you give up (e.g., "tRPC gives instant TypeScript safety, but locks us to TypeScript clients"). |
| **Rejected Alternatives** | Other options you considered and why you didn't pick them—saves teammates from re-proposing the same idea. |

---

## Technical Architecture: RFC Decision Flow & Architectural Consensus

Engineering organizations avoid costly architectural rewrites by establishing a structured proposal, review, and decision pipeline:

```mermaid
graph TD
    IdentifyProblem[Identify Architectural Pain Point / Scaling Limit] --> DraftRFC[Author RFC Document: Problem, Invariants, Tradeoffs]
    
    DraftRFC --> PeerReviewPeriod["RFC Review Period: RFC PR Opened in docs/rfcs/"]
    
    subgraph Multi-Disciplinary Review Matrix
        PeerReviewPeriod --> SecurityReview[Security Review: Threat Modeling & Auth Boundaries]
        PeerReviewPeriod --> SREPerformance[SRE Review: Latency, DB Indexes & Failure Modes]
        PeerReviewPeriod --> FrontendBackend[Product Engineers: DX, Typings & API Ergonomics]
    end
    
    SecurityReview & SREPerformance & FrontendBackend --> ConsensusMeeting{"Consensus Reached?"}
    
    ConsensusMeeting -->|Revisions Requested| ReviseRFC[Address Comments & Update Benchmarks]
    ReviseRFC --> PeerReviewPeriod
    
    ConsensusMeeting -->|Approved| ADRCommit["Commit Architectural Decision Record (ADR): Status = ACCEPTED"]
    ADRCommit --> IncrementalRollout[Execute Phased Implementation in Production]
```

---

## What is a Request for Comments (RFC)?

An RFC details a proposed architectural change, migration, or interface design prior to implementation. It gathers peer review to surface architectural risks and edge cases before substantial engineering time is invested.

---

## Standard RFC Structure

```markdown
# RFC-042: Migration from REST to tRPC for Internal Admin Dashboard

- **Author**: @engineer-name
- **Status**: Proposed / Under Review / Approved / Rejected
- **Target Implementation Date**: Q4 2026

## 1. Problem Statement
The internal dashboard frequently encounters runtime type mismatches when backend DTOs change, resulting in broken UI views and manual type duplication.

## 2. Proposed Architecture
Migrate internal RPC endpoints to tRPC v11, sharing Zod schemas directly across monorepo package boundaries.

## 3. Tradeoffs and Rejected Alternatives
- Alternative A: GraphQL - Rejected due to resolver overhead and schema stitching complexity for a single internal client.
- Alternative B: OpenAPI Generation - Viable, but introduces a manual build step on every backend change.

## 4. Migration Plan and Rollout Phases
- Phase 1: Establish tRPC router in monorepo with 1 new feature endpoint.
- Phase 2: Migrate existing authentication & user endpoints.
- Phase 3: Deprecate legacy REST `/admin/api/*` endpoints.

## 5. Open Questions and Risks
- Impact on serverless cold-start latency under high concurrency.
```

---

## Common Mistakes & Troubleshooting

| Mistake | Why It Happens | How to Fix It |
| :--- | :--- | :--- |
| **Writing an RFC *after* you already built the whole feature** | Seeking rubber-stamp approval instead of real feedback. | Share the 1-page RFC *before* writing code so teammates can catch blind spots early. |
| **Listing only the pros of your proposal** | Trying to "sell" an idea instead of evaluating it honestly. | Always include a **Tradeoffs and Rejected Alternatives** section—it builds massive trust with reviewers. |
| **Writing a 10-page wall of prose** | No one has time to read 10 pages for a simple decision. | Keep RFCs concise (1–2 pages) with a Mermaid diagram and clear bullet points. |

---

## Study Check & Practice Exercises

### Self-Test Questions

1. **What is the main difference between an RFC and an ADR?**
   <details>
   <summary>Reveal Answer</summary>
   An RFC (Request for Comments) is a proposal open for team discussion *before* a decision is finalized. An ADR (Architecture Decision Record) is the permanent historical record of the final accepted decision.
   </details>

2. **Why is the "Rejected Alternatives" section so valuable in an RFC?**
   <details>
   <summary>Reveal Answer</summary>
   It shows reviewers you explored other options and explains *why* they fell short, preventing repeated debates months later.
   </details>

### Hands-On Mini-Exercise (15 Minutes)
Write a short 5-section mini-RFC (using the template above) proposing a real change in a personal or school project—for example, switching from SQLite to PostgreSQL or adding Zod validation to an API.

---

## References & Next Steps

- [Architecture Decision Records (ADR) GitHub Organization](https://adr.github.io/)
- **Next Guide**: [The Standard of Constructive Code Reviews](./the-art-of-code-review.md)

---

## Contributor Challenges
- [ ] Architecture Decision Record (ADR) template and comparison with RFCs.
- [ ] Technical diagram standards with Mermaid and Excalidraw.
