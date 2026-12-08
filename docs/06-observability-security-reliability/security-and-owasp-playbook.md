# Application Hardening & OWASP Security Playbook

> **Difficulty**: Beginner to Intermediate  
> **Estimated Study Time**: 30 minutes  
> **Prerequisites**: [Authentication Architecture](../04-fullstack-and-api-engineering/auth-and-session-management.md) and [Database Mastery](../04-fullstack-and-api-engineering/database-mastery-and-indexing.md)  
> **Target Outcome**: Understand the most common real-world web vulnerabilities (IDOR, SQL Injection, XSS) and apply defense-in-depth protections.

---

## Why This Matters (Plain-English Introduction)

Security is not something you "sprinkle on" the day before launch. Most data breaches happen because of simple, preventable mistakes: forgetting to check whether User A actually owns Document #103, gluing user input directly into a SQL string, or rendering unescaped HTML from a user's profile bio.

The **OWASP Top 10** is the industry-standard checklist of the most dangerous web security risks. By building **defense-in-depth** (multiple layers of protection from the edge firewall down to parameterized SQL queries), a single mistake won't expose your entire database.

---

## Core Vocabulary (Beginner Glossary)

| Term | Plain-English Meaning |
| :--- | :--- |
| **OWASP** | Open Worldwide Application Security Project—a non-profit that publishes the definitive Top 10 web security risks list. |
| **IDOR (Insecure Direct Object Reference)** | A bug where changing an ID in a URL (e.g., `/invoices/102` -> `/invoices/103`) lets a user view someone else's private data. |
| **SQL Injection (SQLi)** | Tricking a database into running attacker-controlled SQL by concatenating raw user input into a query string. |
| **XSS (Cross-Site Scripting)** | Injecting malicious `<script>` tags into a webpage so they run inside other users' browsers and steal cookies/data. |
| **CSP (Content Security Policy)** | An HTTP header telling the browser *which* scripts and domains are allowed to run on your page, blocking injected scripts. |
| **WAF (Web Application Firewall)** | A shield in front of your server (e.g., Cloudflare) that blocks common attack traffic and DDoS floods automatically. |

---

## Technical Architecture: Defense-in-Depth Application Security Perimeter

Security cannot rely on a single defensive layer. Production systems enforce layered, zero-trust cryptographic and behavioral gates:

```mermaid
graph TD
    PublicInternet[Untrusted Public Internet / Threat Actors] --> EdgeFirewall[Layer 1: Edge WAF & DDoS Mitigation: Cloudflare / AWS Shield]
    
    EdgeFirewall --> NetworkGateway[Layer 2: API Gateway: TLS 1.3 Termination & Rate Limiting]
    NetworkGateway --> AuthGate[Layer 3: Authentication & Scope Authorization: OAuth2 / RBAC]
    
    AuthGate --> AppFirewall[Layer 4: Ingress Schema Validation & Sanitization: Anti-XSS / Zod]
    
    subgraph Data & Storage Security Layer
        AppFirewall --> ORMQuery[Layer 5: Parameterized SQL Prepared Statements: Anti-SQLi]
        ORMQuery --> TenantScope[Layer 6: Tenant Isolation & IDOR Invariant: WHERE tenant_id = $X]
        TenantScope --> EncryptedDB[(Layer 7: Database Encrypted at Rest: AES-256-GCM / SQLCipher)]
    end
```

---

## OWASP Top Security Mitigations

### 1. Broken Access Control & IDOR
- Attack Vector: Changing `GET /api/documents/102` to `GET /api/documents/103` to access cross-tenant records.
- Countermeasure: Always enforce tenant and user ownership within query constraints:
  ```sql
  SELECT * FROM documents WHERE id = $1 AND organization_id = $2;
  ```

### 2. Injection Vulnerabilities
- Countermeasure: Use parameterized SQL queries and validated ORM schemas exclusively.

### 3. Cross-Site Scripting (XSS)
- Countermeasure: Context-aware HTML escaping, strict Content Security Policy (CSP), and avoiding unsafe DOM manipulation.

### 4. HTTP Security Headers
Configure hardened HTTP response headers (e.g. using `helmet` in Node.js):

```typescript
import helmet from 'helmet';
import express from 'express';

const app = express();
app.use(helmet({
  contentSecurityPolicy: {
    directives: {
      defaultSrc: ["'self'"],
      scriptSrc: ["'self'"],
      objectSrc: ["'none'"],
      upgradeInsecureRequests: [],
    },
  },
  crossOriginEmbedderPolicy: true,
  hsts: { maxAge: 31536000, includeSubDomains: true, preload: true },
}));
```

---

## Common Mistakes & Troubleshooting

| Mistake | Why It Happens | How to Fix It |
| :--- | :--- | :--- |
| **Checking ownership only on the frontend** | Hiding an "Edit" button in React does not stop someone from calling `DELETE /api/docs/103` with `curl`. | Always enforce `WHERE id = $1 AND user_id = $2` in your backend SQL query. |
| **String interpolation in SQL (`\`SELECT * FROM users WHERE id = ${id}\``)** | Attackers can pass `1 OR 1=1` to dump the whole table. | Always use parameterized queries (`$1`, `?`) or a query builder/ORM (Prisma, Drizzle). |
| **Using `dangerouslySetInnerHTML` with user input** | Allows attackers to inject `<script>` tags (XSS) into other users' browsers. | Never render raw user HTML; if rich text is needed, sanitize it with DOMPurify first. |

---

## Study Check & Practice Exercises

### Self-Test Questions

1. **What is an IDOR vulnerability, and how do you prevent it?**
   <details>
   <summary>Reveal Answer</summary>
   IDOR (Insecure Direct Object Reference) happens when a user changes an ID in a URL/request to access another user's record. Prevent it by scoping every database query to the authenticated user's <code>user_id</code> or <code>organization_id</code>.
   </details>

2. **Why do parameterized SQL queries (`WHERE email = $1`) stop SQL Injection?**
   <details>
   <summary>Reveal Answer</summary>
   The database treats <code>$1</code> strictly as data, never as executable SQL syntax—even if the user types quotes or SQL keywords.
   </details>

3. **What does the `helmet` middleware add to an Express app?**
   <details>
   <summary>Reveal Answer</summary>
   Hardened HTTP security headers such as Content Security Policy (CSP), HSTS, and X-Content-Type-Options.
   </details>

### Hands-On Mini-Exercise (10 Minutes)
Review one API route in a project you have built (or an example repo) and check three things:
1. Does it validate inputs with a schema (like Zod)?
2. Does it use parameterized queries?
3. Does it verify that the logged-in user actually owns the requested resource ID?

---

## References & Next Steps

- [OWASP Top 10 Official Project](https://owasp.org/www-project-top-ten/)
- **Next Guide**: [Observability: Structured Logging, Metrics & OpenTelemetry](./observability-metrics-tracing.md)

---

## Contributor Challenges
- [ ] CORS misconfiguration vectors and security hardening.
- [ ] Distributed rate limiting and DDoS mitigation with Cloudflare and Redis.
