# Aura Complete One-Stop Command & Concept Reference Encyclopedia

> **Zero-Skipped-Topic Reference Manuals** — 19 exhaustive, beginner-friendly manuals organized across 7 engineering domains. Every command, flag, SQL clause, HTTP status, cryptographic primitive, and workflow is explained in plain English with syntax, real-world examples, and safety warnings.

---

## Quick Finder: "I Want to Look Up..."

| I want to look up... | Go straight to... |
| :--- | :--- |
| `ls`, `grep`, `find`, `chmod`, `chown`, `tar`, `ssh`, `scp`, `curl`, `systemd` | [Linux & POSIX Commands](./01-shell-and-os-commands/linux-posix-commands.md) |
| `rg`, `fd`, `fzf`, `bat`, `eza`, `jq`, `yq`, `tmux`, `zsh` | [Modern CLI & Zsh Power Tools](./01-shell-and-os-commands/modern-cli-and-zsh-power-tools.md) |
| `mise`, `nvm`, `pyenv`, `uv`, `npm`, `pnpm`, `brew`, `apt`, `cargo` | [Package Managers & `mise`](./01-shell-and-os-commands/package-managers-and-mise.md) |
| `git rebase`, `git bisect`, `git reflog`, `git worktree`, `git reset`, `git cherry-pick` | [Git All Commands A-to-Z](./02-git-and-github-complete/git-all-commands-a-to-z.md) |
| `gh pr`, `gh issue`, `gh run`, `gh workflow`, `gh release`, `gh api` | [GitHub CLI (`gh`) Complete Reference](./02-git-and-github-complete/github-cli-gh-complete.md) |
| `SOLID`, Strategy, Repository, Middleware, Hexagonal Architecture | [Design Patterns & SOLID Complete](./03-architecture-testing-and-types/design-patterns-and-solid-complete.md) |
| `vitest`, `jest`, `pytest`, `playwright`, TDD Red-Green-Refactor, mocking | [Testing & TDD Commands](./03-architecture-testing-and-types/testing-and-tdd-commands.md) |
| TypeScript utility types, generics, `zod` schemas, `tsc` flags | [TypeScript & Zod Reference](./03-architecture-testing-and-types/typescript-and-zod-reference.md) |
| OAuth2 PKCE, JWT claims/signing, cookies, RBAC, session rotation | [Auth, OAuth2 & JWT Complete](./04-fullstack-sql-and-apis/auth-oauth2-jwt-complete.md) |
| HTTP methods/status codes, REST pagination, GraphQL, gRPC, WebSockets | [HTTP, REST, GraphQL & gRPC Reference](./04-fullstack-sql-and-apis/http-rest-graphql-grpc-reference.md) |
| `SELECT`, `JOIN`, CTEs, window functions, `EXPLAIN ANALYZE`, B-Tree/GIN indexes | [SQL & PostgreSQL Complete](./04-fullstack-sql-and-apis/sql-and-postgres-complete.md) |
| `docker build`, multi-stage builds, `docker compose`, volumes, networking | [Docker & Compose Complete](./05-devops-docker-k8s-and-iac/docker-and-compose-complete.md) |
| GitHub Actions triggers, `jobs`, `needs`, matrix, caching, OIDC secrets | [GitHub Actions YAML Reference](./05-devops-docker-k8s-and-iac/github-actions-yaml-reference.md) |
| `kubectl`, pods, deployments, services, ingress, blue-green & canary rollouts | [Kubernetes & Deployment Commands](./05-devops-docker-k8s-and-iac/kubernetes-and-deployment-commands.md) |
| `terraform init/plan/apply`, HCL syntax, state locking, modules, workspaces | [Terraform & OpenTofu Complete](./05-devops-docker-k8s-and-iac/terraform-and-opentofu-complete.md) |
| OWASP Top 10, XSS/CSRF, Argon2id, AES-256-GCM, Ed25519, `trivy`, `gitleaks`, `openssl` | [OWASP Security & Crypto Reference](./06-security-observability-and-sre/owasp-security-and-crypto-reference.md) |
| Structured JSON logs, PII redaction, OpenTelemetry `traceparent`, PromQL | [Observability, OTel, PromQL & Logs](./06-security-observability-and-sre/observability-otel-promql-logs.md) |
| Node `--prof`/`--heap-prof`, Go `pprof`, `py-spy`, `ss`, `lsof`, `vmstat`, SEV-1/2/3 | [Profiling & Incident Runbook](./06-security-observability-and-sre/profiling-and-incident-runbook.md) |
| RFC & ADR templates, `[Blocking]`/`[Nit]` code reviews, fork-and-sync, L0-L5 rubric | [RFCs, ADRs, Code Review & OSS](./07-engineering-craft-and-career/rfcs-adrs-code-review-and-oss.md) |

---

## Domain Index (All 19 Manuals)

### 01. Shell, OS & CLI Foundations

1. [**Linux & POSIX Commands (`linux-posix-commands.md`)**](./01-shell-and-os-commands/linux-posix-commands.md)
   File navigation, permissions, text processing (`grep`, `sed`, `awk`), archives, networking (`curl`, `ssh`, `scp`), and process management.
2. [**Modern CLI & Zsh Power Tools (`modern-cli-and-zsh-power-tools.md`)**](./01-shell-and-os-commands/modern-cli-and-zsh-power-tools.md)
   High-speed replacements (`rg`, `fd`, `fzf`, `bat`, `eza`), structured data (`jq`, `yq`), `tmux` multiplexing, and Zsh productivity.
3. [**Package Managers & `mise` (`package-managers-and-mise.md`)**](./01-shell-and-os-commands/package-managers-and-mise.md)
   Polyglot runtime version management (`mise`), Node (`npm`, `pnpm`), Python (`uv`, `pip`), Rust (`cargo`), and OS package managers (`brew`, `apt`).

### 02. Git & GitHub Craft

4. [**Git All Commands A-to-Z (`git-all-commands-a-to-z.md`)**](./02-git-and-github-complete/git-all-commands-a-to-z.md)
   Every everyday and advanced Git command (`init`, `clone`, `switch`, `rebase`, `cherry-pick`, `bisect`, `reflog`, `worktree`, `reset`, `stash`).
5. [**GitHub CLI (`gh`) Complete Reference (`github-cli-gh-complete.md`)**](./02-git-and-github-complete/github-cli-gh-complete.md)
   Managing PRs, Issues, Actions workflows, Releases, and raw REST/GraphQL API calls directly from the terminal.

### 03. Architecture, Testing & Type Safety

6. [**Design Patterns & SOLID Complete (`design-patterns-and-solid-complete.md`)**](./03-architecture-testing-and-types/design-patterns-and-solid-complete.md)
   All five SOLID principles, production patterns (Strategy, Repository, Middleware, Factory, Observer), and clean module boundaries.
7. [**Testing & TDD Commands (`testing-and-tdd-commands.md`)**](./03-architecture-testing-and-types/testing-and-tdd-commands.md)
   Red-Green-Refactor workflow, `vitest`, `jest`, `pytest`, Playwright E2E, test doubles (mocks/stubs/fakes), and coverage flags.
8. [**TypeScript & Zod Reference (`typescript-and-zod-reference.md`)**](./03-architecture-testing-and-types/typescript-and-zod-reference.md)
   Strict `tsconfig.json` flags, utility types (`Pick`, `Omit`, `Record`, `Infer`), discriminated unions, and runtime boundary validation with Zod.

### 04. Fullstack, SQL & APIs

9. [**Auth, OAuth2 & JWT Complete (`auth-oauth2-jwt-complete.md`)**](./04-fullstack-sql-and-apis/auth-oauth2-jwt-complete.md)
   OAuth 2.0 Authorization Code + PKCE, JWT header/payload/signature anatomy, refresh token rotation, cookies, and RBAC/ABAC.
10. [**HTTP, REST, GraphQL & gRPC Reference (`http-rest-graphql-grpc-reference.md`)**](./04-fullstack-sql-and-apis/http-rest-graphql-grpc-reference.md)
    HTTP verbs, status codes, caching headers, idempotency, cursor pagination, GraphQL queries/mutations, gRPC/Protobuf, and WebSockets.
11. [**SQL & PostgreSQL Complete (`sql-and-postgres-complete.md`)**](./04-fullstack-sql-and-apis/sql-and-postgres-complete.md)
    DDL/DML, joins, CTEs, window functions, ACID transactions, isolation levels, `EXPLAIN ANALYZE`, and B-Tree/GIN/partial indexes.

### 05. DevOps, Docker, Kubernetes & IaC

12. [**Docker & Compose Complete (`docker-and-compose-complete.md`)**](./05-devops-docker-k8s-and-iac/docker-and-compose-complete.md)
    Dockerfile instructions, multi-stage builds, layer caching, `docker compose` orchestration, volumes, networks, and cleanup commands.
13. [**GitHub Actions YAML Reference (`github-actions-yaml-reference.md`)**](./05-devops-docker-k8s-and-iac/github-actions-yaml-reference.md)
    Workflow syntax (`on`, `jobs`, `steps`, `needs`, `strategy.matrix`), caching, artifacts, concurrency locks, and OIDC cloud auth.
14. [**Kubernetes & Deployment Commands (`kubernetes-and-deployment-commands.md`)**](./05-devops-docker-k8s-and-iac/kubernetes-and-deployment-commands.md)
    `kubectl` essentials, Pods, Deployments, Services, Ingress, ConfigMaps/Secrets, health probes, and Blue-Green/Canary rollouts.
15. [**Terraform & OpenTofu Complete (`terraform-and-opentofu-complete.md`)**](./05-devops-docker-k8s-and-iac/terraform-and-opentofu-complete.md)
    HCL syntax, `init`/`plan`/`apply`/`destroy`, remote state & locking, modules, workspaces, and drift detection.

### 06. Security, Observability & SRE

16. [**OWASP Security & Crypto Reference (`owasp-security-and-crypto-reference.md`)**](./06-security-observability-and-sre/owasp-security-and-crypto-reference.md)
    All OWASP Top 10 risks (Vulnerable vs. Secure code), XSS/CSRF, SHA-256 vs. Argon2id, AES-256-GCM, Ed25519, HMAC, TLS 1.3, and security CLIs (`trivy`, `gitleaks`, `trufflehog`, `npm audit`, `openssl`).
17. [**Observability, OTel, PromQL & Logs (`observability-otel-promql-logs.md`)**](./06-security-observability-and-sre/observability-otel-promql-logs.md)
    Three Pillars, Four Golden Signals, structured JSON logging with PII redaction, OpenTelemetry (`Resource`, `Tracer`, `Span`, `traceparent`, OTLP), and PromQL recipes.
18. [**Profiling & Incident Runbook (`profiling-and-incident-runbook.md`)**](./06-security-observability-and-sre/profiling-and-incident-runbook.md)
    Node.js (`--prof`, `--cpu-prof`, `--heap-prof`, `--inspect`), Go `pprof`, Python (`cProfile`, `py-spy`), Linux diagnostics (`htop`, `lsof`, `ss`, `vmstat`, `iostat`, `dmesg`, `journalctl`), and SEV-1/2/3 Incident Playbook.

### 07. Engineering Craft & Career

19. [**RFCs, ADRs, Code Review & OSS (`rfcs-adrs-code-review-and-oss.md`)**](./07-engineering-craft-and-career/rfcs-adrs-code-review-and-oss.md)
    Worked RFC & ADR templates, `[Blocking]`/`[Nit]`/`[Question]`/`[Praise]` code review taxonomy, fork-and-sync Git workflow, and L0-L5 Career Rubric.

---

## Navigation

- [Back to Aura Root README](../../README.md)
- [Aura Developer Study Notes & Quick-Reference Hub](../DEVELOPER_NOTES.md)
- [Beginner Onboarding Flow](../BEGINNER_ONBOARDING_FLOW.md)
