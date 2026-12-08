# Pull Request Etiquette & GitHub CLI (`gh`)

> **Difficulty**: Beginner to Intermediate  
> **Estimated Study Time**: 25 minutes  
> **Prerequisites**: [Git Workflow & Branching Strategies](./git-workflow-and-branching.md)  
> **Target Outcome**: Write clear, fast-to-review Pull Requests and manage your entire GitHub workflow from the terminal using `gh`.

---

## Why This Matters (Plain-English Introduction)

A **Pull Request (PR)** is not just a button to merge code—it is a conversation with your teammates. If you open a 1,500-line PR with an empty description and failing tests, reviewers will dread looking at it and it may sit untouched for days.

Great engineers make their PRs **small, well-explained, and pre-verified**. Using the official **GitHub CLI (`gh`)**, you can also create PRs, check CI status, and review teammates' branches without ever leaving your terminal.

---

## Core Vocabulary (Beginner Glossary)

| Term | Plain-English Meaning |
| :--- | :--- |
| **Pull Request (PR)** | A proposal on GitHub asking to merge your feature branch into another branch (usually `main`), with space for review and automated checks. |
| **CI (Continuous Integration)** | Automated bots (like GitHub Actions) that run linters, type checks, and tests on every PR to catch bugs before a human reviews it. |
| **Draft PR** | An early PR marked "Work in Progress" to get feedback on an approach before it is ready to merge. |
| **Squash and Merge** | Merging a PR by combining all its commits into one clean commit on `main`. |
| **`gh` CLI** | GitHub's official command-line tool for creating PRs, checking CI logs, and reviewing code from your terminal. |

---

## Technical Architecture: Pull Request Lifecycle & CI Quality Gates

A high-signal engineering workflow prevents regressions by automating verification before peer review:

```mermaid
graph TD
    LocalBranch["Local Topic Branch: feat/token-rotation"] --> GitPush["Signed Push to Remote Fork"]
    GitPush --> OpenPR["Open Pull Request via gh pr create"]
    
    subgraph Automated Continuous Integration Matrix
        OpenPR --> RunnerMatrix{Parallel CI Runners}
        RunnerMatrix --> LintJob["Linter & Typecheck: Biome / tsc"]
        RunnerMatrix --> TestJob["Unit & Integration Tests: Vitest / Cargo"]
        RunnerMatrix --> SecurityJob["Static Security Scan: CodeQL / Trivy"]
    end
    
    LintJob & TestJob & SecurityJob --> StatusChecks{"All Checks Pass?"}
    
    StatusChecks -->|No| BlockMerge["Block Merge: Post Diagnostic Logs to PR"]
    StatusChecks -->|Yes| PeerReview["Peer Review Gate: Senior Engineer Inspection"]
    
    PeerReview --> Approval{"Approved & Signed Off?"}
    Approval --> FastForward["Linear Squash & Merge to Main Branch"]
```

---

## Anatomy of a Standard Pull Request

A well-structured PR minimizes review latency and provides clear historical context.

### Standard Sections:
1. **Summary & Rationale**: Concise description of changes and motivations.
2. **Key Adjustments**: Bulleted breakdown of architectural modifications.
3. **Verification**: Terminal output, test run logs, or reproduction steps.
4. **Issue Linkage**: Reference to tracking issues (`Closes #42`).

```markdown
## Summary
Implements JWT token refresh rotation to eliminate session drops during token expiration windows.

## Changes Made
- Added Redis-backed token blacklist with 15-minute TTL.
- Updated `useAuthStore` interceptor in frontend to retry 401 requests once.
- Added comprehensive unit tests covering token replay attacks.

## Verification
- Ran `npm run test:auth` (All 14 tests passing).
- Verified session refresh flow in staging environment.
```

---

## GitHub CLI (`gh`) Workflows

```bash
# Authenticate GitHub CLI
gh auth login

# Create a PR interactively from terminal
gh pr create --title "feat(auth): token refresh rotation" --body "Closes #42"

# View status of CI checks on your PR
gh pr checks

# Checkout a teammate's PR locally
gh pr checkout 104

# Review and approve a PR directly from CLI
gh pr review 104 --approve --body "Verified implementation."

# Squash and merge PR, then delete remote branch
gh pr merge 104 --squash --delete-branch
```

---

## Common Mistakes & Troubleshooting

| Mistake | Why It Happens | How to Fix It |
| :--- | :--- | :--- |
| **Giant 2,000-line PRs** | Working for weeks on one branch without splitting tasks. | Keep PRs focused on one logical change (ideally under 300–400 lines) so reviewers can spot bugs easily. |
| **Opening a PR with failing tests or linter errors** | Pushing before running local checks. | Always run `npm test` / `pytest` / linter locally before requesting review. |
| **Empty PR description** | Leaving reviewers to guess *why* the code was changed. | Fill out Summary, Changes Made, and Verification steps (including screenshots for UI changes). |

---

## Study Check & Practice Exercises

### Self-Test Questions

1. **Why is a smaller, focused PR better than one huge PR containing 5 features?**
   <details>
   <summary>Reveal Answer</summary>
   Smaller PRs are faster to review, easier to test, less likely to hide subtle bugs, and much easier to revert if something goes wrong in production.
   </details>

2. **What does `Closes #42` in a PR description do on GitHub?**
   <details>
   <summary>Reveal Answer</summary>
   It links the PR to Issue #42 and automatically closes Issue #42 when the PR is merged into the default branch.
   </details>

3. **How can you test a teammate's PR on your own computer using `gh`?**
   <details>
   <summary>Reveal Answer</summary>
   Run <code>gh pr checkout &lt;PR_NUMBER&gt;</code>.
   </details>

### Hands-On Mini-Exercise (10 Minutes)
1. Install `gh` (`brew install gh` / `winget install GitHub.cli` / `sudo apt install gh`) and run `gh auth status`.
2. Run `gh pr list` inside any open-source repo you have cloned to inspect how real contributors title and format their PRs.

---

## References & Next Steps

- [GitHub CLI (`gh`) Manual](https://cli.github.com/manual/)
- **Next Guide**: [Git Security, SSH Keys & Cryptographic Commit Signing](./git-security-and-gpg.md)

---

## Contributor Challenges
- [ ] Guide on configuring `.github/CODEOWNERS` for automated reviewer assignments.
- [ ] Standards for constructive, asynchronous code review discussions.
