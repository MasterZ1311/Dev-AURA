# OWASP Security, Cryptography, and Security CLI Reference

> **Track 06 Reference Manual** — A complete, plain-English guide to the OWASP Top 10 vulnerabilities (with Vulnerable vs. Secure code), core cryptographic primitives, and the security CLI tools used to audit code, containers, secrets, and TLS certificates.

---

## Table of Contents

1. [OWASP Top 10 Vulnerabilities (Vulnerable vs. Secure)](#1-owasp-top-10-vulnerabilities-vulnerable-vs-secure)
2. [XSS and CSRF Deep Dive](#2-xss-and-csrf-deep-dive)
3. [Essential Cryptography Primitives](#3-essential-cryptography-primitives)
4. [Essential Security CLI Tools](#4-essential-security-cli-tools)
5. [Related Aura Guides](#5-related-aura-guides)

---

## 1. OWASP Top 10 Vulnerabilities (Vulnerable vs. Secure)

The **OWASP Top 10** is the industry-standard list of the most critical web application security risks. Below, every category is explained in plain English with a realistic vulnerable snippet and its secure replacement.

### A01: Broken Access Control (and IDOR)

- **Plain-English Meaning**: The application checks *who* you are (authentication), or forgets to check at all, and fails to verify *what* you are allowed to touch (authorization). **IDOR (Insecure Direct Object Reference)** is the classic example: changing `?orderId=1001` to `?orderId=1002` lets you read someone else's order.
- **Vulnerable Code (TypeScript / Express)**:

```typescript
// VULNERABLE: Trusts req.params.id without checking ownership
app.get('/api/invoices/:id', requireAuth, async (req, res) => {
  const invoice = await db.invoices.findUnique({
    where: { id: req.params.id },
  });
  return res.json(invoice);
});
```

- **Secure Code (TypeScript / Express)**:

```typescript
// SECURE: Scopes the query to the authenticated user's ID (or verifies role)
app.get('/api/invoices/:id', requireAuth, async (req, res) => {
  const invoice = await db.invoices.findFirst({
    where: {
      id: req.params.id,
      ownerId: req.user.id, // Enforces ownership at the data layer
    },
  });

  if (!invoice) {
    // Return 404 instead of 403 so attackers cannot enumerate valid IDs
    return res.status(404).json({ error: 'Invoice not found' });
  }
  return res.json(invoice);
});
```

---

### A02: Cryptographic Failures

- **Plain-English Meaning**: Sensitive data (passwords, credit cards, tokens, PII) is stored in plaintext, transmitted without TLS, or protected with broken algorithms (MD5, SHA-1, ECB mode, hardcoded keys).
- **Vulnerable Code (Python)**:

```python
# VULNERABLE: Fast, unsalted SHA-256 for passwords (crackable at billions/sec on GPU)
import hashlib

def hash_password(password: str) -> str:
    return hashlib.sha256(password.encode()).hexdigest()
```

- **Secure Code (Python)**:

```python
# SECURE: Memory-hard, salted Argon2id password hashing
from argon2 import PasswordHasher

ph = PasswordHasher(time_cost=3, memory_cost=65536, parallelism=4)

def hash_password(password: str) -> str:
    return ph.hash(password)

def verify_password(stored_hash: str, password: str) -> bool:
    return ph.verify(stored_hash, password)
```

---

### A03: Injection (SQL Injection & Command Injection)

- **Plain-English Meaning**: Untrusted user input is concatenated directly into a query or shell command, allowing the attacker to break out of data context and execute arbitrary SQL or OS commands.

#### SQL Injection

- **Vulnerable Code (Node.js)**:

```typescript
// VULNERABLE: String interpolation lets attacker pass "' OR '1'='1"
const user = await db.query(
  `SELECT id, email FROM users WHERE email = '${req.body.email}'`
);
```

- **Secure Code (Node.js)**:

```typescript
// SECURE: Parameterized query separates SQL code from user-supplied data
const user = await db.query(
  'SELECT id, email FROM users WHERE email = $1',
  [req.body.email]
);
```

#### OS Command Injection

- **Vulnerable Code (Node.js)**:

```typescript
// VULNERABLE: Passing user input to a shell lets attacker run "; rm -rf /"
import { exec } from 'node:child_process';

exec(`convert ${req.body.filename} output.png`);
```

- **Secure Code (Node.js)**:

```typescript
// SECURE: execFile passes arguments as an array without invoking a shell
import { execFile } from 'node:child_process';
import path from 'node:path';

const safeName = path.basename(req.body.filename);
execFile('convert', [safeName, 'output.png'], { shell: false });
```

---

### A04: Insecure Design

- **Plain-English Meaning**: Missing security controls in the architecture itself—not a coding typo, but a flawed business workflow (e.g., unlimited password reset attempts, negative quantities in a shopping cart, or trusting client-supplied prices).
- **Vulnerable Code (TypeScript)**:

```typescript
// VULNERABLE: Trusts totalPrice and quantity from the browser request
app.post('/api/checkout', async (req, res) => {
  const { items, totalPrice } = req.body;
  await chargeCard(req.user.id, totalPrice);
});
```

- **Secure Code (TypeScript)**:

```typescript
// SECURE: Validates positive integer quantities and computes prices server-side
app.post('/api/checkout', async (req, res) => {
  const items = CheckoutSchema.parse(req.body.items); // Zod: qty is int >= 1
  const dbProducts = await db.products.findManyByIds(items.map((i) => i.id));
  const totalCents = items.reduce((sum, item) => {
    const product = dbProducts.get(item.id);
    if (!product) throw new Error('Invalid product');
    return sum + product.priceCents * item.qty;
  }, 0);
  await chargeCard(req.user.id, totalCents);
});
```

---

### A05: Security Misconfiguration

- **Plain-English Meaning**: Default passwords left enabled, overly permissive CORS (`*` with credentials), verbose stack traces sent to users, unnecessary ports open, or missing security headers.
- **Vulnerable Code (TypeScript / Express)**:

```typescript
// VULNERABLE: Wildcard CORS + leaking internal stack traces
app.use(cors({ origin: '*', credentials: true }));
app.use((err, req, res, next) => {
  res.status(500).json({ error: err.message, stack: err.stack });
});
```

- **Secure Code (TypeScript / Express)**:

```typescript
// SECURE: Explicit allowlist CORS, Helmet headers, and opaque error responses
import helmet from 'helmet';

app.use(helmet());
app.use(cors({ origin: ['https://app.example.com'], credentials: true }));
app.use((err, req, res, next) => {
  req.log.error({ err, traceId: req.id }, 'Unhandled server error');
  res.status(500).json({ error: 'Internal server error', traceId: req.id });
});
```

---

### A06: Vulnerable and Outdated Components

- **Plain-English Meaning**: Your own code may be clean, but you import third-party packages, OS base images, or binaries with known CVEs (Common Vulnerabilities and Exposures).
- **Vulnerable Practice**: Pinning unmaintained dependencies (`"lodash": "4.17.15"`), never running `npm audit` / `trivy`, or using `node:latest` without digest pinning or security updates.
- **Secure Practice**:
  1. Commit lockfiles (`package-lock.json`, `pnpm-lock.yaml`, `Cargo.lock`, `poetry.lock`).
  2. Run `npm audit --audit-level=high` and `trivy fs .` in CI on every PR.
  3. Enable automated dependency PRs (Dependabot or Renovate).

---

### A07: Identification and Authentication Failures

- **Plain-English Meaning**: Weak password rules, brute-forceable login endpoints, predictable session IDs, missing MFA on privileged accounts, or accepting `alg: "none"` in JWT verification.
- **Vulnerable Code (TypeScript)**:

```typescript
// VULNERABLE: jwt.decode() does NOT verify the cryptographic signature
const payload = jwt.decode(token);
req.user = payload;
```

- **Secure Code (TypeScript)**:

```typescript
// SECURE: Explicitly verify signature, allowed algorithms, issuer, and audience
const payload = jwt.verify(token, process.env.JWT_PUBLIC_KEY!, {
  algorithms: ['EdDSA'],
  issuer: 'https://auth.example.com',
  audience: 'https://api.example.com',
});
```

---

### A08: Software and Data Integrity Failures

- **Plain-English Meaning**: Trusting code, plugins, CI/CD artifacts, or serialized data without verifying their cryptographic integrity (e.g., `curl ... | bash`, unverified webhooks, or unsafe deserialization).
- **Vulnerable Code (Python)**:

```python
# VULNERABLE: pickle.loads executes arbitrary code embedded in untrusted bytes
import pickle

data = pickle.loads(request.body)
```

- **Secure Code (Python)**:

```python
# SECURE: Parse strictly as JSON and validate structure with Pydantic
import json
from pydantic import BaseModel

class EventPayload(BaseModel):
    event_id: str
    amount_cents: int

payload = EventPayload(**json.loads(request.body))
```

---

### A09: Security Logging and Monitoring Failures

- **Plain-English Meaning**: Attacks happen and nobody notices because failed logins, privilege changes, and 403/500 spikes are not logged—or worse, sensitive secrets/passwords are written directly into log files.
- **Vulnerable Code (TypeScript)**:

```typescript
// VULNERABLE: Logs raw request body (contains password) and skips audit trail
console.log('Login attempt:', req.body);
```

- **Secure Code (TypeScript)**:

```typescript
// SECURE: Logs structured security event with actor, IP, outcome, and zero secrets
logger.warn({
  event: 'auth.login.failed',
  emailHash: sha256(req.body.email),
  ip: req.ip,
  userAgent: req.get('user-agent'),
  traceId: req.id,
});
```

---

### A10: Server-Side Request Forgery (SSRF)

- **Plain-English Meaning**: The server fetches a URL supplied by the user (e.g., webhook URL, avatar fetcher, PDF renderer). An attacker passes `http://169.254.169.254/latest/meta-data/` or `http://127.0.0.1:6379/` to pivot into your internal cloud metadata or private network.
- **Vulnerable Code (TypeScript)**:

```typescript
// VULNERABLE: Directly fetches any URL the user provides
const response = await fetch(req.body.webhookUrl);
```

- **Secure Code (TypeScript)**:

```typescript
// SECURE: Enforce HTTPS, resolve DNS first, and block private/loopback/link-local IPs
import dns from 'node:dns/promises';
import ipaddr from 'ipaddr.js';

async function safeFetch(rawUrl: string) {
  const url = new URL(rawUrl);
  if (url.protocol !== 'https:') throw new Error('Only HTTPS allowed');

  const { address } = await dns.lookup(url.hostname);
  const parsed = ipaddr.parse(address);
  if (parsed.range() !== 'unicast') {
    throw new Error(`Blocked non-public IP range: ${parsed.range()}`);
  }
  return fetch(url.toString(), { redirect: 'error' });
}
```

---

## 2. XSS and CSRF Deep Dive

Although folded into OWASP categories, **XSS** and **CSRF** remain two of the most common web exploits.

### Cross-Site Scripting (XSS)

- **Plain-English Meaning**: An attacker injects malicious JavaScript into a page viewed by other users. That script runs with the victim's cookies, localStorage, and session privileges.
- **Vulnerable Code (React / Browser)**:

```tsx
// VULNERABLE: Raw HTML injection executes <img src=x onerror=alert(1)>
function Bio({ html }: { html: string }) {
  return <div dangerouslySetInnerHTML={{ __html: html }} />;
}
```

- **Secure Code (React / Browser)**:

```tsx
// SECURE: Default JSX text interpolation auto-escapes HTML, or sanitize with DOMPurify
import DOMPurify from 'dompurify';

function Bio({ text, richHtml }: { text: string; richHtml?: string }) {
  if (!richHtml) return <p>{text}</p>;
  return <div dangerouslySetInnerHTML={{ __html: DOMPurify.sanitize(richHtml) }} />;
}
```

### Cross-Site Request Forgery (CSRF)

- **Plain-English Meaning**: A malicious website tricks the victim's browser into sending an authenticated request (with cookies automatically attached) to your site—such as transferring money or changing an email address.
- **Vulnerable Configuration**:

```typescript
// VULNERABLE: Session cookie has SameSite=None and no CSRF token check
res.cookie('session_id', sid, { httpOnly: true, secure: true, sameSite: 'none' });
```

- **Secure Configuration**:

```typescript
// SECURE: SameSite=Lax/Strict + anti-CSRF token header for state-changing requests
res.cookie('session_id', sid, {
  httpOnly: true,
  secure: true,
  sameSite: 'lax',
  path: '/',
});
// Plus verify X-CSRF-Token header matches per-session secret on POST/PUT/PATCH/DELETE
```

---

## 3. Essential Cryptography Primitives

Never invent your own cryptography. Choose the right primitive for the exact problem you are solving:

| Primitive | Algorithm | Purpose | Reversible? | Key Required? |
| :--- | :--- | :--- | :--- | :--- |
| **Cryptographic Hash** | `SHA-256` / `BLAKE3` | File integrity, content addressing, checksums | No | No |
| **Password Hash (KDF)** | `Argon2id` | Storing user passwords, deriving keys from passphrases | No | Salt (auto-generated) |
| **Symmetric Encryption** | `AES-256-GCM` / `ChaCha20-Poly1305` | Encrypting data at rest or in payloads (confidentiality + integrity) | Yes (with key) | Shared secret key + unique nonce |
| **Asymmetric Signing** | `Ed25519` | Proving who sent a message or signed a JWT/commit | No (verifies) | Private key signs; Public key verifies |
| **Asymmetric Encryption** | `RSA-OAEP` / `X25519` | Key exchange or encrypting small secrets to a public key | Yes (with private key) | Public key encrypts; Private key decrypts |
| **MAC** | `HMAC-SHA256` | Verifying webhook payloads and API signatures with a shared secret | No (verifies) | Shared secret key |
| **Transport Security** | `TLS 1.3` | Encrypting network traffic in transit with forward secrecy | N/A | Server X.509 certificate |

### Hashing (SHA-256) vs. Password Hashing (Argon2id)

- **SHA-256** is designed to be **blazingly fast**. That makes it ideal for verifying a 2 GB ISO file download, but terrible for passwords because attackers can guess billions of passwords per second on GPUs.
- **Argon2id** is designed to be **slow and memory-hard**. It forces every guess to consume significant RAM (e.g., 64 MiB), neutralizing GPU/ASIC cracking rigs.

```bash
# SHA-256 checksum of a file (integrity check)
sha256sum release-v1.2.0.tar.gz

# Never use sha256sum to store user passwords!
```

### Symmetric Encryption (AES-256-GCM)

- **What it does**: Encrypts data using a single 256-bit secret key *and* produces an authentication tag (`GCM`). If a single bit of ciphertext is tampered with, decryption fails immediately (AEAD = Authenticated Encryption with Associated Data).
- **Golden Rule**: **Never reuse a nonce (IV) with the same key.** Always generate a fresh random 96-bit (12-byte) nonce for every encryption operation.

```typescript
import crypto from 'node:crypto';

export function encryptAesGcm(plaintext: Buffer, key32Bytes: Buffer) {
  const nonce = crypto.randomBytes(12); // Fresh 96-bit nonce every time
  const cipher = crypto.createCipheriv('aes-256-gcm', key32Bytes, nonce);
  const ciphertext = Buffer.concat([cipher.update(plaintext), cipher.final()]);
  const tag = cipher.getAuthTag();
  return { nonce, ciphertext, tag };
}
```

### Asymmetric Signing & Encryption (Ed25519, RSA)

- **Ed25519**: Modern elliptic-curve digital signature algorithm. Tiny 32-byte keys, fast signing, immune to many side-channel pitfalls. Use Ed25519 for SSH keys, Git commit signing, JWTs (`EdDSA`), and artifact signatures.
- **RSA**: Legacy asymmetric algorithm (2048-bit minimum, 4096-bit common) still used for compatibility in X.509 certificates and older enterprise systems. Prefer Ed25519/ECDSA/X25519 for new designs.

### HMAC (Hash-based Message Authentication Code)

- **What it does**: Combines a secret key with a message using SHA-256 (`HMAC-SHA256`) to prove that a webhook or API request came from someone holding the shared secret and was not altered in transit.
- **Golden Rule**: Always compare HMAC digests with **constant-time comparison** (`crypto.timingSafeEqual`) to prevent timing attacks.

```typescript
import crypto from 'node:crypto';

export function verifyWebhookSignature(
  rawBody: Buffer,
  headerSignatureHex: string,
  webhookSecret: string
): boolean {
  const expected = crypto
    .createHmac('sha256', webhookSecret)
    .update(rawBody)
    .digest();
  const received = Buffer.from(headerSignatureHex, 'hex');
  if (expected.length !== received.length) return false;
  return crypto.timingSafeEqual(expected, received);
}
```

### TLS 1.3

- **What it does**: Encrypts data in transit between client and server (HTTPS). TLS 1.3 removed weak legacy ciphers (RC4, 3DES, CBC, static RSA key exchange), mandates **Forward Secrecy** (ephemeral ECDHE), and completes handshakes in 1 round-trip (1-RTT).
- **Rule of Thumb**: Configure reverse proxies (Nginx, Caddy, Cloudflare, ALB) to allow `TLSv1.3` (and `TLSv1.2` only if legacy clients require it). Never allow TLS 1.0 or 1.1.

---

## 4. Essential Security CLI Tools

### `trivy` — Vulnerability, Misconfiguration & Secret Scanner

- **What it does**: Scans container images, local filesystems, Git repositories, and Terraform/Kubernetes manifests for known CVEs, misconfigurations, and exposed secrets.
- **Syntax & Most Useful Flags**:
  - `trivy image [flags] <image:tag>` — Scan a Docker/OCI image.
  - `trivy fs [flags] <path>` — Scan local project dependencies and files.
  - `--severity HIGH,CRITICAL` — Filter findings to actionable severities.
  - `--exit-code 1` — Fail CI pipelines when matching vulnerabilities are found.
  - `--ignore-unfixed` — Skip CVEs that have no upstream patch yet.
- **Real-World Example**:

```bash
# Scan a built container image and fail CI on Critical/High fixable CVEs
trivy image --severity HIGH,CRITICAL --ignore-unfixed --exit-code 1 myapp:1.4.0

# Scan current repo for dependency vulnerabilities and IaC misconfigurations
trivy fs --scanners vuln,misconfig,secret .
```

### `gitleaks` — Git Secret Scanner

- **What it does**: Scans your current files and entire Git commit history for accidentally committed API keys, private keys, database URLs, and tokens.
- **Syntax & Most Useful Flags**:
  - `gitleaks detect [flags]` — Scan a repository's Git history.
  - `gitleaks protect --staged` — Run as a pre-commit hook on staged files only.
  - `--no-git` — Scan plain directories without Git metadata.
  - `--redact` — Mask secret values in terminal output.
- **Real-World Example**:

```bash
# Scan entire git history and redact matched secrets in output
gitleaks detect --source . --redact --verbose

# Check only staged changes before committing
gitleaks protect --staged --verbose
```

### `trufflehog` — Deep Secret Scanner with Live Verification

- **What it does**: Finds secrets across Git history, filesystems, and S3 buckets, and optionally **verifies** whether discovered credentials (AWS, GitHub, Stripe, Slack) are still active against the provider's API.
- **Syntax & Most Useful Flags**:
  - `trufflehog git file://. [flags]` — Scan a local Git repository.
  - `trufflehog filesystem <path>` — Scan a directory.
  - `--only-verified` — Show only credentials confirmed to be active.
  - `--fail` — Exit with non-zero code if secrets are found.
- **Real-World Example**:

```bash
# Scan local repo and fail CI if any verified active secret is found
trufflehog git file://. --only-verified --fail
```

> **Safety Warning**: Never run `--only-verified` against untrusted third-party repositories without authorization, as verification makes live API calls using the discovered credentials. If a real secret is found in Git history, **rotating/revoking the secret immediately** is mandatory—removing it from history alone is not enough.

### `npm audit` — Node.js Dependency Vulnerability Audit

- **What it does**: Checks `package-lock.json` against the npm security advisory database to report vulnerable packages and available patch versions.
- **Syntax & Most Useful Flags**:
  - `npm audit` — Print full vulnerability table.
  - `npm audit --omit=dev` — Check production runtime dependencies only.
  - `npm audit --audit-level=high` — Exit non-zero only on High or Critical CVEs.
  - `npm audit fix` — Automatically install compatible semver updates.
  - `npm audit fix --force` — Upgrade across major breaking versions (use with caution).
- **Real-World Example**:

```bash
# Check production dependencies in CI
npm audit --omit=dev --audit-level=high

# Apply non-breaking security patches
npm audit fix
```

> **Safety Warning**: Avoid blindly running `npm audit fix --force` in production projects—it can install major breaking version bumps and break your build.

### `openssl` — TLS Inspection & Cryptographic Key Generation

- **What it does**: The Swiss-Army knife for inspecting live TLS/SSL certificates, testing cipher suites, and generating cryptographically secure random keys.
- **Syntax & Most Useful Flags**:
  - `openssl s_client -connect <host>:443 -servername <host>` — Connect to a TLS server and inspect its certificate chain and protocol version.
  - `openssl rand -hex 32` — Generate 32 cryptographically random bytes (256 bits) as a 64-character hex string.
  - `openssl rand -base64 32` — Same 256-bit random key in Base64.
- **Real-World Example**:

```bash
# Inspect TLS version, cipher, and certificate expiration for a domain
echo | openssl s_client -connect example.com:443 -servername example.com 2>/dev/null | openssl x509 -noout -dates -subject -issuer

# Verify TLS 1.3 is negotiated
echo | openssl s_client -connect example.com:443 -tls1_3 2>/dev/null | grep -E "Protocol|Cipher"

# Generate a secure 256-bit secret for JWT/HMAC/AES keys
openssl rand -hex 32
```

---

## 5. Related Aura Guides

- [Application Hardening & OWASP Security Playbook](../../06-observability-security-reliability/security-and-owasp-playbook.md)
- [Authentication Architecture, OAuth2, and Token Rotation](../../04-fullstack-and-api-engineering/auth-and-session-management.md)
- [Git Security, SSH Keys, and Cryptographic Commit Signing](../../02-git-and-github-craft/git-security-and-gpg.md)
- [Cryptographic Fortress & Zero-Trust Learning Path](../../learning-paths/02-cryptographic-fortress-and-zero-trust/README.md)
