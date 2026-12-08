# Docker and Docker Compose Complete Reference

A complete, beginner-friendly reference manual for Docker images, containers, volumes, networks, `Dockerfile` instructions, and `docker compose` workflows.

---

## Core Concepts in Plain English

Before running commands, it helps to understand four foundational terms:

- **Image**: A read-only blueprint containing your application code, runtime, libraries, and configuration. Think of it as a class definition or a snapshot template.
- **Container**: A live, isolated, running instance of an image. You can start, stop, and delete containers without modifying the underlying image.
- **Volume**: Persistent storage managed by Docker that lives outside the container filesystem. When a container is deleted, data in a volume survives.
- **Network**: A virtual private network created by Docker so containers can talk to each other by service or container name instead of hardcoded IP addresses.

---

## Images and Builds

### docker build

Builds a Docker image from a `Dockerfile` and a build context (the directory of files sent to the Docker daemon).

**Syntax:**

```bash
docker build [OPTIONS] PATH
```

**Most Useful Flags:**

| Flag | Short | Description |
| :--- | :--- | :--- |
| `--tag` | `-t` | Names and optionally tags the image in `name:tag` format (e.g., `myapp:1.0.0`). |
| `--no-cache` | | Ignores cached layers from previous builds and rebuilds every step from scratch. |
| `--target` | | Stops a multi-stage build at a specific named stage (`AS <stage-name>`). |
| `--build-arg` | | Passes build-time variables (`ARG`) into the `Dockerfile`. |
| `--file` | `-f` | Specifies a custom Dockerfile path if it is not named `Dockerfile` in the root context. |
| `--platform` | | Sets the target OS/architecture (e.g., `linux/amd64`, `linux/arm64`). |

**Real-World Examples:**

```bash
# Build an image from the current directory and tag it
docker build -t my-api:1.2.0 .

# Force a clean rebuild without using any cached layers
docker build --no-cache -t my-api:1.2.0 .

# Build only the "builder" or "test" stage of a multi-stage Dockerfile
docker build --target test -t my-api:test .

# Pass a build-time argument (defined via ARG in the Dockerfile)
docker build --build-arg NODE_ENV=production -t my-api:prod .
```

---

### docker images

Lists all Docker images stored locally on your machine.

**Syntax:**

```bash
docker images [OPTIONS] [REPOSITORY[:TAG]]
```

**Most Useful Flags:**

| Flag | Short | Description |
| :--- | :--- | :--- |
| `--all` | `-a` | Shows all images, including intermediate build layers. |
| `--quiet` | `-q` | Prints only image IDs, useful for scripting. |
| `--filter` | `-f` | Filters output (e.g., `dangling=true` for untagged images). |

**Real-World Example:**

```bash
# List all locally available images
docker images

# List only untagged (dangling) images
docker images -f "dangling=true"
```

---

### docker rmi

Removes one or more local images from disk.

**Syntax:**

```bash
docker rmi [OPTIONS] IMAGE [IMAGE...]
```

**Most Useful Flags:**

| Flag | Short | Description |
| :--- | :--- | :--- |
| `--force` | `-f` | Forces removal even if stopped containers reference the image. |

> **Safety Warning**: Removing an image deletes it from your local cache. If it is not pushed to a remote registry, you will have to rebuild it. Using `-f` can leave stopped containers referencing a deleted image ID.

**Real-World Example:**

```bash
# Remove a specific image by name and tag
docker rmi my-api:1.0.0

# Remove multiple images by ID
docker rmi a1b2c3d4e5f6 9f8e7d6c5b4a
```

---

### docker tag

Creates a new alias (repository name and/or tag) pointing to an existing local image. It does not copy the image data; it adds a new label to the same image ID.

**Syntax:**

```bash
docker tag SOURCE_IMAGE[:TAG] TARGET_IMAGE[:TAG]
```

**Real-World Example:**

```bash
# Tag a local image for Docker Hub or a private registry before pushing
docker tag my-api:1.2.0 ghcr.io/my-org/my-api:1.2.0
docker tag my-api:1.2.0 ghcr.io/my-org/my-api:latest
```

---

### docker push

Uploads a local image to a container registry (such as Docker Hub, GitHub Container Registry, Amazon ECR, or Google Artifact Registry). You must be logged in (`docker login`) and the image must be tagged with the registry path.

**Syntax:**

```bash
docker push [OPTIONS] NAME[:TAG]
```

**Real-World Example:**

```bash
# Push a tagged image to GitHub Container Registry
docker push ghcr.io/my-org/my-api:1.2.0
```

---

### docker pull

Downloads an image from a container registry to your local machine without starting a container.

**Syntax:**

```bash
docker pull [OPTIONS] NAME[:TAG|@DIGEST]
```

**Most Useful Flags:**

| Flag | Description |
| :--- | :--- |
| `--platform` | Pulls a specific architecture variant (e.g., `linux/amd64`). |
| `--all-tags` | Downloads all tagged versions of the repository (use with caution on large repos). |

**Real-World Example:**

```bash
# Pull the official PostgreSQL 16 Alpine image
docker pull postgres:16-alpine
```

---

## Containers

### docker run

Creates a new container from an image and immediately starts it. If the image is not present locally, Docker pulls it automatically.

**Syntax:**

```bash
docker run [OPTIONS] IMAGE [COMMAND] [ARG...]
```

**Most Useful Flags:**

| Flag | Short | Description |
| :--- | :--- | :--- |
| `--detach` | `-d` | Runs the container in the background and prints its container ID. |
| `--publish` | `-p` | Maps a host port to a container port (`HOST_PORT:CONTAINER_PORT`). |
| `--volume` | `-v` | Mounts a named volume or host directory (`SOURCE:TARGET[:ro]`). |
| `--env` | `-e` | Sets an environment variable inside the container (`KEY=VALUE`). |
| `--env-file` | | Loads multiple environment variables from a file (e.g., `.env`). |
| `--name` | | Assigns a human-readable name to the container. |
| `--rm` | | Automatically deletes the container when it exits. |
| `--network` | | Connects the container to a specific Docker network. |
| `--interactive` | `-i` | Keeps `STDIN` open even if not attached. |
| `--tty` | `-t` | Allocates a pseudo-terminal (commonly combined as `-it`). |
| `--restart` | | Sets restart policy (`no`, `always`, `unless-stopped`, `on-failure`). |

**Real-World Examples:**

```bash
# Run Nginx in the background, mapping host port 8080 to container port 80
docker run -d --name web-proxy -p 8080:80 nginx:alpine

# Run a Node API with an env file, named volume, and custom network
docker run -d \
  --name orders-api \
  --network app-net \
  --env-file .env.production \
  -e LOG_LEVEL=info \
  -v orders-uploads:/app/uploads \
  -p 3000:3000 \
  my-api:1.2.0

# Run a one-off database migration tool and automatically clean up the container
docker run --rm --network app-net -e DATABASE_URL=postgres://... my-api:1.2.0 npm run migrate
```

---

### docker ps

Lists containers on your machine. By default, it only shows **running** containers.

**Syntax:**

```bash
docker ps [OPTIONS]
```

**Most Useful Flags:**

| Flag | Short | Description |
| :--- | :--- | :--- |
| `--all` | `-a` | Shows all containers, including stopped and exited ones. |
| `--quiet` | `-q` | Outputs only container IDs. |
| `--filter` | `-f` | Filters by status, name, or label (e.g., `status=exited`). |

**Real-World Example:**

```bash
# Show all running and stopped containers
docker ps -a
```

---

### docker stop

Gracefully stops one or more running containers by sending `SIGTERM` first, waiting a grace period (default 10 seconds), and then sending `SIGKILL` if the process has not exited.

**Syntax:**

```bash
docker stop [OPTIONS] CONTAINER [CONTAINER...]
```

**Most Useful Flags:**

| Flag | Short | Description |
| :--- | :--- | :--- |
| `--time` | `-t` | Seconds to wait before forcefully killing the container (default `10`). |

**Real-World Example:**

```bash
# Give the API 30 seconds to finish in-flight requests before stopping
docker stop -t 30 orders-api
```

---

### docker start

Starts one or more existing **stopped** containers, preserving their configuration, volumes, and writable layer.

**Syntax:**

```bash
docker start [OPTIONS] CONTAINER [CONTAINER...]
```

**Most Useful Flags:**

| Flag | Short | Description |
| :--- | :--- | :--- |
| `--attach` | `-a` | Attaches `STDOUT`/`STDERR` to your terminal. |

**Real-World Example:**

```bash
docker start orders-api
```

---

### docker restart

Stops and then starts one or more containers.

**Syntax:**

```bash
docker restart [OPTIONS] CONTAINER [CONTAINER...]
```

**Most Useful Flags:**

| Flag | Short | Description |
| :--- | :--- | :--- |
| `--time` | `-t` | Seconds to wait before killing during the stop phase. |

**Real-World Example:**

```bash
docker restart web-proxy
```

---

### docker rm

Deletes one or more containers. By default, a container must be stopped before it can be removed.

**Syntax:**

```bash
docker rm [OPTIONS] CONTAINER [CONTAINER...]
```

**Most Useful Flags:**

| Flag | Short | Description |
| :--- | :--- | :--- |
| `--force` | `-f` | Forcefully removes a running container (sends `SIGKILL`). |
| `--volumes` | `-v` | Also removes anonymous volumes attached to the container. |

> **Safety Warning**: `docker rm -f` kills a running process immediately without graceful shutdown, which can corrupt in-flight writes. Any data written inside the container's writable layer (outside mounted volumes) is permanently lost.

**Real-World Example:**

```bash
# Remove a stopped container
docker rm orders-api

# Force-remove all exited containers
docker rm $(docker ps -aq -f status=exited)
```

---

### docker logs

Fetches the `STDOUT` and `STDERR` logs from a container.

**Syntax:**

```bash
docker logs [OPTIONS] CONTAINER
```

**Most Useful Flags:**

| Flag | Short | Description |
| :--- | :--- | :--- |
| `--follow` | `-f` | Streams new log lines in real time (press `Ctrl+C` to stop watching). |
| `--tail` | `-n` | Shows only the last `N` lines (e.g., `--tail 100`). |
| `--timestamps` | `-t` | Prepends RFC3339 timestamps to every log line. |
| `--since` | | Shows logs since a timestamp or relative time (e.g., `15m`, `2h`). |

**Real-World Example:**

```bash
# Show the last 50 lines and stream new logs with timestamps
docker logs -f --tail 50 -t orders-api
```

---

### docker exec

Runs a new command inside an already-running container. Most commonly used to open an interactive shell for debugging.

**Syntax:**

```bash
docker exec [OPTIONS] CONTAINER COMMAND [ARG...]
```

**Most Useful Flags:**

| Flag | Short | Description |
| :--- | :--- | :--- |
| `--interactive` | `-i` | Keeps `STDIN` open. |
| `--tty` | `-t` | Allocates a pseudo-TTY terminal. Usually combined as `-it`. |
| `--user` | `-u` | Runs the command as a specific user (e.g., `-u root`). |
| `--workdir` | `-w` | Sets the working directory for the command. |

**Real-World Examples:**

```bash
# Open a shell inside a running Alpine-based container
docker exec -it orders-api sh

# Open a bash shell inside a Debian/Ubuntu-based container
docker exec -it postgres-db bash

# Run a one-off database check without entering an interactive shell
docker exec postgres-db pg_isready -U postgres
```

---

### docker inspect

Outputs detailed low-level JSON metadata about a container, image, volume, or network (IP addresses, mounted volumes, environment variables, health status, restart count).

**Syntax:**

```bash
docker inspect [OPTIONS] NAME|ID [NAME|ID...]
```

**Most Useful Flags:**

| Flag | Short | Description |
| :--- | :--- | :--- |
| `--format` | `-f` | Extracts a specific field using a Go template. |

**Real-World Examples:**

```bash
# Print full JSON details of a container
docker inspect orders-api

# Extract only the container's IP address on its network
docker inspect -f '{{range.NetworkSettings.Networks}}{{.IPAddress}}{{end}}' orders-api
```

---

### docker stats

Displays a live, real-time stream of CPU, memory, network I/O, and block I/O usage for running containers.

**Syntax:**

```bash
docker stats [OPTIONS] [CONTAINER...]
```

**Most Useful Flags:**

| Flag | Description |
| :--- | :--- |
| `--no-stream` | Prints a single snapshot of current resource usage and exits. |

**Real-World Example:**

```bash
# Live resource monitor for all running containers
docker stats

# Single snapshot for a specific container
docker stats --no-stream orders-api
```

---

## Volumes, Networks, and Cleanup

### Volume Commands

Volumes store persistent data outside container lifecycles.

| Command | Description |
| :--- | :--- |
| `docker volume ls` | Lists all Docker-managed volumes. |
| `docker volume create <name>` | Creates a new named volume. |
| `docker volume inspect <name>` | Shows mount point on the host, driver, and labels. |
| `docker volume rm <name>` | Deletes a specific volume (must not be in use by any container). |
| `docker volume prune` | Removes all unused local volumes. |

> **Safety Warning**: `docker volume rm` and `docker volume prune` permanently delete data stored in those volumes (such as database files or user uploads). Always verify backups before pruning volumes.

**Real-World Examples:**

```bash
# Create a named volume for PostgreSQL data
docker volume create pg_data

# List all volumes
docker volume ls

# Remove a specific unused volume
docker volume rm old_cache_vol

# Remove all volumes not currently attached to any container
docker volume prune
```

---

### Network Commands

Custom bridge networks provide automatic DNS resolution between containers on the same network.

| Command | Description |
| :--- | :--- |
| `docker network ls` | Lists all Docker networks (`bridge`, `host`, `none`, and custom networks). |
| `docker network create <name>` | Creates a new isolated bridge network. |
| `docker network inspect <name>` | Shows subnet, gateway, and all connected containers with their IPs. |
| `docker network rm <name>` | Deletes a custom network (no containers can be attached). |

**Real-World Examples:**

```bash
# Create an isolated network for your backend services
docker network create app-net

# Inspect which containers are attached to app-net
docker network inspect app-net

# Remove an unused network
docker network rm app-net
```

---

### docker system df

Shows how much disk space Docker is using across images, containers, local volumes, and build cache.

**Syntax:**

```bash
docker system df [OPTIONS]
```

**Most Useful Flags:**

| Flag | Short | Description |
| :--- | :--- | :--- |
| `--verbose` | `-v` | Breaks down disk usage per individual image, container, and volume. |

**Real-World Example:**

```bash
docker system df -v
```

---

### docker system prune

Cleans up unused Docker resources to reclaim disk space.

**Syntax:**

```bash
docker system prune [OPTIONS]
```

**Most Useful Flags:**

| Flag | Short | Description |
| :--- | :--- | :--- |
| `--all` | `-a` | Removes all unused images (not just dangling ones), not referenced by any container. |
| `--volumes` | | Also prunes all unused anonymous and named volumes. |
| `--force` | `-f` | Skips the interactive confirmation prompt. |

> **Safety Warning**: `docker system prune -a --volumes` is destructive. It deletes all stopped containers, all unused networks, all images not currently used by a running container, and all unattached volumes (including database volumes if the database container is currently stopped). Never run `--volumes` in production without confirming your database containers are running or backed up.

**Real-World Examples:**

```bash
# Safe cleanup: removes stopped containers, unused networks, and dangling images
docker system prune

# Aggressive cleanup: removes ALL unused images and build cache (keeps volumes)
docker system prune -a
```

---

## Complete Dockerfile Instruction Reference

A `Dockerfile` is a text file containing step-by-step instructions to assemble an image. Each instruction creates a read-only layer.

| Instruction | Purpose |
| :--- | :--- |
| `FROM` | Sets the base image for subsequent instructions. Must be the first instruction (except `ARG`). |
| `WORKDIR` | Sets the working directory for `RUN`, `CMD`, `ENTRYPOINT`, `COPY`, and `ADD`. Creates it if missing. |
| `COPY` | Copies files or directories from the host build context into the image filesystem. |
| `ADD` | Similar to `COPY`, but also auto-extracts local `.tar` archives and can fetch remote URLs (prefer `COPY` unless extraction is needed). |
| `RUN` | Executes a command during **build time** and commits the result as a new image layer. |
| `ENV` | Sets persistent environment variables available during both build time and container **runtime**. |
| `ARG` | Defines a build-time variable passed via `--build-arg`. Not persisted in the final running container. |
| `EXPOSE` | Documents which port(s) the container listens on at runtime (does not publish the port by itself). |
| `USER` | Sets the username or UID used for subsequent `RUN`, `CMD`, and `ENTRYPOINT` instructions (avoid running as `root`). |
| `HEALTHCHECK` | Tells Docker how to test whether the application inside the container is still healthy. |
| `CMD` | Provides default command and/or arguments when the container starts. Easily overridden on `docker run`. |
| `ENTRYPOINT` | Configures the container to run as a fixed executable. Arguments passed to `docker run` are appended to `ENTRYPOINT`. |

### CMD vs ENTRYPOINT Explained

- Use `CMD ["node", "server.js"]` when you want a default command that users might replace (e.g., `docker run my-image sh`).
- Use `ENTRYPOINT ["python", "cli.py"]` when the container acts like a dedicated CLI tool, optionally paired with `CMD ["--help"]` for default flags.
- Always prefer the **exec form** (`["executable", "arg1"]`) over the **shell form** (`executable arg1`) so that `SIGTERM` signals reach your application directly instead of being swallowed by `/bin/sh -c`.

### Production Multi-Stage Dockerfile Example

```dockerfile
# Stage 1: Build dependencies and compile application
FROM node:20-alpine AS builder
WORKDIR /app

COPY package.json package-lock.json ./
RUN npm ci

COPY . .
RUN npm run build

# Stage 2: Minimal production runtime
FROM node:20-alpine AS runner
WORKDIR /app

ARG APP_VERSION=1.0.0
ENV NODE_ENV=production \
    APP_VERSION=${APP_VERSION}

# Create a non-root user for security
RUN addgroup -S appgroup && adduser -S appuser -G appgroup

COPY --from=builder --chown=appuser:appgroup /app/dist ./dist
COPY --from=builder --chown=appuser:appgroup /app/node_modules ./node_modules
COPY --from=builder --chown=appuser:appgroup /app/package.json ./

USER appuser
EXPOSE 3000

HEALTHCHECK --interval=30s --timeout=5s --start-period=10s --retries=3 \
  CMD wget -qO- http://localhost:3000/health || exit 1

CMD ["node", "dist/server.js"]
```

---

## Docker Compose Reference

Docker Compose lets you define and run multi-container applications (for example, an API, a worker, and a PostgreSQL database) using a single `compose.yaml` file.

### Essential docker compose Commands

| Command | What It Does |
| :--- | :--- |
| `docker compose up -d` | Creates networks/volumes, builds images if needed, and starts all services in the background. |
| `docker compose down` | Stops and removes containers and networks created by `up`. (Add `-v` to also delete named volumes.) |
| `docker compose ps` | Lists the status, ports, and health of services in the current Compose project. |
| `docker compose logs -f [service]` | Streams logs from all services or a single named service. |
| `docker compose exec <service> <cmd>` | Runs a command inside a running service container (e.g., `docker compose exec api sh`). |
| `docker compose build [--no-cache]` | Builds or rebuilds images for services that specify a `build:` section. |
| `docker compose restart [service]` | Restarts all services or a specific service without recreating containers. |

> **Safety Warning**: `docker compose down -v` deletes all named volumes declared in `compose.yaml`, wiping local databases. Omit `-v` during normal stop/start cycles.

### Annotated compose.yaml Example

```yaml
# compose.yaml — Full-stack API + PostgreSQL + Redis setup
services:
  api:
    build:
      context: .
      dockerfile: Dockerfile
      target: runner
    container_name: aura-api
    restart: unless-stopped
    ports:
      - "3000:3000"
    env_file:
      - .env
    environment:
      DATABASE_URL: postgres://postgres:${POSTGRES_PASSWORD}@db:5432/appdb
      REDIS_URL: redis://cache:6379
    depends_on:
      db:
        condition: service_healthy
      cache:
        condition: service_started
    networks:
      - backend

  db:
    image: postgres:16-alpine
    container_name: aura-db
    restart: unless-stopped
    environment:
      POSTGRES_USER: postgres
      POSTGRES_PASSWORD: ${POSTGRES_PASSWORD}
      POSTGRES_DB: appdb
    volumes:
      - pg_data:/var/lib/postgresql/data
    healthcheck:
      test: ["CMD-SHELL", "pg_isready -U postgres -d appdb"]
      interval: 10s
      timeout: 5s
      retries: 5
    networks:
      - backend

  cache:
    image: redis:7-alpine
    container_name: aura-cache
    restart: unless-stopped
    networks:
      - backend

volumes:
  pg_data:

networks:
  backend:
    driver: bridge
```

---

## Related Manuals

- [Kubernetes and Zero-Downtime Deployment Commands](./kubernetes-and-deployment-commands.md)
- [Terraform and OpenTofu Complete Reference](./terraform-and-opentofu-complete.md)
- [GitHub Actions YAML Reference](./github-actions-yaml-reference.md)
