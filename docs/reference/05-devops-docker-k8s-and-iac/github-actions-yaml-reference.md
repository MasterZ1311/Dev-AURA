# GitHub Actions YAML Reference

A complete, beginner-friendly reference manual for authoring CI/CD pipelines in `.github/workflows/*.yml`, covering triggers, jobs, conditionals, matrix builds, caching, artifacts, and keyless OIDC cloud authentication.

---

## Core Concepts in Plain English

- **Workflow**: An automated pipeline defined in a YAML file inside `.github/workflows/`.
- **Event / Trigger (`on:`)**: What starts the workflow (a `git push`, a pull request, a cron schedule, or a manual button click).
- **Job**: A unit of work that runs on a fresh virtual machine (**runner**). By default, jobs run in parallel unless linked with `needs:`.
- **Step**: An individual task inside a job—either running a shell command (`run:`) or invoking a reusable packaged action (`uses:`).

---

## Workflow Triggers (`on:`)

### push

Runs when commits or tags are pushed to matching branches or paths.

```yaml
on:
  push:
    branches:
      - main
      - "release/*"
    paths-ignore:
      - "docs/**"
      - "*.md"
```

### pull_request

Runs when a pull request is opened, synchronized (new commits pushed), or reopened targeting specified branches.

```yaml
on:
  pull_request:
    branches:
      - main
    types: [opened, synchronize, reopened]
```

### workflow_dispatch

Adds a manual **"Run workflow"** button in the GitHub Actions UI and allows passing typed inputs.

```yaml
on:
  workflow_dispatch:
    inputs:
      environment:
        description: "Target deployment environment"
        required: true
        type: choice
        options:
          - staging
          - production
      dry_run:
        description: "Preview without deploying"
        required: false
        type: boolean
        default: false
```

### schedule (cron)

Runs a workflow on a recurring UTC schedule using standard 5-field POSIX cron syntax (`minute hour day-of-month month day-of-week`).

```yaml
on:
  schedule:
    # Run every weekday at 06:00 UTC
    - cron: "0 6 * * 1-5"
```

Note: Scheduled workflows run against the default branch and may be delayed slightly during high GitHub Actions load.

### workflow_call

Turns a workflow into a **reusable workflow** that other workflows can invoke, with typed inputs and secrets.

```yaml
on:
  workflow_call:
    inputs:
      node_version:
        required: true
        type: string
    secrets:
      DEPLOY_TOKEN:
        required: true
```

Calling a reusable workflow from another file:

```yaml
jobs:
  call-build:
    uses: ./.github/workflows/reusable-build.yml
    with:
      node_version: "20"
    secrets:
      DEPLOY_TOKEN: ${{ secrets.DEPLOY_TOKEN }}
```

---

## Jobs, Runners, and Control Flow

### jobs and runs-on

Every job needs a unique ID and a `runs-on` runner label (such as `ubuntu-latest`, `ubuntu-24.04`, `windows-latest`, `macos-latest`, or a self-hosted runner label).

```yaml
jobs:
  test:
    name: Run Unit Tests
    runs-on: ubuntu-latest
```

### needs

Defines job dependencies so a job waits for one or more upstream jobs to succeed before starting.

```yaml
jobs:
  lint:
    runs-on: ubuntu-latest
    steps:
      - run: echo "Linting..."

  test:
    runs-on: ubuntu-latest
    steps:
      - run: echo "Testing..."

  deploy:
    needs: [lint, test]
    runs-on: ubuntu-latest
    steps:
      - run: echo "Deploying after lint and test both passed!"
```

### if Conditionals

Controls whether a job or step runs based on branch, event, or previous outcome.

Common status check functions:
- `success()`: Default; runs only if all previous steps/jobs succeeded.
- `failure()`: Runs only if a previous step/job failed (useful for Slack/PagerDuty alerts).
- `always()`: Runs even if a previous step failed or was cancelled (useful for uploading debug logs).
- `cancelled()`: Runs only if the workflow was cancelled.

```yaml
jobs:
  deploy-prod:
    needs: [test]
    if: github.ref == 'refs/heads/main' && github.event_name == 'push'
    runs-on: ubuntu-latest
    steps:
      - name: Deploy
        run: ./scripts/deploy.sh
      - name: Upload failure logs
        if: failure()
        uses: actions/upload-artifact@v4
        with:
          name: deploy-logs
          path: logs/
```

### strategy.matrix

Runs a job multiple times in parallel across combinations of OS, language versions, or test shards.

```yaml
jobs:
  test-matrix:
    runs-on: ${{ matrix.os }}
    strategy:
      fail-fast: false
      matrix:
        os: [ubuntu-latest, windows-latest]
        node: [18, 20, 22]
        exclude:
          - os: windows-latest
            node: 18
    steps:
      - uses: actions/checkout@v4
      - uses: actions/setup-node@v4
        with:
          node-version: ${{ matrix.node }}
```

Setting `fail-fast: false` ensures that if one matrix cell fails, the remaining combinations still finish so you get complete test results.

### concurrency

Prevents duplicate workflow runs from racing each other—for example, cancelling an outdated PR build when a new commit is pushed, or queueing production deployments one at a time.

```yaml
concurrency:
  group: ${{ github.workflow }}-${{ github.ref }}
  cancel-in-progress: true
```

> **Safety Warning**: Set `cancel-in-progress: false` on production deployment workflows. Cancelling a deployment mid-flight can leave cloud resources or database migrations in a half-applied state.

### permissions (Least Privilege)

Restricts what the automatic `GITHUB_TOKEN` is allowed to do. Always follow least privilege: start with `permissions: {}` or `contents: read` at the workflow level and grant elevated permissions only on the specific job that needs them.

```yaml
permissions:
  contents: read

jobs:
  publish-release:
    runs-on: ubuntu-latest
    permissions:
      contents: write
      packages: write
      id-token: write
    steps:
      - run: echo "Can write releases, packages, and request OIDC tokens"
```

---

## Steps, Variables, and Secrets

### uses vs run

| Key | Purpose | Example |
| :--- | :--- | :--- |
| `uses:` | Runs a reusable action from GitHub Marketplace or a local path. Pin to a major tag (`@v4`) or full commit SHA for security. | `uses: actions/checkout@v4` |
| `run:` | Executes shell commands on the runner (`bash` on Linux/macOS, `pwsh` on Windows). | `run: npm test` |

Multi-line shell commands use `|`:

```yaml
- name: Build and verify
  run: |
    npm ci
    npm run build
    npm test
```

### env, secrets, and vars

| Context | Where Defined | Use For |
| :--- | :--- | :--- |
| `env` | Workflow, job, or step YAML | Non-sensitive runtime environment variables (`NODE_ENV`, `LOG_LEVEL`). |
| `secrets` | Repository / Organization / Environment Settings | Sensitive credentials (API tokens, passwords, signing keys). Masked in logs automatically. |
| `vars` | Repository / Organization / Environment Settings | Non-sensitive configuration shared across workflows (AWS region, registry URL, feature flags). |

```yaml
env:
  APP_ENV: staging

jobs:
  build:
    runs-on: ubuntu-latest
    steps:
      - name: Run with env, vars, and secrets
        env:
          API_BASE_URL: ${{ vars.STAGING_API_URL }}
          API_KEY: ${{ secrets.STAGING_API_KEY }}
        run: ./scripts/smoke-test.sh
```

---

## Caching and Artifacts

### Built-in Setup Action Caching (Recommended)

Official setup actions (`actions/setup-node`, `actions/setup-python`, `actions/setup-go`) include built-in dependency caching with a single flag:

```yaml
- uses: actions/checkout@v4
- uses: actions/setup-node@v4
  with:
    node-version: "20"
    cache: "npm"
- run: npm ci
```

### actions/cache (Custom Caching)

Use `actions/cache@v4` when caching custom build directories, Rust `target/`, or toolchains not covered by a setup action.

```yaml
- name: Cache Cargo dependencies
  uses: actions/cache@v4
  with:
    path: |
      ~/.cargo/bin/
      ~/.cargo/registry/index/
      ~/.cargo/registry/cache/
      target/
    key: ${{ runner.os }}-cargo-${{ hashFiles('**/Cargo.lock') }}
    restore-keys: |
      ${{ runner.os }}-cargo-
```

### Artifacts (`upload-artifact` and `download-artifact`)

While **caches** speed up builds across runs, **artifacts** pass build outputs (compiled binaries, coverage reports, Playwright screenshots) between jobs in the *same* workflow run and remain downloadable from the GitHub UI.

```yaml
jobs:
  build:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - run: npm ci && npm run build
      - name: Upload build output
        uses: actions/upload-artifact@v4
        with:
          name: dist-bundle
          path: dist/
          retention-days: 7

  package:
    needs: build
    runs-on: ubuntu-latest
    steps:
      - name: Download build output
        uses: actions/download-artifact@v4
        with:
          name: dist-bundle
          path: dist/
      - run: ls -la dist/
```

---

## OIDC Cloud Authentication (Keyless Auth)

Instead of storing long-lived cloud access keys (`AWS_ACCESS_KEY_ID` / `AWS_SECRET_ACCESS_KEY`) in GitHub Secrets, **OpenID Connect (OIDC)** lets GitHub Actions request a short-lived, cryptographically signed JWT token (`id-token: write`) and exchange it directly with AWS, GCP, or Azure for temporary credentials.

### Why OIDC Is Better

- No static secrets to rotate or leak.
- Cloud IAM trust policies can restrict access to a specific repository, branch (`refs/heads/main`), or GitHub Environment (`production`).

### AWS OIDC Example

```yaml
permissions:
  id-token: write
  contents: read

jobs:
  deploy-aws:
    runs-on: ubuntu-latest
    environment: production
    steps:
      - uses: actions/checkout@v4

      - name: Configure AWS credentials via OIDC
        uses: aws-actions/configure-aws-credentials@v4
        with:
          role-to-assume: arn:aws:iam::123456789012:role/github-actions-deploy
          aws-region: us-east-1

      - name: Verify caller identity
        run: aws sts get-caller-identity
```

### GCP OIDC Example

```yaml
permissions:
  id-token: write
  contents: read

jobs:
  deploy-gcp:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4

      - name: Authenticate to Google Cloud via Workload Identity
        uses: google-github-actions/auth@v2
        with:
          workload_identity_provider: projects/123456789/locations/global/workloadIdentityPools/github/providers/my-repo
          service_account: deploy-sa@my-project.iam.gserviceaccount.com
```

---

## Complete End-to-End CI/CD Workflow Example

```yaml
name: CI and Production Deploy

on:
  push:
    branches: [main]
  pull_request:
    branches: [main]
  workflow_dispatch:

concurrency:
  group: ${{ github.workflow }}-${{ github.ref }}
  cancel-in-progress: ${{ github.event_name == 'pull_request' }}

permissions:
  contents: read

jobs:
  test:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - uses: actions/setup-node@v4
        with:
          node-version: "20"
          cache: "npm"
      - run: npm ci
      - run: npm run lint
      - run: npm test
      - run: npm run build
      - uses: actions/upload-artifact@v4
        with:
          name: app-dist
          path: dist/
          retention-days: 5

  deploy:
    needs: test
    if: github.ref == 'refs/heads/main' && github.event_name != 'pull_request'
    runs-on: ubuntu-latest
    environment: production
    permissions:
      contents: read
      id-token: write
    steps:
      - uses: actions/download-artifact@v4
        with:
          name: app-dist
          path: dist/
      - uses: aws-actions/configure-aws-credentials@v4
        with:
          role-to-assume: ${{ vars.AWS_DEPLOY_ROLE_ARN }}
          aws-region: ${{ vars.AWS_REGION }}
      - run: aws s3 sync dist/ s3://${{ vars.APP_BUCKET }}/ --delete
```

---

## Related Manuals

- [Docker and Docker Compose Complete Reference](./docker-and-compose-complete.md)
- [Kubernetes and Zero-Downtime Deployment Commands](./kubernetes-and-deployment-commands.md)
- [Terraform and OpenTofu Complete Reference](./terraform-and-opentofu-complete.md)
