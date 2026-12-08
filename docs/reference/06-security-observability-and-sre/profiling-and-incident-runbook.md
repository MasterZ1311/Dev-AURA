# Performance Profiling and Incident Response Runbook

> **Track 06 Reference Manual** — A practical, zero-guesswork runbook for profiling CPU and memory leaks in Node.js, Go, and Python, diagnosing live Linux servers under pressure, and running calm, blameless production incident response.

---

## Table of Contents

1. [Node.js CPU & Memory Profiling](#1-nodejs-cpu--memory-profiling)
2. [Go Profiling with `pprof`](#2-go-profiling-with-pprof)
3. [Python Profiling with `cProfile` and `py-spy`](#3-python-profiling-with-cprofile-and-py-spy)
4. [Linux Live-System Diagnostic Commands](#4-linux-live-system-diagnostic-commands)
5. [Incident Response Playbook](#5-incident-response-playbook)
6. [Related Aura Guides](#6-related-aura-guides)

---

## 1. Node.js CPU & Memory Profiling

### `--prof` and `--prof-process` (V8 Built-in Tick Profiler)

- **What it does**: Records low-overhead V8 JavaScript/C++ CPU ticks to an `isolate-*.log` file, then summarizes where CPU time was spent (JS functions, GC, C++ bindings).
- **Syntax & Useful Flags**:
  - `node --prof app.js` — Start the app with V8 tick profiling enabled.
  - `node --prof-process isolate-*.log > summary.txt` — Convert the raw tick log into a human-readable report.
- **Real-World Example**:

```bash
# 1. Run the service under load for 30-60 seconds, then stop it (Ctrl+C)
node --prof dist/server.js

# 2. Process the generated isolate log into a readable summary
node --prof-process isolate-0x*-v8.log > cpu-summary.txt
head -n 60 cpu-summary.txt
```

### `--cpu-prof` (Chrome DevTools CPU Profile)

- **What it does**: Writes a `.cpuprofile` JSON file on exit that you can load directly into Chrome DevTools (**Performance** tab) or `speedscope.app` as an interactive flamegraph.
- **Syntax & Useful Flags**:
  - `--cpu-prof` — Enable CPU profiling.
  - `--cpu-prof-dir=/tmp/profiles` — Output directory.
  - `--cpu-prof-interval=100` — Sampling interval in microseconds (default `1000`).
- **Real-World Example**:

```bash
node --cpu-prof --cpu-prof-dir=/tmp/profiles dist/worker.js
```

### `--heap-prof` and `--heapsnapshot-signal` (Memory Leak Profiling)

- **What it does**:
  - `--heap-prof` records memory allocations over time into a `.heapprofile` file.
  - `--heapsnapshot-signal=SIGUSR2` lets you capture an exact heap snapshot from a **running** production process on demand without restarting it.
- **Real-World Example**:

```bash
# Start server with on-demand heap snapshot signal support
node --heapsnapshot-signal=SIGUSR2 dist/server.js

# Later, when memory climbs, trigger a snapshot from another terminal
kill -USR2 <PID>
# Load the resulting .heapsnapshot file in Chrome DevTools -> Memory tab
```

> **Safety Warning**: Taking a full heap snapshot pauses the Node.js event loop for several seconds on large heaps (e.g., 1-4 GB) and temporarily doubles memory usage. Drain traffic from the pod before sending `SIGUSR2` in production.

### `--inspect` and `--inspect-brk` (Live Remote Debugger)

- **What it does**: Opens the V8 Inspector WebSocket server (`127.0.0.1:9229`) so you can attach Chrome DevTools (`chrome://inspect`) or VS Code for breakpoints, live heap snapshots, and CPU profiling.
- **Syntax & Useful Flags**:
  - `--inspect` — Listen on `127.0.0.1:9229` and run immediately.
  - `--inspect=0.0.0.0:9229` — Bind all interfaces (only inside an isolated container + SSH tunnel).
  - `--inspect-brk` — Pause on line 1 until a debugger attaches.
- **Real-World Example**:

```bash
# Local debugging
node --inspect dist/server.js

# Securely tunnel to a remote container without exposing port 9229 publicly
ssh -L 9229:127.0.0.1:9229 ops@staging-host
```

> **Safety Warning**: Never expose `--inspect=0.0.0.0:9229` to the public internet. Anyone who can reach the V8 Inspector port can execute arbitrary JavaScript on your server.

---

## 2. Go Profiling with `pprof`

### Enabling `net/http/pprof`

- **What it does**: Exposes Go's built-in runtime profiler (`cpu`, `heap`, `goroutine`, `allocs`, `block`, `mutex`) over HTTP.
- **Best Practice**: Bind `pprof` to a **private localhost/admin port** (never your public API router).

```go
package main

import (
    "log"
    "net/http"
    _ "net/http/pprof" // Registers /debug/pprof/ on http.DefaultServeMux
)

func main() {
    go func() {
        // Bind ONLY to localhost so it is not exposed publicly
        log.Println(http.ListenAndServe("127.0.0.1:6060", nil))
    }()
    // ... start your main API server on :8080
}
```

### `go tool pprof` CLI

- **Syntax & Useful Flags**:
  - `go tool pprof -http=:8081 <url>` — Download profile and open interactive Web UI (flamegraphs, call graphs).
  - `/debug/pprof/profile?seconds=30` — 30-second CPU profile.
  - `/debug/pprof/heap` — Live heap memory allocations.
  - `/debug/pprof/goroutine?debug=2` — Full stack dump of all active goroutines (great for deadlock/leak hunting).
- **Real-World Example**:

```bash
# Capture a 30-second CPU profile and open the flamegraph UI in your browser
go tool pprof -http=:8081 http://127.0.0.1:6060/debug/pprof/profile?seconds=30

# Compare two heap snapshots to find what grew between t0 and t1 (memory leak)
curl -s http://127.0.0.1:6060/debug/pprof/heap > heap1.pb.gz
sleep 60
curl -s http://127.0.0.1:6060/debug/pprof/heap > heap2.pb.gz
go tool pprof -http=:8081 -diff_base=heap1.pb.gz heap2.pb.gz
```

---

## 3. Python Profiling with `cProfile` and `py-spy`

### `cProfile` (Built-in Deterministic Profiler)

- **What it does**: Hooks every Python function call to measure exact call counts (`ncalls`), self time (`tottime`), and cumulative time including subcalls (`cumtime`). Best for local/dev benchmarking (adds noticeable overhead).
- **Syntax & Useful Flags**:
  - `python -m cProfile -s cumtime <script.py>` — Sort output by cumulative time.
  - `python -m cProfile -o out.prof <script.py>` — Save binary stats for visualization (e.g., `snakeviz out.prof`).
- **Real-World Example**:

```bash
# Run script and print top 20 slowest functions by cumulative time
python -m cProfile -s cumtime batch_importer.py | head -n 25
```

### `py-spy` (Zero-Overhead Production Sampling Profiler)

- **What it does**: Attaches to a **running** Python process from the outside by reading process memory—requiring zero code changes, zero restarts, and near-zero CPU overhead.
- **Syntax & Useful Flags**:
  - `py-spy top --pid <PID>` — Live `top`-like view of hot Python functions.
  - `py-spy record -o profile.svg --pid <PID> --duration 30` — Generate an interactive SVG flamegraph.
  - `py-spy dump --pid <PID>` — Print current stack traces of all Python threads (great for hung workers).
  - `--native` — Include C/C++ extension frames (NumPy, PyTorch, Cython).
- **Real-World Example**:

```bash
# Record a 30-second flamegraph of a live Gunicorn/Uvicorn worker
sudo py-spy record -o worker-flame.svg --pid 4821 --duration 30 --native

# Quickly inspect why a Python worker is hung
sudo py-spy dump --pid 4821
```

---

## 4. Linux Live-System Diagnostic Commands

When an alert fires, use the **USE Method** (Utilization, Saturation, Errors) across CPU, Memory, Disk, and Network with these commands:

### `htop` / `btop` — Interactive Process & Resource Monitor

- **What it does**: Shows live per-core CPU usage (user vs. kernel vs. I/O wait), RAM/swap usage, load averages, and processes sorted by CPU or memory.
- **Useful Keys**:
  - `P` (sort by CPU), `M` (sort by Memory), `T` (sort by Time), `t` (tree view), `F4` (filter by process name).
- **Real-World Example**:

```bash
# Launch htop showing only processes owned by the app user
htop -u www-data
```

### `lsof` — List Open Files & Network Sockets

- **What it does**: Shows every open file descriptor, pipe, and network socket held by processes. (In Linux, "everything is a file.")
- **Syntax & Useful Flags**:
  - `lsof -i :8080` — Find which process is listening on or connected to port `8080`.
  - `lsof -p <PID>` — List all files and sockets opened by `<PID>`.
  - `lsof +L1` — Find **deleted files still held open** by a process (classic cause of "disk is 100% full but `du` shows free space").
- **Real-World Example**:

```bash
# Find what is occupying port 5432
sudo lsof -i :5432 -n -P

# Find deleted log files still consuming disk space
sudo lsof +L1
```

### `ss` — Socket Statistics (Modern `netstat` Replacement)

- **What it does**: Inspects listening TCP/UDP ports, active connections, and socket states (`ESTABLISHED`, `TIME-WAIT`, `SYN-RECV`) directly from kernel netlink.
- **Syntax & Useful Flags**:
  - `-t` (TCP), `-u` (UDP), `-l` (listening sockets only), `-p` (show process/PID), `-n` (numeric ports/IPs, skip slow DNS lookups), `-s` (summary counts).
- **Real-World Example**:

```bash
# List all listening TCP/UDP ports and their owning processes
sudo ss -tulpn

# Count connections by TCP state (detect connection leaks or TIME_WAIT exhaustion)
ss -tan | awk 'NR>1 {print $1}' | sort | uniq -c | sort -nr
```

### `vmstat` — Virtual Memory, CPU Run Queue & Swap Monitor

- **What it does**: Prints periodic snapshots of runnable processes (`r`), blocked I/O processes (`b`), swap in/out (`si`/`so`), context switches (`cs`), and CPU breakdown (`us`, `sy`, `id`, `wa`).
- **Syntax & Useful Flags**:
  - `vmstat <interval_sec> <count>` — Print stats every N seconds.
  - `-w` — Wide output for modern high-memory servers.
- **Real-World Example**:

```bash
# Sample system health every 1 second, 10 times
vmstat -w 1 10
```

- **How to Read It**:
  - `r > number of CPU cores` -> CPU saturation (tasks waiting for CPU).
  - `si` or `so > 0` -> Active swapping (severe memory pressure).
  - `wa > 20%` -> CPU is sitting idle waiting on slow disk or network I/O.

### `iostat` — Disk I/O Utilization & Latency

- **What it does**: Shows per-device disk read/write throughput, IOPS, queue depth, and average wait latency (`await`).
- **Syntax & Useful Flags**:
  - `iostat -xz 1` — Extended stats (`-x`), skip idle devices (`-z`), refresh every 1 second.
- **Real-World Example**:

```bash
iostat -xz 1 5
```

- **How to Read It**: Watch `await` (average I/O wait in milliseconds) and `%util` (how busy the disk is). High `await` with `%util` near `100%` means your database or logger is saturating disk IOPS.

### `dmesg` — Kernel Ring Buffer Messages

- **What it does**: Displays hardware, driver, and kernel-level events—most importantly **OOM (Out of Memory) Killer** terminations and disk/network link drops.
- **Syntax & Useful Flags**:
  - `dmesg -T` — Human-readable timestamps.
  - `dmesg -T -l err,crit,alert,emerg` — Filter to errors and critical events only.
- **Real-World Example**:

```bash
# Check if the Linux OOM killer terminated your application
sudo dmesg -T | grep -iE "killed process|out of memory|oom"
```

### `journalctl` — Systemd Service & System Logs

- **What it does**: Queries structured logs collected by `systemd-journald` for services, boot sessions, and kernel messages.
- **Syntax & Useful Flags**:
  - `-u <service>` — Filter by systemd unit (e.g., `nginx`, `postgresql`, `docker`).
  - `-f` — Follow (tail) logs in real time.
  - `-p err` — Show priority `error` and higher.
  - `--since "15 minutes ago"` / `--until "2026-12-08 14:00:00"` — Time window filter.
- **Real-World Example**:

```bash
# Tail errors for the payments API service over the last 30 minutes
sudo journalctl -u payments-api.service --since "30 minutes ago" -p err -f
```

---

## 5. Incident Response Playbook

### Severity Definitions (SEV-1 / SEV-2 / SEV-3)

| Severity | Definition | Response SLA | Status Update Cadence |
| :--- | :--- | :--- | :--- |
| **SEV-1 (Critical)** | Total outage, severe data loss risk, or active security breach affecting all/majority of users. | Immediate (< 5 min page) | Every 15 minutes |
| **SEV-2 (High)** | Major feature degraded, high error rate (> 5%), or workaround required for a subset of users. | < 15 minutes | Every 30-60 minutes |
| **SEV-3 (Medium)** | Minor bug, non-critical background job delayed, or single-tenant issue with easy workaround. | Next business hour | Daily / on resolution |

### Incident Roles

1. **Incident Commander (IC)**: Owns the timeline, assigns tasks, makes rollback/mitigation decisions, and keeps the channel focused. **Does not** debug code directly if others are available.
2. **Communications Lead**: Updates the public status page, stakeholders, and support team on cadence so engineers aren't interrupted by "any update?" pings.
3. **Operations / Investigators**: Run diagnostics, check dashboards/logs, execute rollbacks, and verify recovery.
4. **Scribe**: Logs key timestamps, hypotheses, commands run, and metrics observed in the incident channel for the postmortem.

### The 4-Phase Response Loop

```text
1. TRIAGE    -> Confirm severity, declare IC, open incident channel, check recent deploys/flags.
2. MITIGATE  -> Stop the bleeding FIRST (rollback deploy, flip feature flag, scale pods, fail over).
                Do NOT wait for a root-cause fix before restoring user service!
3. RESOLVE   -> Verify Golden Signals (Latency, Traffic, Errors, Saturation) return to baseline.
4. POSTMORTEM-> Hold a blameless review within 48 hours and assign tracked action items.
```

### Blameless Postmortem & 5 Whys Checklist

A **blameless postmortem** assumes every engineer acted with good intent using the information and tools available at the time. Focus on **systemic defenses**, never individual blame.

- [ ] **Timeline** recorded with exact UTC timestamps (detection, mitigation, resolution).
- [ ] **Customer Impact** quantified (duration, % of requests failed, affected regions/tenants).
- [ ] **5 Whys Root Cause Analysis** completed (drilling past "engineer ran wrong command" to "why did the system allow a destructive command without a dry-run or guard?"):
  1. *Why* did checkout return 500s? -> DB connection pool was exhausted.
  2. *Why* was the pool exhausted? -> A new query did a full table scan taking 8s per request.
  3. *Why* did it do a full table scan? -> Missing index on `orders(customer_id, created_at)`.
  4. *Why* wasn't it caught before production? -> Staging had only 200 rows; CI didn't run `EXPLAIN` checks.
  5. *Why* didn't the pool recover automatically? -> No statement timeout (`statement_timeout`) was configured on the DB role.
- [ ] **Action Items** have a concrete owner, ticket link, and priority (`Prevent`, `Detect`, `Mitigate`).

---

## 6. Related Aura Guides

- [Performance Profiling & Memory Leak Diagnostics](../../06-observability-security-reliability/performance-profiling.md)
- [Incident Management & Blameless Postmortems](../../06-observability-security-reliability/incident-response-and-postmortems.md)
- [Observability, OpenTelemetry, PromQL, and Structured Logging Reference](./observability-otel-promql-logs.md)
