# RFCs, ADRs, Code Review, Open-Source Workflow, and Career Rubric Reference

> **Track 07 Reference Manual** — A complete, actionable guide to technical writing (RFCs & ADRs with worked examples), constructive code reviews, the open-source fork-and-sync Git workflow, and the L0-to-L5 engineering progression rubric.

---

## Table of Contents

1. [RFC vs. ADR: When to Write Which](#1-rfc-vs-adr-when-to-write-which)
2. [Full RFC Template (with Real Example)](#2-full-rfc-template-with-real-example)
3. [Full ADR Template (with Real Example)](#3-full-adr-template-with-real-example)
4. [Constructive Code Review Taxonomy & PR Author Checklist](#4-constructive-code-review-taxonomy--pr-author-checklist)
5. [Open-Source Fork-and-Sync Git Workflow](#5-open-source-fork-and-sync-git-workflow)
6. [Engineering Career Rubric (L0 to L5)](#6-engineering-career-rubric-l0-to-l5)
7. [Related Aura Guides](#7-related-aura-guides)

---

## 1. RFC vs. ADR: When to Write Which

| Document | Purpose | Timing | Length | Lifecycle |
| :--- | :--- | :--- | :--- | :--- |
| **RFC (Request for Comments)** | Propose a significant architecture change, cross-team API, or new system and gather feedback **before** building. | Before implementation starts | 1-5 pages | `Draft` -> `In Review` -> `Approved` / `Rejected` |
| **ADR (Architecture Decision Record)** | Record a single concrete technical choice, its context, alternatives considered, and trade-offs **permanently** in the repo (`docs/adr/`). | During or right after decision is made | 0.5-1 page | `Proposed` -> `Accepted` -> `Deprecated` / `Superseded by ADR-XXXX` |

---

## 2. Full RFC Template (with Real Example)

Save RFCs in `docs/rfcs/NNNN-short-title.md`. Always state the problem *before* pitching the solution, and always include alternatives and a rollback plan.

```markdown
# RFC-0014: Introduce Idempotency Keys for Payment Endpoints

- **Author**: Priya Sharma
- **Status**: Approved
- **Reviewers**: @backend-platform, @payments-team
- **Created**: 2026-11-10

## 1. Problem Statement
Mobile clients on flaky 3G/4G networks frequently retry `POST /api/v1/charges`
when they receive a network timeout, even though the server already processed
the first request. This has caused 14 duplicate customer charges in the last
30 days.

## 2. Goals & Non-Goals
- **Goals**:
  - Guarantee at-most-once charge execution for identical retried requests within 24 hours.
  - Return the exact original HTTP status and JSON body on duplicate retries.
- **Non-Goals**:
  - Cross-endpoint deduplication (keys are scoped per user + route + key).

## 3. Proposed Design
1. Clients send an `Idempotency-Key: <uuid-v4>` header on `POST /api/v1/charges`.
2. Middleware checks `idempotency_keys(user_id, route, key)` in PostgreSQL inside
   a transaction:
   - **New key**: Insert row with `status = 'IN_PROGRESS'` and `request_hash`.
   - **Existing key (`IN_PROGRESS`)**: Return `409 Conflict` (`Retry-After: 2`).
   - **Existing key (`COMPLETED`)**: Verify `request_hash` matches; if it differs,
     return `422 Unprocessable Entity`. Otherwise return the cached response.
3. A daily cron deletes rows older than 24 hours.

## 4. Alternatives Considered
- **Redis-only store**: Faster, but Redis eviction or failover could lose keys
  and allow duplicate charges. Rejected in favor of PostgreSQL ACID guarantees.

## 5. Security, Performance & Rollback Plan
- **Security**: Keys are scoped to `req.user.id` so users cannot probe others' keys.
- **Rollback**: Feature flag `ENABLE_IDEMPOTENCY_MIDDLEWARE=false` disables the
  middleware immediately without schema rollback.
```

---

## 3. Full ADR Template (with Real Example)

Save ADRs in `docs/adr/NNNN-short-title.md`. Never delete an accepted ADR—if you change your mind later, write a new ADR and mark the old one `Superseded by ADR-NNNN`.

```markdown
# ADR-0007: Use Argon2id for Password Hashing Instead of bcrypt

- **Date**: 2026-10-18
- **Status**: Accepted
- **Deciders**: Security & Auth Working Group

## Context
We are building a new authentication service in Node.js/TypeScript. Passwords
must be resistant to both GPU cracking and custom ASICs, and we want no
72-byte password truncation limit (a known bcrypt limitation).

## Decision
We will use **Argon2id** (via `argon2` npm package) with minimum parameters:
- Memory cost (`m`): 65536 KiB (64 MiB)
- Time cost (`t`): 3 iterations
- Parallelism (`p`): 4 lanes

## Alternatives Considered
1. **bcrypt**: Battle-tested, but caps passwords at 72 bytes and is less
   resistant to FPGA/ASIC attacks than memory-hard Argon2id.
2. **scrypt**: Memory-hard, but Argon2id is the Password Hashing Competition
   winner and OWASP's top recommendation.

## Consequences
- **Positive**: Strong resistance to GPU/ASIC brute-force; no silent password truncation.
- **Negative**: Each login/signup consumes 64 MiB of RAM for ~40-80ms, so we must
  rate-limit `/login` and size auth worker memory accordingly.
```

---

## 4. Constructive Code Review Taxonomy & PR Author Checklist

### Comment Prefixes (Conventional Comments)

Prefixing review comments removes ambiguity about whether a comment is a hard requirement or a minor suggestion:

| Prefix | Meaning | Blocks Merge? | Example |
| :--- | :--- | :--- | :--- |
| **`[Blocking]`** | Correctness bug, security flaw, data loss risk, or missing test for critical path. | **Yes** | `[Blocking] This SQL query interpolates req.params.id directly. Please use a parameterized query ($1).` |
| **`[Question]`** | Seeking clarity on intent or edge-case behavior. | Only if it uncovers a bug | `[Question] What happens here if the webhook fires twice before the DB commits?` |
| **`[Suggestion]`** | Concrete alternative implementation that improves readability or performance. | Usually No | `[Suggestion] We can replace this nested loop with a Map lookup to drop from O(n^2) to O(n).` |
| **`[Nit]`** | Tiny style, naming, or formatting preference. Author is free to ignore or defer. | **No** | `[Nit] Rename tempVal to elapsedMs for clarity.` |
| **`[Praise]`** | Highlighting great tests, clean abstractions, or thoughtful error handling. | **No** | `[Praise] Great job adding the property-based test for negative balances!` |

**Bad vs. Good Review Comment**:
- **Bad**: `"Why did you write it like this? This is messy."` (Attacks the person, gives no actionable path.)
- **Good**: `"[Suggestion] Extracting the retry logic into a helper function here would make the happy path easier to scan and let us unit-test backoff timing directly."` (Focuses on the code, explains *why*, and proposes a solution.)

### PR Author Checklist (Before Requesting Review)

- [ ] **Small & Atomic**: PR focuses on one logical change (ideally `< 400` lines changed).
- [ ] **Self-Reviewed**: You read your own diff line-by-line on GitHub and removed debug logs, unused imports, and commented-out code.
- [ ] **Tests & Checks Pass**: Unit/integration tests, linter, and typechecker pass locally.
- [ ] **Context Provided**: PR description explains *What*, *Why*, *How to Test*, and includes screenshots/recordings for UI changes or `curl` output for API changes.

---

## 5. Open-Source Fork-and-Sync Git Workflow

When contributing to an open-source repository where you do not have direct write access, you work with **two remotes**:
- `origin` -> Your personal fork on GitHub (`github.com/your-username/Aura`).
- `upstream` -> The original maintainer repository (`github.com/MasterZ1311/Aura`).

### Step-by-Step Fork-and-Sync Commands

#### 1. Fork and Clone

- **What it does**: Creates your own copy on GitHub and clones it locally, then links the original repo as `upstream`.
- **Commands**:

```bash
# Option A: Using GitHub CLI (automatically forks, clones, and sets upstream!)
gh repo fork MasterZ1311/Aura --clone

# Option B: Manual Git setup after clicking "Fork" on GitHub
git clone https://github.com/<your-username>/Aura.git
cd Aura
git remote add upstream https://github.com/MasterZ1311/Aura.git

# Verify both remotes are configured
git remote -v
```

#### 2. Create a Dedicated Feature Branch (Never Work on `main`)

- **What it does**: Keeps your `main` branch as an exact mirror of `upstream/main` so you never get tangled merge conflicts between multiple PRs.

```bash
git checkout main
git fetch upstream
git rebase upstream/main
git checkout -b docs/add-redis-guide
```

#### 3. Sync Your Feature Branch with Upstream Changes

- **What it does**: Downloads the latest commits from `upstream` and replays your local branch commits cleanly on top of `upstream/main`.
- **Syntax & Useful Flags**:
  - `git fetch upstream` — Downloads upstream commits without modifying your working tree.
  - `git rebase upstream/main` — Moves your branch's base commit to the tip of `upstream/main`.
  - `git push --force-with-lease origin <branch>` — Updates your PR branch safely after rebasing.

```bash
# 1. Fetch latest commits from the original repo
git fetch upstream

# 2. Replay your feature branch commits on top of upstream/main
git rebase upstream/main

# 3. Update your fork's branch safely (only if you already pushed this branch)
git push --force-with-lease origin docs/add-redis-guide
```

> **Safety Warning**: Never use bare `git push --force`—it blindly overwrites remote commits even if a collaborator pushed new work to the same branch. Always use `--force-with-lease`, which aborts if the remote branch changed unexpectedly. Also, **never rebase a shared branch** that other engineers have pulled.

#### 4. Sync Your `main` Branch with One Command (`gh repo sync`)

```bash
# Fast-forward your GitHub fork's main branch and local main to match upstream
gh repo sync <your-username>/Aura -b main
git checkout main && git pull origin main
```

---

## 6. Engineering Career Rubric (L0 to L5)

| Level | Title / Archetype | Technical Depth | Execution & Autonomy | Communication & Craft | Scope of Impact |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **L0** | **Foundations** | Learning language syntax, terminal basics, Git fundamentals. | Completes well-defined starter tasks with close guidance. | Asks clear questions with error logs; writes basic commit messages. | Individual tasks |
| **L1** | **Implementation** | Builds standard CRUD features, unit tests, and typed APIs. | Delivers small features end-to-end with PR review feedback. | Writes clear PR descriptions and responds constructively to reviews. | Single feature / ticket |
| **L2** | **Fluency** | Fluent in Git rebase, debugging, SQL indexing, and design patterns. | Independently ships multi-file features with edge-case tests. | Gives helpful `[Nit]`/`[Suggestion]` reviews; documents modules clearly. | Component / service |
| **L3** | **Production Engineer** | Masters CI/CD, Docker, observability, security, and profiling. | Owns production reliability, on-call triage, and zero-downtime deploys. | Writes crisp ADRs and blameless postmortems; mentors L0-L1 engineers. | Entire service / team |
| **L4** | **Architect / Staff** | Designs distributed systems, data models, and cross-service contracts. | Leads ambiguous, multi-quarter initiatives from RFC to production. | Authors high-leverage RFCs; resolves cross-team architectural trade-offs. | Multi-team / org |
| **L5** | **Principal Craft** | Deep systems mastery across security, performance, and business domain. | Unblocks organization-wide bottlenecks; sets technical strategy. | Force multiplier through standards, tooling, and technical leadership. | Company / ecosystem |

---

## 7. Related Aura Guides

- [Technical Writing, Architecture Decision Records, and RFCs](../../07-dev-aura-and-soft-skills/technical-writing-and-rfcs.md)
- [The Standard of Constructive Code Reviews](../../07-dev-aura-and-soft-skills/the-art-of-code-review.md)
- [Open Source Citizenship & Collaboration Etiquette](../../07-dev-aura-and-soft-skills/open-source-citizenship.md)
- [Engineering Career Velocity, Flow State, and Presence](../../07-dev-aura-and-soft-skills/career-progression-and-mindset.md)
