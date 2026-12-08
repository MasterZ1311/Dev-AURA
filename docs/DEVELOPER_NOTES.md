# Aura Developer Study Notes & Quick-Reference Hub

> A plain-English, standalone study sheet that distills the entire Aura engineering handbook (Tracks 01-07, the 7 Sovereign Learning Paths, the 8 Core Engineering Principles, and 19 Production Case Studies) into scannable mental models, commands, pitfalls, and cheat sheets.

---

## 1. How to Use These Notes

Whether you are opening a terminal for the first time or brushing up before a systems design interview, use this document as your home base:

- **Total Beginners**: Read Track 01 through Track 03 in order. Focus on the **Plain-English Summary** and **Common Pitfalls** first, then click into the linked topic guides and follow the [Beginner Onboarding Flow](./BEGINNER_ONBOARDING_FLOW.md).
- **Interview Prep**: Review the **Key Mental Model** for Tracks 03-06, the **8 Core Engineering Principles**, and the **Production Case Studies Index** so you can explain real trade-offs (like Optimistic Concurrency Control, B-Tree vs. Sequential Scans, and Double-Entry Ledgers).
- **Daily Reference**: Jump straight to the **Daily Developer Cheat Sheet** at the bottom for copy-paste Terminal, Git, Docker, SQL, and HTTP status code lookups, or open the [**Complete One-Stop Command & Concept Reference Encyclopedia**](./reference/README.md) for all 19 exhaustive A-to-Z manuals across Domains 01-07.

---

## 2. Visual System Map

The diagram below shows how the 7 foundational tracks, 8 engineering principles, 7 sovereign learning paths, and 19 production case studies connect into one unified engineering standard.

![Aura Architecture Map](./assets/visuals/aura-architecture-map.png)

---

## 3. Track-by-Track Study Notes (Tracks 01 to 07)

### Track 01: Foundations & Setup

![LSP and Terminal Pipeline](./assets/visuals/01-lsp-and-terminal-pipeline.gif)

- **Plain-English Summary**: Before writing production code, you need a fast, predictable workstation. This track teaches you how your editor talks to language servers (LSP) for autocomplete and type-checking, how to navigate files and text from the terminal without touching the mouse, and how to set up clean toolchains across macOS, Linux, and Windows WSL2.
- **Key Mental Model**: Your IDE is just a thin UI around a Language Server Protocol (LSP) process, and your shell is a programmable pipeline where small text-processing tools (`rg`, `fzf`, `bat`, `jq`) compose together via pipes (`|`).
- **Must-Know Commands & Snippets**:

```bash
# Search codebases fast with ripgrep (ignores .git and node_modules)
rg "useTaskStore" src/

# Fuzzy-find any file and preview it with bat
fzf --preview "bat --color=always --style=numbers {}"

# Check which binary your shell is actually running
which node && node -v
echo $PATH | tr ':' '\n'
```

- **Common Pitfalls**:
  - Installing multiple versions of Node or Python globally without a version manager (`nvm`, `fnm`, `pyenv`, `uv`), causing "works on my machine" errors.
  - Developing inside the Windows filesystem (`/mnt/c/...`) from WSL2 instead of the Linux home directory (`~/projects/...`), which makes file I/O and `git status` dramatically slower.
- **Topic Guides**:
  - [Track 01 Overview](./01-foundations-and-setup/README.md)
  - [IDE & Editor Mastery: VS Code, Cursor, and Typography](./01-foundations-and-setup/ide-and-editor-mastery.md)
  - [Terminal & Shell Configuration: Starship, Zsh, and Modern CLI Utilities](./01-foundations-and-setup/terminal-and-shell-alchemy.md)
  - [Operating System & Toolchain Setup: macOS, Linux, and Windows WSL2](./01-foundations-and-setup/os-and-toolchain-setup.md)

---

### Track 02: Git & GitHub Craft

![Git Rebase vs Merge](./assets/visuals/02-git-rebase-vs-merge.gif)

- **Plain-English Summary**: Git is not just a backup folder; it is a verifiable ledger of why your code changed. This track covers clean branching workflows, writing Conventional Commits, squashing messy work-in-progress commits with interactive rebase, opening focused Pull Requests with `gh`, and cryptographically signing commits so teammates know they came from you.
- **Key Mental Model**: A branch is just a movable pointer to a commit. `git merge` ties two timelines together with a merge bubble; `git rebase` replays your local commits cleanly on top of the latest `main` so history reads like a straight line.
- **Must-Know Commands & Snippets**:

```bash
# Sync your feature branch cleanly on top of main
git fetch origin
git rebase origin/main

# Clean up the last 3 messy commits into a single atomic commit
git rebase -i HEAD~3

# Create a PR from the terminal using GitHub CLI
gh pr create --title "feat(auth): add token rotation" --body "Implements refresh token rotation."

# Verify commit signatures in history
git log --show-signature -n 5
```

- **Common Pitfalls**:
  - Running `git rebase` on a shared branch that other teammates have already pulled, rewriting their history. Only rebase your own unmerged feature branches.
  - Committing `.env` secrets or API keys—even if you delete them in the next commit, they remain in Git history forever unless scrubbed.
- **Topic Guides**:
  - [Track 02 Overview](./02-git-and-github-craft/README.md)
  - [Git Workflows & Branching Strategies](./02-git-and-github-craft/git-workflow-and-branching.md)
  - [Conventional Commits & History Management via Interactive Rebase](./02-git-and-github-craft/conventional-commits-and-history.md)
  - [Pull Request Etiquette & GitHub CLI (`gh`) Workflows](./02-git-and-github-craft/pr-etiquette-and-code-reviews.md)
  - [Git Security, SSH Keys, and Cryptographic Commit Signing](./02-git-and-github-craft/git-security-and-gpg.md)

---

### Track 03: Code Craft & Architecture

![TDD Red-Green-Refactor Cycle](./assets/visuals/03-tdd-red-green-refactor.gif)

- **Plain-English Summary**: Working code is only half the job; maintainable code is what survives six months later. This track teaches how to structure modules with SOLID principles, write tests first using the Red-Green-Refactor loop, apply practical design patterns (Strategy, Repository, Middleware), and enforce runtime type contracts at system boundaries.
- **Key Mental Model**: TypeScript types disappear at runtime. Validate untrusted external data (API bodies, env vars, CSV rows) at the edge using a schema library (`zod` or `pydantic`), then pass trusted, strongly typed objects into your pure business logic.
- **Must-Know Commands & Snippets**:

```typescript
import { z } from "zod";

// Define the runtime contract at the boundary
const CreateOrderSchema = z.object({
  userId: z.string().uuid(),
  amountCents: z.number().int().positive(),
});

type CreateOrderInput = z.infer<typeof CreateOrderSchema>;

export function parseOrder(raw: unknown): CreateOrderInput {
  return CreateOrderSchema.parse(raw); // Fails fast if invalid
}
```

- **Common Pitfalls**:
  - Writing too many slow end-to-end (E2E) browser tests and zero fast unit tests, leading to a brittle, inverted testing pyramid.
  - Using `as MyType` type assertions in TypeScript on JSON responses—this silences the compiler without actually checking the data at runtime.
- **Topic Guides**:
  - [Track 03 Overview](./03-code-craft-and-architecture/README.md)
  - [Clean Code & SOLID Principles in Practice](./03-code-craft-and-architecture/clean-code-and-solid.md)
  - [The Testing Pyramid & Test-Driven Development (TDD)](./03-code-craft-and-architecture/testing-pyramid-and-tdd.md)
  - [Production Design Patterns (Strategy, Repository, Middleware)](./03-code-craft-and-architecture/design-patterns-in-practice.md)
  - [Type Safety, Runtime Schema Validation, and API Contracts](./03-code-craft-and-architecture/type-safety-and-contracts.md)

---

### Track 04: Fullstack & API Engineering

![B-Tree Index vs Sequential Scan](./assets/visuals/04-btree-index-vs-seqscan.gif)

- **Plain-English Summary**: Fullstack systems fail when APIs return inconsistent errors, databases scan millions of rows because of missing indexes, or auth tokens are stored insecurely. This track covers predictable REST/RPC API design, frontend rendering performance, SQL query tuning with `EXPLAIN ANALYZE`, and OAuth2/JWT session security.
- **Key Mental Model**: A database without an index reads every single row on disk (Sequential Scan, `O(N)`). A B-Tree index lets the database jump straight to the matching rows (`O(log N)`). Always measure with `EXPLAIN ANALYZE` before guessing.
- **Must-Know Commands & Snippets**:

```sql
-- Inspect whether Postgres is doing a Seq Scan or Index Scan
EXPLAIN ANALYZE
SELECT id, email, created_at
FROM users
WHERE organization_id = 'org_123'
ORDER BY created_at DESC
LIMIT 20;

-- Create a composite index matching the WHERE + ORDER BY columns
CREATE INDEX CONCURRENTLY idx_users_org_created
ON users (organization_id, created_at DESC);
```

- **Common Pitfalls**:
  - Storing long-lived JWTs in `localStorage` where any XSS script can steal them, instead of `HttpOnly; Secure; SameSite=Lax` cookies.
  - Using `OFFSET 10000` for pagination on large tables; use cursor-based (keyset) pagination instead.
- **Topic Guides**:
  - [Track 04 Overview](./04-fullstack-and-api-engineering/README.md)
  - [Production API Design Standards & Error Envelopes](./04-fullstack-and-api-engineering/backend-and-api-design.md)
  - [Frontend Performance & State Architecture](./04-fullstack-and-api-engineering/frontend-performance-and-state.md)
  - [Database Indexing, Query Optimization, and EXPLAIN ANALYZE](./04-fullstack-and-api-engineering/database-mastery-and-indexing.md)
  - [Authentication Architecture, OAuth2, and Token Rotation](./04-fullstack-and-api-engineering/auth-and-session-management.md)

---

### Track 05: DevOps, CI/CD & Cloud

![Canary and Blue-Green Deployments](./assets/visuals/05-canary-bluegreen-deploy.gif)

- **Plain-English Summary**: Shipping code should be boring and repeatable. This track shows you how to shrink Docker images using multi-stage builds, automate linting and testing in GitHub Actions, define cloud infrastructure as versioned code (Terraform/OpenTofu), and deploy updates with zero downtime using Blue-Green and Canary strategies.
- **Key Mental Model**: Treat servers like cattle, not pets. Never SSH into a production box to edit a config file by hand—declare the desired state in Infrastructure as Code (IaC) and let your CI/CD pipeline roll out immutable containers.
- **Must-Know Commands & Snippets**:

```dockerfile
# Multi-stage Dockerfile: build in full SDK, run in minimal runtime
FROM node:20-alpine AS builder
WORKDIR /app
COPY package*.json ./
RUN npm ci
COPY . .
RUN npm run build

FROM node:20-alpine AS runner
WORKDIR /app
ENV NODE_ENV=production
COPY --from=builder /app/dist ./dist
COPY --from=builder /app/package*.json ./
RUN npm ci --omit=dev
USER node
CMD ["node", "dist/index.js"]
```

- **Common Pitfalls**:
  - Running containers as `root` or baking `.env` secrets into Docker image layers where anyone with image access can extract them.
  - Pushing unpinned base images (`FROM node:latest`) that silently break builds months later.
- **Topic Guides**:
  - [Track 05 Overview](./05-devops-cicd-and-cloud/README.md)
  - [Docker & Multi-Stage Production Containerization](./05-devops-cicd-and-cloud/docker-and-containerization.md)
  - [Production CI/CD Pipelines with GitHub Actions](./05-devops-cicd-and-cloud/cicd-pipelines-and-automation.md)
  - [Infrastructure as Code with Terraform and OpenTofu](./05-devops-cicd-and-cloud/infrastructure-as-code.md)
  - [Zero-Downtime Deployment Strategies (Blue-Green, Canary)](./05-devops-cicd-and-cloud/zero-downtime-deployments.md)

---

### Track 06: Observability, Security & Reliability

![OpenTelemetry Distributed Trace](./assets/visuals/06-observability-otel-trace.gif)

- **Plain-English Summary**: Once your app is live, you need to see inside it, defend it, and recover calmly when things break. This track covers OWASP security defenses, the three pillars of observability (structured logs, metrics, and OpenTelemetry traces), memory/CPU profiling, and running blameless postmortems.
- **Key Mental Model**: Logs tell you *what* happened at a specific line, metrics tell you *how much* or *how fast* over time, and distributed traces (`trace_id` propagated across services) tell you *where* time was spent across a single request.
- **Must-Know Commands & Snippets**:

```typescript
// Structured JSON logging with correlation ID (never console.log plain strings in prod)
logger.info({
  event: "payment_processed",
  traceId: req.headers["x-trace-id"],
  orderId: order.id,
  durationMs: elapsed,
});
```

- **Common Pitfalls**:
  - Logging sensitive PII, passwords, or authorization headers into log aggregators.
  - Blaming an individual engineer during an outage instead of fixing the missing guardrail, automated check, or runbook that allowed the failure.
- **Topic Guides**:
  - [Track 06 Overview](./06-observability-security-reliability/README.md)
  - [Application Hardening & OWASP Security Playbook](./06-observability-security-reliability/security-and-owasp-playbook.md)
  - [Observability: Structured Logging, Metrics, and OpenTelemetry](./06-observability-security-reliability/observability-metrics-tracing.md)
  - [Incident Management & Blameless Postmortems](./06-observability-security-reliability/incident-response-and-postmortems.md)
  - [Performance Profiling & Memory Leak Diagnostics](./06-observability-security-reliability/performance-profiling.md)

---

### Track 07: Dev Aura & Soft Skills

![RFC and Code Review Flow](./assets/visuals/07-rfc-and-code-review-flow.gif)

- **Plain-English Summary**: Senior engineers multiply the output of everyone around them. This track teaches how to write clear technical RFCs and Architecture Decision Records (ADRs) before coding, give kind and actionable code reviews, contribute effectively to open-source repositories, and protect deep focus for long-term career velocity.
- **Key Mental Model**: Writing a 1-page RFC before writing 1,000 lines of code is the cheapest way to catch architectural mistakes—because changing a paragraph takes 2 minutes, while rewriting a coupled subsystem takes 2 weeks.
- **Must-Know Commands & Snippets**:

```markdown
# Code Review Comment Pattern: Label + Reason + Suggestion
[nit] Consider extracting this date formatting into `formatIsoDate()` so it is reused across the invoice and receipt views.
[blocking] This SQL query interpolates `userInput` directly; please switch to a parameterized query to prevent SQL injection.
```

- **Common Pitfalls**:
  - Leaving vague review comments like "This is bad" or "Fix this" without explaining the underlying risk or offering a concrete alternative.
  - Skipping ADRs, leaving future teammates wondering *why* a seemingly strange technical choice was made.
- **Topic Guides**:
  - [Track 07 Overview](./07-dev-aura-and-soft-skills/README.md)
  - [Technical Writing, Architecture Decision Records, and RFCs](./07-dev-aura-and-soft-skills/technical-writing-and-rfcs.md)
  - [The Standard of Constructive Code Reviews](./07-dev-aura-and-soft-skills/the-art-of-code-review.md)
  - [Open Source Citizenship & Collaboration Etiquette](./07-dev-aura-and-soft-skills/open-source-citizenship.md)
  - [Engineering Career Velocity, Flow State, and Presence](./07-dev-aura-and-soft-skills/career-progression-and-mindset.md)

---

## 4. The 7 Sovereign Learning Paths (Quick Study Summary)

While Tracks 01-07 teach universal software engineering craft, the [Sovereign Developer Learning Path](./learning-paths/README.md) takes you through 7 specialized builder stages to construct resilient, local-first, high-agency systems:

| Stage | Focus Area | Key Technologies & Concepts | Direct Link |
| :--- | :--- | :--- | :--- |
| **Stage 1** | **Foundations to Local-First Systems** | Zsh, SQLite/SQLCipher, Tauri 2.0, Rust FFI, virtualized 60 FPS DOM lists | [Stage 1 Guide](./learning-paths/01-foundations-to-local-first/README.md) |
| **Stage 2** | **Cryptographic Fortress & Zero-Trust** | Argon2id, AES-256-GCM, air-gapped Android Keystore, WebRTC & Double Ratchet | [Stage 2 Guide](./learning-paths/02-cryptographic-fortress-and-zero-trust/README.md) |
| **Stage 3** | **High-Performance Compute & WASM** | Web Workers, zero-copy transferable `ArrayBuffer`, client-side `pdf-lib` & WASM | [Stage 3 Guide](./learning-paths/03-high-performance-compute-and-wasm/README.md) |
| **Stage 4** | **Real-Time Engines & Physical Systems** | 10-PC LAN station state machines, Berger Round-Robin, 25-team CSV scoring | [Stage 4 Guide](./learning-paths/04-realtime-engines-and-physical-systems/README.md) |
| **Stage 5** | **Sovereign AI & Multi-Agent Swarms** | Local PyTorch (Apple MPS / CUDA), Model Context Protocol (MCP), event buses | [Stage 5 Guide](./learning-paths/05-sovereign-ai-and-multi-agent-swarms/README.md) |
| **Stage 6** | **Distributed Commerce & 3D Shaders** | Optimistic Concurrency Control, double-entry integer ledgers, 60 FPS GLSL shaders | [Stage 6 Guide](./learning-paths/06-distributed-commerce-and-creative-engineering/README.md) |
| **Stage 7** | **P2P Networks, Mesh & Edge RF Sensing** | BitTorrent Bencoding & Kademlia DHT, store-and-forward mesh, Wi-Fi CSI, local RAG | [Stage 7 Guide](./learning-paths/07-p2p-mesh-and-edge-rf-sensing/README.md) |

---

## 5. The 8 Core Engineering Principles (Cheat Sheet)

Distilled from our production portfolio in the [Engineering Principles Hub](./engineering-principles/README.md):

| # | Principle | One-Line Rule of Thumb | Guide |
| :--- | :--- | :--- | :--- |
| **01** | **Sovereign & Local-First Computing** | Own your data locally first; treat cloud sync as an optional enhancement, not a hard dependency. | [Principle 01](./engineering-principles/01-sovereign-and-local-first-computing/README.md) |
| **02** | **Privacy by Design & Zero-Trust** | Use memory-hard KDFs (Argon2id), authenticated encryption (AES-GCM), and manifest air-gaps instead of trust. | [Principle 02](./engineering-principles/02-privacy-by-design-and-zero-trust-cryptography/README.md) |
| **03** | **Invariant-Driven State Machines** | Model real-world physical and business constraints as explicit state transitions so illegal states cannot exist. | [Principle 03](./engineering-principles/03-invariant-driven-state-machines/README.md) |
| **04** | **Client-Side Heavy Compute & WASM** | Offload heavy parsing and binary transforms to Web Workers and WASM so the UI thread stays at 60 FPS. | [Principle 04](./engineering-principles/04-client-side-heavy-compute-and-wasm/README.md) |
| **05** | **Autonomous Multi-Agent Choreography** | Decouple agents with typed MCP tool contracts and asynchronous event streams rather than brittle monolith prompts. | [Principle 05](./engineering-principles/05-autonomous-multi-agent-choreography/README.md) |
| **06** | **Clinical & Ethical Data Governance** | Compute sensitive risk scores locally in memory and use non-extractive OAuth verification without hoarding PII. | [Principle 06](./engineering-principles/06-clinical-and-ethical-data-governance/README.md) |
| **07** | **Sensory Ergonomics & Spatial Design** | Clamp Retina DPR, dispose GPU buffers, and use subtle harmonic audio biofeedback for calm, responsive interfaces. | [Principle 07](./engineering-principles/07-sensory-ergonomics-and-spatial-design/README.md) |
| **08** | **Living Documentation & SSoT** | Write specifications and invariant tests upfront so documentation and code never drift out of sync. | [Principle 08](./engineering-principles/08-living-documentation-and-ssot/README.md) |

---

## 6. Production Case Studies Index

Every system in the [Project Case Studies Hub](./project-case-studies/README.md) demonstrates how these principles work in real production code:

| System | Domain | What You Learn From This System | Case Study |
| :--- | :--- | :--- | :--- |
| **CodexOS** | Native Desktop | Replacing Electron with Tauri 2.0 and spawning low-latency Rust PTY terminals. | [CodexOS](./project-case-studies/native-desktop-and-systems/codexos-developer-os.md) |
| **Aura 3.0** | Native Desktop | Local-first Zustand state persistence paired with Tone.js acoustic feedback. | [Aura 3.0](./project-case-studies/native-desktop-and-systems/aura-3-mindful-productivity.md) |
| **Kryptyx** | Cryptography | Building a zero-network Android password vault with Argon2id, Keystore, and ML-KEM-768. | [Kryptyx](./project-case-studies/cryptography-and-zero-knowledge/kryptyx-password-fortress.md) |
| **Ghost Messenger (Calypso)** | Cryptography | P2P WebRTC DataChannels, Signal Double Ratchet forward secrecy, and BIP-39 identities. | [Calypso](./project-case-studies/cryptography-and-zero-knowledge/calypso-ghost-messenger.md) |
| **ErgonPDF** | Client WASM | In-browser binary PDF editing with `pdf-lib`, Web Workers, and clean Blob URL disposal. | [ErgonPDF](./project-case-studies/client-side-wasm-compute/ergonpdf-document-workspace.md) |
| **Rheo / VoiceBox** | Sovereign AI | Local zero-shot speech synthesis using PyTorch dynamic MPS/CUDA device dispatch. | [Rheo](./project-case-studies/sovereign-ai-and-neural-speech/rheo-neural-speech-engine.md) |
| **Skills Bot** | Sovereign AI | Standardized Model Context Protocol (MCP) tool manifests and sandboxed agent execution. | [Skills Bot](./project-case-studies/sovereign-ai-and-neural-speech/skills-bot-agent-ecosystem.md) |
| **Frameworkless Local RAG** | Sovereign AI | 384-dimensional dense embeddings, pure cosine similarity dot products, and local Ollama. | [Local RAG](./project-case-studies/sovereign-ai-and-neural-speech/frameworkless-local-rag.md) |
| **RuView (WiFi DensePose)** | Edge RF Sensing | ESP32-S3 OFDM subcarrier phase unwrapping and bandpass filtering for non-optical sensing. | [RuView](./project-case-studies/edge-sensing-and-radio-physics/ruview-wifi-densepose.md) |
| **NuTorrent** | P2P & Mesh | Pure Kotlin Multiplatform BitTorrent v1 wire engine, Bencoding, and Kademlia DHT XOR routing. | [NuTorrent](./project-case-studies/peer-to-peer-and-mesh-protocols/nutorrent-bittorrent-engine.md) |
| **NOVA** | P2P & Mesh | Offline mDNS discovery, 1 MiB streaming chunk pipelines, and ephemeral ECDH + SAS pairing. | [NOVA](./project-case-studies/peer-to-peer-and-mesh-protocols/nova-offline-mesh-sharing.md) |
| **MeshLink** | P2P & Mesh | Delay-tolerant store-and-forward epidemic sync handshakes for zero-infrastructure networks. | [MeshLink](./project-case-studies/peer-to-peer-and-mesh-protocols/meshlink-epidemic-routing.md) |
| **Valorant Tourney Ops** | Realtime Ops | Berger Round-Robin scheduling and 10-PC physical hardware station state machines. | [Valorant Ops](./project-case-studies/realtime-operations-and-esports/valorant-tournament-operations.md) |
| **BGMI TCC** | Realtime Ops | 25-team multi-lobby Battle Royale scoring matrices and streaming CSV ingestion. | [BGMI TCC](./project-case-studies/realtime-operations-and-esports/bgmi-tournament-control-center.md) |
| **Parkly** | Marketplaces | Optimistic Concurrency Control (OCC) with version counters to prevent double-booking. | [Parkly](./project-case-studies/distributed-commerce-and-marketplaces/parkly-smart-parking-marketplace.md) |
| **COUNT / FinTrack** | Marketplaces | Immutable double-entry ledger invariants, integer cents math, and property-based tests. | [COUNT](./project-case-studies/distributed-commerce-and-marketplaces/count-and-transaction-ledgers.md) |
| **PinkPulse** | Clinical & Ethics | Client-side Gail Model oncology risk calculation with zero server PII persistence. | [PinkPulse](./project-case-studies/clinical-health-and-verification/pinkpulse-oncology-platform.md) |
| **SDA Matrimony Site** | Clinical & Ethics | Non-extractive DigiLocker OAuth2 identity verification without storing raw documents. | [SDA DigiLocker](./project-case-studies/clinical-health-and-verification/sda-matrimony-digilocker.md) |
| **ZEUS / Zeus Web** | 3D Web & Shaders | Custom GLSL vertex/fragment wave shaders, DPR clamping, and GPU resource cleanup at 60 FPS. | [ZEUS](./project-case-studies/creative-engineering-and-3d-web/zeus-interactive-3d-shaders.md) |

---

## 7. Daily Developer Cheat Sheet

> Need deeper flag-by-flag explanations? Open the [**Complete One-Stop Command & Concept Reference Encyclopedia**](./reference/README.md) (19 exhaustive manuals covering Shell, Git, TypeScript, SQL, Docker, Kubernetes, Terraform, OWASP, OpenTelemetry, PromQL, and RFCs).

### Terminal & Shell

```bash
# Find files by name (fd) or text content (rg)
fd "\.ts$" src/
rg -n "TODO|FIXME" src/

# Inspect listening ports and kill a stuck process
lsof -i :3000
kill -9 <PID>

# Format JSON responses from curl
curl -s https://api.example.com/health | jq .
```

### Git Quick Reference

```bash
# Undo last commit while keeping changes staged
git reset --soft HEAD~1

# Save uncommitted work temporarily and restore it later
git stash push -m "wip: auth refactor"
git stash pop

# Find the exact commit that introduced a bug
git bisect start
git bisect bad HEAD
git bisect good v1.0.0
```

### Docker Quick Reference

```bash
# Build and run a container locally
docker build -t my-app:dev .
docker run --rm -p 8080:8080 --env-file .env my-app:dev

# Open a shell inside a running container and tail logs
docker exec -it <container_id> sh
docker logs -f --tail 100 <container_id>

# Clean up unused images, stopped containers, and build cache
docker system prune -af
```

### SQL Quick Reference

```sql
-- Check table row counts and index usage
SELECT relname, n_live_tup FROM pg_stat_user_tables ORDER BY n_live_tup DESC;

-- Safe transactional update pattern
BEGIN;
UPDATE accounts SET balance_cents = balance_cents - 500 WHERE id = 1 AND version = 4;
-- Verify 1 row affected before committing
COMMIT;
```

### HTTP Status Codes

| Code | Meaning | When to Use |
| :--- | :--- | :--- |
| **200 OK** | Request succeeded | Standard `GET`, `PUT`, or `PATCH` with response body |
| **201 Created** | Resource created | `POST` that creates a new record (include `Location` header) |
| **204 No Content** | Succeeded, empty body | `DELETE` or `PUT` where no body is needed |
| **400 Bad Request** | Validation failed | Malformed JSON or failed Zod/Pydantic schema check |
| **401 Unauthorized** | Not authenticated | Missing, expired, or invalid token/session |
| **403 Forbidden** | Not authorized | Authenticated user lacks permission for this resource |
| **404 Not Found** | Missing resource | ID does not exist (or hidden for security) |
| **409 Conflict** | State conflict | Optimistic Concurrency version mismatch or duplicate key |
| **429 Too Many Requests** | Rate limited | Client exceeded quota (include `Retry-After` header) |
| **500 Internal Server Error** | Unhandled server bug | Unexpected crash; log `trace_id` and never leak stack traces |
