# Git Workflow & Branching Strategies

> **Difficulty**: Beginner to Intermediate  
> **Estimated Study Time**: 25 minutes  
> **Prerequisites**: [Operating System & Toolchain Setup](../01-foundations-and-setup/os-and-toolchain-setup.md)  
> **Target Outcome**: Understand how Git branches work, compare Trunk-Based Development vs GitFlow, and manage a clean feature branch without breaking your team's `main` branch.

---

## Why This Matters (Plain-English Introduction)

Imagine editing a shared Google Doc with 10 teammates, where every time someone types a half-finished sentence, everyone else's screen crashes. That is what coding without **branches** feels like.

A **Git branch** is a safe, isolated copy of the project timeline where you can build a feature or fix a bug without touching the stable `main` branch. Once your work is tested and reviewed, you merge it back cleanly. Knowing how to keep your branch up-to-date—and how to avoid messy merge conflicts—is one of the most important day-to-day skills in software engineering.

---

## Visual Walkthrough

![Git Rebase vs Merge](../assets/visuals/02-git-rebase-vs-merge.gif)

## Core Vocabulary (Beginner Glossary)

| Term | Plain-English Meaning |
| :--- | :--- |
| **`main` (or Trunk)** | The primary, always-working branch of a repository. Production code usually deploys from here. |
| **Feature Branch** | A short-lived branch (e.g., `feat/user-profiles`) created off `main` for a single task. |
| **Merge** | Combining one branch's changes into another by creating a new "merge commit" that ties two histories together. |
| **Rebase** | Moving your branch's commits so they sit cleanly on top of the latest `main` commits, creating a straight-line history. |
| **Squash** | Combining multiple messy work-in-progress commits (like "wip", "fix typo") into one clean commit before merging. |
| **Force Push (`--force-with-lease`)** | Updating a remote branch after rewriting local history (like rebasing). `--force-with-lease` checks that nobody else pushed new commits first. |

---

## Trunk-Based Development vs GitFlow

In modern continuous deployment environments, **Trunk-Based Development** is standard practice.

```mermaid
gitGraph
    commit id: "v1.0.0"
    branch feat/auth-tokens
    checkout feat/auth-tokens
    commit id: "feat: add jwt verify"
    commit id: "test: auth unit tests"
    checkout main
    merge feat/auth-tokens id: "PR #102 Merged"
    commit id: "v1.1.0"
```

| Strategy | Ideal Use Case | Operational Tradeoffs |
| :--- | :--- | :--- |
| **Trunk-Based (Standard)** | High-frequency deployments, microservices | Requires short-lived branches (<2 days) and feature flags |
| **GitFlow** | Scheduled release cycles (e.g. mobile App Store releases) | High merge conflict overhead; complex branching hierarchy |

---

## Standard Feature Branch Lifecycle

### 1. Branching from Latest `main`
```bash
git checkout main
git pull --rebase origin main
git checkout -b feat/user-profiles
```

### 2. Maintaining Branch Freshness via Rebase
Avoid merge commits (`"Merge branch 'main' into feat/..."`) while developing:
```bash
git fetch origin
git rebase origin/main
```

### 3. Cleaning Commits Prior to Pull Request
Squash intermediate checkpoint commits into clean semantic units:
```bash
git rebase -i HEAD~3
```

---

## Force Push Safety

- Avoid `git push --force` (can overwrite upstream team changes).
- Use `git push --force-with-lease` (safely halts if remote ref contains uninspected commits).

---

## Common Mistakes & Troubleshooting

| Mistake | Why It Happens | How to Fix It |
| :--- | :--- | :--- |
| **Committing directly to `main`** | Forgetting to create a branch before writing code. | Before pushing, run `git checkout -b feat/my-fix` (your commits move to the new branch), then reset `main` if needed. |
| **Using `git push --force` on a shared branch** | Overwrites teammates' commits on the remote without warning. | Always use `git push --force-with-lease`, and only rewrite history on your own personal feature branches. |
| **Merge conflict panic during rebase** | Two branches edited the same lines. | Open the conflicted file, choose the right code between `<<<<<<<` and `>>>>>>>`, `git add <file>`, and run `git rebase --continue` (or `git rebase --abort` to cancel safely). |

---

## Study Check & Practice Exercises

### Self-Test Questions

1. **Why do modern teams prefer Trunk-Based Development over GitFlow for web apps?**
   <details>
   <summary>Reveal Answer</summary>
   Trunk-Based Development uses short-lived feature branches (&lt;2 days) merged frequently into <code>main</code>, avoiding painful long-lived branch merge conflicts and enabling continuous deployment.
   </details>

2. **What is the difference between `git push --force` and `git push --force-with-lease`?**
   <details>
   <summary>Reveal Answer</summary>
   <code>--force</code> blindly overwrites the remote branch. <code>--force-with-lease</code> refuses to push if someone else added new commits to the remote branch since your last fetch.
   </details>

3. **If you start a `git rebase` and get confused by conflicts, how do you safely return to how things were before?**
   <details>
   <summary>Reveal Answer</summary>
   Run <code>git rebase --abort</code>.
   </details>

### Hands-On Mini-Exercise (10 Minutes)
1. Create a temporary practice folder (`mkdir git-practice && cd git-practice && git init`).
2. Make an initial commit on `main`, then create a branch `git checkout -b feat/hello`.
3. Add a file, commit it, switch back to `main`, add a different file, and practice rebasing `feat/hello` onto `main` (`git checkout feat/hello && git rebase main`).

---

## References & Next Steps

- [Atlassian Git Tutorials: Comparing Workflows](https://www.atlassian.com/git/tutorials/comparing-workflows)
- **Next Guide**: [Conventional Commits & Linear History Management](./conventional-commits-and-history.md)

---

## Contributor Challenges
- [ ] Comparison table of Git Worktrees versus Git Stashing.
- [ ] Interactive walkthrough for resolving three-way merge conflicts.
