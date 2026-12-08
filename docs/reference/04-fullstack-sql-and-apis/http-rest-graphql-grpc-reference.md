# HTTP, REST, GraphQL, gRPC, WebSockets, and SSE Reference

This manual is a complete reference for HTTP semantics (methods, status codes, headers) and modern API communication protocols: REST, GraphQL, gRPC, WebSockets, and Server-Sent Events (SSE).

## Table of Contents

1. [HTTP Methods, Safety, and Idempotency](#http-methods-safety-and-idempotency)
2. [HTTP Status Codes (`1xx` - `5xx`)](#http-status-codes-1xx---5xx)
3. [Essential HTTP Headers](#essential-http-headers)
4. [REST vs GraphQL vs gRPC vs WebSockets vs SSE](#rest-vs-graphql-vs-grpc-vs-websockets-vs-sse)
5. [Protocol Examples](#protocol-examples)

---

## HTTP Methods, Safety, and Idempotency

Two key concepts govern how clients, proxies, and retries treat HTTP requests:
- **Safe:** Calling the method does not alter server state (read-only).
- **Idempotent:** Calling the method 1 time or 10 times with the same payload produces the same server state (e.g., deleting a record twice still leaves it deleted; charging a credit card with `POST` is *not* idempotent unless an `Idempotency-Key` is used).

| Method | Purpose | Request Body | Safe | Idempotent | Typical Status Codes |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `GET` | Retrieve a resource or list | No | Yes | Yes | `200`, `304`, `404` |
| `HEAD` | Retrieve headers only (no body) | No | Yes | Yes | `200`, `404` |
| `OPTIONS` | Query supported methods / CORS preflight | No | Yes | Yes | `200`, `204` |
| `POST` | Create a resource or trigger an action | Yes | No | No | `201`, `200`, `202`, `400` |
| `PUT` | Replace an entire resource at a known URI | Yes | No | Yes | `200`, `201`, `204` |
| `PATCH` | Partially update a resource | Yes | No | No* | `200`, `204`, `400` |
| `DELETE` | Remove a resource | Optional | No | Yes | `200`, `204`, `404` |

*\*Note: `PATCH` can be implemented idempotently (e.g., `{ "email": "a@b.com" }`), but is not guaranteed idempotent by the HTTP spec (e.g., `{ "incrementBy": 1 }`).*

---

## HTTP Status Codes (`1xx` - `5xx`)

### `1xx` — Informational
| Code | Name | Meaning |
| :--- | :--- | :--- |
| `100` | Continue | Server received request headers; client should send the request body. |
| `101` | Switching Protocols | Server agrees to upgrade the connection (e.g., HTTP/1.1 to WebSocket). |

### `2xx` — Success
| Code | Name | Meaning |
| :--- | :--- | :--- |
| `200` | OK | Standard success response with a body (`GET`, `PUT`, `PATCH`). |
| `201` | Created | New resource created (`POST`); include a `Location` header pointing to it. |
| `202` | Accepted | Request queued for asynchronous background processing. |
| `204` | No Content | Succeeded with no response body (common for `DELETE` or `OPTIONS`). |
| `206` | Partial Content | Returning a byte range (used for video streaming or resumable downloads). |

### `3xx` — Redirection
| Code | Name | Meaning |
| :--- | :--- | :--- |
| `301` | Moved Permanently | Resource permanently moved to a new URL; clients/SEO update bookmarks. |
| `302` | Found | Temporary redirect (browsers may change `POST` to `GET`). |
| `304` | Not Modified | Cached copy is still valid (paired with `ETag` / `If-None-Match`). |
| `307` | Temporary Redirect | Temporary redirect that strictly preserves HTTP method and body. |
| `308` | Permanent Redirect | Permanent redirect that strictly preserves HTTP method and body. |

### `4xx` — Client Errors
| Code | Name | Meaning |
| :--- | :--- | :--- |
| `400` | Bad Request | Malformed JSON, missing fields, or failed schema validation. |
| `401` | Unauthorized | Missing or invalid authentication credentials (not logged in). |
| `403` | Forbidden | Authenticated, but lacks permission for this resource/action. |
| `404` | Not Found | Resource does not exist at this URL (or hidden for security). |
| `405` | Method Not Allowed | HTTP method (e.g., `DELETE`) is not supported on this endpoint. |
| `409` | Conflict | State conflict (e.g., duplicate email on signup, optimistic lock mismatch). |
| `413` | Payload Too Large | Request body exceeds server size limit. |
| `415` | Unsupported Media Type | `Content-Type` header is not supported (e.g., sent XML instead of JSON). |
| `422` | Unprocessable Entity | Valid JSON syntax, but semantic/business validation failed. |
| `429` | Too Many Requests | Rate limit exceeded; check `Retry-After` header before retrying. |

### `5xx` — Server Errors
| Code | Name | Meaning |
| :--- | :--- | :--- |
| `500` | Internal Server Error | Unhandled exception or unexpected server failure. |
| `502` | Bad Gateway | Reverse proxy/load balancer received an invalid response from upstream. |
| `503` | Service Unavailable | Server overloaded or in maintenance; safe to retry with backoff. |
| `504` | Gateway Timeout | Reverse proxy timed out waiting for an upstream service to respond. |

---

## Essential HTTP Headers

### Request and Response Headers

| Header | Direction | Purpose & Example |
| :--- | :--- | :--- |
| `Authorization` | Request | Carries credentials: `Authorization: Bearer <jwt_or_api_key>` |
| `Content-Type` | Both | Media type of the body: `Content-Type: application/json; charset=utf-8` |
| `Accept` | Request | Media types the client understands: `Accept: application/json` |
| `Cache-Control` | Both | Caching rules: `Cache-Control: public, max-age=3600` or `no-store` (for sensitive data) |
| `ETag` | Response | Content hash/version for conditional caching: `ETag: "v1-a8f3c"` |
| `If-None-Match` | Request | Client sends cached `ETag`; server replies `304 Not Modified` if unchanged |
| `Set-Cookie` | Response | Stores a cookie in browser: `Set-Cookie: sid=abc; HttpOnly; Secure; SameSite=Lax` |
| `Idempotency-Key` | Request | Unique UUID per logical operation so retried `POST` requests do not double-charge |
| `Retry-After` | Response | Seconds (or HTTP date) to wait after `429` or `503` |

### CORS (Cross-Origin Resource Sharing) Headers

Browsers block JavaScript from calling an API on a different origin (scheme + domain + port) unless the server explicitly permits it via CORS response headers:

```http
Access-Control-Allow-Origin: https://app.example.com
Access-Control-Allow-Methods: GET, POST, PUT, DELETE, OPTIONS
Access-Control-Allow-Headers: Authorization, Content-Type, Idempotency-Key
Access-Control-Allow-Credentials: true
Access-Control-Max-Age: 86400
```

> **Security Warning:** Never combine `Access-Control-Allow-Origin: *` with `Access-Control-Allow-Credentials: true` (browsers reject it, and echoing arbitrary `Origin` headers without an allowlist leaks authenticated data).

---

## REST vs GraphQL vs gRPC vs WebSockets vs SSE

| Feature | REST (HTTP/JSON) | GraphQL | gRPC | WebSockets | SSE (Server-Sent Events) |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **Data Format** | JSON (text) | JSON (text) | Protocol Buffers (binary) | Text or Binary | UTF-8 Text (`text/event-stream`) |
| **Transport** | HTTP/1.1, HTTP/2, HTTP/3 | HTTP (`POST /graphql`) | HTTP/2 | TCP (upgraded from HTTP) | HTTP/1.1, HTTP/2 |
| **Direction** | Request / Response | Request / Response (+ Subscriptions) | Unary + Bidirectional Streaming | Full-duplex (Client <-> Server) | Server -> Client push only |
| **Contract** | OpenAPI / Swagger (optional) | GraphQL SDL (strict schema) | `.proto` files (strict schema) | Custom message schema | Custom event payloads |
| **Browser Native** | Yes (`fetch`) | Yes (`fetch`) | Needs `grpc-web` proxy | Yes (`new WebSocket()`) | Yes (`new EventSource()`) |
| **Best For** | Public APIs, CRUD, caching | Complex UIs needing exact fields, BFFs | Internal microservices, low latency | Chat, multiplayer games, live collaboration | AI token streaming, live feeds, notifications |

---

## Protocol Examples

### 1. REST Example

```http
POST /v1/orders HTTP/1.1
Host: api.example.com
Authorization: Bearer tok_live_123
Content-Type: application/json
Idempotency-Key: 550e8400-e29b-41d4-a716-446655440000

{
  "itemId": "sku_42",
  "quantity": 2
}
```

### 2. GraphQL Example

Client requests only the exact fields it needs in a single round trip:

```graphql
query GetOrder($id: ID!) {
  order(id: $id) {
    id
    status
    items {
      name
      quantity
    }
  }
}
```

### 3. gRPC (`.proto` Contract) Example

```protobuf
syntax = "proto3";
package orders.v1;

service OrderService {
  rpc GetOrder (GetOrderRequest) returns (OrderResponse);
}

message GetOrderRequest {
  string order_id = 1;
}

message OrderResponse {
  string order_id = 1;
  string status = 2;
  int64 total_cents = 3;
}
```

### 4. Server-Sent Events (SSE) Example

Server streams events over a standard HTTP response with `Content-Type: text/event-stream`:

```http
HTTP/1.1 200 OK
Content-Type: text/event-stream
Cache-Control: no-cache

event: token
data: {"text": "Hello"}

event: token
data: {"text": " world"}

event: done
data: {"finishReason": "stop"}
```

### 5. WebSockets Example (Browser Client)

```typescript
const socket = new WebSocket('wss://api.example.com/ws');

socket.addEventListener('open', () => {
  socket.send(JSON.stringify({ type: 'join', room: 'general' }));
});

socket.addEventListener('message', (event) => {
  console.log('Received:', JSON.parse(event.data));
});
```
