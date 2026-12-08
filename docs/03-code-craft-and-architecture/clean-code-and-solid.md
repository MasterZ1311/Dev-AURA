# Clean Code & SOLID Principles in Practice

> **Difficulty**: Beginner to Intermediate  
> **Estimated Study Time**: 30 minutes  
> **Prerequisites**: Basic familiarity with functions, classes, or interfaces in any language  
> **Target Outcome**: Understand why messy "spaghetti code" breaks as projects grow, and apply SOLID principles to keep business logic clean, testable, and easy to change.

---

## Why This Matters (Plain-English Introduction)

When you write a 50-line school assignment, you can put everything—reading input, checking rules, saving to a file, and printing output—in a single function and it works fine. But in real software with 50,000+ lines, mixing everything together creates a **house of cards**: changing how you send an email accidentally breaks database saving, and you cannot test a single rule without spinning up a whole database.

**Clean Code** and the **SOLID principles** are practical rules of thumb for organizing code into small, focused pieces so you can change one piece without breaking ten others.

---

## Core Vocabulary (Beginner Glossary)

| Term | Plain-English Meaning |
| :--- | :--- |
| **Separation of Concerns** | Keeping different jobs (like database queries, email sending, and business rules) in separate files or classes. |
| **Interface / Port** | A contract describing *what* a helper must do (e.g., `save(user)`) without saying *how* it does it (Postgres vs in-memory). |
| **Dependency Injection** | Passing helper tools (like a database or logger) into a class from the outside instead of hardcoding `new Database()` inside it. |
| **Adapter** | A wrapper that connects your core code to an external tool (e.g., a Stripe adapter or Postgres adapter). |
| **SQL Injection** | A dangerous security bug caused by gluing raw user input directly into a SQL query string. |

---

## Core Principles

1. **Single Responsibility Principle (SRP)**: A module or class should have only one reason to change.
2. **Open/Closed Principle (OCP)**: Entities should be open for extension, but closed for modification.
3. **Liskov Substitution Principle (LSP)**: Subtypes must be substitutable for base types without breaking invariants.
4. **Interface Segregation Principle (ISP)**: Many client-specific interfaces are preferable to a single general-purpose interface.
5. **Dependency Inversion Principle (DIP)**: Depend upon abstractions, not concrete implementations.

---

## Technical Architecture: Hexagonal Ports & Adapters Architecture

The Dependency Inversion Principle (DIP) isolates core business domain logic from external frameworks, databases, and third-party APIs:

```mermaid
graph TD
    subgraph Core Domain: Pure Business Invariants
        Entities[Domain Entities & Value Objects]
        UseCases[Application Use Cases / Interactors]
        Ports[Inbound & Outbound Ports: Interfaces / Contracts]
    end
    
    subgraph Adapters: External Boundary Implementation
        HTTPAdapter[Inbound HTTP / REST / GraphQL Controller] -->|Calls Inbound Port| UseCases
        UseCases -->|Invokes Outbound Port| Ports
        
        DBAdapter[Outbound Postgres / SQLite Repository Adapter] -.->|Implements| Ports
        MailAdapter[Outbound SMTP / SES Email Adapter] -.->|Implements| Ports
        MQAdapter[Outbound RabbitMQ / Kafka Event Bus Adapter] -.->|Implements| Ports
    end
```

---

## Practical Refactoring: Before and After

### Anti-Pattern: Mixed Concerns in Single Class
```typescript
// Violates SRP: Handles validation, database access, notification, and logging
class UserService {
  async registerUser(email: string, pass: string) {
    if (!email.includes('@')) throw new Error('Invalid email');
    
    const db = new Database();
    await db.query(`INSERT INTO users VALUES ('${email}', '${pass}')`);
    
    const mailer = new SMTPLib();
    await mailer.sendMail(email, 'Welcome!');
    
    console.log('User registered at ' + new Date());
  }
}
```

### Standard Pattern: Inverted Dependencies and Isolated Domains
```typescript
interface UserRepository {
  save(user: User): Promise<void>;
}

interface NotificationService {
  sendWelcome(email: string): Promise<void>;
}

class RegisterUserUseCase {
  constructor(
    private userRepo: UserRepository,
    private notifier: NotificationService,
    private logger: Logger
  ) {}

  async execute(dto: RegisterUserDTO): Promise<User> {
    const user = User.create(dto);
    await this.userRepo.save(user);
    await this.notifier.sendWelcome(user.email);
    this.logger.info('User registered', { userId: user.id });
    return user;
  }
}
```

---

## Common Mistakes & Troubleshooting

| Mistake | Why It Happens | How to Fix It |
| :--- | :--- | :--- |
| **Over-engineering tiny scripts** | Creating 8 interfaces and 5 files for a 30-line script. | Apply SOLID when a module starts having multiple reasons to change or becomes hard to test—not blindly on day 1. |
| **Hardcoding `new Database()` inside business logic** | Makes unit testing impossible without a real database running. | Pass the repository in via the constructor (Dependency Injection) so tests can pass a fake/in-memory version. |
| **God Classes (`AppManager`, `Utils`)** | Dumping unrelated helper functions into one massive 2,000-line file. | Group functions by domain (`billing/`, `auth/`, `notifications/`) so each file has one clear responsibility. |

---

## Study Check & Practice Exercises

### Self-Test Questions

1. **In the "Before" `UserService` example above, how many different responsibilities are mixed together?**
   <details>
   <summary>Reveal Answer</summary>
   Four: email validation, raw SQL database insertion, SMTP email sending, and console logging.
   </details>

2. **What does the "D" (Dependency Inversion) in SOLID mean in plain English?**
   <details>
   <summary>Reveal Answer</summary>
   Your core business logic should depend on an abstract interface (e.g., <code>UserRepository</code>), not on a specific database library (e.g., Postgres or MySQL).
   </details>

3. **Why does Dependency Injection make unit testing dramatically easier?**
   <details>
   <summary>Reveal Answer</summary>
   In your test, you can pass a fast in-memory mock/fake repository instead of needing a real database or email server.
   </details>

### Hands-On Mini-Exercise (15 Minutes)
Take a function you wrote recently that both fetches data and formats/prints it. Split it into two pure pieces:
1. A function that takes raw data and returns formatted output (easy to unit test).
2. A thin wrapper that fetches the data and passes it to the formatter.

---

## References & Next Steps

- [Clean Code Summary & Principles](https://github.com/ryanmcdermott/clean-code-javascript)
- **Next Guide**: [Testing Pyramid & Test-Driven Development (TDD)](./testing-pyramid-and-tdd.md)

---

## Contributor Challenges
- [ ] Interface Segregation examples in Go and TypeScript.
- [ ] Cognitive complexity versus cyclomatic complexity analysis.
