# Git Security, SSH Keys & Cryptographic Commit Signing

> **Difficulty**: Intermediate  
> **Estimated Study Time**: 20 minutes  
> **Prerequisites**: [Git Workflow & Branching Strategies](./git-workflow-and-branching.md)  
> **Target Outcome**: Understand why unsigned Git commits can be impersonated, and configure SSH-based commit signing so every commit you push carries a "Verified" badge.

---

## Why This Matters (Plain-English Introduction)

By default, Git trusts whatever name and email you type into `git config`. Anyone on earth can set `user.name = "Linus Torvalds"` and make a commit that *looks* like it came from someone else.

**Commit signing** solves this using **public-key cryptography**. When you sign a commit with your private SSH key, Git attaches a mathematical signature to the commit. GitHub checks that signature against your public key—and if it matches, your commit gets a green **Verified** badge proving it truly came from you and wasn't tampered with.

---

## Core Vocabulary (Beginner Glossary)

| Term | Plain-English Meaning |
| :--- | :--- |
| **Public Key (`*.pub`)** | A key you can safely share with the world (upload to GitHub). Others use it to verify your signatures. |
| **Private Key (`id_ed25519`)** | A secret key that **never** leaves your computer. You use it to create signatures and authenticate. |
| **Ed25519** | A modern, fast, and highly secure cryptographic key algorithm recommended for SSH authentication and Git signing. |
| **Commit Provenance** | Proof of *who* actually authored a commit and that it has not been altered since it was signed. |
| **Secret Scanner** | A tool (like `trufflehog` or `gitleaks`) that scans commits for accidentally committed API keys, passwords, or `.env` secrets. |

---

## Technical Architecture: Cryptographic Commit Verification Pipeline

Commit signing embeds an asymmetric digital signature directly inside the raw Git commit object buffer:

```mermaid
graph TD
    CommitPayload["Git Commit Buffer: tree, parent, author, committer, message"] --> PrivateKey["Developer Private Key: Ed25519 (~/.ssh/id_ed25519)"]
    
    PrivateKey --> DigitalSignature["Generate Digital Signature (Ed25519 / SSH-SIG)"]
    DigitalSignature --> SignedObject["Embed 'gpgsig' Header into Git Commit Object"]
    
    SignedObject --> GitPush["git push origin main"]
    GitPush --> GitHubServer["GitHub Remote Repository Hook"]
    
    GitHubServer --> KeyLookup["Lookup Author's Registered Public Key Ring"]
    KeyLookup --> VerificationGate{"Verify Signature: Hash(Commit) == Decrypt(Sig, PubKey)"}
    
    VerificationGate -->|Valid Signature| VerifiedBadge["Status: VERIFIED (Green Badge)"]
    VerificationGate -->|Mismatch / Unsigned| UnverifiedStatus["Status: UNVERIFIED / REJECTED"]
```

---

## Importance of Commit Signing

Without cryptographic signing, git commit metadata can be arbitrarily forged:
```bash
git config user.name "Linus Torvalds"
git config user.email "torvalds@linux-foundation.org"
```
Cryptographic signatures guarantee identity and provenance for every commit pushed to remote repositories.

---

## SSH-Based Commit Signing (Git 2.34+)

Modern Git supports SSH keys directly for commit signatures:

### 1. Configure Git to Use SSH Signing:
```bash
git config --global gpg.format ssh
git config --global user.signingkey ~/.ssh/id_ed25519.pub
git config --global commit.gpgsign true
```

### 2. Add Signing Key to GitHub:
1. Export public key:
   ```bash
   cat ~/.ssh/id_ed25519.pub
   ```
2. Navigate to **GitHub Settings -> SSH and GPG Keys -> New SSH Key**.
3. Set **Key type** to **Signing Key**.
4. Paste the public key and save.

All subsequent commits will display the verified badge on GitHub.

---

## Preventing Credential Exposure

Integrate automated secret scanners into pre-commit workflows:

```bash
# Scan repository for secrets prior to push
trufflehog git file://. --since-commit HEAD~10
```

---

## Common Mistakes & Troubleshooting

| Mistake | Why It Happens | How to Fix It |
| :--- | :--- | :--- |
| **Adding SSH key only as "Authentication Key"** | GitHub separates **Authentication Keys** (for `git push`) and **Signing Keys** (for `Verified` badges). | Upload the same `.pub` key a second time on GitHub with **Key type** set to **Signing Key**. |
| **`error: gpg.ssh.defaultKeyCommand` or `ssh-keygen` not found** | Using an outdated Git version (&lt; 2.34). | Run `git --version` and upgrade Git to 2.34+ (or latest). |
| **Accidentally committing `.env` or API keys** | Running `git add .` without a `.gitignore` entry for `.env`. | Add `.env` to `.gitignore` immediately, rotate/revoke the leaked key, and never rely on just deleting it in a later commit. |

---

## Study Check & Practice Exercises

### Self-Test Questions

1. **Why is `git config user.email` alone not proof of who made a commit?**
   <details>
   <summary>Reveal Answer</summary>
   Anyone can type any name or email into <code>git config</code>. Only a cryptographic signature proves the author possessed the private key.
   </details>

2. **Which file should NEVER be shared or committed to GitHub: `id_ed25519` or `id_ed25519.pub`?**
   <details>
   <summary>Reveal Answer</summary>
   <code>id_ed25519</code> (the private key) must never leave your machine. Only <code>id_ed25519.pub</code> (the public key) is uploaded to GitHub.
   </details>

3. **If you accidentally push an API key to a public repo, is deleting the file in a new commit enough?**
   <details>
   <summary>Reveal Answer</summary>
   No! The secret still exists in Git's commit history. You must immediately revoke/rotate the API key on the provider's dashboard.
   </details>

### Hands-On Mini-Exercise (10 Minutes)
1. Check if you already have an Ed25519 SSH key with `ls ~/.ssh/id_ed25519.pub` (if not, generate one with `ssh-keygen -t ed25519 -C "your_email@example.com"`).
2. Configure SSH commit signing locally (`gpg.format ssh`, `user.signingkey`, `commit.gpgsign true`).
3. Make a test commit in a scratch repo and run `git log --show-signature -n 1`.

---

## References & Next Steps

- [GitHub Docs: Telling Git about your SSH signing key](https://docs.github.com/en/authentication/managing-commit-signature-verification/telling-git-about-your-signing-key)
- **Next Track**: [Track 03: Code Craft & Architecture](../03-code-craft-and-architecture/README.md)

---

## Contributor Challenges
- [ ] Hardware Security Key (YubiKey) GPG commit signing guide.
- [ ] Pre-commit hook setup with automated Gitleaks verification.
