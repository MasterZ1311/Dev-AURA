# Authentication Architecture, OAuth2 & Session Management

> **Difficulty**: Intermediate to Advanced  
> **Estimated Study Time**: 30 minutes  
> **Prerequisites**: [Production API Design Standards & Best Practices](./backend-and-api-design.md)  
> **Target Outcome**: Understand how login systems actually remember who you are across stateless HTTP requests, and implement secure sessions or rotating JWTs.

---

## Why This Matters (Plain-English Introduction)

HTTP is **stateless**—every time your browser loads a new page or calls an API, the server has total amnesia and forgets who you are. **Authentication** proves who you are once (via password, passkey, or Google login), and **session management** gives your browser a tamper-proof pass so you do not have to type your password on every single click.

If you store that pass in the wrong place (like `localStorage` where malicious JavaScript can steal it) or forget to rotate refresh tokens, attackers can hijack user accounts. This guide breaks down the two main approaches—server sessions and JWTs—in plain English.

---

## Core Vocabulary (Beginner Glossary)

| Term | Plain-English Meaning |
| :--- | :--- |
| **Authentication (AuthN)** | Proving *who* you are (e.g., logging in with email + password). |
| **Authorization (AuthZ)** | Checking *what* you are allowed to do (e.g., "Can this user delete Post #5?"). |
| **Session Cookie** | A random ID stored in a browser cookie (`HttpOnly`) that points to user info saved in Redis or a database on the server. |
| **JWT (JSON Web Token)** | A self-contained, cryptographically signed string carrying user info (claims like `userId` and `exp`) so the server can verify it without a database lookup. |
| **`HttpOnly` Flag** | A cookie setting that blocks JavaScript (`document.cookie`) from reading the cookie, protecting against XSS token theft. |
| **`SameSite=Strict` / `Lax`** | A cookie setting that prevents third-party websites from tricking the browser into sending your cookie (defending against CSRF attacks). |
| **Refresh Token Rotation** | Issuing a brand-new refresh token every time the old one is used, and immediately invalidating the old one so stolen tokens are caught. |

---

## Sessions vs JWT Tokens

| Evaluation Dimension | HttpOnly Cookie Sessions | Stateless JWTs |
| :--- | :--- | :--- |
| **Revocation** | Instant (delete session record in Redis/DB) | Requires token blacklist or awaiting expiration |
| **Payload Size** | Minimal (~32-byte session identifier) | Larger (encoded claims and signatures ~1KB) |
| **Standard Usage** | Monoliths, SSR web apps, SaaS dashboards | Microservices, third-party API clients, mobile apps |

---

## Token Rotation Architecture

When utilizing JWTs for SPAs or mobile clients:
1. **Access Token (Short-lived)**: 10-15 minutes, stored in memory.
2. **Refresh Token (Long-lived)**: 7-30 days, stored in `HttpOnly, Secure, SameSite=Strict` cookie.
3. **Rotation Policy**: Each refresh token issuance invalidates previous refresh tokens.

```mermaid
sequenceDiagram
    participant Client
    participant Server
    participant Redis

    Client->>Server: POST /api/auth/refresh (Cookie: refreshToken_v1)
    Server->>Redis: Check if refreshToken_v1 is active
    Redis-->>Server: Token Valid
    Server->>Redis: Revoke refreshToken_v1 & Save refreshToken_v2
    Server-->>Client: Set-Cookie: refreshToken_v2 + Body: { accessToken_v2 }
```

---

## Common Mistakes & Troubleshooting

| Mistake | Why It Happens | How to Fix It |
| :--- | :--- | :--- |
| **Storing JWTs in `localStorage`** | Easy to write `localStorage.setItem('token', ...)` in tutorials. | Any third-party script or XSS bug can read `localStorage`. Store refresh tokens in `HttpOnly, Secure, SameSite=Strict` cookies and short-lived access tokens in memory. |
| **Putting sensitive secrets inside a JWT payload** | Confusing *signing* with *encryption*. | Anyone can base64-decode a JWT payload! Only put public IDs/roles (`sub`, `role`) in a JWT, never passwords or PII. |
| **Long-lived access tokens (e.g., 30 days) with no revocation** | Cannot log out a compromised user for a month. | Keep access tokens short (10–15 minutes) and rotate refresh tokens on the server. |

---

## Study Check & Practice Exercises

### Self-Test Questions

1. **If you need to log out a user immediately across all devices, which is simpler: HttpOnly Cookie Sessions or Stateless JWTs?**
   <details>
   <summary>Reveal Answer</summary>
   HttpOnly Cookie Sessions, because you simply delete the session row in Redis/DB and the user is logged out on the very next request.
   </details>

2. **What does the `HttpOnly` cookie flag protect against?**
   <details>
   <summary>Reveal Answer</summary>
   It prevents client-side JavaScript (including XSS payloads) from reading the cookie via <code>document.cookie</code>.
   </details>

3. **Can anyone read the data inside a standard JWT?**
   <details>
   <summary>Reveal Answer</summary>
   Yes! A standard JWT is Base64-encoded, not encrypted. The signature only proves it wasn't tampered with.
   </details>

### Hands-On Mini-Exercise (10 Minutes)
1. Go to [jwt.io](https://jwt.io/) and paste a sample JWT to inspect the three parts (Header, Payload, Signature).
2. Notice how the Payload is immediately readable without any secret key—confirming why you must never store secrets in a JWT.

---

## References & Next Steps

- [OWASP Authentication Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/Authentication_Cheat_Sheet.html)
- **Next Track**: [Track 05: DevOps, CI/CD & Cloud](../05-devops-cicd-and-cloud/README.md)

---

## Contributor Challenges
- [ ] PKCE (Proof Key for Code Exchange) flow for Single Page Applications.
- [ ] Passkey / WebAuthn implementation guide.
