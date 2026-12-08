# Package Managers and Runtime Version Management (`mise`) Reference

This manual covers system package managers (macOS, Linux, Windows), language runtime management with `mise`, and language-specific package managers for JavaScript/TypeScript, Python, Rust, and Go.

## Table of Contents

- [1. Homebrew (`brew`) - macOS and Linux](#1-homebrew-brew---macos-and-linux)
- [2. APT (`apt`) - Ubuntu and Debian](#2-apt-apt---ubuntu-and-debian)
- [3. Windows Package Managers (`winget` and `scoop`)](#3-windows-package-managers-winget-and-scoop)
- [4. `mise` - Unified Runtime and Tool Version Manager](#4-mise---unified-runtime-and-tool-version-manager)
- [5. JavaScript and TypeScript (`npm`, `pnpm`, `npx`)](#5-javascript-and-typescript-npm-pnpm-npx)
- [6. Python (`pip` and `uv`)](#6-python-pip-and-uv)
- [7. Rust (`cargo`)](#7-rust-cargo)
- [8. Go (`go` CLI)](#8-go-go-cli)

---

## 1. Homebrew (`brew`) - macOS and Linux

**What it does:** Installs, updates, and manages CLI tools (formulae) and macOS GUI apps (casks).

**Essential commands:**

```bash
brew update                 # Fetch latest package definitions
brew upgrade                # Upgrade all installed packages
brew upgrade package_name   # Upgrade a single package
brew install ripgrep        # Install a CLI formula
brew install --cask iterm2  # Install a macOS GUI application
brew uninstall package_name # Remove a package
brew search keyword         # Search available packages
brew info package_name      # Show version, dependencies, and caveats
brew list                   # List installed packages
brew cleanup                # Remove old downloaded versions and cache
brew doctor                 # Diagnose common Homebrew configuration issues
```

**Real-world example:**

```bash
brew update && brew install fd bat eza fzf zoxide
```

---

## 2. APT (`apt`) - Ubuntu and Debian

**What it does:** The Advanced Package Tool manages `.deb` software packages on Ubuntu, Debian, and WSL Ubuntu distributions. Most modifying commands require `sudo`.

**Essential commands:**

```bash
sudo apt update                # Refresh package index from repositories (run first!)
sudo apt upgrade               # Upgrade all installed packages
sudo apt full-upgrade          # Upgrade packages, handling dependency removals if needed
sudo apt install pkg1 pkg2     # Install one or more packages
sudo apt remove pkg            # Remove package (keeps config files)
sudo apt purge pkg             # Remove package AND its system config files
sudo apt autoremove            # Remove orphaned dependencies no longer needed
apt search keyword             # Search package descriptions
apt show pkg                   # Show detailed package metadata
apt list --installed           # List all installed packages
```

> **SAFETY WARNING:** Always inspect the list of packages `sudo apt autoremove` or `sudo apt purge` plans to remove before typing `y`, especially after kernel or desktop environment changes.

**Real-world example:**

```bash
sudo apt update && sudo apt install -y curl git build-essential jq
```

---

## 3. Windows Package Managers (`winget` and `scoop`)

### `winget` (Official Windows Package Manager)

**What it does:** Built into Windows 10/11 to install and update Windows applications, runtimes, and CLI tools from the Microsoft community repository.

**Essential commands:**

```powershell
winget search "Git"                  # Search for a package
winget install --id Git.Git -e       # Install by exact ID (-e)
winget list                          # List installed software
winget upgrade                       # Show available upgrades
winget upgrade --all                 # Upgrade all supported apps
winget uninstall --id Git.Git        # Uninstall an app
```

### `scoop` (Developer-Focused Windows CLI Installer)

**What it does:** Installs portable CLI tools into `~/scoop` without requiring Administrator privileges or polluting `Program Files` and the Windows Registry.

**Essential commands:**

```powershell
scoop bucket add extras              # Add the "extras" repository bucket
scoop search ripgrep                 # Search available tools
scoop install ripgrep fd bat jq      # Install CLI tools cleanly
scoop update                         # Update scoop and app manifests
scoop update *                       # Update all installed scoop apps
scoop uninstall app_name             # Remove an app cleanly
scoop list                           # List installed apps
```

---

## 4. `mise` - Unified Runtime and Tool Version Manager

**What it does:** Replaces `nvm`, `pyenv`, `rbenv`, `rustup` wrappers, and `asdf` with a single fast Rust binary. `mise` installs specific versions of Node, Python, Go, Rust, Terraform, and hundreds of CLI tools, and automatically switches versions when you `cd` into a project containing a `.mise.toml` or `.tool-versions` file.

**Setup (add to `~/.zshrc` or `~/.bashrc`):**

```bash
eval "$(mise activate zsh)"   # or bash
```

**Essential commands:**

```bash
mise ls                      # List installed tool versions and active sources
mise ls-remote node          # List all available Node.js versions
mise use --global node@22    # Install and set Node 22 as your global default
mise use python@3.12         # Install Python 3.12 and pin it in local .mise.toml
mise install                 # Install all tools defined in the project's .mise.toml
mise upgrade                 # Upgrade installed tools to latest matching versions
mise exec -- node -v         # Run a command using the project's configured runtime
mise doctor                  # Check mise setup and PATH health
```

**Example `.mise.toml` in a project root:**

```toml
[tools]
node = "22.11"
python = "3.12"
jq = "latest"
```

---

## 5. JavaScript and TypeScript (`npm`, `pnpm`, `npx`)

### `npm` (Node Package Manager)

**What it does:** Default package manager bundled with Node.js.

**Essential commands:**

```bash
npm init -y                  # Create a default package.json
npm install                  # Install dependencies from package.json / package-lock.json
npm ci                       # Clean install strictly from package-lock.json (best for CI)
npm install zod              # Add a runtime dependency
npm install -D vitest        # Add a devDependency (-D / --save-dev)
npm install -g typescript    # Install a CLI tool globally (-g)
npm uninstall zod            # Remove a dependency
npm run build                # Run the "build" script from package.json
npm test                     # Run the "test" script
npm outdated                 # Check for newer package versions
npm audit                    # Scan dependencies for known vulnerabilities
```

### `pnpm` (Performant `npm`)

**What it does:** A fast, disk-space-efficient alternative to `npm` that stores packages in a single global content-addressable store and links them into `node_modules`. Prevents "phantom dependencies" by default.

**Essential commands:**

```bash
pnpm install                 # Install dependencies from pnpm-lock.yaml
pnpm install --frozen-lockfile  # Strict CI install (fails if lockfile is out of sync)
pnpm add zod                 # Add runtime dependency
pnpm add -D typescript       # Add devDependency
pnpm remove zod              # Remove dependency
pnpm dev                     # Run "dev" script ("run" is optional in pnpm)
pnpm dlx create-next-app     # Download and execute a package without installing it
pnpm -r test                 # Run "test" recursively across all monorepo workspace packages
```

### `npx` (Node Package Executor)

**What it does:** Executes a Node CLI package directly—using a local `./node_modules/.bin` binary if present, or temporarily downloading it from the npm registry.

**Real-world example:**

```bash
npx tsc --noEmit
npx prettier --write "src/**/*.ts"
```

---

## 6. Python (`pip` and `uv`)

### `pip` (Standard Python Package Installer)

**What it does:** Installs Python packages from PyPI into the active Python environment.

> **Best Practice:** Always activate a virtual environment (`python3 -m venv .venv && source .venv/bin/activate`) before running `pip install` so you do not pollute or break your OS Python installation.

**Essential commands:**

```bash
pip install requests               # Install a package
pip install -r requirements.txt    # Install all pinned dependencies
pip install -e .                   # Install current project in editable mode
pip uninstall requests             # Remove a package
pip list                           # List installed packages
pip freeze > requirements.txt      # Export exact installed versions
```

### `uv` (Modern Ultra-Fast Python Package and Project Manager)

**What it does:** Written in Rust by Astral, `uv` replaces `pip`, `pip-tools`, `venv`, `pyenv`, and `pipx` in one tool—typically 10x to 100x faster.

**Essential commands:**

```bash
uv init my-app               # Initialize a new Python project with pyproject.toml
uv venv                      # Create a .venv virtual environment
uv add fastapi uvicorn       # Add dependencies to pyproject.toml & update uv.lock
uv add --dev pytest ruff     # Add development dependencies
uv remove fastapi            # Remove a dependency
uv sync                      # Create/update .venv to match uv.lock exactly
uv run pytest                # Run a command inside the project's .venv automatically
uv pip install -r reqs.txt   # Drop-in replacement for pip install
uv tool install ruff         # Install a global Python CLI tool in an isolated env
uv python install 3.12       # Install a Python interpreter version
```

---

## 7. Rust (`cargo`)

**What it does:** Rust's official build system and package manager. Manages dependencies (`crates`), compiles code, runs tests, and builds documentation.

**Essential commands:**

```bash
cargo new my_project         # Create a new binary crate
cargo new --lib my_lib       # Create a new library crate
cargo init                   # Initialize Cargo.toml in an existing folder
cargo build                  # Compile in debug mode
cargo build --release        # Compile with full optimizations (target/release/)
cargo run                    # Build and run the binary
cargo check                  # Fast type-check and borrow-check without producing a binary
cargo test                   # Run unit and integration tests
cargo add serde --features derive  # Add a crate dependency to Cargo.toml
cargo remove serde           # Remove a crate dependency
cargo update                 # Update Cargo.lock to latest compatible versions
cargo fmt                    # Format code using rustfmt
cargo clippy                 # Run the Rust linter for idiomatic improvements
cargo doc --open             # Build and open local HTML documentation for all deps
```

---

## 8. Go (`go` CLI)

**What it does:** The single official toolchain binary for Go: initializes modules, downloads dependencies, compiles binaries, runs tests, and formats code.

**Essential commands:**

```bash
go mod init github.com/user/app  # Create a new go.mod file
go get github.com/gin-gonic/gin  # Add or update a dependency
go mod tidy                      # Add missing and remove unused dependencies in go.mod/go.sum
go build ./...                   # Compile all packages in the module
go run .                         # Compile and run the main package
go test ./...                    # Run all tests recursively (-v for verbose, -race for race detector)
go fmt ./...                     # Format all Go source files (standard gofmt style)
go vet ./...                     # Run static analysis checks for suspicious constructs
go install golang.org/x/tools/gopls@latest  # Install a Go CLI binary globally into GOBIN
go env                           # Print Go environment variables (GOPATH, GOROOT, GOOS, GOARCH)
```
