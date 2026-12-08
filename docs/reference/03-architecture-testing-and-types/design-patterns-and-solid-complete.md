# Design Patterns and SOLID Principles Reference

This manual is a complete, beginner-friendly reference for object-oriented design principles (SOLID), classic design patterns (Creational, Structural, Behavioral), and modern architectural styles. Every concept is explained in plain English with real-world TypeScript and Python examples.

## Table of Contents

1. [SOLID Principles](#solid-principles)
2. [Creational Patterns](#creational-patterns)
3. [Structural Patterns](#structural-patterns)
4. [Behavioral Patterns](#behavioral-patterns)
5. [Architectural Styles](#architectural-styles)

---

## SOLID Principles

SOLID is an acronym for five core software design principles introduced by Robert C. Martin. Following them keeps code modular, testable, and easy to change without breaking unrelated features.

### 1. Single Responsibility Principle (SRP)

**What it means:** A class, module, or function should have only one reason to change—meaning it should own one cohesive job.

**Why it matters:** When one class handles database queries, business rules, and email formatting, changing the email template forces you to touch and re-test database code.

#### Bad Example (TypeScript)

```typescript
class UserService {
  async registerUser(email: string, password: string): Promise<void> {
    // 1. Validation logic
    if (!email.includes('@')) {
      throw new Error('Invalid email');
    }

    // 2. Database persistence logic
    console.log(`INSERT INTO users (email, password) VALUES (${email}, ...)`);

    // 3. Email formatting & sending logic
    console.log(`Sending welcome email to ${email} via SMTP...`);
  }
}
```

#### Good Example (TypeScript)

```typescript
class UserValidator {
  validateEmail(email: string): void {
    if (!email.includes('@')) {
      throw new Error('Invalid email');
    }
  }
}

class UserRepository {
  async save(email: string, passwordHash: string): Promise<void> {
    console.log(`INSERT INTO users (email, password_hash) VALUES (${email}, ${passwordHash})`);
  }
}

class WelcomeEmailSender {
  async send(email: string): Promise<void> {
    console.log(`Sending welcome email to ${email} via SMTP...`);
  }
}

class UserRegistrationService {
  constructor(
    private validator: UserValidator,
    private repo: UserRepository,
    private mailer: WelcomeEmailSender
  ) {}

  async register(email: string, passwordHash: string): Promise<void> {
    this.validator.validateEmail(email);
    await this.repo.save(email, passwordHash);
    await this.mailer.send(email);
  }
}
```

#### Good Example (Python)

```python
class UserValidator:
    def validate_email(self, email: str) -> None:
        if "@" not in email:
            raise ValueError("Invalid email")


class UserRepository:
    def save(self, email: str, password_hash: str) -> None:
        print(f"INSERT INTO users (email, password_hash) VALUES ({email}, {password_hash})")


class WelcomeEmailSender:
    def send(self, email: str) -> None:
        print(f"Sending welcome email to {email}")


class UserRegistrationService:
    def __init__(
        self,
        validator: UserValidator,
        repo: UserRepository,
        mailer: WelcomeEmailSender,
    ) -> None:
        self.validator = validator
        self.repo = repo
        self.mailer = mailer

    def register(self, email: str, password_hash: str) -> None:
        self.validator.validate_email(email)
        self.repo.save(email, password_hash)
        self.mailer.send(email)
```

---

### 2. Open/Closed Principle (OCP)

**What it means:** Software entities should be **open for extension**, but **closed for modification**. You should be able to add new behavior without editing existing, tested code.

**Why it matters:** Adding a new discount type or payment method should not require modifying a giant `if/else` or `switch` statement that risks breaking existing cases.

#### Bad Example (TypeScript)

```typescript
class DiscountCalculator {
  calculate(customerType: string, amount: number): number {
    if (customerType === 'regular') {
      return amount * 0.95;
    } else if (customerType === 'vip') {
      return amount * 0.8;
    }
    // Every new tier requires modifying this method
    return amount;
  }
}
```

#### Good Example (TypeScript)

```typescript
interface DiscountPolicy {
  apply(amount: number): number;
}

class RegularDiscount implements DiscountPolicy {
  apply(amount: number): number {
    return amount * 0.95;
  }
}

class VipDiscount implements DiscountPolicy {
  apply(amount: number): number {
    return amount * 0.8;
  }
}

class SeasonalDiscount implements DiscountPolicy {
  apply(amount: number): number {
    return amount * 0.7;
  }
}

class DiscountCalculator {
  calculate(policy: DiscountPolicy, amount: number): number {
    return policy.apply(amount);
  }
}
```

#### Good Example (Python)

```python
from abc import ABC, abstractmethod


class DiscountPolicy(ABC):
    @abstractmethod
    def apply(self, amount: float) -> float:
        pass


class RegularDiscount(DiscountPolicy):
    def apply(self, amount: float) -> float:
        return amount * 0.95


class VipDiscount(DiscountPolicy):
    def apply(self, amount: float) -> float:
        return amount * 0.80


def calculate_discount(policy: DiscountPolicy, amount: float) -> float:
    return policy.apply(amount)
```

---

### 3. Liskov Substitution Principle (LSP)

**What it means:** Subtypes must be substitutable for their base types without breaking the caller's expectations. If `B` inherits from `A`, any code expecting `A` should work seamlessly with `B`.

**Why it matters:** Throwing `NotImplementedError` in a subclass or silently changing return semantics causes runtime crashes when polymorphism is used.

#### Bad Example (Python)

```python
class Bird:
    def fly(self) -> str:
        return "Flying high"


class Ostrich(Bird):
    def fly(self) -> str:
        # Violates LSP: callers of Bird.fly() do not expect a crash
        raise NotImplementedError("Ostriches cannot fly")
```

#### Good Example (Python)

```python
from abc import ABC, abstractmethod


class Bird(ABC):
    @abstractmethod
    def move(self) -> str:
        pass


class Sparrow(Bird):
    def move(self) -> str:
        return "Flying through the sky"


class Ostrich(Bird):
    def move(self) -> str:
        return "Running on land"


def make_bird_move(bird: Bird) -> None:
    print(bird.move())
```

#### Good Example (TypeScript)

```typescript
interface Bird {
  move(): string;
}

class Sparrow implements Bird {
  move(): string {
    return 'Flying through the sky';
  }
}

class Ostrich implements Bird {
  move(): string {
    return 'Running on land';
  }
}

function makeBirdMove(bird: Bird): void {
  console.log(bird.move());
}
```

---

### 4. Interface Segregation Principle (ISP)

**What it means:** Clients should not be forced to depend on interfaces (or methods) they do not use. Prefer several small, focused interfaces over one giant "fat" interface.

**Why it matters:** A read-only storage adapter should not have to implement `delete()` and `write()` stubs just to satisfy a bloated interface.

#### Bad Example (TypeScript)

```typescript
interface Worker {
  work(): void;
  eat(): void;
  sleep(): void;
}

class RobotWorker implements Worker {
  work(): void {
    console.log('Assembling parts');
  }
  eat(): void {
    throw new Error('Robots do not eat');
  }
  sleep(): void {
    throw new Error('Robots do not sleep');
  }
}
```

#### Good Example (TypeScript)

```typescript
interface Workable {
  work(): void;
}

interface Feedable {
  eat(): void;
}

class HumanWorker implements Workable, Feedable {
  work(): void {
    console.log('Writing code');
  }
  eat(): void {
    console.log('Eating lunch');
  }
}

class RobotWorker implements Workable {
  work(): void {
    console.log('Assembling parts');
  }
}
```

#### Good Example (Python)

```python
from typing import Protocol


class Workable(Protocol):
    def work(self) -> None: ...


class Feedable(Protocol):
    def eat(self) -> None: ...


class RobotWorker:
    def work(self) -> None:
        print("Assembling parts")
```

---

### 5. Dependency Inversion Principle (DIP)

**What it means:**
1. High-level modules (business logic) should not depend on low-level modules (database drivers, HTTP clients). Both should depend on abstractions (interfaces/protocols).
2. Abstractions should not depend on details; details should depend on abstractions.

**Why it matters:** You can swap PostgreSQL for an in-memory mock in unit tests without changing a single line of your business logic.

#### Bad Example (TypeScript)

```typescript
class PostgresDatabase {
  query(sql: string): void {
    console.log(`Executing on Postgres: ${sql}`);
  }
}

class OrderService {
  // Tightly coupled to concrete PostgresDatabase
  private db = new PostgresDatabase();

  createOrder(id: string): void {
    this.db.query(`INSERT INTO orders VALUES ('${id}')`);
  }
}
```

#### Good Example (TypeScript)

```typescript
interface OrderStore {
  saveOrder(id: string): void;
}

class PostgresOrderStore implements OrderStore {
  saveOrder(id: string): void {
    console.log(`Postgres INSERT order ${id}`);
  }
}

class InMemoryOrderStore implements OrderStore {
  public orders: string[] = [];
  saveOrder(id: string): void {
    this.orders.push(id);
  }
}

class OrderService {
  constructor(private store: OrderStore) {}

  createOrder(id: string): void {
    this.store.saveOrder(id);
  }
}
```

#### Good Example (Python)

```python
from typing import Protocol


class OrderStore(Protocol):
    def save_order(self, order_id: str) -> None: ...


class PostgresOrderStore:
    def save_order(self, order_id: str) -> None:
        print(f"Postgres INSERT order {order_id}")


class InMemoryOrderStore:
    def __init__(self) -> None:
        self.orders: list[str] = []

    def save_order(self, order_id: str) -> None:
        self.orders.append(order_id)


class OrderService:
    def __init__(self, store: OrderStore) -> None:
        self.store = store

    def create_order(self, order_id: str) -> None:
        self.store.save_order(order_id)
```

---

## Creational Patterns

Creational patterns control how objects are instantiated, hiding complex setup logic and decoupling callers from concrete classes.

### 1. Factory Pattern

**What it does:** Centralizes object creation behind a function or method so callers ask for an abstraction without knowing which concrete class is instantiated.

**When to use:** When the exact object type depends on configuration, user input, or environment (e.g., choosing between S3 storage and local disk storage).

#### TypeScript Example (Factory Function / Method)

```typescript
interface NotificationSender {
  send(to: string, message: string): void;
}

class EmailSender implements NotificationSender {
  send(to: string, message: string): void {
    console.log(`Email to ${to}: ${message}`);
  }
}

class SmsSender implements NotificationSender {
  send(to: string, message: string): void {
    console.log(`SMS to ${to}: ${message}`);
  }
}

function createNotificationSender(channel: 'email' | 'sms'): NotificationSender {
  switch (channel) {
    case 'email':
      return new EmailSender();
    case 'sms':
      return new SmsSender();
  }
}

const sender = createNotificationSender('email');
sender.send('alice@example.com', 'Your order shipped.');
```

#### Python Example

```python
from typing import Literal, Protocol


class NotificationSender(Protocol):
    def send(self, to: str, message: str) -> None: ...


class EmailSender:
    def send(self, to: str, message: str) -> None:
        print(f"Email to {to}: {message}")


class SmsSender:
    def send(self, to: str, message: str) -> None:
        print(f"SMS to {to}: {message}")


def create_sender(channel: Literal["email", "sms"]) -> NotificationSender:
    if channel == "email":
        return EmailSender()
    if channel == "sms":
        return SmsSender()
    raise ValueError(f"Unsupported channel: {channel}")
```

---

### 2. Builder Pattern

**What it does:** Constructs complex objects step-by-step using a fluent API, avoiding constructors with 10+ optional parameters.

**When to use:** Building SQL queries, HTTP requests, configuration objects, or test data fixtures with many optional fields.

#### TypeScript Example

```typescript
interface HttpRequestConfig {
  method: string;
  url: string;
  headers: Record<string, string>;
  timeoutMs: number;
  body?: string;
}

class HttpRequestBuilder {
  private config: HttpRequestConfig = {
    method: 'GET',
    url: '',
    headers: {},
    timeoutMs: 5000,
  };

  setMethod(method: 'GET' | 'POST' | 'PUT' | 'DELETE'): this {
    this.config.method = method;
    return this;
  }

  setUrl(url: string): this {
    this.config.url = url;
    return this;
  }

  addHeader(key: string, value: string): this {
    this.config.headers[key] = value;
    return this;
  }

  setTimeout(ms: number): this {
    this.config.timeoutMs = ms;
    return this;
  }

  setJsonBody(data: unknown): this {
    this.addHeader('Content-Type', 'application/json');
    this.config.body = JSON.stringify(data);
    return this;
  }

  build(): HttpRequestConfig {
    if (!this.config.url) {
      throw new Error('URL is required');
    }
    return { ...this.config, headers: { ...this.config.headers } };
  }
}

const req = new HttpRequestBuilder()
  .setMethod('POST')
  .setUrl('https://api.example.com/users')
  .setJsonBody({ name: 'Alice' })
  .setTimeout(3000)
  .build();
```

---

### 3. Singleton Pattern (and Why It Is Often an Anti-Pattern)

**What it does:** Ensures a class has only one instance across the entire application and provides a global access point to it.

#### Classic Singleton (TypeScript)

```typescript
class ConfigManager {
  private static instance: ConfigManager | null = null;
  public readonly apiUrl: string;

  private constructor() {
    this.apiUrl = process.env.API_URL ?? 'http://localhost:3000';
  }

  static getInstance(): ConfigManager {
    if (!ConfigManager.instance) {
      ConfigManager.instance = new ConfigManager();
    }
    return ConfigManager.instance;
  }
}
```

#### Why Singleton Is Often an Anti-Pattern

1. **Hidden Dependencies:** Functions that call `ConfigManager.getInstance()` hide their dependencies from their function signature.
2. **Global Mutable State:** Tests running in parallel or sequentially can leak state through the singleton, causing flaky tests.
3. **Hard to Mock:** Replacing a singleton with a fake in a unit test requires monkey-patching globals instead of passing a mock parameter.
4. **Concurrency Issues:** In multi-threaded runtimes, lazy initialization requires locking; in serverless/worker environments, "single instance" assumptions break across isolates.

**Safer Alternative:** Create a single instance at your application's **composition root** (entry point) and pass it down via **Dependency Injection** (or use a module-scoped read-only constant for pure configuration).

---

### 4. Dependency Injection (DI)

**What it does:** Instead of a class creating its own dependencies with `new`, the caller provides ("injects") them—most commonly through the constructor.

**Why it matters:** Enables unit testing with mocks, enforces DIP, and keeps components decoupled.

#### TypeScript Example (Constructor Injection)

```typescript
interface Logger {
  info(msg: string): void;
}

interface PaymentGateway {
  charge(amountCents: number): Promise<boolean>;
}

class CheckoutService {
  constructor(
    private readonly payments: PaymentGateway,
    private readonly logger: Logger
  ) {}

  async checkout(amountCents: number): Promise<void> {
    this.logger.info(`Charging ${amountCents} cents`);
    const ok = await this.payments.charge(amountCents);
    if (!ok) {
      throw new Error('Payment failed');
    }
  }
}

// Composition Root (e.g., main.ts)
const consoleLogger: Logger = { info: (m) => console.log(m) };
const stripeGateway: PaymentGateway = { charge: async () => true };
const checkoutService = new CheckoutService(stripeGateway, consoleLogger);
```

---

## Structural Patterns

Structural patterns describe how to compose classes and objects into larger structures while keeping them flexible and easy to maintain.

### 1. Adapter Pattern

**What it does:** Translates an incompatible interface from a third-party library or legacy system into the interface your application expects.

**Real-world example:** Wrapping Stripe's SDK or an old XML API so your app only talks to a clean `PaymentProcessor` interface.

#### TypeScript Example

```typescript
// Target interface expected by our app
interface WeatherProvider {
  getTemperatureCelsius(city: string): Promise<number>;
}

// Legacy third-party SDK returning Fahrenheit and nested objects
class LegacyWeatherApi {
  async fetchWeather(location: string): Promise<{ tempF: number }> {
    return { tempF: 77 };
  }
}

// Adapter translating LegacyWeatherApi -> WeatherProvider
class LegacyWeatherAdapter implements WeatherProvider {
  constructor(private legacyApi: LegacyWeatherApi) {}

  async getTemperatureCelsius(city: string): Promise<number> {
    const data = await this.legacyApi.fetchWeather(city);
    return ((data.tempF - 32) * 5) / 9;
  }
}
```

---

### 2. Facade Pattern

**What it does:** Provides a single, simplified interface to a complex subsystem of multiple classes, libraries, or APIs.

**Real-world example:** A `VideoConverterFacade.convert(file, 'mp4')` method that internally coordinates demuxing, codec selection, audio resampling, and bitrate adjustment.

#### Python Example

```python
class AudioExtractor:
    def extract(self, file_path: str) -> bytes:
        return b"raw-audio"


class VideoTranscoder:
    def transcode(self, file_path: str, codec: str) -> bytes:
        return b"transcoded-video"


class Muxer:
    def combine(self, video: bytes, audio: bytes, out_path: str) -> None:
        print(f"Saved muxed file to {out_path}")


class MediaConversionFacade:
    def __init__(self) -> None:
        self._audio = AudioExtractor()
        self._video = VideoTranscoder()
        self._muxer = Muxer()

    def convert_to_mp4(self, source: str, destination: str) -> None:
        audio = self._audio.extract(source)
        video = self._video.transcode(source, "h264")
        self._muxer.combine(video, audio, destination)
```

---

### 3. Decorator Pattern

**What it does:** Dynamically wraps an object to add new behavior (like logging, caching, retries, or timing) without modifying the original class or using deep inheritance trees.

**Real-world example:** Adding caching or retry logic around an HTTP client or repository.

#### TypeScript Example

```typescript
interface DataFetcher {
  fetch(key: string): Promise<string>;
}

class HttpDataFetcher implements DataFetcher {
  async fetch(key: string): Promise<string> {
    console.log(`Fetching ${key} over network...`);
    return `value-for-${key}`;
  }
}

class CachingDataFetcher implements DataFetcher {
  private cache = new Map<string, string>();

  constructor(private inner: DataFetcher) {}

  async fetch(key: string): Promise<string> {
    const cached = this.cache.get(key);
    if (cached !== undefined) {
      return cached;
    }
    const fresh = await this.inner.fetch(key);
    this.cache.set(key, fresh);
    return fresh;
  }
}

const fetcher = new CachingDataFetcher(new HttpDataFetcher());
```

---

### 4. Proxy Pattern

**What it does:** Provides a placeholder or surrogate for another object to control access to it—such as lazy initialization, access control (permissions), rate limiting, or remote RPC calls.

**Decorator vs. Proxy:** A Decorator adds responsibilities/enhancements (often stacked); a Proxy controls access to the underlying subject and usually manages its lifecycle or security boundary.

#### TypeScript Example (Access Control Proxy)

```typescript
interface DocumentStore {
  read(docId: string): string;
  delete(docId: string): void;
}

class RealDocumentStore implements DocumentStore {
  read(docId: string): string {
    return `Contents of ${docId}`;
  }
  delete(docId: string): void {
    console.log(`Deleted ${docId}`);
  }
}

class ProtectedDocumentProxy implements DocumentStore {
  constructor(
    private realStore: DocumentStore,
    private userRole: 'admin' | 'viewer'
  ) {}

  read(docId: string): string {
    return this.realStore.read(docId);
  }

  delete(docId: string): void {
    if (this.userRole !== 'admin') {
      throw new Error('Forbidden: only admins can delete documents');
    }
    this.realStore.delete(docId);
  }
}
```

---

### 5. Repository Pattern

**What it does:** Mediates between the domain/business layer and the data mapping layer (SQL, ORM, NoSQL), exposing a collection-like interface (`findById`, `save`, `delete`) for domain entities.

**Why it matters:** Keeps SQL queries and ORM details out of your business services, making business logic easy to test with an in-memory repository.

#### TypeScript Example

```typescript
interface User {
  id: string;
  email: string;
}

interface UserRepository {
  findById(id: string): Promise<User | null>;
  save(user: User): Promise<void>;
}

class PostgresUserRepository implements UserRepository {
  async findById(id: string): Promise<User | null> {
    // Runs SQL: SELECT id, email FROM users WHERE id = $1
    return { id, email: 'alice@example.com' };
  }

  async save(user: User): Promise<void> {
    // Runs SQL: INSERT INTO users ... ON CONFLICT DO UPDATE
    console.log(`Saved user ${user.id}`);
  }
}
```

---

## Behavioral Patterns

Behavioral patterns define how objects communicate, assign responsibilities, and manage state transitions.

### 1. Strategy Pattern

**What it does:** Defines a family of interchangeable algorithms, encapsulates each one, and lets you swap them at runtime.

**Real-world example:** Selecting a sorting algorithm, shipping rate calculator, or authentication provider at runtime.

#### Python Example

```python
from typing import Protocol


class CompressionStrategy(Protocol):
    def compress(self, data: bytes) -> bytes: ...


class ZipCompression:
    def compress(self, data: bytes) -> bytes:
        return b"ZIP:" + data


class GzipCompression:
    def compress(self, data: bytes) -> bytes:
        return b"GZIP:" + data


class FileArchiver:
    def __init__(self, strategy: CompressionStrategy) -> None:
        self.strategy = strategy

    def archive(self, data: bytes) -> bytes:
        return self.strategy.compress(data)
```

---

### 2. Observer / Pub-Sub Pattern

**What it does:**
- **Observer:** A subject maintains a list of dependents (observers) and notifies them automatically when its state changes.
- **Pub-Sub (Publish-Subscribe):** Publishers emit events to a central event bus/broker without knowing who the subscribers are.

**Real-world example:** UI event listeners, React state updates, or emitting an `OrderPaid` event that triggers email receipts, inventory deduction, and analytics independently.

#### TypeScript Example (Typed Event Emitter / Pub-Sub)

```typescript
type Listener<T> = (payload: T) => void;

class EventBus<Events extends Record<string, unknown>> {
  private listeners = new Map<keyof Events, Set<Listener<never>>>();

  subscribe<K extends keyof Events>(event: K, listener: Listener<Events[K]>): () => void {
    if (!this.listeners.has(event)) {
      this.listeners.set(event, new Set());
    }
    const set = this.listeners.get(event)!;
    set.add(listener as Listener<never>);
    return () => set.delete(listener as Listener<never>);
  }

  publish<K extends keyof Events>(event: K, payload: Events[K]): void {
    const set = this.listeners.get(event);
    if (!set) return;
    for (const listener of set) {
      (listener as Listener<Events[K]>)(payload);
    }
  }
}

type AppEvents = {
  orderPlaced: { orderId: string; total: number };
};

const bus = new EventBus<AppEvents>();
const unsubscribe = bus.subscribe('orderPlaced', (e) => {
  console.log(`Send receipt for ${e.orderId}`);
});
bus.publish('orderPlaced', { orderId: 'ord_123', total: 4999 });
unsubscribe();
```

---

### 3. Middleware / Chain of Responsibility

**What it does:** Passes a request along a chain of handlers. Each handler can inspect/modify the request, short-circuit and return early (e.g., auth failure), or call `next()` to pass control to the next handler.

**Real-world example:** Express/Hono/Fastify HTTP middleware, Redux middleware, or validation pipelines.

#### TypeScript Example

```typescript
interface RequestContext {
  userId?: string;
  path: string;
}

type NextFn = () => Promise<void>;
type Middleware = (ctx: RequestContext, next: NextFn) => Promise<void>;

async function runPipeline(ctx: RequestContext, middlewares: Middleware[]): Promise<void> {
  let index = -1;
  async function dispatch(i: number): Promise<void> {
    if (i <= index) throw new Error('next() called multiple times');
    index = i;
    const fn = middlewares[i];
    if (!fn) return;
    await fn(ctx, () => dispatch(i + 1));
  }
  await dispatch(0);
}

const loggerMiddleware: Middleware = async (ctx, next) => {
  console.log(`-> ${ctx.path}`);
  await next();
  console.log(`<- ${ctx.path}`);
};

const authMiddleware: Middleware = async (ctx, next) => {
  if (!ctx.userId) {
    throw new Error('Unauthorized');
  }
  await next();
};
```

---

### 4. Command Pattern

**What it does:** Encapsulates a request or action as a standalone object containing all information needed to execute it—enabling undo/redo, queuing, logging, and deferred execution.

**Real-world example:** Text editor undo/redo stacks, job queues, or transactional operations.

#### TypeScript Example

```typescript
interface Command {
  execute(): void;
  undo(): void;
}

class TextBuffer {
  public content = '';
}

class AppendTextCommand implements Command {
  constructor(
    private buffer: TextBuffer,
    private text: string
  ) {}

  execute(): void {
    this.buffer.content += this.text;
  }

  undo(): void {
    this.buffer.content = this.buffer.content.slice(0, -this.text.length);
  }
}

const doc = new TextBuffer();
const cmd = new AppendTextCommand(doc, 'Hello');
cmd.execute(); // doc.content === 'Hello'
cmd.undo();    // doc.content === ''
```

---

### 5. State Machine Pattern

**What it does:** Models an entity as a finite set of explicit states and allowed transitions, preventing invalid states (like shipping a cancelled order).

**Why it matters:** Replaces fragile boolean flags (`isPaid`, `isCancelled`, `isShipped`) with a single `state` and explicit transition rules.

#### TypeScript Example

```typescript
type OrderState = 'pending' | 'paid' | 'shipped' | 'cancelled';
type OrderEvent = 'PAY' | 'SHIP' | 'CANCEL';

const transitions: Record<OrderState, Partial<Record<OrderEvent, OrderState>>> = {
  pending: { PAY: 'paid', CANCEL: 'cancelled' },
  paid: { SHIP: 'shipped', CANCEL: 'cancelled' },
  shipped: {},
  cancelled: {},
};

class OrderStateMachine {
  constructor(private state: OrderState = 'pending') {}

  get currentState(): OrderState {
    return this.state;
  }

  transition(event: OrderEvent): OrderState {
    const nextState = transitions[this.state][event];
    if (!nextState) {
      throw new Error(`Invalid transition: ${this.state} -> ${event}`);
    }
    this.state = nextState;
    return this.state;
  }
}
```

---

## Architectural Styles

Architectural styles organize an entire codebase or distributed system into clear boundaries and dependency rules.

### 1. Layered (N-Tier) Architecture

**How it works:** Code is organized into horizontal layers, typically:
1. **Presentation Layer** (HTTP controllers, UI components)
2. **Business / Service Layer** (domain rules, workflows)
3. **Data Access Layer** (repositories, SQL/ORM)

**Dependency rule:** Each layer only calls the layer directly below it.

**Pros:** Simple, familiar, fast to scaffold for CRUD apps.
**Cons:** Tends to become database-centric over time; business logic often leaks into controllers or ORM models.

```text
[ Presentation / Controllers ]
              |
              v
[  Business / Service Layer  ]
              |
              v
[    Data Access / ORM       ]
              |
              v
[         Database           ]
```

---

### 2. Hexagonal Architecture (Ports & Adapters)

**How it works:** Places the core application/domain logic in the center, completely isolated from frameworks, databases, and external APIs.
- **Ports:** Interfaces defined by the core (e.g., `OrderRepository` for outgoing data, `CreateOrderUseCase` for incoming commands).
- **Adapters:** Concrete implementations outside the core that plug into ports (e.g., HTTP REST controller as a driving adapter; Postgres repository or Stripe client as a driven adapter).

**Dependency rule:** All dependencies point **inward** toward the core.

```text
  HTTP Adapter ---> [ Driving Port ]
                          |
                    [ Core Domain ]
                          |
                    [ Driven Port ] <--- Postgres Adapter
                                    <--- Stripe Adapter
```

---

### 3. Clean Architecture

**How it works:** Extends Hexagonal Architecture into concentric rings:
1. **Entities (innermost):** Enterprise-wide business rules and core data structures.
2. **Use Cases:** Application-specific workflows (e.g., `TransferFunds`).
3. **Interface Adapters:** Controllers, Presenters, Gateways/Repositories converting data between Use Cases and external formats.
4. **Frameworks & Drivers (outermost):** Express, Django, PostgreSQL, React, CLI.

**The Golden Dependency Rule:** Source code dependencies can only point **inward**. Nothing in an inner circle can know anything about an outer circle.

---

### 4. Event-Driven Architecture (EDA)

**How it works:** Services communicate asynchronously by producing and consuming events (e.g., via Kafka, RabbitMQ, AWS EventBridge, or Redis Streams) rather than synchronous HTTP/RPC calls.

**Pros:** Loose coupling, high scalability, resilient to downstream slowdowns (consumers process at their own pace).
**Cons:** Harder to trace/debug distributed flows, eventual consistency, requires idempotent consumers and dead-letter queues (DLQs).

```text
[Order Service] --(OrderCreated)--> [Message Broker]
                                        |----> [Inventory Service]
                                        |----> [Email Service]
                                        |----> [Analytics Service]
```

---

### 5. CQRS (Command Query Responsibility Segregation)

**How it works:** Separates the model and data path for **writes (Commands)** from **reads (Queries)**:
- **Command side:** Validates business invariants, updates the write store (often normalized SQL or an Event Store).
- **Query side:** Reads from a denormalized, fast read store (e.g., materialized views, Elasticsearch, Redis) tailored to UI screens.

**When to use:** High-read / complex-write systems where a single normalized schema cannot serve both transactional integrity and fast reporting queries.
**Caution:** Adds complexity and eventual consistency if separate databases are used; avoid for simple CRUD apps.
