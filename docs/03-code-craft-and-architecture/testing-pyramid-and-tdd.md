# Testing Pyramid & Test-Driven Development (TDD)

> **Difficulty**: Beginner to Intermediate  
> **Estimated Study Time**: 25 minutes  
> **Prerequisites**: Basic knowledge of functions and running `npm test` or `pytest`  
> **Target Outcome**: Know which types of tests to write (and how many), and practice the Red-Green-Refactor loop so you can ship code with confidence.

---

## Why This Matters (Plain-English Introduction)

Testing your app by clicking around in the browser after every tiny edit is slow, exhausting, and misses edge cases. Automated tests let the computer verify hundreds of scenarios in under a second every time you save a file.

The **Testing Pyramid** answers the #1 beginner question about testing: *"Should I write unit tests, integration tests, or browser tests?"* It shows why you should have many fast **Unit Tests** at the base, a solid layer of **Integration Tests** in the middle, and a small number of **End-to-End (E2E) Tests** at the top.

---

## Visual Walkthrough

![TDD Red-Green-Refactor Cycle and Testing Pyramid](../assets/visuals/03-tdd-red-green-refactor.gif)

## Core Vocabulary (Beginner Glossary)

| Term | Plain-English Meaning |
| :--- | :--- |
| **Unit Test** | A tiny, super-fast test that checks one function or rule in isolation (no database, no network). |
| **Integration Test** | A test that checks how two or more parts work together (e.g., your API route talking to a real test database). |
| **E2E (End-to-End) Test** | A test that opens a real headless browser (e.g., Playwright) and clicks through your app just like a human user. |
| **TDD (Test-Driven Development)** | Writing a failing test *first* before writing the feature code, so you design clean, testable functions from the start. |
| **Assertion (`expect(...)`)** | A statement in a test checking that the actual output matches what you expected. |

---

## The Testing Pyramid

```mermaid
graph TD
    A[E2E / Browser Tests - Top 10% - Critical Golden Paths] --> B[Integration Tests - Mid 30% - DB / API / Services]
    B --> C[Unit Tests - Base 60% - Fast, Pure Logic, Isolated]
```

1. **Unit Tests (60%)**: Test isolated functions, state transitions, and business logic invariants. Execution time must remain under milliseconds.
2. **Integration Tests (30%)**: Verify interactions across database repositories, HTTP handlers, and cache layers.
3. **End-to-End Tests (10%)**: Validate core user workflows (e.g., Registration -> Checkout -> Confirmation) using Playwright or Cypress.

---

## Test-Driven Development Cycle

1. **Red**: Write a failing test specifying the desired behavior.
2. **Green**: Write the minimal code required to pass the test.
3. **Refactor**: Improve design, readability, and performance while keeping tests green.

### Code Sample (Vitest / Jest):
```typescript
import { describe, it, expect } from 'vitest';
import { calculateDiscount } from './discount';

describe('calculateDiscount', () => {
  it('applies 20% discount for VIP tier users on orders over $100', () => {
    const result = calculateDiscount({
      userTier: 'VIP',
      orderTotal: 150
    });

    expect(result.discountAmount).toBe(30);
    expect(result.finalTotal).toBe(120);
  });

  it('does not apply discount if order total is under $100', () => {
    const result = calculateDiscount({
      userTier: 'VIP',
      orderTotal: 80
    });

    expect(result.discountAmount).toBe(0);
    expect(result.finalTotal).toBe(80);
  });
});
```

---

## Common Mistakes & Troubleshooting

| Mistake | Why It Happens | How to Fix It |
| :--- | :--- | :--- |
| **Inverted Pyramid (Ice Cream Cone)** | Writing 100 slow browser E2E tests and 0 unit tests. | Move business-rule checks (discounts, permissions, math) into fast unit tests; keep E2E tests for critical user flows only. |
| **Testing implementation details** | Asserting on private helper calls instead of final inputs and outputs. | Test *behavior* ("given VIP + $150, finalTotal is $120") so you can refactor internal code freely. |
| **Flaky tests that pass sometimes and fail sometimes** | Depending on real clocks (`new Date()`), random numbers, or shared database state. | Pass timestamps/randomness as arguments and reset test state before each test (`beforeEach`). |

---

## Study Check & Practice Exercises

### Self-Test Questions

1. **In the Testing Pyramid, which type of test should make up the largest share (~60%) and why?**
   <details>
   <summary>Reveal Answer</summary>
   Unit tests, because they run in milliseconds, require no database or browser, and pinpoint exact bugs immediately.
   </details>

2. **What are the three steps of the TDD cycle in order?**
   <details>
   <summary>Reveal Answer</summary>
   Red (write a failing test) -&gt; Green (write the simplest code to pass it) -&gt; Refactor (clean up the code while keeping the test passing).
   </details>

3. **Why should E2E browser tests only cover ~10% of your suite?**
   <details>
   <summary>Reveal Answer</summary>
   They are slow to run, require a full browser and running server, and are more prone to timing flakiness than unit tests.
   </details>

### Hands-On Mini-Exercise (15 Minutes)
Using TDD (Red -> Green -> Refactor):
1. Write a failing test for a `clamp(value, min, max)` function (e.g., `clamp(15, 0, 10)` returns `10`, `clamp(-5, 0, 10)` returns `0`).
2. Run the test and watch it fail (Red).
3. Implement `clamp` and watch it pass (Green), then add edge-case tests (`min === max`).

---

## References & Next Steps

- [Martin Fowler: The Practical Test Pyramid](https://martinfowler.com/articles/practical-test-pyramid.html)
- **Next Guide**: [Production Design Patterns](./design-patterns-in-practice.md)

---

## Contributor Challenges
- [ ] Guide on using **Testcontainers** for real PostgreSQL and Redis integration testing.
- [ ] API Contract testing guide using **Pact**.
