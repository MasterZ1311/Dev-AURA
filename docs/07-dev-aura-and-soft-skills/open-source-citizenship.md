# Open Source Citizenship & Collaboration Etiquette

> **Difficulty**: Beginner to Intermediate  
> **Estimated Study Time**: 20 minutes  
> **Prerequisites**: [Pull Request Etiquette & GitHub CLI](../02-git-and-github-craft/pr-etiquette-and-code-reviews.md)  
> **Target Outcome**: Make your first high-quality open-source contribution without annoying maintainers—and turn public GitHub work into real-world experience.

---

## Why This Matters (Plain-English Introduction)

Contributing to open-source software is one of the fastest ways for a beginner or student to learn production engineering. You get free code reviews from experienced maintainers and real-world Git experience.

However, maintainers are often volunteers with limited time. Opening a huge unrequested PR or posting `"fix this please"` without reproduction steps will get your PR closed. Following simple open-source etiquette makes maintainers excited to review and merge your work.

---

## Core Vocabulary (Beginner Glossary)

| Term | Plain-English Meaning |
| :--- | :--- |
| **Fork** | Your personal copy of someone else's GitHub repository under your own account where you have permission to push branches. |
| **Upstream** | The original repository you forked from (e.g., `MasterZ1311/Aura`). |
| **`CONTRIBUTING.md`** | The rulebook file inside a repo explaining how to run tests, format code, and submit PRs. |
| **Minimal Reproduction** | The smallest possible code snippet or command that triggers a bug so maintainers can see it immediately. |
| **`good first issue`** | A GitHub issue label specifically tagged by maintainers as welcoming and well-scoped for newcomers. |

---

## Technical Architecture: Open-Source Contribution Lifecycle

High-value open-source contributions follow a disciplined lifecycle that respects maintainer bandwidth:

```mermaid
graph TD
    IdentifyNeed[Identify Bug / Improvement / Good First Issue] --> SearchRepo[Search Prior Issues & RFC Discussions]
    
    SearchRepo --> ForkRepo[Fork Repository & Clone Locally]
    ForkRepo --> TestBranch[Create Topic Branch: fix/issue-123]
    
    TestBranch --> WriteCode[Implement Atomic Solution + Failing Test Fix]
    WriteCode --> LocalVerification[Run Test Suite & Linters: npm test / cargo test]
    
    LocalVerification --> OpenPR[Submit Pull Request with Minimal Reproduction]
    
    subgraph Maintainer Triage & CI Pipeline
        OpenPR --> AutomatedCI{CI Quality Gates Pass?}
        AutomatedCI -->|No| FixFeedback[Address Automated Failures Promptly]
        FixFeedback --> OpenPR
        
        AutomatedCI -->|Yes| MaintainerReview[Maintainer Code Review & Sign-off]
        MaintainerReview --> MergeUpstream[Merge into Upstream Main Branch]
    end
```

---

## Standards of Open Source Collaboration

1. **Review Contributing Guidelines First**: Inspect `CONTRIBUTING.md`, style guides, and PR requirements prior to opening pull requests.
2. **Search Prior Issues**: Avoid duplicate submissions by searching open and closed issues beforehand.
3. **Provide Minimal Reproductions**: When reporting bugs, attach a minimal reproducible repository or environment script.
4. **Respect Maintainer Capacity**: Provide clear context and communicate constructively.

---

## Identifying Contribution Opportunities

- Search for issues labeled `good first issue` or `help wanted`.
- Improve documentation, test coverage, and typing definitions.
- Progress toward resolving architectural bugs and feature requests.

---

## Common Mistakes & Troubleshooting

| Mistake | Why It Happens | How to Fix It |
| :--- | :--- | :--- |
| **Opening a huge PR without reading `CONTRIBUTING.md`** | Skipping setup/lint rules causes CI failures and wasted maintainer time. | Always read `CONTRIBUTING.md` and run `npm test` / linters locally before pushing. |
| **Reporting a bug with "It doesn't work"** | Maintainers cannot fix what they cannot reproduce. | Include OS, version, exact error log, and a minimal code snippet that reproduces the bug. |
| **Editing unrelated files or formatting the whole repo** | Running an auto-formatter on files you didn't touch creates huge noisy diffs. | Keep your PR strictly scoped to the issue you are solving. |

---

## Study Check & Practice Exercises

### Self-Test Questions

1. **Before opening a new GitHub Issue or PR on an open-source repo, what two things should you check first?**
   <details>
   <summary>Reveal Answer</summary>
   Read <code>CONTRIBUTING.md</code> and search existing open/closed issues to make sure it isn't already reported or solved.
   </details>

2. **What is the difference between your `fork` and `upstream`?**
   <details>
   <summary>Reveal Answer</summary>
   Your <code>fork</code> is your personal copy on GitHub; <code>upstream</code> is the original repository maintained by the project team.
   </details>

### Hands-On Mini-Exercise (10 Minutes)
1. Browse GitHub for any project you like and filter Issues by `label:"good first issue"`.
2. Read the project's `CONTRIBUTING.md` and see what local test command they require before opening a PR.

---

## References & Next Steps

- [First Contributions Guide](https://github.com/firstcontributions/first-contributions)
- **Next Guide**: [Technical Writing, ADRs & RFCs](./technical-writing-and-rfcs.md)

---

## Contributor Challenges
- [ ] Guide on effective issue triage and issue template automation.
- [ ] Sustainable maintenance strategies for open-source project leads.
