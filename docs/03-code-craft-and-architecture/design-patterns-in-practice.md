# Production Design Patterns

> **Difficulty**: Intermediate  
> **Estimated Study Time**: 25 minutes  
> **Prerequisites**: [Clean Code & SOLID Principles in Practice](./clean-code-and-solid.md)  
> **Target Outcome**: Learn the three design patterns you will actually use every week in real jobs (Strategy, Repository, and Middleware) without memorizing 23 textbook patterns.

---

## Why This Matters (Plain-English Introduction)

Beginners often hear about "Design Patterns" and feel intimidated by dozens of academic names. In reality, 90% of modern web and backend engineering relies on just a handful of practical patterns.

A **design pattern** is simply a reusable blueprint for solving a common structural problem—like *"How do I support both Stripe and PayPal without writing giant `if/else` chains everywhere?"* (Strategy Pattern) or *"How do I run authentication and logging before every API route?"* (Middleware Pattern).

---

## Core Vocabulary (Beginner Glossary)

| Term | Plain-English Meaning |
| :--- | :--- |
| **Strategy Pattern** | Swapping out an algorithm or provider (like Stripe vs PayPal) at runtime behind a shared interface. |
| **Repository Pattern** | Hiding database SQL/ORM details behind clean methods like `findById()` and `save()` so the rest of your app does not care which database you use. |
| **Middleware Pipeline** | A chain of small functions that each inspect or transform a request (auth -> rate-limit -> validate -> handler) before sending a response. |
| **Polymorphism** | Treating different classes (e.g., `StripePayment` and `PayPalPayment`) the same way because they share the same interface. |

---

## High-Value Production Patterns

### 1. Strategy Pattern
Enables interchangeable implementations (e.g. payment processors, storage adapters) without altering consuming code.

```typescript
interface PaymentStrategy {
  processPayment(amount: number): Promise<{ success: boolean; txId: string }>;
}

class StripePaymentStrategy implements PaymentStrategy {
  async processPayment(amount: number) {
    return { success: true, txId: 'ch_stripe_123' };
  }
}

class PayPalPaymentStrategy implements PaymentStrategy {
  async processPayment(amount: number) {
    return { success: true, txId: 'PAYPAL-987' };
  }
}

class CheckoutService {
  constructor(private strategy: PaymentStrategy) {}

  async checkout(amount: number) {
    return this.strategy.processPayment(amount);
  }
}
```

---

### 2. Repository Pattern
Decouples domain business logic from specific persistence mechanisms (SQL, NoSQL, in-memory caches).

```mermaid
classDiagram
    class UserRepository {
        <<interface>>
        +findById(id: string) User
        +save(user: User) void
    }
    class PostgresUserRepository {
        -dbPool: Pool
        +findById(id: string) User
        +save(user: User) void
    }
    class InMemoryUserRepository {
        -store: Map
        +findById(id: string) User
        +save(user: User) void
    }
    UserRepository <|.. PostgresUserRepository
    UserRepository <|.. InMemoryUserRepository
```

---

### 3. Middleware Pipeline Pattern
Sequentially chains orthogonal concerns: Authentication -> Rate Limiting -> Input Validation -> Handler Execution -> Metric Logging.

```typescript
// Conceptual middleware chain (Express / Hono / Fastify style)
async function authMiddleware(req, res, next) {
  if (!req.headers.authorization) {
    return res.status(401).json({ error: 'Missing token' });
  }
  await next(); // Pass control to the next step in the pipeline
}
```

---

## Common Mistakes & Troubleshooting

| Mistake | Why It Happens | How to Fix It |
| :--- | :--- | :--- |
| **Giant `if/else` chains for providers** | Adding `if (provider === 'stripe') ... else if (provider === 'paypal') ...` in 10 files. | Use the **Strategy Pattern**: define one `PaymentStrategy` interface and map provider names to classes. |
| **Leaking ORM/SQL types out of Repositories** | Returning raw database rows everywhere in your app. | Have your Repository return clean domain objects so changing your database never breaks your UI or business logic. |
| **Forgetting `await next()` in Middleware** | Requests hang forever and never reach the route handler. | Every middleware must either send a response (e.g., `401`) OR call `next()` to continue the chain. |

---

## Study Check & Practice Exercises

### Self-Test Questions

1. **When should you reach for the Strategy Pattern?**
   <details>
   <summary>Reveal Answer</summary>
   When you have multiple interchangeable ways to perform the same task (e.g., Stripe vs PayPal payments, S3 vs local disk file storage) and want to swap them without changing your core checkout code.
   </details>

2. **What problem does the Repository Pattern solve?**
   <details>
   <summary>Reveal Answer</summary>
   It isolates database queries in one place behind a clean interface, keeping SQL/ORM details out of your business logic and making tests fast with an <code>InMemoryUserRepository</code>.
   </details>

3. **In a Middleware pipeline, what happens if an authentication middleware rejects a request?**
   <details>
   <summary>Reveal Answer</summary>
   It returns an error response (like <code>401 Unauthorized</code>) immediately and does not call <code>next()</code>, so the route handler never runs.
   </details>

### Hands-On Mini-Exercise (15 Minutes)
Implement a `NotificationStrategy` interface with a `send(message: string)` method, and create two classes: `ConsoleNotification` and `FileNotification`. Write a `Notifier` class that accepts any `NotificationStrategy` in its constructor.

---

## References & Next Steps

- [Refactoring Guru: Design Patterns](https://refactoring.guru/design-patterns)
- **Next Guide**: [Type Safety, Runtime Schema Validation & API Contracts](./type-safety-and-contracts.md)

---

## Contributor Challenges
- [ ] Functional Options pattern in Go versus Builder Pattern.
- [ ] Pub-Sub pattern with Redis and EventEmitter implementations.
