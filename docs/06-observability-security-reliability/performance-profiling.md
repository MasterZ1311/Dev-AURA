# Performance Profiling & Memory Leak Diagnostics

> **Difficulty**: Intermediate to Advanced  
> **Estimated Study Time**: 25 minutes  
> **Prerequisites**: Basic Node.js or backend runtime experience  
> **Target Outcome**: Stop guessing why an app is slow or running out of memory—learn how to read flamegraphs and spot common memory leaks.

---

## Why This Matters (Plain-English Introduction)

When an app slows to a crawl or crashes with `JavaScript heap out of memory`, beginners often guess randomly ("maybe if I add `async` here..."). Guessing rarely fixes performance bugs.

**Profiling** measures *exactly* which function is burning CPU time or holding onto RAM. A **flamegraph** turns thousands of CPU samples into a simple visual chart: the widest bars at the top show you the exact function slowing down your app.

---

## Core Vocabulary (Beginner Glossary)

| Term | Plain-English Meaning |
| :--- | :--- |
| **Event Loop** | Node.js's single main worker thread that handles incoming requests. If one slow synchronous function blocks it, *every* user waits. |
| **CPU Profiling** | Recording which functions are running thousands of times per second to find "hot paths" (bottlenecks). |
| **Flamegraph** | A stacked bar chart of function calls where **width = CPU time spent** and **height = call stack depth**. |
| **Heap Snapshot** | A photo of everything currently stored in RAM, used to find objects that should have been garbage-collected. |
| **Memory Leak** | Memory that your app allocates and never releases (e.g., an array or cache that grows forever until the server crashes). |

---

## Node.js Event Loop Profiling

When CPU saturation occurs, investigate synchronous bottlenecks (heavy serialization, unoptimized regular expressions, or cryptographic hashing on the main thread).

```bash
# Profile CPU usage natively in Node.js
node --prof app.js

# Process isolate log output
node --prof-process isolate-0xnnnnnnnn-v8.log > processed-profile.txt
```

---

## Interpreting Flamegraphs

In a standard flamegraph visualization:
- **X-Axis**: Execution frequency (wider blocks represent larger proportions of CPU time consumed).
- **Y-Axis**: Call stack depth (from parent callers to nested functions).
- **Optimization Target**: Wide plateaus at top stack levels indicate direct execution bottlenecks.

```mermaid
graph TD
    A[main()] --> B[handleRequest()]
    B --> C[parsePayload() - 10% CPU]
    B --> D[regexValidation() - 85% CPU Bottleneck]
```

---

## Memory Leak Root Causes

1. **Retained Event Listeners**: Missing `.off()` cleanup on long-lived event emitters.
2. **Unbounded Caches**: Storing items in memory without eviction limits (use LRU cache structures).
3. **Closure Reference Retention**: Timers or closures holding unintended references to large structures.

---

## Common Mistakes & Troubleshooting

| Mistake | Why It Happens | How to Fix It |
| :--- | :--- | :--- |
| **Premature optimization without profiling** | Rewriting fast code while ignoring the real 85% bottleneck. | Always profile first with `--prof` or Chrome DevTools Performance tab before optimizing. |
| **Blocking the Node.js Event Loop with `JSON.parse` / sync crypto** | Heavy synchronous work freezes all other incoming user requests. | Offload heavy CPU work to Worker Threads, use async crypto (`scrypt`/`argon2`), and paginate huge payloads. |
| **Growing an in-memory `Map` or array forever** | Caching API responses in a plain `const cache = {}` without a size limit. | Use a bounded **LRU Cache** (with `max` items and `ttl`) or Redis. |

---

## Study Check & Practice Exercises

### Self-Test Questions

1. **In a CPU flamegraph, what does a wide horizontal bar near the top indicate?**
   <details>
   <summary>Reveal Answer</summary>
   A function that is consuming a large percentage of total CPU time directly—your prime target for optimization.
   </details>

2. **Why is an unbounded in-memory cache (`const cache = new Map()`) dangerous in a long-running server?**
   <details>
   <summary>Reveal Answer</summary>
   Items are never evicted, so memory usage grows continuously until the process crashes with an Out-Of-Memory (OOM) error.
   </details>

3. **Why does one slow synchronous function hurt *all* users in Node.js?**
   <details>
   <summary>Reveal Answer</summary>
   Node.js runs JavaScript on a single Event Loop thread; while one synchronous task blocks it, no other requests can be processed.
   </details>

### Hands-On Mini-Exercise (10 Minutes)
1. Open Chrome DevTools -> **Memory** tab on any web page, take a **Heap Snapshot**, and inspect which constructors (`Array`, `String`, `Detached HTMLElement`) use the most memory.
2. Or run `node --cpu-prof -e "for(let i=0;i<1e7;i++){}"` to generate a `.cpuprofile` file you can drop directly into Chrome DevTools -> **Performance** tab!

---

## References & Next Steps

- [Node.js Official Guide: Profiling Node.js Applications](https://nodejs.org/en/learn/getting-started/profiling)
- **Next Guide**: [Incident Response & Blameless Postmortems](./incident-response-and-postmortems.md)

---

## Contributor Challenges
- [ ] Go `pprof` CPU and heap profiling reference guide.
- [ ] Clinic.js (`clinic flame`, `clinic doctor`) deep-dive.
