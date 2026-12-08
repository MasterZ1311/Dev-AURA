# Operating System & Toolchain Setup: macOS, Linux, and Windows WSL2

> **Difficulty**: Beginner  
> **Estimated Study Time**: 30 minutes  
> **Prerequisites**: Administrator/sudo access on your computer  
> **Target Outcome**: Set up a clean, reproducible developer workstation with system package managers, `mise` for language versions, and Windows WSL2 if you are on Windows.

---

## Why This Matters (Plain-English Introduction)

One of the most frustrating experiences for a beginner is the **"it works on my machine, why does it fail on mine?"** problem. Maybe a tutorial uses Node.js 22 while your computer has Node.js 16, or a Python script breaks because of a system-installed version conflict.

Professional engineers solve this by **never** manually downloading `.exe` or `.pkg` installers from random websites when a **package manager** or **version manager** can do it cleanly. With the right setup, you can install tools in one command, switch between Node.js or Python versions per project automatically, and keep your operating system clean.

---

## Core Vocabulary (Beginner Glossary)

| Term | Plain-English Meaning |
| :--- | :--- |
| **Package Manager** | An app store for the command line (Homebrew on macOS, `apt` on Ubuntu/Debian, `winget`/`scoop` on Windows) that installs and updates software safely. |
| **Toolchain / Runtime** | The software needed to run or compile code in a specific language (e.g., Node.js for JavaScript, Python interpreter, Rust `cargo`, Go compiler). |
| **Version Manager (`mise`)** | A tool that lets you install multiple versions of Node, Python, Go, or Rust side-by-side and automatically switches to the version a project expects. |
| **PATH** | An environment variable listing the folders your shell searches when you type a command like `node` or `git`. If a command says "not found", it is usually missing from `PATH`. |
| **WSL2 (Windows Subsystem for Linux)** | A lightweight, real Linux environment built directly into Windows 11 so you can run Linux tools, Bash/Zsh, and Docker natively. |
| **Container (Docker)** | A lightweight, isolated mini-environment that packages an app or database (like PostgreSQL or Redis) so it runs identically everywhere. |

---

## What You Will Master

- Installing and using system package managers (Homebrew, Winget/Scoop, Apt).
- Managing multi-version runtimes (Node.js, Python, Go, Rust) using **`mise`** without global version conflicts.
- Configuring Windows 11 + WSL2 for native Linux speed and avoiding the `/mnt/c/` performance trap.

---

## Technical Architecture: Host Virtualization and Toolchain Execution

Modern cross-platform development relies on strict isolation between system host kernels, container runtimes, and userland polyglot toolchains:

```mermaid
graph TD
    Hardware[Host Physical Hardware: CPU / RAM / NVMe / GPU] --> HostKernel[Host OS Kernel: Windows NT / Darwin / Linux]
    
    HostKernel --> WSL2[WSL2 Hyper-V Micro-VM: Real Linux 6.x Kernel]
    HostKernel --> NativeOS[Native Host Userland]
    
    subgraph Isolated Runtime Layer: mise / asdf
        WSL2 --> MiseWSL[mise Environment Manager]
        NativeOS --> MiseHost[mise Environment Manager]
        
        MiseWSL --> NodeEnv[Node.js / Bun Runtime]
        MiseWSL --> RustEnv[Rust toolchain: rustup / cargo]
        MiseWSL --> PyEnv[Python virtualenvs: uv / pyenv]
    end
    
    WSL2 --> DockerEngine[Docker Daemon / Container Namespaces & Cgroups]
    DockerEngine --> DevContainers[Isolated Service Containers: PostgreSQL / Redis]
```

---

## 1. System Package Managers

### macOS: Homebrew
```bash
/bin/bash -c "$(curl -fsSL https://raw.githubusercontent.com/Homebrew/install/HEAD/install.sh)"
```

### Windows: Winget and Scoop
```powershell
Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser
Invoke-RestMethod -Uri https://get.scoop.sh | Invoke-Expression
```

### Linux (Debian / Ubuntu):
```bash
sudo apt update && sudo apt upgrade -y
sudo apt install -y build-essential curl git unzip pkg-config libssl-dev
```

---

## 2. Universal Runtime Management with `mise`

Use **`mise`** as a single polyglot tool version manager:

### Installation:
```bash
curl https://mise.run | sh
echo 'eval "$(~/.local/bin/mise activate zsh)"' >> ~/.zshrc
```

### Toolchain Provisioning:
```bash
# Install Node.js LTS and set as global default
mise use -g node@lts

# Install Python 3.12
mise use -g python@3.12

# Install Go & Rust
mise use -g go@latest
mise use -g rust@latest

# Verify active versions
mise current
```

---

## 3. Windows 11 WSL2 Configuration

For developers on Windows, WSL2 provides a native Linux kernel:

1. Open PowerShell as Administrator:
   ```powershell
   wsl --install -d Ubuntu-24.04
   ```
2. Enable Systemd support in `/etc/wsl.conf`:
   ```ini
   [boot]
   systemd=true

   [interop]
   appendWindowsPath = false
   ```
3. Store repositories inside the Linux filesystem (`/home/username/work/`), rather than on `/mnt/c/`, to maximize disk I/O performance.

---

## Common Mistakes & Troubleshooting

| Mistake | Why It Happens | How to Fix It |
| :--- | :--- | :--- |
| **Putting code in `/mnt/c/Users/...` on WSL2** | Crossing the Windows-to-Linux filesystem bridge (9P protocol) makes `npm install` and `git status` up to 10x slower. | Keep your repos in `~/projects/` inside the Linux filesystem (`\\wsl$\Ubuntu\home\...`). |
| **`mise` installed but `node` still uses old version** | The `mise activate` line was not added to `~/.zshrc` or `~/.bashrc`, or the shell was not restarted. | Add `eval "$(~/.local/bin/mise activate zsh)"` (or `bash`) and run `source ~/.zshrc`. |
| **Using `sudo npm install -g`** | Installing global npm packages with `sudo` breaks folder permissions later. | Use `mise` to manage Node.js in your user home directory—never use `sudo` with `npm`. |

---

## Study Check & Practice Exercises

### Self-Test Questions

1. **Why is `mise` preferred over downloading installers from `nodejs.org` or `python.org`?**
   <details>
   <summary>Reveal Answer</summary>
   <code>mise</code> lets you install multiple versions of Node, Python, Go, and Rust side-by-side and switch versions automatically per project folder via a <code>.mise.toml</code> file.
   </details>

2. **On Windows with WSL2, where should you store your Git repositories for best performance?**
   <details>
   <summary>Reveal Answer</summary>
   Inside the native Linux filesystem (e.g., <code>~/projects/</code>), not under <code>/mnt/c/</code>.
   </details>

3. **What does the `PATH` environment variable do?**
   <details>
   <summary>Reveal Answer</summary>
   It tells your shell which directories to search when you type a command name (like <code>git</code> or <code>node</code>).
   </details>

### Hands-On Mini-Exercise (10 Minutes)
1. Open your terminal (or WSL2 Ubuntu on Windows) and verify your system package manager works (`brew --version`, `apt --version`, or `winget --version`).
2. Run `echo $PATH` (or `$env:PATH` in PowerShell) to inspect where your computer looks for executables.
3. Run `git --version` and `node -v` to confirm your baseline tools are reachable.

---

## References & Next Steps

- [mise-en-place Official Documentation](https://mise.jdx.dev/)
- [Microsoft WSL2 Official Install Guide](https://learn.microsoft.com/en-us/windows/wsl/install)
- **Next Guide**: [IDE & Editor Mastery](./ide-and-editor-mastery.md)

---

## Contributor Challenges
- [ ] Add Nix / Nix Flakes guide for declarative machine configuration.
- [ ] Add macOS containerization guide (Docker Desktop vs OrbStack vs Colima).
