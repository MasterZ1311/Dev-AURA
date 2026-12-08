# Docker & Multi-Stage Production Containerization

> **Difficulty**: Beginner to Intermediate  
> **Estimated Study Time**: 30 minutes  
> **Prerequisites**: [Operating System & Toolchain Setup](../01-foundations-and-setup/os-and-toolchain-setup.md)  
> **Target Outcome**: Understand what a container is, why "multi-stage builds" shrink images by 80%+, and how to run apps safely as a non-root user.

---

## Why This Matters (Plain-English Introduction)

If you send your code to a friend or deploy it to a cloud server, it might fail because their machine has a different OS, a missing system library, or Node 18 instead of Node 22.

**Docker** packages your code *together* with its exact operating system libraries and runtime into a single portable box called a **container**. A **multi-stage `Dockerfile`** takes this one step further: it uses a big box with compilers to build your app, then copies *only* the finished app into a tiny, locked-down production box.

---

## Core Vocabulary (Beginner Glossary)

| Term | Plain-English Meaning |
| :--- | :--- |
| **Docker Image** | A read-only blueprint/template containing your app, runtime, and dependencies (like a frozen snapshot). |
| **Container** | A live, running instance created from a Docker image. |
| **`Dockerfile`** | A step-by-step recipe file that tells Docker how to build an image (`FROM`, `COPY`, `RUN`, `CMD`). |
| **Layer Caching** | Docker saves each step in a `Dockerfile` as a cache layer. Putting `COPY package.json` before `COPY . .` avoids reinstalling `node_modules` on every code edit! |
| **Multi-Stage Build** | Using multiple `FROM ... AS ...` blocks so build tools (like TypeScript compilers) stay out of the final production image. |
| **Non-Root User (`USER nodejs`)** | Running your app with limited permissions instead of `root` (admin), so an attacker cannot take over the whole container if your app has a bug. |

---

## Technical Architecture: Multi-Stage OCI Container Layering

Multi-stage containerization drastically reduces attack surfaces and image footprints by stripping build compilers and package managers from the runtime image:

```mermaid
graph TD
    SourceCode[Application Source Code + Manifests] --> Stage1[Stage 1: Dependencies Container: node:20-alpine]
    Stage1 --> NPMInstall[npm ci: Full devDependencies & Native Compilers]
    
    NPMInstall --> Stage2[Stage 2: Builder Container]
    Stage2 --> BuildProcess[TypeScript Compiler: tsc / bundler -> dist/ Output]
    BuildProcess --> PruneProcess[npm prune --production: Strip devDependencies]
    
    subgraph Final Minimal Production Image: runner
        PruneProcess -->|Copy Compiled dist/ only| MinimalRunner[Alpine / Distroless Base: ~50 MB]
        PruneProcess -->|Copy Production node_modules| MinimalRunner
        MinimalRunner --> NonRootUser[Security Invariant: Run as Non-Root UID 1001]
    end
    
    MinimalRunner --> DeployedContainer[Production Container: Read-Only Root Filesystem]
```

---

## Multi-Stage Build Architecture

Multi-stage builds separate build-time dependencies from the final minimal production image:

```dockerfile
# Stage 1: Build Dependencies
FROM node:20-alpine AS deps
WORKDIR /app
COPY package.json package-lock.json ./
RUN npm ci

# Stage 2: Build Application
FROM node:20-alpine AS builder
WORKDIR /app
COPY --from=deps /app/node_modules ./node_modules
COPY . .
RUN npm run build && npm prune --production

# Stage 3: Minimal Production Runtime
FROM node:20-alpine AS runner
WORKDIR /app

ENV NODE_ENV=production
ENV PORT=3000

# Security: Run as non-root user
RUN addgroup --system --gid 1001 nodejs && \
    adduser --system --uid 1001 nodejs

COPY --from=builder --chown=nodejs:nodejs /app/dist ./dist
COPY --from=builder --chown=nodejs:nodejs /app/node_modules ./node_modules
COPY --from=builder --chown=nodejs:nodejs /app/package.json ./package.json

USER nodejs
EXPOSE 3000

CMD ["node", "dist/main.js"]
```

---

## Docker Production Standards

1. Order Dockerfile instructions from least frequently changed to most frequently changed to maximize layer cache hit rate.
2. Include a `.dockerignore` file containing `.git`, `node_modules`, `.env`, and test artifacts.
3. Run container processes under dedicated non-root users.
4. Scan container images for CVE vulnerabilities using `trivy image <image_name>`.

---

## Common Mistakes & Troubleshooting

| Mistake | Why It Happens | How to Fix It |
| :--- | :--- | :--- |
| **Running `COPY . .` before `RUN npm ci`** | Every single line edit in your code invalidates the `npm ci` cache and forces a full re-download. | Copy `package.json` and `package-lock.json` *first*, run `npm ci`, and then `COPY . .`. |
| **Missing `.dockerignore` file** | `COPY . .` copies your local `node_modules/` and `.git/` folder (hundreds of MBs) into the image. | Create a `.dockerignore` containing `node_modules`, `.git`, `.env`, and `dist`. |
| **Running containers as `root`** | Docker defaults to `root` if no `USER` instruction is specified. | Create a non-root user (`adduser`) and switch with `USER nodejs` before `CMD`. |

---

## Study Check & Practice Exercises

### Self-Test Questions

1. **Why do we use a multi-stage `Dockerfile` instead of a single-stage `Dockerfile`?**
   <details>
   <summary>Reveal Answer</summary>
   Multi-stage builds keep build tools, compilers, and <code>devDependencies</code> out of the final production image—making the image much smaller, faster to deploy, and more secure.
   </details>

2. **Why should `COPY package*.json ./` and `RUN npm ci` come BEFORE `COPY . .`?**
   <details>
   <summary>Reveal Answer</summary>
   Docker caches layers top-to-bottom. Putting dependency installation before source code means changing a TypeScript file won't force Docker to reinstall all npm packages.
   </details>

3. **Why is a `.dockerignore` file important?**
   <details>
   <summary>Reveal Answer</summary>
   It prevents massive local folders like <code>node_modules</code> and sensitive files like <code>.env</code> from being sent into the Docker build context.
   </details>

### Hands-On Mini-Exercise (15 Minutes)
1. Write a minimal `.dockerignore` file (`node_modules`, `.git`, `.env`).
2. Run `docker build -t my-app:local .` on a sample project and compare `docker images` size with and without a multi-stage build.

---

## References & Next Steps

- [Docker Official Docs: Multi-Stage Builds](https://docs.docker.com/build/building/multi-stage/)
- **Next Guide**: [Infrastructure as Code with Terraform and OpenTofu](./infrastructure-as-code.md)

---

## Contributor Challenges
- [ ] Multi-stage Dockerfiles for Go, Rust, and Python (FastAPI).
- [ ] Dev Containers (`.devcontainer/devcontainer.json`) reference configuration.
