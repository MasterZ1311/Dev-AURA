# Testing and TDD Commands Reference

This manual is a complete reference for software testing layers, Test-Driven Development (TDD), and the CLI commands and assertion APIs for Vitest, Jest, Pytest, Playwright, Rust (`cargo test`), and Go (`go test`).

## Table of Contents

1. [The Testing Pyramid and Test Types](#the-testing-pyramid-and-test-types)
2. [Test-Driven Development (TDD) Cycle](#test-driven-development-tdd-cycle)
3. [Vitest and Jest Reference](#vitest-and-jest-reference)
4. [Pytest Reference](#pytest-reference)
5. [Playwright E2E Reference](#playwright-e2e-reference)
6. [Rust Testing (`cargo test`)](#rust-testing-cargo-test)
7. [Go Testing (`go test`)](#go-testing-go-test)

---

## The Testing Pyramid and Test Types

A healthy test suite balances speed, cost, and confidence. Fast, isolated tests make up the base; slower, full-stack tests sit at the top.

```text
          /  E2E  \          Slowest, highest realism, fewest tests
         /Contract \         Verifies API schemas between services
        /Integration\        Tests real DB, cache, or HTTP boundaries
       /  Unit Tests \       Fastest, isolated, largest volume
```

### 1. Unit Tests
- **What they test:** A single function, class, or module in isolation, with external I/O (databases, HTTP APIs, filesystem) mocked or stubbed.
- **Speed:** Milliseconds per test.

### 2. Integration Tests
- **What they test:** Multiple components working together across real boundaries—for example, an API route talking to a real PostgreSQL container or Redis instance.
- **Speed:** Tens to hundreds of milliseconds per test.

### 3. Contract Tests
- **What they test:** That a service's API request/response format matches what its consumers expect (e.g., OpenAPI schema validation, Pact consumer-driven contracts), preventing silent breaking changes between microservices.

### 4. End-to-End (E2E) Tests
- **What they test:** Full user journeys in a real browser (e.g., Playwright clicking buttons, submitting forms, and verifying database state).
- **Speed:** Seconds per test; run on critical paths (signup, checkout, login).

### 5. Smoke Tests
- **What they test:** A minimal set of fast checks run immediately after deployment (e.g., `GET /health` returns `200 OK`, homepage renders, login works) to verify the environment is alive.

### 6. Load / Performance Tests
- **What they test:** How the system behaves under concurrent traffic (latency percentiles p95/p99, throughput, memory leaks, error rates) using tools like `k6`, `locust`, or `artillery`.

---

## Test-Driven Development (TDD) Cycle

TDD follows a strict three-step loop known as **Red - Green - Refactor**:

1. **Red:** Write a failing test that describes the desired behavior before writing any production code.
2. **Green:** Write the simplest production code needed to make the test pass.
3. **Refactor:** Clean up duplication, improve naming, and optimize structure while keeping all tests green.

---

## Vitest and Jest Reference

Vitest (modern Vite-native runner) and Jest (classic Node/React runner) share nearly identical syntax and CLI flags.

### CLI Commands and Flags

```bash
# Run all tests once (Vitest default in CI; in local dev Vitest watches by default)
npx vitest run
npx jest

# Run in watch mode (re-runs affected tests on file save)
npx vitest
npx jest --watch

# Run tests with code coverage report
npx vitest run --coverage
npx jest --coverage

# Filter tests by test name or describe block (-t / --testNamePattern)
npx vitest run -t "calculates tax"
npx jest -t "calculates tax"

# Run only tests in a specific file
npx vitest run src/utils/pricing.test.ts
npx jest src/utils/pricing.test.ts

# Open Vitest interactive browser UI dashboard
npx vitest --ui

# Update snapshots (use carefully—verify diffs first!)
npx vitest run -u
npx jest -u
```

**Flag Reference:**
- `--watch`: Keeps the runner open and re-runs tests when files change.
- `--coverage`: Measures line, branch, function, and statement coverage (uses `v8` or `istanbul`).
- `-t <pattern>`: Filters individual `it()` / `test()` blocks whose full name matches the regex or substring.
- `--ui`: Launches a local web UI (Vitest) to inspect test trees, console logs, and module graphs.
- `--bail <n>`: Stops execution after `n` test failures (useful in CI for fast feedback).

### Assertion API (`expect`)

```typescript
import { describe, it, expect, beforeEach, afterEach, vi } from 'vitest';

describe('Pricing calculator', () => {
  it('uses strict equality for primitives with toBe', () => {
    expect(2 + 2).toBe(4);
    expect('hello').toBe('hello');
  });

  it('uses deep equality for objects and arrays with toEqual', () => {
    const user = { id: 1, roles: ['admin'] };
    expect(user).toEqual({ id: 1, roles: ['admin'] });
  });

  it('checks thrown errors with toThrow', () => {
    const parseJson = () => JSON.parse('invalid');
    expect(parseJson).toThrow();
    expect(parseJson).toThrow(SyntaxError);
  });

  it('handles async promises with resolves / rejects', async () => {
    await expect(Promise.resolve('ok')).resolves.toBe('ok');
    await expect(Promise.reject(new Error('fail'))).rejects.toThrow('fail');
  });
});
```

### Mocking, Spying, and Lifecycle Hooks

> **Note:** In Jest, replace `vi.fn()`, `vi.spyOn()`, and `vi.restoreAllMocks()` with `jest.fn()`, `jest.spyOn()`, and `jest.restoreAllMocks()`.

```typescript
import { describe, it, expect, beforeEach, afterEach, vi } from 'vitest';

const mailer = {
  send: (to: string, body: string) => `sent to ${to}`,
};

describe('Order notifications', () => {
  beforeEach(() => {
    // Runs before every test in this describe block
    vi.clearAllMocks();
  });

  afterEach(() => {
    // Restores original implementations of spied methods
    vi.restoreAllMocks();
  });

  it('creates a mock function with vi.fn()', () => {
    const onComplete = vi.fn((id: string) => true);
    onComplete('ord_1');

    expect(onComplete).toHaveBeenCalledTimes(1);
    expect(onComplete).toHaveBeenCalledWith('ord_1');
    expect(onComplete).toHaveReturnedWith(true);
  });

  it('spies on an existing object method with vi.spyOn()', () => {
    const spy = vi.spyOn(mailer, 'send').mockReturnValue('mocked');

    const result = mailer.send('alice@example.com', 'Hi');

    expect(result).toBe('mocked');
    expect(spy).toHaveBeenCalledWith('alice@example.com', 'Hi');
  });
});
```

---

## Pytest Reference

Pytest is the standard testing framework for Python. It discovers files named `test_*.py` or `*_test.py` and functions prefixed with `test_`.

### CLI Commands and Flags

```bash
# Run all tests
pytest

# Verbose output (prints every test name and PASSED/FAILED status)
pytest -v

# Filter tests by keyword expression (-k)
pytest -k "login and not slow"

# Show print() / stdout output even for passing tests (-s)
pytest -s

# Stop immediately on the first failure (-x)
pytest -x

# Drop into the Python debugger (pdb) on failure (--pdb)
pytest --pdb

# Run with code coverage (requires pytest-cov)
pytest --cov=src --cov-report=term-missing

# Run a specific file or a specific test function
pytest tests/test_auth.py::test_valid_token
```

**Flag Reference:**
- `-v` / `--verbose`: Shows full test node IDs and assertion diffs.
- `-k <expr>`: Runs tests matching a boolean expression of substrings (supports `and`, `or`, `not`).
- `-s`: Disables stdout/stderr capture so `print()` statements appear in real time.
- `-x` / `--exitfirst`: Halts the test run on the first failure.
- `--pdb`: Launches Python's interactive debugger at the exact line where an exception occurred.
- `--cov=<pkg>`: Measures coverage for `<pkg>`; `--cov-report=term-missing` lists uncovered line numbers.

### Fixtures and `@pytest.mark.parametrize`

```python
import pytest


# Fixture: reusable setup/teardown injected by parameter name
@pytest.fixture
def sample_user():
    user = {"id": 1, "email": "alice@example.com", "active": True}
    yield user
    # Teardown code runs after the test finishes
    user.clear()


def test_user_is_active(sample_user):
    assert sample_user["active"] is True


# Parametrize: run the same test logic across multiple input/output pairs
@pytest.mark.parametrize(
    "raw_email, expected_valid",
    [
        ("alice@example.com", True),
        ("bob@company.org", True),
        ("not-an-email", False),
        ("", False),
    ],
)
def test_email_validation(raw_email: str, expected_valid: bool):
    is_valid = "@" in raw_email and "." in raw_email.split("@")[-1]
    assert is_valid == expected_valid


# Testing expected exceptions
def test_division_by_zero():
    with pytest.raises(ZeroDivisionError):
        _ = 10 / 0
```

---

## Playwright E2E Reference

Playwright automates Chromium, Firefox, and WebKit for reliable end-to-end browser testing with automatic waiting.

### CLI Commands and Flags

```bash
# Run all E2E tests headlessly
npx playwright test

# Run a specific test file
npx playwright test tests/login.spec.ts

# Open interactive UI mode with time-travel trace viewer
npx playwright test --ui

# Step through a test with Playwright Inspector and visible browser
npx playwright test --debug

# Run tests in headed mode (visible browser window)
npx playwright test --headed

# Record clicks/typing in a browser and auto-generate test code
npx playwright codegen http://localhost:3000

# Open the last HTML test report
npx playwright show-report
```

**Flag Reference:**
- `--ui`: Opens a visual runner to watch, filter, and time-travel through every DOM snapshot and network request.
- `--debug`: Pauses execution before each action with the Playwright Inspector.
- `codegen <url>`: Launches a browser and writes Playwright locator/action code as you interact with the page.
- `--project=chromium`: Restricts the run to a single browser engine defined in `playwright.config.ts`.

### Recommended Locators and Assertions

Prefer user-facing locators (`getByRole`, `getByLabel`, `getByText`) over brittle CSS/XPath selectors.

```typescript
import { test, expect } from '@playwright/test';

test('user can sign in', async ({ page }) => {
  await page.goto('http://localhost:3000/login');

  // Locate form inputs by their accessible <label>
  await page.getByLabel('Email').fill('alice@example.com');
  await page.getByLabel('Password').fill('correct-horse-battery-staple');

  // Locate interactive elements by ARIA role and accessible name
  await page.getByRole('button', { name: 'Sign in' }).click();

  // Web-first assertions automatically retry until timeout
  await expect(page).toHaveURL(/\/dashboard$/);
  await expect(page.getByRole('heading', { name: 'Welcome back' })).toBeVisible();
});
```

---

## Rust Testing (`cargo test`)

Rust has a built-in test runner. Unit tests live in `#[cfg(test)] mod tests` inside source files; integration tests live in the `tests/` directory.

### CLI Commands and Flags

```bash
# Run all unit, integration, and doc tests
cargo test

# Filter tests by name substring
cargo test parse_config

# Show println! output for passing tests (-- separates cargo args from test binary args)
cargo test -- --nocapture

# Run tests sequentially on 1 thread (useful if tests share external resources)
cargo test -- --test-threads=1

# Run only tests marked with #[ignore]
cargo test -- --ignored
```

### Example Rust Unit Test

```rust
pub fn add(a: i32, b: i32) -> i32 {
    a + b
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn adds_two_numbers() {
        assert_eq!(add(2, 3), 5);
    }

    #[test]
    #[should_panic(expected = "index out of bounds")]
    fn panics_on_invalid_index() {
        let items = vec![1, 2];
        let _ = items[5];
    }
}
```

---

## Go Testing (`go test`)

Go includes testing in the standard library (`testing` package). Test files end in `_test.go` and test functions start with `Test`.

### CLI Commands and Flags

```bash
# Run all tests in the current module recursively
go test ./...

# Verbose output
go test -v ./...

# Enable the Go race detector (catches concurrent data races)
go test -race ./...

# Measure test coverage across all packages
go test ./... -race -cover

# Generate an HTML coverage profile
go test -coverprofile=coverage.out ./...
go tool cover -html=coverage.out

# Run a specific test function by regex
go test -v -run TestCalculateTotal ./...
```

**Flag Reference:**
- `./...`: Recursively matches all packages in the current directory tree.
- `-race`: Instruments memory accesses to detect data races between goroutines.
- `-cover`: Prints the percentage of statements covered by tests per package.
- `-v`: Prints each test name, `t.Log()` messages, and execution time.

### Example Go Table-Driven Test

```go
package mathutil

import "testing"

func Add(a, b int) int {
	return a + b
}

func TestAdd(t *testing.T) {
	cases := []struct {
		name     string
		a, b     int
		expected int
	}{
		{name: "positives", a: 2, b: 3, expected: 5},
		{name: "negatives", a: -1, b: -4, expected: -5},
		{name: "zeros", a: 0, b: 0, expected: 0},
	}

	for _, tc := range cases {
		t.Run(tc.name, func(t *testing.T) {
			got := Add(tc.a, tc.b)
			if got != tc.expected {
				t.Fatalf("Add(%d, %d) = %d; want %d", tc.a, tc.b, got, tc.expected)
			}
		})
	}
}
```
