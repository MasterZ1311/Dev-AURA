# TypeScript and Zod Reference

This manual is a complete reference for TypeScript's type system, generics, built-in utility types, strict `tsconfig.json` compiler flags, and runtime schema validation with Zod (v3/v4).

## Table of Contents

1. [TypeScript Core Types](#typescript-core-types)
2. [`unknown` vs `any` vs `never`](#unknown-vs-any-vs-never)
3. [Type Narrowing](#type-narrowing)
4. [Generics](#generics)
5. [Built-in Utility Types](#built-in-utility-types)
6. [`tsconfig.json` Strict Flags Explained](#tsconfigjson-strict-flags-explained)
7. [Zod Runtime Validation Reference (v3 / v4)](#zod-runtime-validation-reference-v3--v4)

---

## TypeScript Core Types

### Primitives

```typescript
const username: string = 'alice';
const age: number = 30;
const isActive: boolean = true;
const bigId: bigint = 9007199254740993n;
const sym: symbol = Symbol('key');
const empty: null = null;
const missing: undefined = undefined;
```

### Literal Types

Literal types restrict a variable to an exact value rather than any `string` or `number`.

```typescript
type HttpMethod = 'GET' | 'POST' | 'PUT' | 'DELETE';
type DiceRoll = 1 | 2 | 3 | 4 | 5 | 6;

const method: HttpMethod = 'POST';
```

### Union (`|`) and Intersection (`&`) Types

- **Union (`A | B`):** A value can be **either** `A` or `B`.
- **Intersection (`A & B`):** A value must satisfy **both** `A` and `B` simultaneously.

```typescript
// Union: string OR number
type Id = string | number;

// Intersection: combines all properties of both types
type Timestamped = { createdAt: Date; updatedAt: Date };
type UserRecord = { id: string; email: string } & Timestamped;

const record: UserRecord = {
  id: 'usr_1',
  email: 'alice@example.com',
  createdAt: new Date(),
  updatedAt: new Date(),
};
```

---

## `unknown` vs `any` vs `never`

| Type | Meaning | Type-Safe? | Common Use Case |
| :--- | :--- | :--- | :--- |
| `any` | Disables type checking completely | No (unsafe) | Gradual migration from JS (avoid in new code) |
| `unknown` | Top type: could be anything, must narrow before use | Yes | Parsed JSON, caught `error` in `catch (e)` |
| `never` | Bottom type: represents values that never occur | Yes | Exhaustiveness checks, functions that always throw |

```typescript
// unknown forces you to check the type before accessing properties
function parseMessage(raw: unknown): string {
  if (typeof raw === 'string') {
    return raw.toUpperCase();
  }
  throw new Error('Expected string');
}

// never represents an impossible state or a function that never returns
function fail(message: string): never {
  throw new Error(message);
}
```

---

## Type Narrowing

TypeScript refines a broad union type into a specific type inside conditional branches.

### 1. `typeof` Guard

Works for primitives (`"string"`, `"number"`, `"boolean"`, `"undefined"`, `"bigint"`, `"symbol"`, `"function"`, `"object"`).

```typescript
function formatId(id: string | number): string {
  if (typeof id === 'string') {
    return id.trim();
  }
  return id.toFixed(0);
}
```

### 2. `in` Operator Guard

Checks whether a property exists on an object.

```typescript
type Dog = { bark: () => void };
type Cat = { meow: () => void };

function speak(pet: Dog | Cat): void {
  if ('bark' in pet) {
    pet.bark();
  } else {
    pet.meow();
  }
}
```

### 3. Discriminated Unions

Every member of the union shares a literal property (the "discriminant", e.g. `status` or `kind`). Using `switch` with a `never` default gives compile-time exhaustiveness checking.

```typescript
type ApiResponse =
  | { status: 'success'; data: string[] }
  | { status: 'error'; message: string }
  | { status: 'loading' };

function handleResponse(res: ApiResponse): string {
  switch (res.status) {
    case 'success':
      return `Loaded ${res.data.length} items`;
    case 'error':
      return `Error: ${res.message}`;
    case 'loading':
      return 'Loading...';
    default: {
      // Compile-time error if a new status is added and not handled above
      const _exhaustive: never = res;
      return _exhaustive;
    }
  }
}
```

---

## Generics

Generics let you write reusable functions, interfaces, and classes that preserve type relationships between inputs and outputs.

```typescript
// Generic function
function firstItem<T>(items: T[]): T | undefined {
  return items[0];
}

const num = firstItem([10, 20, 30]); // inferred as number | undefined

// Generic interface
interface ApiResult<TData> {
  ok: boolean;
  data: TData;
}

// Generic constraint with `extends`
function getProperty<T, K extends keyof T>(obj: T, key: K): T[K] {
  return obj[key];
}

const user = { id: '1', name: 'Alice' };
const userName = getProperty(user, 'name'); // inferred as string
```

---

## Built-in Utility Types

TypeScript ships with global utility types to transform existing types without duplicating definitions.

```typescript
interface User {
  id: string;
  email: string;
  name?: string;
}

type Role = 'admin' | 'editor' | 'viewer';

function createUser(email: string, isAdmin: boolean): Promise<{ id: string; email: string }> {
  return Promise.resolve({ id: '1', email });
}
```

### 1. `Partial<T>`
Makes all properties of `T` optional. Ideal for `PATCH` update payloads.

```typescript
type UserUpdate = Partial<User>;
// { id?: string; email?: string; name?: string }
```

### 2. `Required<T>`
Makes all properties of `T` required (removes `?`).

```typescript
type CompleteUser = Required<User>;
// { id: string; email: string; name: string }
```

### 3. `Readonly<T>`
Marks all properties of `T` as `readonly` (prevents reassignment).

```typescript
type ImmutableUser = Readonly<User>;
```

### 4. `Pick<T, K>`
Constructs a type by selecting only the specified keys `K` from `T`.

```typescript
type UserCredentials = Pick<User, 'id' | 'email'>;
// { id: string; email: string }
```

### 5. `Omit<T, K>`
Constructs a type by removing the specified keys `K` from `T`.

```typescript
type NewUserInput = Omit<User, 'id'>;
// { email: string; name?: string }
```

### 6. `Record<K, V>`
Constructs an object type whose property keys are `K` and values are `V`.

```typescript
type RolePermissions = Record<Role, string[]>;
// { admin: string[]; editor: string[]; viewer: string[] }
```

### 7. `Exclude<T, U>`
Removes from union `T` all members assignable to `U`.

```typescript
type NonAdminRole = Exclude<Role, 'admin'>;
// 'editor' | 'viewer'
```

### 8. `Extract<T, U>`
Keeps from union `T` only members assignable to `U`.

```typescript
type ElevatedRole = Extract<Role, 'admin' | 'editor' | 'billing'>;
// 'admin' | 'editor'
```

### 9. `ReturnType<F>`
Extracts the return type of a function type `F`.

```typescript
type CreateUserReturn = ReturnType<typeof createUser>;
// Promise<{ id: string; email: string }>
```

### 10. `Parameters<F>`
Extracts the parameter types of a function type `F` as a tuple.

```typescript
type CreateUserArgs = Parameters<typeof createUser>;
// [email: string, isAdmin: boolean]
```

### 11. `Awaited<T>`
Recursively unwraps `Promise<...>` types to get the resolved value type.

```typescript
type CreatedUser = Awaited<ReturnType<typeof createUser>>;
// { id: string; email: string }
```

---

## `tsconfig.json` Strict Flags Explained

Enable `"strict": true` in `tsconfig.json` for all new projects. Below is what each strictness flag enforces.

```json
{
  "compilerOptions": {
    "target": "ES2022",
    "module": "NodeNext",
    "moduleResolution": "NodeNext",
    "strict": true,
    "noUncheckedIndexedAccess": true,
    "exactOptionalPropertyTypes": true,
    "noImplicitOverride": true,
    "skipLibCheck": true
  }
}
```

| Flag | What It Does |
| :--- | :--- |
| `strict` | Master switch enabling `strictNullChecks`, `noImplicitAny`, `strictFunctionTypes`, `strictBindCallApply`, `strictPropertyInitialization`, `noImplicitThis`, and `alwaysStrict`. |
| `strictNullChecks` | `null` and `undefined` are distinct types; you must check for them before accessing properties. |
| `noImplicitAny` | Errors whenever TypeScript cannot infer a type and would silently fall back to `any`. |
| `strictPropertyInitialization` | Ensures class fields are initialized in the constructor (or marked optional/definite). |
| `noUncheckedIndexedAccess` | Accessing `arr[0]` or `record[key]` includes `undefined` in the return type, preventing runtime `TypeError`s. |
| `exactOptionalPropertyTypes` | Prevents assigning `undefined` explicitly to `prop?: string` unless `prop?: string \| undefined` is declared. |
| `noImplicitOverride` | Requires the `override` keyword when a subclass overrides a base class method. |

---

## Zod Runtime Validation Reference (v3 / v4)

TypeScript types are erased at compile time—they do not protect against malformed JSON from APIs, forms, or environment variables at runtime. **Zod** validates unknown runtime data and automatically infers the TypeScript type.

> **Note on Zod v3 vs v4:** Core schema builders (`z.string()`, `z.object()`, `.safeParse()`, `.transform()`, `.refine()`, `z.infer`) work identically in Zod v3 and v4. In Zod v4, top-level format helpers like `z.email()` and `z.url()` are also available alongside `z.string().email()` (deprecated in v4 in favor of `z.email()`, though both patterns appear across codebases).

### Primitives and Built-in Checks

```typescript
import { z } from 'zod';

const nameSchema = z.string().min(2).max(100).trim();
const ageSchema = z.number().int().min(0).max(150);
const activeSchema = z.boolean().default(true);
const emailSchema = z.string().email(); // In Zod v4, z.email() is preferred
const uuidSchema = z.string().uuid();   // In Zod v4, z.uuid() is preferred
```

### Objects, Arrays, and Enums

```typescript
const RoleEnum = z.enum(['admin', 'editor', 'viewer']);

const UserSchema = z.object({
  id: z.string(),
  email: z.string().email(),
  role: RoleEnum,
  tags: z.array(z.string()).default([]),
  bio: z.string().optional(), // string | undefined
});

// Infer the static TypeScript type directly from the schema
type User = z.infer<typeof UserSchema>;
```

### Unions and Discriminated Unions

```typescript
// Standard union (tries each schema in order)
const StringOrNumber = z.union([z.string(), z.number()]);

// Discriminated union (O(1) lookup by literal key; faster & clearer errors)
const EventSchema = z.discriminatedUnion('type', [
  z.object({ type: z.literal('user.created'), userId: z.string() }),
  z.object({ type: z.literal('order.paid'), orderId: z.string(), amount: z.number() }),
]);

type AppEvent = z.infer<typeof EventSchema>;
```

### Parsing: `.parse()` vs `.safeParse()`

- `.parse(data)`: Returns the validated, typed data or **throws** a `ZodError`.
- `.safeParse(data)`: Never throws; returns `{ success: true, data }` or `{ success: false, error }`.

```typescript
const result = UserSchema.safeParse(unknownPayload);

if (!result.success) {
  console.error('Validation failed:', result.error.flatten());
} else {
  // result.data is strongly typed as User
  console.log(result.data.email);
}
```

### `.transform()` and `.refine()`

- **`.transform(fn)`:** Converts the validated value into a new shape or type during parsing.
- **`.refine(predicate, message)`:** Adds custom validation logic that built-in validators cannot express (e.g., comparing two fields).

```typescript
// Transform: normalize string input into a Date or trimmed lowercase string
const NormalizedEmail = z
  .string()
  .email()
  .transform((val) => val.trim().toLowerCase());

// Refine: cross-field validation
const PasswordResetSchema = z
  .object({
    password: z.string().min(8),
    confirmPassword: z.string(),
  })
  .refine((data) => data.password === data.confirmPassword, {
    message: 'Passwords do not match',
    path: ['confirmPassword'],
  });
```
