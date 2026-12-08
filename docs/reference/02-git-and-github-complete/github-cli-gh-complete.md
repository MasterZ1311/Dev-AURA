# GitHub CLI (`gh`) Complete Reference

The GitHub CLI (`gh`) brings pull requests, issues, GitHub Actions, releases, gists, secrets, and the GitHub API directly into your terminal. When run inside a local Git repository, `gh` automatically detects the repository from your `origin` remote. You can also target any repository from anywhere using `--repo owner/name` (`-R owner/name`).

## Table of Contents

- [1. `gh auth` - Authentication and Accounts](#1-gh-auth---authentication-and-accounts)
- [2. `gh repo` - Repository Management](#2-gh-repo---repository-management)
- [3. `gh issue` - Issue Tracking](#3-gh-issue---issue-tracking)
- [4. `gh pr` - Pull Requests](#4-gh-pr---pull-requests)
- [5. `gh workflow` and `gh run` - GitHub Actions CI/CD](#5-gh-workflow-and-gh-run---github-actions-cicd)
- [6. `gh release` - Releases and Assets](#6-gh-release---releases-and-assets)
- [7. `gh gist` - Gists](#7-gh-gist---gists)
- [8. `gh secret` and `gh variable` - Actions Secrets and Variables](#8-gh-secret-and-gh-variable---actions-secrets-and-variables)
- [9. `gh ssh-key` and `gh gpg-key` - Signing and Auth Keys](#9-gh-ssh-key-and-gh-gpg-key---signing-and-auth-keys)
- [10. `gh search` - Global GitHub Search](#10-gh-search---global-github-search)
- [11. `gh api` and Utilities (`browse`, `status`, `alias`, `codespace`)](#11-gh-api-and-utilities-browse-status-alias-codespace)

---

## 1. `gh auth` - Authentication and Accounts

**What it does:** Manages your GitHub login credentials, OAuth scopes, and active account.

**Subcommands:**
- `gh auth login`: Interactive setup to authenticate via browser or Personal Access Token (PAT) and configure Git protocol (HTTPS or SSH).
- `gh auth status`: Shows currently logged-in accounts, active token scopes, and Git protocol.
- `gh auth switch`: Switches between multiple logged-in GitHub accounts (e.g., personal vs. work).
- `gh auth token`: Prints the current auth token to stdout (useful for piping into `curl` or Docker login).
- `gh auth refresh`: Adds new permission scopes (e.g., `-s delete_repo` or `-s workflow`) to your existing token.

**Real-world examples:**

```bash
gh auth login
gh auth status
gh auth switch --user work-account
gh auth refresh -s delete_repo
```

---

## 2. `gh repo` - Repository Management

**What it does:** Creates, clones, forks, syncs, edits, and deletes GitHub repositories.

**Subcommands:**
- `gh repo create`: Creates a new repository on GitHub (interactively or with flags like `--public`, `--private`, `--source=. --push`).
- `gh repo clone <owner/repo>`: Clones a repository; if it is a fork, automatically configures `upstream`.
- `gh repo fork`: Forks a repository to your account (`--clone` clones it right away).
- `gh repo sync`: Updates your fork's branch with the latest commits from the upstream repository.
- `gh repo view`: Displays the repository description and README in the terminal (`--web` opens it in your browser).
- `gh repo list [owner]`: Lists repositories for your account or an organization.
- `gh repo edit`: Updates repository settings (description, homepage, default branch, merge options).
- `gh repo delete`: Permanently deletes a repository (requires `delete_repo` scope).
- `gh repo set-default`: Sets the default remote repository for `gh` commands in the current directory (essential for forks).

> **SAFETY WARNING:** `gh repo delete` permanently destroys the repository, its issues, PRs, and wiki. Always double-check the repository name before confirming.

**Real-world examples:**

```bash
gh repo create my-new-app --private --source=. --remote=origin --push
gh repo clone cli/cli
gh repo sync myuser/cli --branch main
gh repo list my-org --limit 50
gh repo set-default org/upstream-repo
```

---

## 3. `gh issue` - Issue Tracking

**What it does:** Lists, creates, comments on, and links GitHub Issues to branches.

**Subcommands:**
- `gh issue list`: Lists open issues (`--state all`, `--assignee @me`, `--label bug`).
- `gh issue view <number>`: Prints issue details and comments (`--comments`, `--web`).
- `gh issue create`: Creates a new issue (`--title`, `--body`, `--label`, `--assignee`).
- `gh issue edit <number>`: Modifies title, body, labels, or assignees.
- `gh issue comment <number>`: Adds a comment (`--body "..."`).
- `gh issue close <number>`: Closes an issue (`--reason completed` or `not planned`).
- `gh issue reopen <number>`: Reopens a closed issue.
- `gh issue develop <number>`: Creates a new Git branch linked to the issue (`--checkout` switches to it immediately).

**Real-world examples:**

```bash
gh issue list --assignee @me --label "priority:high"
gh issue create --title "Login timeout on Safari" --body "Repro steps..." --label bug
gh issue develop 42 --checkout
gh issue close 42 --comment "Fixed in #45"
```

---

## 4. `gh pr` - Pull Requests

**What it does:** Manages the entire Pull Request lifecycle from creation to review and merge.

**Subcommands:**
- `gh pr list`: Lists open PRs (`--author @me`, `--state merged`, `--base main`).
- `gh pr status`: Shows PRs relevant to you (created by you, assigned for your review, and current branch PR).
- `gh pr view [number]`: Displays PR summary, status, and description (`--web` opens in browser).
- `gh pr create`: Opens a PR from your current branch (`--fill` auto-fills title/body from commits, `--draft` creates a draft PR).
- `gh pr checkout <number>`: Checks out a teammate's PR branch locally for testing.
- `gh pr diff [number]`: Prints the PR's code diff in the terminal.
- `gh pr checks [number]`: Shows CI/CD check statuses (`--watch` streams live updates until checks finish).
- `gh pr comment [number]`: Adds a general comment to the PR.
- `gh pr review [number]`: Submits a review (`--approve`, `--request-changes`, `--comment`, with `--body "..."`).
- `gh pr edit [number]`: Edits title, body, reviewers (`--add-reviewer`), or labels.
- `gh pr ready [number]`: Marks a draft PR as ready for review.
- `gh pr merge [number]`: Merges the PR (`--squash`, `--merge`, or `--rebase`, plus `--delete-branch` and `--auto` to merge once checks pass).
- `gh pr close [number]`: Closes a PR without merging.

**Real-world examples:**

```bash
gh pr create --fill --draft
gh pr ready
gh pr checks --watch
gh pr checkout 128
gh pr review 128 --approve --body "Looks clean, tests pass locally."
gh pr merge 128 --squash --delete-branch
```

---

## 5. `gh workflow` and `gh run` - GitHub Actions CI/CD

**What they do:** Inspect, trigger, watch, and debug GitHub Actions workflows and individual workflow runs.

### `gh workflow`

- `gh workflow list`: Lists all workflow files in `.github/workflows/`.
- `gh workflow view <workflow>`: Shows workflow details and recent runs (`--yaml` prints the workflow file).
- `gh workflow run <workflow>`: Manually triggers a `workflow_dispatch` workflow (`-f key=value` passes inputs, `--ref branch` targets a branch).
- `gh workflow enable <workflow>` / `gh workflow disable <workflow>`: Enables or disables a workflow.

### `gh run`

- `gh run list`: Lists recent workflow runs (`--workflow deploy.yml`, `--branch main`, `--limit 10`).
- `gh run view <run_id>`: Shows job/step status (`--log-failed` prints only the failed step's logs!).
- `gh run watch <run_id>`: Streams live progress of an in-progress run.
- `gh run rerun <run_id>`: Re-runs a workflow (`--failed` re-runs only failed jobs).
- `gh run download <run_id>`: Downloads build artifacts produced by the run.

**Real-world examples:**

```bash
gh workflow list
gh workflow run deploy.yml --ref main -f environment=staging
gh run list --limit 5
gh run watch 987654321
gh run view 987654321 --log-failed
gh run rerun 987654321 --failed
gh run download 987654321 -n build-artifacts
```

---

## 6. `gh release` - Releases and Assets

**What it does:** Creates, lists, downloads, uploads, and deletes GitHub Releases and their binary assets.

**Subcommands:**
- `gh release create <tag> [files...]`: Creates a release, optionally attaching files (`--generate-notes` auto-generates release notes from merged PRs, `--draft`, `--prerelease`).
- `gh release list`: Lists published releases.
- `gh release view [tag]`: Shows release notes and attached assets.
- `gh release download [tag]`: Downloads release assets (`-p "*.tar.gz"` filters by pattern).
- `gh release upload <tag> <files...>`: Uploads additional assets to an existing release (`--clobber` overwrites existing files with the same name).
- `gh release delete <tag>`: Deletes a release (`--yes` skips confirmation; add `--cleanup-tag` to also delete the Git tag).

**Real-world examples:**

```bash
gh release create v1.5.0 ./dist/*.tar.gz --generate-notes
gh release list
gh release download v1.5.0 -p "*linux-amd64*"
gh release upload v1.5.0 ./checksums.txt --clobber
```

---

## 7. `gh gist` - Gists

**What it does:** Creates and manages GitHub Gists (shareable code snippets).

**Subcommands:**
- `gh gist create <file...>`: Uploads files as a gist (`--public` makes it public; default is secret).
- `gh gist list`: Lists your gists.
- `gh gist view <id>`: Prints gist contents (`--raw` outputs raw text).
- `gh gist edit <id>`: Opens a gist file in your editor and pushes updates.
- `gh gist clone <id>`: Clones a gist locally as a Git repository.

**Real-world examples:**

```bash
gh gist create debug.log --desc "Nginx error trace"
gh gist create --public snippet.py
gh gist list
gh gist view a1b2c3d4e5f6
```

---

## 8. `gh secret` and `gh variable` - Actions Secrets and Variables

**What they do:** Securely manage encrypted GitHub Actions secrets and plaintext configuration variables at the repository, environment, or organization level.

### `gh secret`

- `gh secret set <NAME>`: Sets a secret (`--body "val"`, or reads from stdin, or `--env production` for environment secrets, or `-f .env` to bulk-import from a file).
- `gh secret list`: Lists secret names (values are never shown).
- `gh secret remove <NAME>`: Deletes a secret.

### `gh variable`

- `gh variable set <NAME> --body "value"`: Sets a non-sensitive configuration variable.
- `gh variable list`: Lists variables and their values.
- `gh variable remove <NAME>`: Deletes a variable.

**Real-world examples:**

```bash
gh secret set NPM_TOKEN --body "$NPM_TOKEN"
gh secret set -f .env.ci
gh secret list --env production
gh variable set DEPLOY_REGION --body "us-east-1"
```

---

## 9. `gh ssh-key` and `gh gpg-key` - Signing and Auth Keys

**What they do:** Upload, inspect, and remove SSH authentication/signing keys and GPG commit-signing keys on your GitHub account.

**Subcommands:**
- `gh ssh-key add <key_file.pub> --title "MacBook Pro"`: Adds an SSH public key (`--type authentication` or `--type signing`).
- `gh ssh-key list`: Lists SSH keys on your account.
- `gh ssh-key delete <key_id>`: Removes an SSH key.
- `gh gpg-key add <key_file.asc>`: Adds an exported GPG public key.
- `gh gpg-key list`: Lists GPG keys on your account.
- `gh gpg-key delete <key_id>`: Removes a GPG key.

**Real-world examples:**

```bash
gh ssh-key add ~/.ssh/id_ed25519.pub --title "Work Laptop"
gh ssh-key list
gh gpg-key list
```

---

## 10. `gh search` - Global GitHub Search

**What it does:** Searches across all of GitHub (not just the current repo) for repositories, issues, PRs, code, or commits.

**Subcommands:**
- `gh search repos <query>`: Searches repositories (`--language`, `--stars ">1000"`).
- `gh search issues <query>`: Searches issues (`--state open`, `--label`).
- `gh search prs <query>`: Searches pull requests (`--author`, `--review-requested @me`).
- `gh search code <query>`: Searches code across public/accessible repos (`--extension ts`).
- `gh search commits <query>`: Searches commit messages (`--author`).

**Real-world examples:**

```bash
gh search repos "cli" --language rust --stars ">500" --limit 10
gh search prs --review-requested @me --state open
gh search code "useEffect" --owner facebook --repo react
```

---

## 11. `gh api` and Utilities (`browse`, `status`, `alias`, `codespace`)

### `gh api` (Raw REST and GraphQL Requests)

**What it does:** Makes authenticated requests to any GitHub REST or GraphQL endpoint, with built-in pagination (`--paginate`) and `jq` filtering (`--jq`).

**Real-world examples:**

```bash
# REST API with built-in jq filtering (uses {owner}/{repo} placeholders automatically)
gh api repos/{owner}/{repo}/releases/latest --jq '.tag_name'

# Paginated REST call
gh api --paginate repos/{owner}/{repo}/issues --jq '.[].title'

# GraphQL query
gh api graphql -f query='
  query {
    viewer { login repositories(first: 5) { nodes { name stargazerCount } } }
  }
'
```

### `gh browse`

**What it does:** Opens the current repository, a specific file/line, an issue, or a PR directly in your web browser.

```bash
gh browse                  # Open repo homepage
gh browse src/index.ts:42  # Open file at line 42
gh browse --settings       # Open repo settings
```

### `gh status`

**What it does:** Prints a cross-repository dashboard of issues assigned to you, PRs awaiting your review, and mentions across GitHub.

```bash
gh status
```

### `gh alias`

**What it does:** Creates custom shortcuts for `gh` commands.

```bash
gh alias set pv 'pr view --web'
gh alias set co 'pr checkout'
gh alias list
```

### `gh codespace`

**What it does:** Creates, lists, connects to via SSH, and deletes GitHub Codespaces (cloud dev environments).

```bash
gh codespace list
gh codespace create --repo owner/repo --branch main
gh codespace ssh
gh codespace stop
```
