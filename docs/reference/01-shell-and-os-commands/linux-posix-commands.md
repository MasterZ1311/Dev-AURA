# Linux and POSIX Shell Commands Reference

This manual is a complete, plain-English reference for essential POSIX, Linux, macOS, and Windows Subsystem for Linux (WSL) terminal commands. Every command includes what it does, its syntax, the most useful flags, real-world examples, and safety warnings where destructive actions are possible.

## Table of Contents

- [1. Navigation and File Management](#1-navigation-and-file-management)
- [2. Reading, Filtering, and Editing Text](#2-reading-filtering-and-editing-text)
- [3. Permissions, Ownership, and Users](#3-permissions-ownership-and-users)
- [4. Processes, Jobs, and System Inspection](#4-processes-jobs-and-system-inspection)
- [5. Networking, Remote Access, and Archives](#5-networking-remote-access-and-archives)
- [6. Redirection, Pipes, and Command Chaining](#6-redirection-pipes-and-command-chaining)

---

## 1. Navigation and File Management

### `pwd` (Print Working Directory)

**What it does:** Prints the full path of the folder you are currently inside.

**Syntax and useful flags:**

```bash
pwd [-L | -P]
```

- `-L`: Shows the logical path, including symbolic links (default in most shells).
- `-P`: Shows the physical path with all symbolic links resolved to the real directory on disk.

**Real-world example:**

```bash
pwd
# Output: /home/alex/projects/aura
```

### `ls` (List Directory Contents)

**What it does:** Lists files and folders inside a directory.

**Syntax and useful flags:**

```bash
ls [flags] [path]
```

- `-l`: Long format showing permissions, owner, file size, and modification date.
- `-a`: Shows all files, including hidden files starting with `.` (like `.gitignore` or `.env`).
- `-h`: Human-readable file sizes (`K`, `M`, `G`) when combined with `-l`.
- `-t`: Sorts by modification time, newest first.
- `-r`: Reverses the sort order.
- `-R`: Lists subdirectories recursively.

**Real-world example:**

```bash
ls -lah /var/log
```

### `cd` (Change Directory)

**What it does:** Moves your current shell session into a different folder.

**Syntax and shortcuts:**

```bash
cd [directory]
```

- `cd` or `cd ~`: Goes to your home directory.
- `cd ..`: Moves up one parent folder.
- `cd -`: Switches back to the previous folder you were in.
- `cd /`: Goes to the root of the filesystem.

**Real-world example:**

```bash
cd ~/projects/aura/docs
```

### `mkdir` (Make Directory)

**What it does:** Creates one or more new folders.

**Syntax and useful flags:**

```bash
mkdir [flags] directory_name
```

- `-p`: Creates parent directories automatically if they do not exist, and does not fail if the directory already exists.
- `-m`: Sets permissions at creation time (e.g., `mkdir -m 700 secrets`).

**Real-world example:**

```bash
mkdir -p src/components/ui
```

### `rmdir` (Remove Empty Directory)

**What it does:** Deletes a folder only if it is completely empty. This is safer than `rm -r` when you want to ensure you do not accidentally delete files.

**Syntax and useful flags:**

```bash
rmdir [flags] directory_name
```

- `-p`: Removes the directory and its empty parent directories.

**Real-world example:**

```bash
rmdir temp_build_output
```

### `touch` (Create Empty File or Update Timestamp)

**What it does:** Creates a new empty file if it does not exist, or updates the last-modified timestamp of an existing file without changing its contents.

**Syntax and useful flags:**

```bash
touch [flags] file_name
```

- `-c`: Does not create a new file if it does not already exist (only updates timestamps).
- `-t YYYYMMDDhhmm`: Sets a specific timestamp.

**Real-world example:**

```bash
touch .env.local README.md
```

### `cp` (Copy Files and Directories)

**What it does:** Duplicates files or folders from a source location to a destination.

**Syntax and useful flags:**

```bash
cp [flags] source destination
```

- `-r` or `-R`: Copies directories recursively (required for folders).
- `-i`: Interactive mode; asks before overwriting an existing file.
- `-v`: Verbose; prints each file as it is copied.
- `-p` or `-a`: Preserves permissions, timestamps, and symbolic links (`-a` is archive mode, ideal for backups).

**Real-world example:**

```bash
cp -av config/ config.backup/
```

### `mv` (Move or Rename Files)

**What it does:** Moves files or directories to a new location, or renames them in place.

**Syntax and useful flags:**

```bash
mv [flags] source destination
```

- `-i`: Prompts before overwriting an existing destination file.
- `-n`: Never overwrites an existing file.
- `-v`: Prints what is being moved.

**Real-world example:**

```bash
mv draft-notes.md final-notes.md
mv final-notes.md docs/
```

### `rm` (Remove Files and Directories)

**What it does:** Permanently deletes files or directories. Unlike a graphical Trash/Recycle Bin, deleted files cannot be easily recovered.

> **SAFETY WARNING:** `rm` permanently destroys data. Never run `rm -rf /`, `rm -rf ~`, or `rm -rf *` without verifying `pwd` first. A single stray space (e.g., `rm -rf / tmp/foo`) can wipe an entire system. Always test wildcards with `ls` or use `-i` when unsure.

**Syntax and useful flags:**

```bash
rm [flags] target
```

- `-f`: Force deletion without prompting and ignore nonexistent files.
- `-r` or `-R`: Recursively deletes a directory and everything inside it.
- `-i`: Prompts for confirmation before every single deletion.
- `-I`: Prompts once before deleting more than three files or recursively deleting.

**Real-world example:**

```bash
rm -i old-log.txt
rm -rf ./dist
```

### `ln -s` (Create Symbolic Links)

**What it does:** Creates a shortcut (symbolic link or symlink) that points to another file or directory. If you edit the symlink, you edit the target file. Deleting the symlink does not delete the original target.

**Syntax and useful flags:**

```bash
ln -s target_path link_name
```

- `-s`: Creates a symbolic link instead of a hard link.
- `-f`: Replaces an existing link if `link_name` already exists.
- `-n`: Treats a symlink to a directory as a normal file so you do not create a link inside the target directory.

**Real-world example:**

```bash
ln -sf /usr/local/bin/python3.12 /usr/local/bin/python
```

### `find` (Search for Files in Real Time)

**What it does:** Walks the directory tree in real time and finds files or directories matching criteria like name, type, size, or modification time.

**Syntax and useful flags:**

```bash
find starting_path [criteria] [action]
```

- `-name "pattern"`: Case-sensitive filename match (supports `*` and `?` wildcards).
- `-iname "pattern"`: Case-insensitive filename match.
- `-type f` / `-type d`: Matches only regular files (`f`) or only directories (`d`).
- `-mtime -7`: Modified within the last 7 days (`+7` means older than 7 days).
- `-size +100M`: Larger than 100 megabytes.
- `-maxdepth N`: Limits how many folder levels deep `find` descends.
- `-exec command {} \;`: Runs a command on each found file.

**Real-world example:**

```bash
find . -maxdepth 3 -type f -name "*.log" -mtime +30
```

### `locate` (Fast Filename Search via Index)

**What it does:** Searches a pre-built system database of filenames. Much faster than `find`, but may not show files created in the last few hours until `updatedb` runs.

**Syntax and useful flags:**

```bash
locate [flags] pattern
```

- `-i`: Case-insensitive search.
- `-c`: Prints only the count of matching files.
- `-n N`: Limits output to the first `N` results.

**Real-world example:**

```bash
locate -i nginx.conf
```

### `tree` (Visual Directory Hierarchy)

**What it does:** Prints folders and files as an indented ASCII/Unicode tree diagram. (May need installation via `apt install tree` or `brew install tree`.)

**Syntax and useful flags:**

```bash
tree [flags] [directory]
```

- `-L N`: Limits depth to `N` levels.
- `-a`: Includes hidden files.
- `-d`: Lists directories only.
- `-I "pattern"`: Excludes matching directories (e.g., `-I "node_modules|.git"`).

**Real-world example:**

```bash
tree -L 2 -I "node_modules|dist"
```

### `stat` (Detailed File Metadata)

**What it does:** Displays low-level metadata for a file or filesystem: exact byte size, inode number, permissions in octal and symbolic form, owner, and timestamps (access, modify, change).

**Syntax and useful flags:**

```bash
stat [flags] file_path
```

- `-c "%a %n"` (Linux) or `-f "%Lp %N"` (macOS): Custom format string (e.g., print octal permissions and filename).

**Real-world example:**

```bash
stat package.json
```

### `file` (Detect File Type)

**What it does:** Inspects the actual bytes (magic numbers) inside a file to determine its true type, regardless of its filename extension.

**Syntax and useful flags:**

```bash
file [flags] file_path
```

- `-i` (Linux) or `-I` (macOS): Outputs MIME type and character encoding.
- `-L`: Follows symbolic links to inspect the target file.

**Real-world example:**

```bash
file mystery_artifact
# Output: mystery_artifact: ELF 64-bit LSB executable, x86-64
```

### `which`, `whereis`, and `type` (Locate Commands)

**What they do:** Help you find where a command lives or how your shell interprets it.

- `which command`: Searches your `$PATH` and prints the full path of the executable that would run.
- `whereis command`: Searches standard binary, source, and manual page locations (Linux).
- `type command`: Built into the shell; tells you whether a name is a shell builtin, alias, function, or external binary. Most reliable for debugging why a command behaves unexpectedly.

**Real-world example:**

```bash
which node
whereis python3
type cd ls git
```

---

## 2. Reading, Filtering, and Editing Text

### `cat` (Concatenate and Print Files)

**What it does:** Reads one or more files and prints their entire contents to standard output. Best for short files; use `less` for large files.

**Syntax and useful flags:**

```bash
cat [flags] [file...]
```

- `-n`: Numbers all output lines.
- `-A`: Shows non-printing characters, tabs (`^I`), and line endings (`$`).

**Real-world example:**

```bash
cat -n .env.example
```

### `less` (Interactive File Pager)

**What it does:** Opens a file one screen at a time so you can scroll forward and backward without loading the entire file into memory.

**Syntax and useful navigation keys:**

```bash
less [flags] file_path
```

- `-N`: Shows line numbers.
- `-S`: Disables line wrapping (scroll horizontally with arrow keys).
- Inside `less`: `Space` (next page), `b` (previous page), `/pattern` (search forward), `n` (next match), `g` (top), `G` (bottom), `q` (quit).

**Real-world example:**

```bash
less -NS /var/log/syslog
```

### `head` (Print First Lines)

**What it does:** Prints the beginning of a file or input stream (default is the first 10 lines).

**Syntax and useful flags:**

```bash
head [flags] [file]
```

- `-n N`: Prints the first `N` lines.
- `-c N`: Prints the first `N` bytes.

**Real-world example:**

```bash
head -n 20 data.csv
```

### `tail` (Print Last Lines and Follow Logs)

**What it does:** Prints the end of a file (default is the last 10 lines). Essential for watching live server logs.

**Syntax and useful flags:**

```bash
tail [flags] [file]
```

- `-n N`: Prints the last `N` lines.
- `-f`: Follow mode; keeps the terminal open and prints new lines in real time as they are appended to the file. Press `Ctrl+C` to stop.
- `-F`: Follow by name; continues following even if the log file is rotated/recreated.

**Real-world example:**

```bash
tail -n 50 -f /var/log/nginx/error.log
```

### `wc` (Word, Line, and Byte Count)

**What it does:** Counts lines, words, and bytes (or characters) in files or piped input.

**Syntax and useful flags:**

```bash
wc [flags] [file]
```

- `-l`: Counts lines only.
- `-w`: Counts words only.
- `-c`: Counts bytes only.

**Real-world example:**

```bash
wc -l src/**/*.ts
```

### `sort` (Sort Lines of Text)

**What it does:** Sorts lines alphabetically or numerically.

**Syntax and useful flags:**

```bash
sort [flags] [file]
```

- `-n`: Numeric sort (so `2` comes before `10`).
- `-h`: Human-numeric sort (understands `2K`, `1G`).
- `-r`: Reverse order.
- `-u`: Removes duplicate lines while sorting.
- `-k N`: Sorts by column `N` (e.g., `-k 2`).
- `-t ","`: Uses `,` as the column delimiter instead of whitespace.

**Real-world example:**

```bash
sort -t "," -k 3 -nr sales.csv
```

### `uniq` (Filter Adjacent Duplicate Lines)

**What it does:** Collapses or counts consecutive identical lines. Because it only checks adjacent lines, you almost always pipe `sort` into `uniq`.

**Syntax and useful flags:**

```bash
uniq [flags] [file]
```

- `-c`: Prefixes each line with the number of occurrences.
- `-d`: Prints only lines that appear more than once.
- `-u`: Prints only lines that appear exactly once.

**Real-world example:**

```bash
sort access.log | uniq -c | sort -nr | head -n 10
```

### `cut` (Extract Columns from Lines)

**What it does:** Slices out specific character ranges or delimiter-separated fields from each line.

**Syntax and useful flags:**

```bash
cut [flags] [file]
```

- `-d "char"`: Sets the field delimiter (default is Tab).
- `-f list`: Selects field numbers (e.g., `-f 1,3` or `-f 1-3`).
- `-c list`: Selects character positions (e.g., `-c 1-10`).

**Real-world example:**

```bash
cut -d ":" -f 1,7 /etc/passwd
```

### `tr` (Translate or Delete Characters)

**What it does:** Replaces or deletes individual characters from standard input. Note: `tr` does not accept a filename argument; use `< file` or a pipe.

**Syntax and useful flags:**

```bash
tr [flags] set1 [set2]
```

- `-d`: Deletes characters in `set1`.
- `-s`: Squeezes repeated characters in `set1` into a single character.

**Real-world example:**

```bash
echo "Hello   World" | tr -s " " | tr "[:upper:]" "[:lower:]"
# Output: hello world
```

### `sed` (Stream Editor)

**What it does:** Performs automated text transformations (search-and-replace, line deletion, line extraction) on a stream or file without opening an editor.

> **SAFETY WARNING:** Using `sed -i` edits files in place. On macOS (BSD `sed`), `-i` requires a backup extension argument (e.g., `sed -i '' 's/a/b/g' file`), whereas GNU `sed` on Linux uses `sed -i 's/a/b/g' file`. Always test without `-i` first.

**Syntax and useful flags:**

```bash
sed [flags] 'script' [file]
```

- `'s/old/new/g'`: Substitutes all occurrences of `old` with `new` on every line (`g` = global).
- `-n` with `p`: Suppresses automatic printing and prints only matching lines (e.g., `sed -n '10,20p' file`).
- `-E`: Enables extended regular expressions.
- `-i`: Edits the file in place.

**Real-world example:**

```bash
sed 's/http:/https:/g' urls.txt > urls_secure.txt
```

### `awk` (Pattern Scanning and Column Processing)

**What it does:** Processes structured text line by line, automatically splitting each line into fields (`$1`, `$2`, ..., `$NF` for the last field, `$0` for the whole line).

**Syntax and useful flags:**

```bash
awk [flags] 'pattern { action }' [file]
```

- `-F "char"`: Sets the field separator (default is whitespace).
- `NR`: Built-in variable for the current line number.
- `NF`: Built-in variable for the number of fields in the current line.

**Real-world example:**

```bash
awk -F "," '$3 > 100 { print $1, $3 }' orders.csv
```

### `grep` (Search Text Patterns)

**What it does:** Searches files or piped input for lines matching a text string or regular expression.

**Syntax and useful flags:**

```bash
grep [flags] "pattern" [file_or_dir]
```

- `-i`: Case-insensitive search.
- `-r` or `-R`: Recursively searches directories.
- `-n`: Prints line numbers.
- `-v`: Inverts match (prints lines that do NOT match).
- `-E`: Extended regular expressions (supports `|`, `+`, `?`).
- `-l`: Prints only the filenames that contain a match.
- `-C N`: Prints `N` lines of context before and after each match.

**Real-world example:**

```bash
grep -rnE "TODO|FIXME" src/
```

### `diff` (Compare Files Line by Line)

**What it does:** Compares two files or directories and shows the exact lines that differ.

**Syntax and useful flags:**

```bash
diff [flags] file1 file2
```

- `-u`: Unified format (the standard patch format with `+` and `-` lines).
- `-r`: Recursively compares directories.
- `-i`: Ignores case differences.

**Real-world example:**

```bash
diff -u config.prod.yml config.staging.yml
```

### `echo` and `printf` (Print Text)

**What they do:** Print text or variable values to the terminal.

- `echo`: Simple printing with an automatic newline at the end. Flag `-n` omits the trailing newline; `-e` interprets backslash escapes like `\n` and `\t`.
- `printf`: Formatted printing (like C's `printf`). Does NOT add a newline automatically unless you include `\n`, making it consistent across Linux and macOS scripts.

**Real-world example:**

```bash
echo "User: $USER"
printf "Name: %-12s Port: %d\n" "api-server" 8080
```

### `tee` (Split Output to Screen and File)

**What it does:** Reads standard input and writes it simultaneously to the terminal (stdout) AND to one or more files.

**Syntax and useful flags:**

```bash
command | tee [flags] file_path
```

- `-a`: Appends to the file instead of overwriting it.

**Real-world example:**

```bash
npm run build 2>&1 | tee -a build.log
```

---

## 3. Permissions, Ownership, and Users

### `chmod` (Change File Permissions)

**What it does:** Controls who can read (`r` = 4), write (`w` = 2), or execute (`x` = 1) a file or directory, across three groups: Owner (`u`), Group (`g`), and Others (`o`).

**Numeric (octal) mode:** Add the numbers for each group:
- `7` = `4+2+1` (`rwx`: read, write, execute)
- `6` = `4+2` (`rw-`: read, write)
- `5` = `4+1` (`r-x`: read, execute)
- `4` = `4` (`r--`: read only)
- `0` = `---` (no access)

Common presets:
- `755`: Owner can do anything; group and others can read and execute (standard for scripts and directories).
- `644`: Owner can read/write; group and others can read only (standard for normal files).
- `600`: Owner can read/write; nobody else has any access (required for SSH private keys).

**Symbolic mode:**
- `chmod +x script.sh`: Adds execute permission for all users.
- `chmod u+w,go-rwx secret.txt`: Grants write to owner, removes all access for group and others.

**Syntax and useful flags:**

```bash
chmod [flags] mode file_or_dir
```

- `-R`: Applies permissions recursively to a directory and its contents.

**Real-world example:**

```bash
chmod +x deploy.sh
chmod 600 ~/.ssh/id_ed25519
```

### `chown` (Change File Owner and Group)

**What it does:** Changes the user and/or group that owns a file or directory. Usually requires `sudo`.

**Syntax and useful flags:**

```bash
chown [flags] user[:group] target
```

- `-R`: Changes ownership recursively.

**Real-world example:**

```bash
sudo chown -R www-data:www-data /var/www/html
```

### `id` and `whoami` (User Identity)

**What they do:**
- `whoami`: Prints your current effective username.
- `id`: Prints your numeric user ID (`uid`), primary group ID (`gid`), and all secondary groups you belong to.

**Real-world example:**

```bash
whoami
id
```

### `sudo` and `su` (Run Commands as Another User)

**What they do:**
- `sudo command`: Runs a single command with elevated (usually `root`) privileges, using your own password and logging the action.
- `sudo -i`: Starts an interactive root login shell.
- `su - username`: Switches to another user account (requires that target user's password, or no password if you are already `root`).

> **SAFETY WARNING:** Running commands with `sudo` bypasses normal filesystem protections. Double-check every path and flag before pressing Enter.

**Real-world example:**

```bash
sudo apt update
sudo -u postgres psql
```

### `umask` (Default Permission Mask)

**What it does:** Sets which permission bits are masked out (removed) when new files or directories are created. For example, a `umask` of `022` means new directories get `777 - 022 = 755` and new files get `666 - 022 = 644`.

**Real-world example:**

```bash
umask
# Output: 0022
umask 027   # New files will not be readable by "others"
```

---

## 4. Processes, Jobs, and System Inspection

### `ps` (Process Status)

**What it does:** Shows a snapshot of currently running processes.

**Syntax and useful flags:**

```bash
ps [flags]
```

- `ps aux`: BSD-style flags showing all processes from all users (`a`, `x`) with user and CPU/memory details (`u`).
- `ps -ef`: POSIX-style flags showing full-format listing of all processes.

**Real-world example:**

```bash
ps aux | grep node
```

### `top` (Live Process Monitor)

**What it does:** Displays a continuously updating dashboard of CPU usage, memory usage, and running processes.

**Useful interactive keys inside `top`:**
- `q`: Quit.
- `M`: Sort by memory usage.
- `P`: Sort by CPU usage.
- `k`: Kill a process by entering its PID.

**Real-world example:**

```bash
top
```

### `kill` and `pkill` (Terminate Processes)

**What they do:** Send signals to running processes (by default `SIGTERM` / `15`, which asks the process to shut down cleanly).
- `kill`: Targets a process by its numeric Process ID (PID).
- `pkill`: Targets processes by name pattern.

> **SAFETY WARNING:** `kill -9` (`SIGKILL`) forces an immediate, unclean termination. The process cannot save files or clean up temporary locks. Always try standard `kill PID` first, and only use `-9` if the process is completely frozen.

**Syntax and useful flags:**

```bash
kill [-signal] PID
pkill [-signal] [-f] pattern
```

- `-9` (`SIGKILL`): Force kill immediately.
- `-15` (`SIGTERM`): Graceful termination (default).
- `pkill -f`: Matches against the full command line, not just the process name.

**Real-world example:**

```bash
kill 4821
kill -9 4821
pkill -f "vite --port 5173"
```

### `jobs`, `bg`, `fg`, and `nohup` (Background Job Control)

**What they do:** Manage commands started from your current terminal session.
- Append `&` to a command to start it in the background immediately.
- Press `Ctrl+Z` to pause (suspend) a running foreground command.
- `jobs`: Lists all background/suspended jobs in the current shell with their job numbers (`[1]`, `[2]`).
- `bg %1`: Resumes suspended job `1` in the background.
- `fg %1`: Brings job `1` back to the foreground.
- `nohup command &`: Starts a command immune to terminal hangups (`SIGHUP`) so it keeps running even if you close your SSH session, writing output to `nohup.out`.

**Real-world example:**

```bash
nohup python3 train.py > train.log 2>&1 &
jobs
fg %1
```

### `df -h` (Disk Free Space)

**What it does:** Reports available and used disk space on mounted filesystems.

**Syntax and useful flags:**

```bash
df [flags]
```

- `-h`: Human-readable units (`G`, `M`, `K`).
- `-T`: Shows filesystem type (`ext4`, `apfs`, `tmpfs`).

**Real-world example:**

```bash
df -h
```

### `du -sh` (Disk Usage of Folders)

**What it does:** Calculates how much disk space a specific file or directory consumes.

**Syntax and useful flags:**

```bash
du [flags] [path]
```

- `-s`: Summary only (total for each argument, instead of listing every subfolder).
- `-h`: Human-readable sizes.
- `-d 1` (Linux/macOS): Shows totals for 1 level of subdirectories.

**Real-world example:**

```bash
du -sh *
du -hd 1 .
```

### `free -h` (Memory and Swap Usage)

**What it does:** Displays total, used, free, and cached RAM and swap space on Linux. (On macOS, use `vm_stat` or `top`.)

**Real-world example:**

```bash
free -h
```

### `uname -a` and `uptime` (System Information)

**What they do:**
- `uname -a`: Prints kernel name, hostname, kernel release, architecture (`x86_64`, `arm64`), and OS.
- `uptime`: Shows how long the system has been running, logged-in user count, and 1-, 5-, and 15-minute CPU load averages.

**Real-world example:**

```bash
uname -a
uptime
```

### `env`, `export`, `source`, `alias`, and `history` (Shell Environment)

**What they do:**
- `env`: Prints all exported environment variables, or runs a command with a modified environment (`env NODE_ENV=production node app.js`).
- `export VAR=value`: Sets a variable and exports it so child processes launched from this shell can read it.
- `source file` (or `. file`): Executes a script in the *current* shell session rather than a subshell, so `export`s and `alias`es inside it take effect immediately (e.g., `source ~/.zshrc` or `source .venv/bin/activate`).
- `alias name='command'`: Creates a command shortcut for the current session. Put aliases in `~/.bashrc` or `~/.zshrc` to keep them permanent.
- `history`: Displays your previously executed commands. Use `!N` to re-run command number `N`, or `Ctrl+R` to search history interactively.

**Real-world example:**

```bash
export PATH="$HOME/.local/bin:$PATH"
alias gs='git status'
source ~/.zshrc
history | tail -n 20
```

---

## 5. Networking, Remote Access, and Archives

### `curl` (Transfer Data from URLs)

**What it does:** Makes HTTP/HTTPS requests from the terminal to test APIs, download files, or inspect headers.

**Syntax and useful flags:**

```bash
curl [flags] URL
```

- `-X POST`: Specifies the HTTP method (`GET`, `POST`, `PUT`, `DELETE`).
- `-H "Header: Value"`: Adds an HTTP request header.
- `-d '{"key":"val"}'`: Sends request body data (implies `POST` if `-X` is omitted).
- `-i`: Includes HTTP response headers in the output.
- `-I`: Fetches headers only (`HEAD` request).
- `-L`: Follows HTTP redirects (`301`/`302`).
- `-o filename`: Saves output to a specific file (`-O` uses the remote filename).
- `-s`: Silent mode (hides progress bar).
- `-f`: Fails with a non-zero exit code on HTTP errors (4xx/5xx).

**Real-world example:**

```bash
curl -s -X POST https://api.example.com/v1/items \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer $API_TOKEN" \
  -d '{"name":"widget"}'
```

### `wget` (Non-Interactive File Downloader)

**What it does:** Downloads files over HTTP, HTTPS, or FTP, with built-in support for resuming interrupted downloads and mirroring websites.

**Syntax and useful flags:**

```bash
wget [flags] URL
```

- `-O filename`: Saves to a custom filename.
- `-c`: Resumes a partially downloaded file.
- `-q`: Quiet mode.

**Real-world example:**

```bash
wget -c https://releases.ubuntu.com/24.04/ubuntu-24.04-live-server-amd64.iso
```

### `ping` (Test Network Reachability)

**What it does:** Sends ICMP Echo Request packets to a host to check if it is reachable and measure round-trip latency.

**Syntax and useful flags:**

```bash
ping [flags] host
```

- `-c N`: Stops after sending `N` packets (important on Linux/macOS where `ping` runs forever by default).

**Real-world example:**

```bash
ping -c 4 1.1.1.1
```

### `dig` and `nslookup` (DNS Lookup Tools)

**What they do:** Query DNS servers to translate domain names into IP addresses or inspect MX, TXT, and CNAME records.
- `dig`: Detailed DNS diagnostic tool preferred on Linux/macOS.
- `nslookup`: Cross-platform interactive/non-interactive DNS lookup tool.

**Real-world example:**

```bash
dig +short example.com A
dig example.com MX
nslookup example.com 8.8.8.8
```

### `ss` / `netstat` and `lsof -i` (Inspect Listening Ports and Connections)

**What they do:** Show which programs are listening on network ports or have active network connections.
- `ss` (Socket Statistics): Modern, fast replacement for `netstat` on Linux.
- `lsof -i`: Lists open network sockets and the exact process/PID using them (works on both Linux and macOS).

**Syntax and useful flags:**

```bash
ss -tulnp
lsof -i :PORT
```

- `ss` flags: `-t` (TCP), `-u` (UDP), `-l` (listening), `-n` (numeric ports, no DNS lookup), `-p` (show process).
- `lsof -i :3000`: Shows whatever process is using port 3000.

**Real-world example:**

```bash
sudo ss -tulnp
lsof -i :5432
```

### `ssh` (Secure Shell Remote Login)

**What it does:** Opens an encrypted terminal session on a remote machine or runs a single command remotely.

**Syntax and useful flags:**

```bash
ssh [flags] user@host [command]
```

- `-i path/to/key`: Specifies a private key file.
- `-p PORT`: Connects on a non-standard SSH port (default is 22).
- `-L local_port:target_host:target_port`: Creates an SSH local port-forwarding tunnel.

**Real-world example:**

```bash
ssh -i ~/.ssh/prod_key ubuntu@203.0.113.10
ssh -L 5432:localhost:5432 ubuntu@203.0.113.10
```

### `scp` (Secure Copy over SSH)

**What it does:** Copies files between your local machine and a remote server over SSH.

**Syntax and useful flags:**

```bash
scp [flags] source destination
```

- `-r`: Recursively copies directories.
- `-P PORT`: Specifies SSH port (note uppercase `-P`).
- `-i key`: Specifies SSH private key.

**Real-world example:**

```bash
scp -r ./build ubuntu@203.0.113.10:/var/www/app
```

### `rsync` (Fast Incremental File Sync)

**What it does:** Synchronizes files and directories locally or over SSH, transferring only the differences between source and destination.

> **SAFETY WARNING:** Using `rsync --delete` removes files in the destination that do not exist in the source. Always run with `--dry-run` (`-n`) first to preview what will be deleted.

**Syntax and useful flags:**

```bash
rsync [flags] source destination
```

- `-a`: Archive mode (recursive, preserves permissions, timestamps, symlinks).
- `-v`: Verbose.
- `-z`: Compresses data during transfer.
- `--progress`: Shows per-file transfer progress.
- `--delete`: Deletes extraneous files from destination.
- `-n` or `--dry-run`: Simulates the sync without changing any files.

**Real-world example:**

```bash
rsync -avz --progress --dry-run ./dist/ ubuntu@203.0.113.10:/var/www/site/
```

### `tar` (Tape Archive)

**What it does:** Bundles multiple files and directories into a single `.tar` archive, optionally compressing them with `gzip` (`.tar.gz` or `.tgz`).

**Syntax and classic flag combinations:**
- Create compressed archive (`-czvf`): `-c` (create), `-z` (gzip), `-v` (verbose), `-f` (filename).
- Extract compressed archive (`-xzvf`): `-x` (extract), `-z` (gzip), `-v` (verbose), `-f` (filename).
- List contents without extracting (`-tvf`): `-t` (list).
- `-C dir`: Extracts into a specific target directory.

**Real-world example:**

```bash
tar -czvf backup-2026.tar.gz src/ docs/
tar -xzvf backup-2026.tar.gz -C /tmp/restore/
```

### `zip`, `unzip`, and `gzip` (Compression Utilities)

**What they do:**
- `zip` / `unzip`: Create and extract cross-platform `.zip` archives.
- `gzip` / `gunzip`: Compress or decompress a single file (replaces `file.log` with `file.log.gz`).

**Syntax and useful flags:**

```bash
zip -r archive.zip folder/
unzip archive.zip -d target_dir/
gzip file.log
gunzip file.log.gz
```

- `zip -r`: Recursive (required for folders).
- `unzip -l`: Lists archive contents without extracting.
- `gzip -k`: Keeps the original uncompressed file alongside the `.gz` file.

---

## 6. Redirection, Pipes, and Command Chaining

Every command has three standard streams:
- `0` (`stdin`): Standard input (keyboard by default).
- `1` (`stdout`): Standard output (normal output on screen).
- `2` (`stderr`): Standard error (error messages on screen).

### Operators Explained

| Operator | Name | What It Does | Example |
| :--- | :--- | :--- | :--- |
| `\|` | Pipe | Sends `stdout` of the left command into `stdin` of the right command. | `ps aux \| grep nginx` |
| `>` | Redirect (Overwrite) | Writes `stdout` to a file, replacing its existing contents. | `ls -la > files.txt` |
| `>>` | Redirect (Append) | Appends `stdout` to the end of a file without erasing it. | `date >> run.log` |
| `2>` | Redirect Error | Redirects `stderr` (stream 2) to a file. | `find / -name foo 2> errors.txt` |
| `2>&1` | Merge Error into Output | Redirects `stderr` (`2`) to wherever `stdout` (`1`) is currently going. Must come *after* `> file`. | `npm test > test.log 2>&1` |
| `&>` | Redirect Both (Bash/Zsh) | Shorthand to send both `stdout` and `stderr` to a file. | `make &> build.log` |
| `&&` | Logical AND | Runs the right command ONLY IF the left command succeeded (exit code `0`). | `npm run build && npm test` |
| `\|\|` | Logical OR | Runs the right command ONLY IF the left command failed (non-zero exit code). | `mkdir dist \|\| echo "Already exists"` |
| `;` | Sequential Separator | Runs the left command, then runs the right command regardless of success or failure. | `cd /tmp; ls` |

**Real-world combined example:**

```bash
# Run tests, save both stdout and stderr to a log, and only deploy if tests pass
pytest > test-results.log 2>&1 && ./deploy.sh || echo "Tests failed; check test-results.log"
```
