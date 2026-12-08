# Production CI/CD Pipelines with GitHub Actions

> **Difficulty**: Beginner to Intermediate  
> **Estimated Study Time**: 25 minutes  
> **Prerequisites**: [Pull Request Etiquette & GitHub CLI](../02-git-and-github-craft/pr-etiquette-and-code-reviews.md)  
> **Target Outcome**: Understand what CI/CD actually means and set up a GitHub Actions workflow that automatically lints, type-checks, and tests every pull request.

---

## Why This Matters (Plain-English Introduction)

Manually remembering to run tests, check formatting, and deploy files over SSH every time you make a change is error-prone. Eventually someone forgets to run `npm test`, merges broken code into `main`, and takes down the website.

**CI/CD (Continuous Integration & Continuous Deployment)** is like having a tireless robot assistant on GitHub: every time you push code, it spins up a fresh Linux machine, installs dependencies, runs your tests and linters, and blocks merging if anything fails.

---

## Core Vocabulary (Beginner Glossary)

| Term | Plain-English Meaning |
| :--- | :--- |
| **CI (Continuous Integration)** | Automatically building and testing every code change as soon as it is pushed or opened as a PR. |
| **CD (Continuous Deployment)** | Automatically shipping code to staging or production once all CI checks pass. |
| **Workflow (`.github/workflows/*.yml`)** | A YAML recipe telling GitHub Actions *when* to run (e.g., `on: pull_request`) and *what* steps to execute. |
| **Runner (`ubuntu-latest`)** | The temporary cloud virtual machine where GitHub executes your workflow steps. |
| **`npm ci`** | "Clean Install"—a stricter, faster version of `npm install` for CI that installs exact versions from `package-lock.json`. |
| **Artifact** | A file saved by a CI job (like test coverage reports or build outputs) so you can download or inspect it later. |

---

## Technical Architecture: Multi-Stage CI/CD Deployment Lifecycle

Automated delivery pipelines enforce progressive gates, caching layers, and deterministic releases:

```mermaid
graph TD
    DeveloperPush[Signed Commit Pushed to Git Branch] --> WebhookTrigger[GitHub Actions Workflow Trigger]
    
    subgraph Parallel Stage 1: Fast Validation (< 2m)
        WebhookTrigger --> LintJob[Lint & Format: Biome]
        WebhookTrigger --> TypecheckJob[Typecheck: tsc --noEmit]
        WebhookTrigger --> SecurityJob[Secret & Dependency Scan: Trivy]
    end
    
    subgraph Stage 2: Automated Testing (< 5m)
        LintJob & TypecheckJob & SecurityJob --> TestRunner[Unit & Integration Test Matrix: Ubuntu / Node 20]
        TestRunner --> CoverageGate{"Coverage > 85%?"}
    end
    
    subgraph Stage 3: Artifact Build & Attestation
        CoverageGate -->|Pass| DockerBuild[Multi-Stage Docker Build & SBOM Attestation]
        DockerBuild --> ContainerRegistry[Push OCI Image to GitHub Packages / ECR]
    end
    
    subgraph Stage 4: Zero-Downtime Deployment
        ContainerRegistry --> StagingDeploy[Deploy to Staging Environment]
        StagingDeploy --> SmokeTests{Automated E2E Smoke Tests Pass?}
        SmokeTests -->|Pass| ProductionDeploy[Canary / Blue-Green Rolling Deployment to Production]
    end
```

---

## Production CI Workflow Configuration

Create `.github/workflows/ci.yml`:

```yaml
name: Continuous Integration

on:
  push:
    branches: [main]
  pull_request:
    branches: [main]

concurrency:
  group: ${{ github.workflow }}-${{ github.ref }}
  cancel-in-progress: true

jobs:
  validate:
    name: Lint, Typecheck & Test
    runs-on: ubuntu-latest

    steps:
      - name: Checkout Code
        uses: actions/checkout@v4

      - name: Setup Node.js & Cache npm
        uses: actions/setup-node@v4
        with:
          node-version: 20
          cache: 'npm'

      - name: Install Dependencies
        run: npm ci

      - name: Run Linter & Formatter
        run: npm run lint

      - name: Run Typecheck
        run: npm run typecheck

      - name: Run Unit & Integration Tests
        run: npm test -- --coverage

      - name: Upload Coverage Artifacts
        uses: actions/upload-artifact@v4
        if: always()
        with:
          name: code-coverage
          path: coverage/
```

---

## CI Pipeline Optimization Strategies

- **Concurrent Run Cancellation**: Utilize `concurrency` to terminate redundant workflows when newer commits are pushed.
- **Dependency Caching**: Cache package manager stores (`npm`, `cargo`, `go-build`, `pip`).
- **Matrix Strategies**: Execute parallel test suites across supported runtime versions and operating systems.

---

## Common Mistakes & Troubleshooting

| Mistake | Why It Happens | How to Fix It |
| :--- | :--- | :--- |
| **Hardcoding API keys in `.github/workflows/ci.yml`** | Workflow files are committed to Git where anyone can read them. | Store keys in **GitHub Repository Settings -> Secrets and variables -> Actions** and reference `${{ secrets.MY_KEY }}`. |
| **Running `npm install` instead of `npm ci`** | `npm install` can silently update `package-lock.json` and skip strict version checks. | Always use `npm ci` in CI for deterministic, faster builds. |
| **Wasting CI minutes on outdated commits** | Pushing 3 quick fixes runs 3 full pipelines in parallel. | Add the `concurrency:` block with `cancel-in-progress: true` so older runs on the same branch stop automatically. |

---

## Study Check & Practice Exercises

### Self-Test Questions

1. **Why is `npm ci` preferred over `npm install` inside GitHub Actions?**
   <details>
   <summary>Reveal Answer</summary>
   <code>npm ci</code> strictly installs the exact dependency tree from <code>package-lock.json</code> without modifying it, failing immediately if <code>package.json</code> and the lockfile are out of sync.
   </details>

2. **What does `cancel-in-progress: true` inside `concurrency:` do?**
   <details>
   <summary>Reveal Answer</summary>
   If you push a new commit while an older CI run for the same branch/PR is still running, GitHub Actions cancels the outdated run automatically.
   </details>

3. **Where should sensitive tokens (like deploy keys) be stored for GitHub Actions?**
   <details>
   <summary>Reveal Answer</summary>
   In GitHub Encrypted Secrets (accessed via <code>${{ secrets.SECRET_NAME }}</code>), never hardcoded in YAML files.
   </details>

### Hands-On Mini-Exercise (15 Minutes)
1. Inspect this repository's own `.github/workflows/` directory (if present) or create a sample `.github/workflows/ci.yml` in a test repo.
2. Add steps to checkout code, set up Node 20 with `cache: 'npm'`, run `npm ci`, and run `npm test`.

---

## References & Next Steps

- [GitHub Actions Official Quickstart](https://docs.github.com/en/actions/writing-workflows/quickstart)
- **Next Guide**: [Docker & Multi-Stage Production Containerization](./docker-and-containerization.md)

---

## Contributor Challenges
- [ ] Automated Docker image build and push to GitHub Container Registry (GHCR).
- [ ] Automated staging environment preview deployments.
