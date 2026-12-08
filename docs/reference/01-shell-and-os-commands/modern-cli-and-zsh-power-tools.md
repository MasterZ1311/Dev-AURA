# Modern CLI and Zsh Power Tools Reference

Modern Rust and Go command-line tools replace slow, dated POSIX utilities with faster defaults, colorized output, `.gitignore` awareness, and interactive filtering. This manual covers every essential modern CLI tool from beginner basics to power-user workflows.

## Table of Contents

- [1. ripgrep (`rg`) - Fast Code Search](#1-ripgrep-rg---fast-code-search)
- [2. fd - Modern File Finder](#2-fd---modern-file-finder)
- [3. bat - Syntax-Highlighted File Viewer](#3-bat---syntax-highlighted-file-viewer)
- [4. eza - Modern Replacement for `ls`](#4-eza---modern-replacement-for-ls)
- [5. fzf - Interactive Fuzzy Finder](#5-fzf---interactive-fuzzy-finder)
- [6. zoxide (`z`) - Smart Directory Jumper](#6-zoxide-z---smart-directory-jumper)
- [7. jq - JSON Processor](#7-jq---json-processor)
- [8. yq - YAML, XML, and TOML Processor](#8-yq---yaml-xml-and-toml-processor)
- [9. httpie and curlie - Human-Friendly HTTP Clients](#9-httpie-and-curlie---human-friendly-http-clients)
- [10. btop - Modern System Resource Monitor](#10-btop---modern-system-resource-monitor)
- [11. tldr - Community Cheatsheets](#11-tldr---community-cheatsheets)
- [12. starship - Cross-Shell Prompt](#12-starship---cross-shell-prompt)
- [13. tmux - Terminal Multiplexer](#13-tmux---terminal-multiplexer)

---

## 1. ripgrep (`rg`) - Fast Code Search

**What it does:** Searches file contents recursively for regex patterns. Unlike `grep`, `rg` automatically skips `.gitignore`d files (like `node_modules` and `.git`), binary files, and hidden files, making it orders of magnitude faster for codebases.

**Syntax and useful flags:**

```bash
rg [flags] "pattern" [path]
```

- `-i`: Case-insensitive search.
- `-S` or `--smart-case`: Case-insensitive if the pattern is all lowercase; case-sensitive if it contains uppercase letters.
- `-F`: Fixed-string search (treats special characters like `.` or `[` literally, not as regex).
- `-t lang`: Filters by file type (e.g., `-t ts`, `-t py`, `-t rust`). Use `-T lang` to exclude a type.
- `-g "glob"`: Includes or excludes files by glob pattern (e.g., `-g "!*.test.ts"`).
- `--hidden` (or `-.`): Includes hidden files/folders (like `.github`).
- `--no-ignore`: Searches files normally ignored by `.gitignore`.
- `-l`: Lists only the filenames that contain matches.
- `-C N`: Shows `N` lines of context before and after each match.

**Real-world examples:**

```bash
# Smart-case search in TypeScript files, excluding tests
rg -S -t ts -g "!*.spec.ts" "createUser" src/

# Literal search for a URL across hidden config files
rg -F --hidden "https://api.example.com"
```

---

## 2. fd - Modern File Finder

**What it does:** A fast, user-friendly alternative to `find`. By default, `fd` searches by regex against filenames, ignores `.gitignore`d directories, and colorizes output.

> **Note:** On Ubuntu/Debian, the binary is sometimes installed as `fdfind`. You can create an alias `alias fd=fdfind` in your `~/.zshrc` or `~/.bashrc`.

**Syntax and useful flags:**

```bash
fd [flags] [pattern] [path]
```

- `-e ext`: Filters by file extension (e.g., `-e md`, `-e ts`).
- `-t f` / `-t d` / `-t l`: Filters by type: file (`f`), directory (`d`), or symlink (`l`).
- `-H`: Includes hidden files and directories.
- `-I`: Does not respect `.gitignore`.
- `-d N`: Limits directory traversal depth to `N`.
- `-x cmd {}`: Executes `cmd` in parallel for each found item (`-X` passes all items as a single argument list).

**Real-world examples:**

```bash
# Find all Markdown files under docs/
fd -e md . docs/

# Find all test files and delete them interactively or inspect them
fd -t f "test" src/

# Convert all .png files to .webp in parallel
fd -e png -x cwebp {} -o {.}.webp
```

---

## 3. bat - Syntax-Highlighted File Viewer

**What it does:** A replacement for `cat` with syntax highlighting, line numbers, Git modification markers in the gutter, and automatic paging through `less`.

> **Note:** On Ubuntu/Debian, the binary may be named `batcat`. Alias `alias bat=batcat` if needed.

**Syntax and useful flags:**

```bash
bat [flags] [file...]
```

- `-p` or `--plain`: Plain output without line numbers or borders.
- `-pp`: Plain output AND no pager (acts like colorized `cat`).
- `-l lang`: Forces a specific syntax language (useful when reading piped input).
- `-r start:end`: Prints only a specific line range (e.g., `-r 10:40`).
- `--diff`: Shows only lines with Git changes plus context.

**Real-world examples:**

```bash
bat src/index.ts
bat -r 1:30 package.json
git show HEAD:README.md | bat -l markdown
```

---

## 4. eza - Modern Replacement for `ls`

**What it does:** A maintained successor to `exa` that replaces `ls` with colors, Git status indicators, tree views, and human-readable defaults.

**Syntax and useful flags:**

```bash
eza [flags] [path]
```

- `-l`: Long detailed view.
- `-a`: Shows hidden files (`-aa` also shows `.` and `..`).
- `-h` / `--header`: Adds column headers.
- `--git`: Shows Git status (`N` new, `M` modified, `I` ignored) per file.
- `--icons`: Displays file-type icons (requires a Nerd Font in your terminal).
- `-T`: Tree view (`-L N` limits tree depth).
- `--group-directories-first`: Lists folders before files.

**Real-world examples:**

```bash
eza -la --git --group-directories-first
eza -T -L 2 --icons src/
```

---

## 5. fzf - Interactive Fuzzy Finder

**What it does:** An interactive filter for any list of text: files, command history, Git branches, processes, or environment variables. Type a few non-consecutive characters and `fzf` narrows the list live.

**Syntax and useful flags:**

```bash
command | fzf [flags]
```

- `-m`: Multi-select mode (use `Tab` to select multiple items, `Enter` to confirm).
- `--preview "cmd {}"`: Displays a live preview pane on the right (commonly paired with `bat`).
- `--height 40%`: Opens `fzf` in a compact split at the bottom instead of taking over the full screen.
- `--reverse`: Places the prompt at the top.

**Built-in shell keybindings (when sourced in `~/.zshrc` or `~/.bashrc`):**
- `Ctrl+T`: Fuzzy-find files in the current directory and paste the path into your command line.
- `Ctrl+R`: Fuzzy-search your shell command history.
- `Alt+C`: Fuzzy-find a subdirectory and `cd` into it.

**Real-world examples:**

```bash
# Open a file in your editor with a live syntax-highlighted preview
$EDITOR $(fd -t f | fzf --preview 'bat --color=always --line-range :100 {}')

# Interactively switch Git branches
git branch | fzf | xargs git switch
```

---

## 6. zoxide (`z`) - Smart Directory Jumper

**What it does:** Learns which directories you visit most often and lets you jump to them from anywhere using partial names, replacing repetitive `cd ../../..` typing.

**Setup (in `~/.zshrc` or `~/.bashrc`):**

```bash
eval "$(zoxide init zsh)"   # or bash
```

**Syntax and useful commands:**

```bash
z partial_name
zi partial_name
```

- `z docs`: Jumps to the highest-ranked directory matching `docs`.
- `z aura ref`: Jumps to a directory matching both `aura` and `ref` in order.
- `zi`: Opens an interactive `fzf`-powered menu of matching directories.
- `z -`: Jumps back to the previous directory.

**Real-world examples:**

```bash
z aura
z 01-shell
zi
```

---

## 7. jq - JSON Processor

**What it does:** Parses, filters, transforms, and formats JSON data from files or API responses.

**Syntax and useful flags:**

```bash
jq [flags] 'filter' [file]
```

- `.`: Pretty-prints the entire JSON document.
- `.field`: Extracts a top-level field (`.user.email` for nested fields).
- `.[]`: Iterates over all elements of an array.
- `.[0]`: Selects the first element of an array.
- `|`: Pipes the output of one `jq` filter into the next.
- `{a, b}`: Constructs a new JSON object with only fields `a` and `b`.
- `select(condition)`: Keeps only items matching a condition.
- `-r`: Raw output (strips surrounding double quotes from strings, essential for shell scripts).
- `-c`: Compact output (one JSON object per line).

**Real-world examples:**

```bash
# Extract names of active users as plain text
curl -s https://api.example.com/users | jq -r '.[] | select(.active == true) | .name'

# Reshape package.json dependencies into key-value pairs
jq '.dependencies | keys[]' package.json
```

---

## 8. yq - YAML, XML, and TOML Processor

**What it does:** Brings `jq`-style querying and editing to YAML, XML, TOML, and INI files (most commonly Mike Farah's Go `yq`).

**Syntax and useful flags:**

```bash
yq [flags] 'expression' file.yml
```

- `-i`: Edits the YAML file in place (preserves comments and formatting).
- `-o json`: Converts YAML output to JSON.
- `-P`: Pretty-prints output.

> **SAFETY WARNING:** `yq -i` modifies configuration files in place. Run without `-i` first to verify your expression produces the expected YAML.

**Real-world examples:**

```bash
# Read a value from Kubernetes deployment YAML
yq '.spec.template.spec.containers[0].image' deployment.yaml

# Update an image tag in place
yq -i '.services.api.image = "myapp:1.4.2"' docker-compose.yml
```

---

## 9. httpie and curlie - Human-Friendly HTTP Clients

**What they do:** Provide clean, colorized, JSON-first interfaces for testing HTTP APIs without remembering `curl`'s verbose `-H` and `-d` flags.
- `httpie` (`http` / `https` commands): Python-based client with automatic JSON serialization and syntax-highlighted output.
- `curlie`: A Go wrapper around `curl` that accepts `httpie`-style syntax while retaining full `curl` speed and compatibility.

**Syntax:**

```bash
http [METHOD] URL [ITEM...]
curlie [METHOD] URL [ITEM...]
```

Item syntax:
- `key=value`: JSON string field.
- `key:=value`: Raw JSON value (number, boolean, array, object).
- `Header:Value`: HTTP request header.
- `param==value`: URL query parameter (`?param=value`).

**Real-world examples:**

```bash
# POST JSON with a Bearer token
http POST https://api.example.com/v1/tasks \
  "Authorization:Bearer $TOKEN" \
  title="Write docs" \
  priority:=1

# Same syntax with curlie
curlie GET https://api.example.com/v1/tasks status==open
```

---

## 10. btop - Modern System Resource Monitor

**What it does:** A visually rich, interactive terminal monitor showing real-time CPU per-core graphs, RAM/swap usage, disk I/O, network throughput, and a filterable process tree.

**Syntax and useful interactive keys:**

```bash
btop
```

- `f`: Filter processes by name.
- `k`: Kill the selected process.
- `t`: Toggle tree view for processes.
- `m`: Cycle memory/preset layouts.
- `Esc` or `q`: Quit.

---

## 11. tldr - Community Cheatsheets

**What it does:** Displays concise, example-driven cheatsheets for CLI commands instead of long, dense `man` pages. (Popular clients include `tealdeer` and `tldr`.)

**Syntax and useful flags:**

```bash
tldr [flags] command
```

- `-u` or `--update`: Updates the local offline cache of pages.
- `-p linux` / `-p osx`: Shows platform-specific examples.

**Real-world example:**

```bash
tldr tar
tldr rsync
```

---

## 12. starship - Cross-Shell Prompt

**What it does:** A fast, customizable prompt written in Rust that works across Zsh, Bash, Fish, and PowerShell. It automatically shows your current directory, Git branch and dirty status, active language runtime version (Node, Python, Rust, Go), and command duration.

**Setup and configuration:**

```bash
# Add to ~/.zshrc
eval "$(starship init zsh)"
```

Configuration lives in `~/.config/starship.toml`:

```toml
add_newline = false

[character]
success_symbol = "[>](bold green)"
error_symbol = "[x](bold red)"

[git_status]
disabled = false
```

Useful `starship` subcommands:
- `starship preset nerd-font-symbols -o ~/.config/starship.toml`: Applies a built-in theme preset.
- `starship explain`: Explains what every symbol in your current prompt means.

---

## 13. tmux - Terminal Multiplexer

**What it does:** Lets you run multiple terminal sessions, windows (tabs), and split panes inside a single terminal window. Crucially, `tmux` sessions stay alive on remote servers even if your SSH connection drops, so you can reattach right where you left off.

### Core Hierarchy

1. **Session:** A named workspace (e.g., `aura-dev`).
2. **Window:** A full-screen tab inside a session.
3. **Pane:** A split region inside a window (horizontal or vertical).

### Prefix Key

By default, every `tmux` keyboard shortcut starts with the **Prefix**: press `Ctrl+b`, release both keys, then press the action key. (In the table below, `Prefix` means `Ctrl+b`.)

### Session Management Commands

```bash
tmux new -s work          # Create and attach to a session named "work"
tmux ls                   # List all running sessions
tmux attach -t work       # Reattach to session "work" (short: tmux a -t work)
tmux kill-session -t work # Destroy session "work"
```

### Essential Keybindings

| Shortcut | Action |
| :--- | :--- |
| `Prefix d` | Detach from the current session (keeps everything running in background) |
| `Prefix s` | Interactive list to switch between sessions |
| `Prefix c` | Create a new window |
| `Prefix n` / `Prefix p` | Switch to next / previous window |
| `Prefix ,` | Rename the current window |
| `Prefix %` | Split current pane vertically (left / right) |
| `Prefix "` | Split current pane horizontally (top / bottom) |
| `Prefix Arrow` | Move focus to pane in that direction |
| `Prefix z` | Toggle zoom (maximize current pane temporarily, press again to restore) |
| `Prefix x` | Close current pane (asks confirmation) |
| `Prefix [` | Enter copy/scroll mode (use arrow keys or `PgUp`/`PgDn`; press `q` to exit) |

### Minimal `~/.tmux.conf` Starter

```text
# Enable mouse scrolling and pane clicking
set -g mouse on

# Start window and pane numbering at 1 instead of 0
set -g base-index 1
setw -g pane-base-index 1

# Increase scrollback history
set -g history-limit 10000
```

After editing `~/.tmux.conf`, reload it inside a running session with:

```bash
tmux source-file ~/.tmux.conf
```
