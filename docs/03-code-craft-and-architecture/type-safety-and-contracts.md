# Type Safety, Runtime Schema Validation & API Contracts

> **Difficulty**: Beginner to Intermediate  
> **Estimated Study Time**: 25 minutes  
> **Prerequisites**: Basic TypeScript or Python type annotations  
> **Target Outcome**: Understand why TypeScript types alone cannot protect your app at runtime, and use schema validators like Zod to catch bad data at the door.

---

## Why This Matters (Plain-English Introduction)

One of the biggest surprises for beginners learning TypeScript is discovering that **TypeScript disappears when your code runs**. TypeScript checks your code *while you write it* (compile time), then strips all types away into plain JavaScript.

That means if an external user, webhook, or buggy mobile app sends `{ "age": "not-a-number" }` to your API, TypeScript cannot stop it! **Runtime schema validation** (using libraries like **Zod**) acts like a bouncer at the door: it inspects incoming JSON while the app is running, rejects invalid data immediately with a clear `400 Bad Request`, and gives you guaranteed safe data inside your app.

---

## Core Vocabulary (Beginner Glossary)

| Term | Plain-English Meaning |
| :--- | :--- |
| **Compile-Time Type** | A type check that runs in your editor/build step (like TypeScript `interface User`). It is erased before the code runs. |
| **Runtime Validation** | Checking actual data values *while the program is running* (e.g., verifying `email` is really a valid email string). |
| **Schema** | A blueprint defining the exact shape, types, and rules (min length, allowed enum values) of a piece of data. |
| **Type Inference (`z.infer`)** | Automatically generating a TypeScript type from your Zod schema so you never have to write the same shape twice. |
| **`unknown` Type** | TypeScript's safe "mystery box" type for untrusted external data—you *must* validate or narrow it before reading properties. |

---

## Technical Architecture: Parse, Don't Validate at System Boundaries

Static types exist only at compile time and are stripped by the compiler. Systems remain reliable by enforcing runtime validation barriers at external I/O boundaries:

```mermaid
graph LR
    UntrustedIO["Untrusted External I/O: HTTP JSON / Webhook / DB Row"] --> BoundaryGateway["System Ingress Boundary: unknown Type"]
    
    BoundaryGateway --> SchemaParser["Runtime Schema Validator: Zod / TypeBox / Valibot"]
    
    SchemaParser -->|Invalid Schema| RejectionGate["Fail Fast: 400 Bad Request with Typed Error Matrix"]
    SchemaParser -->|Valid Schema| InferredType["Type Invariant Core: z.infer<T> / Branded Type"]
    
    InferredType --> SafeDomain["Core Domain Logic: Guaranteed Type Safety & Zero Undefined Checks"]
```

---

## Static Types vs Runtime Boundaries

Static types disappear upon compilation. When untrusted inputs arrive from HTTP requests, message queues, or third-party webhooks, runtime schema validation is necessary.

Standard Solution: Schema validation with type inference (**Zod**, **Valibot**, or **TypeBox**).

---

## Runtime Validation with Zod

```typescript
import { z } from 'zod';

export const CreateUserSchema = z.object({
  username: z.string().min(3).max(30),
  email: z.string().email(),
  age: z.number().int().positive().optional(),
  role: z.enum(['USER', 'ADMIN', 'GUEST']).default('USER'),
});

export type CreateUserInput = z.infer<typeof CreateUserSchema>;

export function handleIncomingRequest(rawPayload: unknown): CreateUserInput {
  const result = CreateUserSchema.safeParse(rawPayload);
  if (!result.success) {
    throw new Error(`Validation failed: ${result.error.message}`);
  }
  return result.data;
}
```

---

## End-to-End Type Safety

Avoid manual type synchronization between frontend and backend:
1. **tRPC**: Direct type inference between Next.js/React and Node.js backend without build generation.
2. **OpenAPI / Swagger + openapi-typescript**: Generate strongly typed client SDKs automatically during CI.

---

## Common Mistakes & Troubleshooting

| Mistake | Why It Happens | How to Fix It |
| :--- | :--- | :--- |
| **Using `as MyType` on `JSON.parse()` or `req.body`** | Type assertions (`as`) only silence TypeScript—they do zero runtime checking. | Always pass `unknown` external payloads through `Schema.safeParse(raw)` first. |
| **Duplicating TypeScript `interface` and Zod `z.object()`** | Maintaining two definitions means they inevitably drift out of sync. | Define the Zod schema once and derive the TypeScript type via `type Foo = z.infer<typeof FooSchema>`. |
| **Using `.parse()` without `try/catch`** | `.parse()` throws an uncaught exception on invalid user input (causing a 500 error). | Use `.safeParse()` and return a clean `400 Bad Request` with `result.error.flatten()`. |

---

## Study Check & Practice Exercises

### Self-Test Questions

1. **Why can a TypeScript `interface` NOT stop an invalid JSON payload sent to your API?**
   <details>
   <summary>Reveal Answer</summary>
   TypeScript interfaces only exist at compile time and are completely erased when compiled to JavaScript. Only runtime validators like Zod inspect live data.
   </details>

2. **What is the advantage of `z.infer<typeof CreateUserSchema>`?**
   <details>
   <summary>Reveal Answer</summary>
   It gives you a Single Source of Truth: your validation rules and your TypeScript type are always 100% in sync.
   </details>

3. **Why is `rawPayload: unknown` safer than `rawPayload: any`?**
   <details>
   <summary>Reveal Answer</summary>
   <code>any</code> disables type checking completely, whereas <code>unknown</code> forces you to validate or narrow the data before accessing any properties.
   </details>

### Hands-On Mini-Exercise (15 Minutes)
Write a Zod schema `ProductSchema` with `name` (non-empty string), `priceCents` (positive integer), and `inStock` (boolean, default `true`). Test `ProductSchema.safeParse()` with both valid input and invalid input (`priceCents: -5`) and print the error message.

---

## References & Next Steps

- [Zod Official Documentation](https://zod.dev/)
- **Next Track**: [Track 04: Fullstack & API Engineering](../04-fullstack-and-api-engineering/README.md)

---

## Contributor Challenges
- [ ] Zod versus Valibot performance and bundle size evaluation.
- [ ] OpenAPI code generation workflow using GitHub Actions.
