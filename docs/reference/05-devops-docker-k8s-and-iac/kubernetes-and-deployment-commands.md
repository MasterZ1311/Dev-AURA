# Kubernetes (`kubectl`) and Zero-Downtime Deployment Reference

A complete, beginner-friendly reference manual for Kubernetes core concepts, `kubectl` commands, zero-downtime deployment strategies, health probes, and graceful shutdown.

---

## Core Concepts in Plain English

| Concept | Plain-English Meaning |
| :--- | :--- |
| **Cluster** | The entire Kubernetes system: a control plane (the brain that schedules work and maintains desired state) plus one or more worker machines. |
| **Node** | A single physical or virtual machine in the cluster that runs your workloads. |
| **Pod** | The smallest deployable unit in Kubernetes. It wraps one or more tightly coupled containers (usually one main app container) that share an IP address and storage. |
| **ReplicaSet** | Ensures a specified number of identical Pod replicas are running at any given time. If a Pod crashes, the ReplicaSet creates a replacement. |
| **Deployment** | A higher-level controller that manages ReplicaSets and handles declarative updates, rolling restarts, and rollbacks without downtime. |
| **Service** | A stable virtual IP and DNS name that load-balances traffic across a dynamic set of Pods (even as Pods are replaced and get new IPs). |
| **Ingress** | An HTTP/HTTPS router at the edge of the cluster that maps external domain names and paths (e.g., `api.example.com/v1`) to internal Services. |
| **ConfigMap** | Stores non-sensitive configuration data (such as feature flags or log levels) as key-value pairs injected into Pods as environment variables or files. |
| **Secret** | Similar to a ConfigMap, but designed for sensitive data such as API keys, database passwords, and TLS certificates. |
| **Namespace** | A virtual sub-cluster used to isolate resources, teams, or environments (e.g., `staging`, `production`, `kube-system`) inside the same physical cluster. |

---

## Essential `kubectl` Commands

### kubectl get

Lists one or more Kubernetes resources and their current summary status.

**Syntax:**

```bash
kubectl get <resource> [NAME] [OPTIONS]
```

**Most Useful Flags:**

| Flag | Short | Description |
| :--- | :--- | :--- |
| `--namespace` | `-n` | Targets a specific namespace. |
| `--all-namespaces` | `-A` | Lists resources across every namespace in the cluster. |
| `--output` | `-o` | Changes output format (`wide`, `yaml`, `json`, `name`). |
| `--watch` | `-w` | Continuously watches for status changes in real time. |
| `--selector` | `-l` | Filters resources by label (e.g., `-l app=orders-api`). |

**Real-World Examples:**

```bash
# List all pods in the production namespace with node & IP details
kubectl get pods -n production -o wide

# List deployments, services, and ingress across all namespaces
kubectl get deployments,svc,ingress -A

# Watch pods as a new deployment rolls out
kubectl get pods -n production -w
```

---

### kubectl describe

Displays detailed human-readable information about a resource, including its configuration, conditions, and the **Events** log (crucial for debugging why a Pod is stuck in `Pending` or `CrashLoopBackOff`).

**Syntax:**

```bash
kubectl describe <resource> <name> [-n NAMESPACE]
```

**Real-World Example:**

```bash
# Inspect why a pod failed to start or schedule
kubectl describe pod orders-api-7f9b8c6d4-xk2pq -n production
```

---

### kubectl apply -f

Creates or updates resources declaratively from a YAML or JSON manifest file (or an entire directory of manifests).

**Syntax:**

```bash
kubectl apply -f <file-or-directory> [-n NAMESPACE]
```

**Most Useful Flags:**

| Flag | Short | Description |
| :--- | :--- | :--- |
| `--filename` | `-f` | Path to a file, directory, or URL. |
| `--recursive` | `-R` | Processes subdirectories recursively when `-f` points to a directory. |
| `--dry-run` | | Simulates the change (`--dry-run=client` or `--dry-run=server`) without applying it. |

**Real-World Examples:**

```bash
# Apply a single deployment manifest
kubectl apply -f k8s/deployment.yaml

# Preview what would be applied without making changes
kubectl apply -f k8s/ --dry-run=server
```

---

### kubectl delete

Deletes resources by file, resource name, or label selector.

**Syntax:**

```bash
kubectl delete (<resource> <name> | -f <file>) [-n NAMESPACE]
```

**Most Useful Flags:**

| Flag | Description |
| :--- | :--- |
| `--grace-period` | Seconds to wait for graceful termination before force-killing. |
| `--force` | Immediately removes the resource from the API server (use with `--grace-period=0` only when a Pod is stuck). |

> **Safety Warning**: Deleting a `Namespace` deletes **every** resource inside it (Pods, Services, Secrets, and PersistentVolumeClaims). Deleting a `StatefulSet` or `PersistentVolumeClaim` can permanently destroy database storage. Always double-check `-n <namespace>` and context before running `kubectl delete`.

**Real-World Examples:**

```bash
# Delete a specific pod (its Deployment will automatically recreate a fresh one)
kubectl delete pod orders-api-7f9b8c6d4-xk2pq -n staging

# Delete resources defined in a manifest
kubectl delete -f k8s/temp-job.yaml
```

---

### kubectl logs

Prints the `STDOUT` and `STDERR` logs of a container inside a Pod.

**Syntax:**

```bash
kubectl logs <pod-name> [-c CONTAINER] [OPTIONS]
```

**Most Useful Flags:**

| Flag | Short | Description |
| :--- | :--- | :--- |
| `--follow` | `-f` | Streams logs live. |
| `--previous` | `-p` | Shows logs from the **previous** crashed container instance (essential for `CrashLoopBackOff`). |
| `--tail` | | Limits output to the last `N` lines (e.g., `--tail=200`). |
| `--container` | `-c` | Targets a specific container when a Pod has multiple containers (e.g., sidecars). |

**Real-World Examples:**

```bash
# Stream live logs from a pod
kubectl logs -f orders-api-7f9b8c6d4-xk2pq -n production

# Inspect why a container crashed right before restarting
kubectl logs --previous orders-api-7f9b8c6d4-xk2pq -n production
```

---

### kubectl exec -it

Executes a command inside a running container in a Pod, typically to open an interactive shell.

**Syntax:**

```bash
kubectl exec -it <pod-name> [-c CONTAINER] [-n NAMESPACE] -- <command>
```

**Real-World Example:**

```bash
# Open an interactive shell inside the main container
kubectl exec -it orders-api-7f9b8c6d4-xk2pq -n production -- sh
```

---

### kubectl port-forward

Creates a secure, temporary local tunnel from a port on your workstation directly to a Pod or Service inside the cluster—without exposing anything publicly.

**Syntax:**

```bash
kubectl port-forward <resource/name> <LOCAL_PORT>:<REMOTE_PORT> [-n NAMESPACE]
```

**Real-World Examples:**

```bash
# Forward local port 8080 to port 3000 on an internal Service
kubectl port-forward svc/orders-api 8080:3000 -n staging

# Forward local port 5432 to a PostgreSQL pod
kubectl port-forward pod/postgres-0 5432:5432 -n staging
```

---

### kubectl rollout

Manages and inspects Deployment rollouts (status, revision history, and instant rollbacks).

| Command | What It Does |
| :--- | :--- |
| `kubectl rollout status deployment/<name>` | Watches a rollout until all new Pods are ready or fails if it times out. |
| `kubectl rollout history deployment/<name>` | Lists numbered revision history of the Deployment. |
| `kubectl rollout undo deployment/<name>` | Rolls back immediately to the previous revision (or `--to-revision=<N>`). |
| `kubectl rollout restart deployment/<name>` | Triggers a zero-downtime rolling restart of all Pods (e.g., to pick up updated ConfigMaps/Secrets). |

**Real-World Examples:**

```bash
# Wait for a deployment to finish rolling out in CI/CD
kubectl rollout status deployment/orders-api -n production --timeout=180s

# Check revision history
kubectl rollout history deployment/orders-api -n production

# Roll back immediately to the previous healthy version
kubectl rollout undo deployment/orders-api -n production
```

---

### kubectl scale

Changes the number of Pod replicas for a Deployment or StatefulSet immediately.

**Syntax:**

```bash
kubectl scale --replicas=<COUNT> deployment/<name> [-n NAMESPACE]
```

**Real-World Example:**

```bash
# Scale up to 6 replicas during a traffic spike
kubectl scale --replicas=6 deployment/orders-api -n production
```

---

### kubectl top

Displays live CPU and memory usage for Nodes or Pods (requires `metrics-server` installed in the cluster).

**Syntax:**

```bash
kubectl top (nodes | pods) [OPTIONS]
```

**Real-World Examples:**

```bash
# Check CPU and memory load on all cluster nodes
kubectl top nodes

# Find the heaviest memory-consuming pods in production
kubectl top pods -n production --sort-by=memory
```

---

### kubectl config

Manages your `kubeconfig` contexts (which cluster, user, and default namespace `kubectl` talks to).

| Command | What It Does |
| :--- | :--- |
| `kubectl config get-contexts` | Lists all configured cluster contexts and marks the active one with `*`. |
| `kubectl config current-context` | Prints only the currently active context name. |
| `kubectl config use-context <name>` | Switches `kubectl` to target a different cluster. |

**Real-World Example:**

```bash
# List available clusters and switch to staging
kubectl config get-contexts
kubectl config use-context eks-staging-us-east-1
```

---

## Deployment Strategies Compared

Choosing the right deployment strategy balances **downtime risk**, **infrastructure cost**, and **rollback speed**.

| Strategy | How It Works | Downtime | Extra Cost | Rollback Speed | Best For |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **Recreate** | Terminates all old Pods first, then starts new Pods. | Yes (brief) | None | Slow (re-deploy) | Non-critical dev/staging apps or apps that cannot run two versions concurrently. |
| **Rolling Update** | Incrementally replaces old Pods with new Pods (`maxUnavailable`, `maxSurge`). | Zero | Low (1+ extra Pod) | Fast (`rollout undo`) | Standard stateless web APIs and microservices (Kubernetes default). |
| **Blue-Green** | Runs full new environment ("Green") alongside old ("Blue"), then flips Service/Ingress traffic at once. | Zero | High (2x capacity) | Instant (flip traffic back) | High-stakes releases requiring instant cutover and full pre-cutover testing. |
| **Canary** | Routes a small percentage of live traffic (e.g., 5% -> 25% -> 100%) to the new version while monitoring error rates. | Zero | Low | Fast (route 0% to canary) | High-traffic production services where catching subtle regressions early is critical. |
| **Shadow / Dark Launch** | Mirrors a copy of live production traffic to the new version asynchronously without returning its responses to users. | Zero | Medium (extra compute) | N/A (users never hit it) | Testing performance, database load, or ML model outputs with real traffic at zero user risk. |

---

## Health Probes and Graceful Shutdown

Zero-downtime deployments depend on two things: **probes** (so Kubernetes knows when a Pod is alive and ready for traffic) and **graceful shutdown** (so in-flight requests finish before a Pod exits).

### The Three Probes

| Probe | Question It Answers | What Happens on Failure |
| :--- | :--- | :--- |
| `startupProbe` | Has the app finished booting? | Delays `livenessProbe` and `readinessProbe` until startup succeeds. If it never succeeds, the Pod is restarted. |
| `readinessProbe` | Is the app ready to receive user traffic? | Kubernetes **removes the Pod IP from Service endpoints** (stops sending new requests) without killing the Pod. |
| `livenessProbe` | Is the app still alive and not deadlocked? | Kubernetes **kills and restarts** the container. |

### Graceful Shutdown (`SIGTERM` Handling)

When Kubernetes replaces or scales down a Pod, two things happen concurrently:
1. Kubernetes removes the Pod from the Service's endpoints (so load balancers stop routing new traffic to it).
2. Kubernetes sends `SIGTERM` to the container's PID 1 process and waits up to `terminationGracePeriodSeconds` (default `30s`) before sending `SIGKILL`.

Because endpoint propagation across nodes can take 1-3 seconds, best-practice production Pods:
- Handle `SIGTERM` in application code: stop accepting new connections, finish in-flight requests, close database pools cleanly, and exit `0`.
- Optionally add a short `preStop` hook (`sleep 5`) so load balancers finish draining before the HTTP server closes its listening socket.

### Production Deployment Manifest Example

```yaml
apiVersion: apps/v1
kind: Deployment
metadata:
  name: orders-api
  namespace: production
spec:
  replicas: 3
  strategy:
    type: RollingUpdate
    rollingUpdate:
      maxSurge: 1
      maxUnavailable: 0
  selector:
    matchLabels:
      app: orders-api
  template:
    metadata:
      labels:
        app: orders-api
    spec:
      terminationGracePeriodSeconds: 45
      containers:
        - name: api
          image: ghcr.io/my-org/my-api:1.2.0
          ports:
            - containerPort: 3000
          lifecycle:
            preStop:
              exec:
                command: ["sh", "-c", "sleep 5"]
          startupProbe:
            httpGet:
              path: /health/live
              port: 3000
            failureThreshold: 12
            periodSeconds: 5
          readinessProbe:
            httpGet:
              path: /health/ready
              port: 3000
            periodSeconds: 5
            timeoutSeconds: 2
            failureThreshold: 3
          livenessProbe:
            httpGet:
              path: /health/live
              port: 3000
            periodSeconds: 10
            timeoutSeconds: 2
            failureThreshold: 3
          resources:
            requests:
              cpu: "250m"
              memory: "256Mi"
            limits:
              cpu: "500m"
              memory: "512Mi"
```

---

## Related Manuals

- [Docker and Docker Compose Complete Reference](./docker-and-compose-complete.md)
- [Terraform and OpenTofu Complete Reference](./terraform-and-opentofu-complete.md)
- [GitHub Actions YAML Reference](./github-actions-yaml-reference.md)
