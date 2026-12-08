# Authentication, OAuth 2.0, OIDC, and JWT Complete Reference

This manual is a complete reference for modern web authentication and authorization—covering password hashing, session cookies vs. JWTs, OAuth 2.0 + OIDC Authorization Code Flow with PKCE, WebAuthn/Passkeys, and RBAC vs. ABAC authorization models.

## Table of Contents

1. [Password Hashing (Argon2id vs bcrypt)](#password-hashing-argon2id-vs-bcrypt)
2. [Session Cookies vs. JSON Web Tokens (JWTs)](#session-cookies-vs-json-web-tokens-jwts)
3. [OAuth 2.0 and OpenID Connect (OIDC)](#oauth-20-and-openid-connect-oidc)
4. [WebAuthn and Passkeys](#webauthn-and-passkeys)
5. [Authorization Models: RBAC vs. ABAC](#authorization-models-rbac-vs-abac)

---

## Password Hashing (Argon2id vs bcrypt)

Passwords must **never** be stored in plaintext or encrypted with a reversible key. They must be hashed using a slow, salted, memory-hard **Password-Based Key Derivation Function (PBKDF)**.

### Why Never MD5, SHA-1, or SHA-256?
- **Too fast:** Modern GPUs can compute **billions of SHA-256 hashes per second**, making brute-force and dictionary attacks trivial.
- **No built-in salt:** Identical passwords produce identical hashes, allowing precomputed **rainbow table** lookups.

### Salts
A **salt** is a unique, cryptographically random string generated per user and stored alongside the hash (Argon2 and bcrypt embed the salt automatically in their output string). Salts defeat rainbow tables and ensure two users with the same password have completely different hashes.

### Argon2id vs. bcrypt

| Feature | Argon2id (Recommended) | bcrypt (Legacy Standard) |
| :--- | :--- | :--- |
| **Memory-Hardness** | Configurable RAM cost (`m`), CPU time (`t`), parallelism (`p`) — resists GPU/ASIC cracking | Fixed 4 KB state — weaker against specialized FPGA/ASIC hardware |
| **Password Length Limit** | Practically unlimited | Truncates passwords at **72 bytes** |
| **Standard** | Winner of the Password Hashing Competition (OWASP #1 choice) | Widely supported, battle-tested |

#### Example (Node.js / TypeScript with `argon2`)

```typescript
import argon2 from 'argon2';

// Hash password on signup
const hash = await argon2.hash(plainPassword, {
  type: argon2.argon2id,
  memoryCost: 19456, // 19 MiB (OWASP minimum baseline)
  timeCost: 2,
  parallelism: 1,
});

// Verify password on login (constant-time comparison)
const isValid = await argon2.verify(hash, candidatePassword);
```

---

## Session Cookies vs. JSON Web Tokens (JWTs)

### Stateful Session Cookies

The server creates a random, opaque session ID, stores session data in Redis/PostgreSQL, and sends the ID to the browser via `Set-Cookie`.

```http
Set-Cookie: sid=9f8a7b6c5d...; HttpOnly; Secure; SameSite=Lax; Path=/; Max-Age=604800
```

**Essential Cookie Security Flags:**
- `HttpOnly`: Blocks JavaScript (`document.cookie`) from reading the cookie, mitigating XSS token theft.
- `Secure`: Browser only sends the cookie over HTTPS connections.
- `SameSite=Lax` (or `Strict`): Mitigates Cross-Site Request Forgery (CSRF) by restricting when cookies are sent on cross-site requests (`Lax` allows top-level navigations like clicking a link; `Strict` blocks all cross-site sends).

### JSON Web Tokens (JWTs)

A JWT is a self-contained, cryptographically signed token consisting of three Base64URL-encoded parts separated by dots:

```text
Header.Payload.Signature
```

1. **Header:** Algorithm and token type (e.g., `{"alg": "EdDSA", "typ": "JWT"}` or `RS256` / `HS256`).
2. **Payload (Claims):**
   - `sub` (Subject): User ID.
   - `iss` (Issuer): Auth server identifier.
   - `aud` (Audience): Intended API/service.
   - `exp` (Expiration): Unix timestamp after which the token is rejected.
   - `iat` (Issued At) & `jti` (Unique Token ID).
3. **Signature:** Verifies integrity—anyone can decode the Base64URL payload, so **never store secrets inside a JWT payload**.

#### Access Tokens + Refresh Token Rotation
Because stateless JWTs cannot be easily revoked before `exp`, use:
- **Short-lived Access Token (JWT):** 5–15 minutes (`exp`).
- **Long-lived Refresh Token (Opaque, stored in DB):** 7–30 days. When used at `POST /auth/refresh`, **rotate** it (issue a new refresh token and invalidate the old one). If a previously used refresh token is replayed, revoke the entire token family immediately (theft detection).

### Comparison: Session Cookies vs. JWTs

| Criteria | Session Cookies | Stateless JWTs |
| :--- | :--- | :--- |
| **Instant Revocation** | Easy (delete row in Redis/DB) | Hard until `exp` expires (unless using a blocklist) |
| **Server Storage** | Requires Redis/DB lookup per request | Zero lookup for signature verification |
| **Best For** | Traditional web apps, BFFs, browser sessions | Cross-service APIs, mobile apps, federated OIDC |

> **Security Warning:** Never trust `alg: "none"` in JWT verification libraries, always validate `iss`, `aud`, and `exp`, and prefer storing browser tokens in `HttpOnly` cookies over `localStorage` to protect against XSS.

---

## OAuth 2.0 and OpenID Connect (OIDC)

- **OAuth 2.0** is an **authorization** framework (delegating access to APIs, e.g., "Allow App X to read my Google Calendar").
- **OpenID Connect (OIDC)** is an **authentication** layer built on top of OAuth 2.0 that adds an **ID Token** (a JWT proving who the user is) and a `/userinfo` endpoint.

### Authorization Code Flow + PKCE (Step-by-Step)

**PKCE (Proof Key for Code Exchange)** is mandatory for all modern OAuth 2.0 clients (SPAs, mobile apps, and confidential web apps) to prevent authorization code interception attacks.

```text
1. Client generates random `code_verifier` and hashes it:
   code_challenge = BASE64URL(SHA256(code_verifier))

2. Client redirects browser to Authorization Server:
   GET /authorize?response_type=code
       &client_id=APP_123
       &redirect_uri=https://app.example.com/callback
       &scope=openid profile email
       &state=RANDOM_CSRF_TOKEN
       &code_challenge=HASH
       &code_challenge_method=S256

3. User logs in and grants consent.

4. Authorization Server redirects back with temporary `code` and `state`:
   GET https://app.example.com/callback?code=AUTH_CODE_XYZ&state=RANDOM_CSRF_TOKEN

5. Client verifies `state` matches, then exchanges `code` + `code_verifier` (back-channel POST):
   POST /token
   grant_type=authorization_code
   &code=AUTH_CODE_XYZ
   &redirect_uri=https://app.example.com/callback
   &client_id=APP_123
   &code_verifier=ORIGINAL_SECRET_STRING

6. Server verifies SHA256(code_verifier) == code_challenge, and returns:
   { "access_token": "...", "id_token": "...", "refresh_token": "..." }
```

**Why `state` matters:** Prevents Login CSRF attacks where an attacker tricks a victim into linking the attacker's OAuth account.

---

## WebAuthn and Passkeys

**WebAuthn** (part of FIDO2) replaces or supplements passwords with asymmetric **public-key cryptography** bound to a hardware authenticator (Touch ID, Face ID, Windows Hello, or a YubiKey).

### How Passkeys Work
1. **Registration:** The browser creates a new public/private key pair scoped strictly to the website's **Relying Party ID** (domain name). The private key never leaves the user's device; the public key is saved on the server.
2. **Authentication:** The server sends a random `challenge`. The device signs the challenge with the private key (after biometric/PIN unlock), and the server verifies the signature using the stored public key.
3. **Phishing Resistance:** Because the browser binds the key to the exact domain (`example.com`), a phishing site (`examp1e.com`) cannot trick a passkey into signing its challenge.

---

## Authorization Models: RBAC vs. ABAC

Authentication answers *"Who are you?"*; **Authorization** answers *"What are you allowed to do?"*.

### 1. RBAC (Role-Based Access Control)
Permissions are grouped into **roles** (e.g., `admin`, `editor`, `viewer`), and users are assigned one or more roles.

- **Pros:** Simple to understand, audit, and cache.
- **Cons:** Role explosion when permissions depend on resource ownership (e.g., "can edit *only their own* invoice").

```typescript
type Role = 'admin' | 'editor' | 'viewer';
type Permission = 'post:read' | 'post:write' | 'post:delete';

const ROLE_PERMISSIONS: Record<Role, Permission[]> = {
  admin: ['post:read', 'post:write', 'post:delete'],
  editor: ['post:read', 'post:write'],
  viewer: ['post:read'],
};

function can(role: Role, permission: Permission): boolean {
  return ROLE_PERMISSIONS[role].includes(permission);
}
```

### 2. ABAC (Attribute-Based Access Control)
Access decisions evaluate policies against attributes of the **subject** (user ID, department, clearance), **resource** (owner ID, status, classification), **action** (`read`, `delete`), and **environment** (time, IP range).

- **Pros:** Expressive and fine-grained (handles ownership, multi-tenancy, and compliance rules cleanly).
- **Cons:** Harder to audit "who has access to what" without policy tooling (e.g., Open Policy Agent / Cedar).

```typescript
interface Subject {
  id: string;
  role: 'admin' | 'member';
  department: string;
}

interface Document {
  ownerId: string;
  department: string;
  confidential: boolean;
}

function canEditDocument(user: Subject, doc: Document): boolean {
  if (user.role === 'admin') return true;
  if (doc.ownerId === user.id) return true;
  return !doc.confidential && user.department === doc.department;
}
```
