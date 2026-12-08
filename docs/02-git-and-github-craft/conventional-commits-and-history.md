# Conventional Commits & Linear History Management

> **Difficulty**: Beginner to Intermediate  
> **Estimated Study Time**: 25 minutes  
> **Prerequisites**: [Git Workflow & Branching Strategies](./git-workflow-and-branching.md)  
> **Target Outcome**: Write structured, meaningful commit messages and clean up messy work-in-progress commits using interactive rebase (`git rebase -i`).

---

## Why This Matters (Plain-English Introduction)

Six months from now, a bug will appear in production, and you (or a teammate) will run `git log` to figure out *why* a line of code was changed. If the commit history says `"fix"`, `"wip"`, `"asdf"`, and `"updates"`, nobody knows what happened.

**Conventional Commits** is a simple, universal naming convention for commit messages (like `feat(auth): add password reset`). Not only does it make your Git history readable like a changelog, it also lets automated tools bump version numbers (`v1.0.0` -> `v1.1.0`) and generate release notes automatically.

---

## Core Vocabulary (Beginner Glossary)

| Term | Plain-English Meaning |
| :--- | :--- |
| **Commit** | A permanent snapshot of your staged changes with a unique ID (hash) and a message explaining *why* the change was made. |
| **DAG (Directed Acyclic Graph)** | The mathematical tree/chain structure Git uses where each commit points back to its parent commit. |
| **Type (`feat`, `fix`, `docs`)** | The category prefix at the start of a Conventional Commit that tells humans and tools what kind of change this is. |
| **Scope (`(api)`, `(ui)`)** | An optional label in parentheses showing which part of the project was changed. |
| **Interactive Rebase (`git rebase -i`)** | A Git command that opens a text editor letting you edit, reorder, delete, or combine (squash) your recent local commits. |
| **Semantic Versioning (SemVer)** | Version numbers formatted as `MAJOR.MINOR.PATCH` (e.g., `2.1.4`): `fix` bumps PATCH, `feat` bumps MINOR, breaking changes bump MAJOR. |

---

## Technical Architecture: Git Object DAG and Linear History Lifecycle

Git models history as a cryptographic Directed Acyclic Graph (DAG) of immutable commit objects. Conventional Commits and interactive rebases rewrite history to maintain linear, bisectable project timelines:

```mermaid
graph LR
    subgraph Feature Development Branch
        C1["c1: feat(api): add auth endpoint"] --> C2["c2: fix: typo in token parsing"]
        C2 --> C3["c3: chore: update test fixtures"]
    end
    
    subgraph Interactive Rebase: Squashing & Reordering
        C1 & C2 & C3 -.->|git rebase -i HEAD~3: squash & reword| CleanC["c1_clean: feat(api): add jwt token authentication"]
    end
    
    subgraph Linear Main Branch
        BaseCommit["main: release v1.0.0"] --> CleanC
        CleanC --> SemanticRelease["Automated Semantic Release: v1.1.0 Bump & Changelog Generation"]
    end
```

---

## Conventional Commit Structure

```text
<type>[optional scope]: <description>

[optional body]

[optional footer(s)]
```

### Primary Commit Types:
- `feat`: A new user-facing feature or API endpoint.
- `fix`: A bug fix.
- `docs`: Documentation changes only.
- `refactor`: Code change that neither fixes a bug nor adds a feature.
- `perf`: Performance optimization.
- `test`: Adding missing tests or correcting existing tests.
- `chore`: Tooling, dependencies, build tasks, repository maintenance.

---

## Examples: Ambiguous vs Standardized Commits

| Ambiguous Message | Standardized Conventional Commit |
| :--- | :--- |
| `fixed stuff` | `fix(auth): handle expired refresh token race condition` |
| `updates` | `feat(billing): integrate stripe webhook handler for recurring subscriptions` |
| `cleanup` | `refactor(db): migrate connection pooling from singleton to dependency injection` |
| `wip` | `feat(api): scaffold user endpoints with zod schema validation` |

---

## Interactive Rebase (`git rebase -i`)

To rewrite, reorder, squash, or edit the last 4 commits:

```bash
git rebase -i HEAD~4
```

Editor command options:
```text
pick e3b4f1a feat(ui): add payment modal markup
squash a1c8d2e fix typo in button label
squash f4a2b9c adjust modal padding
pick 9b8d1e2 feat(api): connect modal to checkout endpoint

# Commands:
# p, pick = use commit
# r, reword = use commit, but edit commit message
# e, edit = use commit, but stop for amending
# s, squash = meld into previous commit
# d, drop = remove commit
```

---

## Common Mistakes & Troubleshooting

| Mistake | Why It Happens | How to Fix It |
| :--- | :--- | :--- |
| **Squashing the very first (`pick`) commit** | Every `squash` must fold *upward* into a `pick` above it. | Always leave the top commit as `pick` and mark subsequent commits as `squash` (or `fixup`). |
| **Rebasing commits already pushed to `main`** | Rewriting shared history breaks everyone else's local copies. | Only run `git rebase -i` on local commits or your personal feature branch before merging. |
| **Writing past-tense or vague subjects** | e.g., `"fixed bug"` instead of `"fix(auth): prevent token expiry crash"`. | Use imperative mood ("add", "fix", "remove") as if completing the sentence: *"If applied, this commit will..."* |

---

## Study Check & Practice Exercises

### Self-Test Questions

1. **In Conventional Commits, what is the difference between `feat:` and `fix:` for automated versioning?**
   <details>
   <summary>Reveal Answer</summary>
   <code>fix:</code> triggers a PATCH bump (e.g., 1.0.0 -&gt; 1.0.1), while <code>feat:</code> triggers a MINOR bump (e.g., 1.0.0 -&gt; 1.1.0).
   </details>

2. **What does `squash` do in `git rebase -i`?**
   <details>
   <summary>Reveal Answer</summary>
   It combines the commit's changes into the commit above it and lets you edit the combined commit message.
   </details>

3. **When should you NEVER run `git rebase -i`?**
   <details>
   <summary>Reveal Answer</summary>
   On shared branches like <code>main</code> where other developers have already pulled those commits.
   </details>

### Hands-On Mini-Exercise (10 Minutes)
1. Rewrite these 3 vague messages into Conventional Commits: `"updated readme"`, `"fixed login crash"`, `"added dark mode toggle"`.
2. In a test repo, make 3 small commits (`wip 1`, `wip 2`, `wip 3`) and run `git rebase -i HEAD~3` to squash them into one clean `feat(demo): add sample module` commit.

---

## References & Next Steps

- [Conventional Commits Official Specification](https://www.conventionalcommits.org/)
- **Next Guide**: [Pull Request Etiquette & GitHub CLI (`gh`)](./pr-etiquette-and-code-reviews.md)

---

## Contributor Challenges
- [ ] Guide on integrating `commitlint` and `husky` for pre-commit commit message enforcement.
- [ ] Guide on automated releases with `semantic-release` or `changesets`.
