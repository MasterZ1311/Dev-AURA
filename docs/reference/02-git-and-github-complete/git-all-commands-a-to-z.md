# Git Complete Command Reference (A to Z)

This manual is an exhaustive, plain-English reference for every essential and advanced Git command. It explains what each command does, its syntax and most useful flags, real-world examples, and explicit safety warnings for commands that rewrite history or discard uncommitted work.

## Table of Contents

- [1. Setup and Configuration](#1-setup-and-configuration)
- [2. The Daily Snapshot Loop](#2-the-daily-snapshot-loop)
- [3. Branching and Switching](#3-branching-and-switching)
- [4. Merging, Rebasing, and Cherry-Picking](#4-merging-rebasing-and-cherry-picking)
- [5. Remotes and Syncing](#5-remotes-and-syncing)
- [6. History and Inspection](#6-history-and-inspection)
- [7. Undo, Recovery, and Stashing](#7-undo-recovery-and-stashing)
- [8. Debugging, Tagging, and Advanced Commands](#8-debugging-tagging-and-advanced-commands)

---

## 1. Setup and Configuration

### `git config`

**What it does:** Reads or writes Git configuration options at three levels: `--system` (machine-wide), `--global` (your user account, `~/.gitconfig`), or `--local` (current repo only, `.git/config`).

**Syntax and useful flags:**

```bash
git config [--global | --local] key [value]
```

- `--global`: Applies the setting to all repositories for your user.
- `--list` (`-l`): Prints all active configuration values and where they are defined (`--show-origin`).
- `alias.<name>`: Creates custom Git command shortcuts.

**Real-world examples:**

```bash
git config --global user.name "Alex Rivera"
git config --global user.email "alex@example.com"
git config --global init.defaultBranch main
git config --global alias.st "status -sb"
git config --global alias.lg "log --oneline --graph --decorate --all"
git config --list --show-origin
```

### `git init`

**What it does:** Turns the current directory (or a new directory) into a Git repository by creating a hidden `.git/` folder.

**Syntax and useful flags:**

```bash
git init [flags] [directory]
```

- `-b main`: Sets the initial branch name to `main`.

**Real-world example:**

```bash
mkdir aura-demo && cd aura-demo
git init -b main
```

### `git clone`

**What it does:** Downloads a complete copy of a remote Git repository, including its commit history and branches, and sets up `origin` automatically.

**Syntax and useful flags:**

```bash
git clone [flags] <url> [target_directory]
```

- `--depth N`: Shallow clone; downloads only the last `N` commits (much faster for huge repos or CI).
- `--branch <name>` (`-b`): Clones and checks out a specific branch or tag instead of the default branch.
- `--recurse-submodules`: Also initializes and clones any Git submodules.

**Real-world example:**

```bash
git clone --depth 1 --branch main https://github.com/org/repo.git
```

---

## 2. The Daily Snapshot Loop

Git tracks changes across three areas:
1. **Working Tree:** Your actual files on disk.
2. **Staging Area (Index):** Changes marked to go into the next commit.
3. **Repository (`.git`):** Committed snapshots.

### `git status`

**What it does:** Shows which branch you are on, which files are staged, which are modified but unstaged, and which are untracked.

**Syntax and useful flags:**

```bash
git status [flags]
```

- `-s` or `--short`: Compact one-line-per-file output (`M` modified, `A` added, `??` untracked).
- `-b`: Shows current branch and ahead/behind tracking counts.

**Real-world example:**

```bash
git status -sb
```

### `git add`

**What it does:** Copies changes from your working tree into the staging area so they will be included in the next commit.

**Syntax and useful flags:**

```bash
git add [flags] <pathspec>
```

- `git add -A` (or `git add .`): Stages all changes—new, modified, and deleted files. (`-A` stages across the whole repo regardless of current subdirectory.)
- `git add -p`: Interactive patch mode; walks through each changed hunk one by one and asks whether to stage it (`y` yes, `n` no, `s` split into smaller hunks). Ideal for keeping commits clean and focused.
- `git add -u`: Stages modifications and deletions of already-tracked files, ignoring untracked files.

**Real-world example:**

```bash
git add src/auth.ts
git add -p
git add -A
```

### `git diff`

**What it does:** Shows line-by-line differences between states.

**Syntax and useful flags:**

```bash
git diff [flags] [commit_or_branch]
```

- `git diff`: Unstaged changes (Working Tree vs. Staging Area).
- `git diff --staged` (or `--cached`): Staged changes (Staging Area vs. last commit `HEAD`).
- `git diff --stat`: Summary showing changed filenames and insertion/deletion counts only.
- `git diff branch1..branch2`: Shows differences between two branches.
- `git diff --name-only`: Lists only the filenames that changed.

**Real-world example:**

```bash
git diff --staged
git diff --stat main..feature/login
```

### `git commit`

**What it does:** Permanently records the staged snapshot in the repository history with an author, timestamp, and message.

**Syntax and useful flags:**

```bash
git commit [flags]
```

- `-m "message"`: Supplies the commit message inline instead of opening an editor.
- `-am "message"`: Stages all modified/deleted *tracked* files and commits in one step (does NOT stage brand-new untracked files).
- `--amend`: Replaces the most recent commit with a new commit containing the current staging area and/or a new message.
- `--no-edit`: Used with `--amend` to keep the existing commit message unchanged.
- `-S`: Cryptographically signs the commit with your GPG or SSH key.

> **SAFETY WARNING:** Never run `git commit --amend` on commits that have already been pushed to a shared branch, because it changes the commit hash and rewrites history.

**Real-world examples:**

```bash
git commit -m "feat(auth): add JWT refresh token rotation"
git commit --amend --no-edit
git commit -S -m "chore: sign release manifest"
```

### `git restore`

**What it does:** Modern, safer command (introduced in Git 2.23) for discarding working tree changes or unstaging files.

> **SAFETY WARNING:** Running `git restore <file>` without `--staged` permanently discards your uncommitted edits in that file.

**Syntax and useful flags:**

```bash
git restore [flags] <file>
```

- `--staged <file>`: Unstages a file (moves it out of the staging area back to modified in the working tree, keeping your edits).
- `--source=<commit> <file>`: Restores a file to how it looked at a specific commit.

**Real-world examples:**

```bash
git restore --staged secrets.env   # Unstage without losing edits
git restore src/broken.ts          # Discard local edits to src/broken.ts
```

### `git rm` and `git mv`

**What they do:**
- `git rm <file>`: Deletes a file from disk AND stages the deletion. Use `git rm --cached <file>` to stop Git from tracking a file (e.g., an accidentally committed `.env`) while keeping the file on your disk.
- `git mv <old> <new>`: Renames or moves a tracked file and stages the rename in one step.

**Real-world examples:**

```bash
git rm --cached .env
git mv old-name.ts new-name.ts
```

---

## 3. Branching and Switching

### `git branch`

**What it does:** Lists, creates, renames, or deletes branches.

**Syntax and useful flags:**

```bash
git branch [flags] [branch_name]
```

- `(no flags)`: Lists local branches; `*` marks the current branch.
- `-a`: Lists both local and remote-tracking branches.
- `-d <name>`: Safely deletes a branch (refuses if it has unmerged commits).
- `-D <name>`: Force-deletes a branch even if unmerged.
- `-m <old> <new>`: Renames a branch (or `git branch -m <new>` for the current branch).

> **SAFETY WARNING:** `git branch -D` deletes a branch pointer without checking if its commits are merged. If deleted by mistake, use `git reflog` to recover the commit hash.

**Real-world examples:**

```bash
git branch -a
git branch -m master main
git branch -d feature/completed
```

### `git switch`

**What it does:** Modern, clear command (Git 2.23+) dedicated solely to switching between branches and creating new ones.

**Syntax and useful flags:**

```bash
git switch [flags] <branch>
```

- `-c <new_branch>`: Creates a new branch and switches to it immediately.
- `-`: Switches back to the previous branch you were on.

**Real-world examples:**

```bash
git switch main
git switch -c feat/user-profile
git switch -
```

### `git checkout`

**What it does:** Legacy multi-purpose command that switches branches, creates branches, or restores files. Prefer `git switch` for branches and `git restore` for files, though you will still see `git checkout` in older tutorials and scripts.

**Syntax and useful flags:**

```bash
git checkout [flags] <branch_or_commit>
```

- `-b <new_branch>`: Creates and switches to a new branch (equivalent to `git switch -c`).
- `-- <file>`: Discards local edits to `<file>` (equivalent to `git restore <file>`).

**Real-world examples:**

```bash
git checkout -b hotfix/typo
git checkout -- README.md
```

---

## 4. Merging, Rebasing, and Cherry-Picking

### `git merge`

**What it does:** Combines the history of another branch into your current branch.

**Syntax and useful flags:**

```bash
git merge [flags] <branch>
```

- `--no-ff`: Forces creation of a merge commit even when a fast-forward is possible, preserving the visual branch history.
- `--squash`: Combines all commits from `<branch>` into staged changes on your current branch without creating a merge commit yet (you run `git commit` afterward).
- `--abort`: Cancels an in-progress merge that has conflicts and restores the pre-merge state.

**Real-world examples:**

```bash
git switch main
git merge --no-ff feature/payments
git merge --abort
```

### `git rebase`

**What it does:** Moves or replays your current branch's commits on top of another base commit (like `main`), creating a clean, linear history.

> **SAFETY WARNING:** Rebasing rewrites commit hashes. Never rebase commits that have already been pushed to a shared branch where teammates are working.

**Syntax and useful flags:**

```bash
git rebase [flags] <upstream_branch>
```

- `-i <base>` (`--interactive`): Opens an editor to reorder, `squash` (combine), `fixup` (combine without keeping message), `reword` (edit message), or `drop` commits.
- `--onto <newbase> <oldbase> <branch>`: Transplants a range of commits onto a different base.
- `--continue`: Resumes a rebase after you resolve merge conflicts and `git add` the resolved files.
- `--abort`: Cancels the rebase and restores your branch to its exact state before rebasing.

**Real-world examples:**

```bash
# Replay your feature branch on top of latest main
git switch feature/api
git rebase main

# Clean up the last 3 commits interactively before opening a PR
git rebase -i HEAD~3
```

### `git cherry-pick`

**What it does:** Copies a single specific commit (by its hash) from anywhere in the repository and applies it as a new commit on your current branch.

**Syntax and useful flags:**

```bash
git cherry-pick [flags] <commit_hash>
```

- `-n` (`--no-commit`): Applies the changes to the working tree/staging area without committing yet.
- `--abort` / `--continue`: Handles conflicts during cherry-picking.

**Real-world example:**

```bash
git switch release/v2.1
git cherry-pick a1b2c3d
```

---

## 5. Remotes and Syncing

### `git remote`

**What it does:** Manages connections to remote repositories (like GitHub or GitLab).

**Syntax and subcommands:**

```bash
git remote -v                          # List remotes and their fetch/push URLs
git remote add <name> <url>            # Add a new remote (e.g., upstream)
git remote set-url <name> <new_url>    # Change URL (e.g., HTTPS to SSH)
git remote remove <name>               # Remove a remote
```

**Real-world example:**

```bash
git remote add upstream https://github.com/original-org/repo.git
git remote set-url origin git@github.com:myuser/repo.git
```

### `git fetch`

**What it does:** Downloads new commits, branches, and tags from a remote repository without modifying your local working files or current branch. Safe to run anytime.

**Syntax and useful flags:**

```bash
git fetch [flags] [remote]
```

- `--prune` (`-p`): Deletes local remote-tracking references (`origin/old-branch`) that no longer exist on the remote.
- `--all`: Fetches from all configured remotes.

**Real-world example:**

```bash
git fetch --all --prune
```

### `git pull`

**What it does:** Runs `git fetch` followed immediately by integrating the remote changes into your current local branch (via merge by default, or rebase with `--rebase`).

**Syntax and useful flags:**

```bash
git pull [flags] [remote] [branch]
```

- `--rebase` (`-r`): Replays your local commits on top of the fetched remote commits instead of creating a merge commit.
- `--ff-only`: Only pulls if it can fast-forward cleanly; fails if histories have diverged.

**Real-world example:**

```bash
git pull --rebase origin main
```

### `git push`

**What it does:** Uploads your local branch commits and tags to a remote repository.

**Syntax and useful flags:**

```bash
git push [flags] [remote] [branch]
```

- `-u` (`--set-upstream`): Links your local branch to the remote branch so future `git push` and `git pull` commands need no arguments.
- `--force-with-lease`: Force-pushes (needed after an interactive rebase), but **refuses** if someone else pushed new commits to the remote branch since your last fetch. Much safer than `--force`.
- `--tags`: Pushes all local tags to the remote.
- `--delete <branch>`: Deletes a branch on the remote server.

> **SAFETY WARNING:** Never use raw `git push --force` on `main` or shared team branches; it can overwrite teammates' commits. Always prefer `--force-with-lease` on your own feature branches.

**Real-world examples:**

```bash
git push -u origin feat/login
git push --force-with-lease
git push origin --delete feat/old-experiment
```

---

## 6. History and Inspection

### `git log`

**What it does:** Displays the commit history of the repository.

**Syntax and useful flags:**

```bash
git log [flags]
```

- `--oneline`: Condenses each commit to a single line (short hash + title).
- `--graph`: Draws an ASCII branch/merge graph on the left.
- `--all`: Shows commits across all branches, not just the current one.
- `-n N`: Limits output to the last `N` commits.
- `-p`: Shows the full diff patch for each commit.
- `-S "string"`: Pickaxe search; finds commits that added or removed `"string"` in code.
- `--show-signature`: Verifies and displays GPG/SSH commit signatures.

**Real-world examples:**

```bash
git log --oneline --graph --all -n 20
git log -S "API_SECRET" -p
```

### `git show`

**What it does:** Displays the metadata and full diff of a specific commit, tag, or object.

**Syntax and real-world example:**

```bash
git show a1b2c3d
git show v1.0.0
git show HEAD~1:package.json   # View a file as it existed 1 commit ago
```

### `git blame`

**What it does:** Annotates every line of a file with the commit hash, author, and timestamp of the last commit that modified that line.

**Syntax and useful flags:**

```bash
git blame [flags] <file>
```

- `-L start,end`: Blames only a specific line range (e.g., `-L 40,65`).
- `-w`: Ignores whitespace-only changes.

**Real-world example:**

```bash
git blame -L 10,35 src/server.ts
```

### `git shortlog`

**What it does:** Summarizes `git log` output grouped by author, useful for release notes and contributor counts.

**Syntax and useful flags:**

```bash
git shortlog -sn --no-merges
```

- `-s`: Shows commit count only.
- `-n`: Sorts by number of commits, highest first.

---

## 7. Undo, Recovery, and Stashing

### `git stash`

**What it does:** Temporarily shelves uncommitted changes (both staged and unstaged) so you have a clean working directory to switch branches or pull updates.

**Syntax and subcommands:**

```bash
git stash push -m "wip: auth form"   # Save changes with a descriptive label
git stash -u                         # Include untracked files too
git stash list                       # List all saved stashes (stash@{0}, stash@{1}...)
git stash pop                        # Re-apply top stash and remove it from the stash list
git stash apply stash@{1}            # Re-apply a specific stash but keep it in the list
git stash drop stash@{0}             # Delete a specific stash
git stash clear                      # Delete ALL stashes
```

### `git reset`

**What it does:** Moves the current branch pointer (`HEAD`) backward to a specified commit, optionally updating the staging area and working tree.

> **SAFETY WARNING:** `git reset --hard` permanently destroys all uncommitted changes in your working tree and staging area, and orphans any commits you reset past. Always check `git status` before running `--hard`. Never reset commits that are already pushed to a shared branch; use `git revert` instead.

**The three modes:**
- `--soft <commit>`: Moves `HEAD` back, but leaves all changes **staged** in the index.
- `--mixed <commit>` (default): Moves `HEAD` back and **unstages** changes, keeping them as edits in your working tree.
- `--hard <commit>`: Moves `HEAD` back and **deletes** all staged and working-tree changes since `<commit>`.

**Real-world examples:**

```bash
git reset --soft HEAD~1    # Undo last commit, keep changes staged
git reset HEAD~1           # Undo last commit, keep changes unstaged
git reset --hard HEAD      # Discard all uncommitted local changes
```

### `git revert`

**What it does:** Safely undoes a past commit by creating a **brand-new commit** that applies the exact inverse changes. Because it does not rewrite history, `git revert` is safe on `main` and shared branches.

**Syntax and useful flags:**

```bash
git revert [flags] <commit_hash>
```

- `--no-commit` (`-n`): Applies the inverse changes to the staging area without committing yet.
- `-m 1 <merge_commit>`: Reverts a merge commit (specifying parent `1` as the mainline).

**Real-world example:**

```bash
git revert a1b2c3d
```

### `git reflog` (How to Rescue Lost Commits)

**What it does:** Records every movement of `HEAD` and branch tips in your local repository—even after `git reset --hard`, an accidental `git branch -D`, or a bad `git rebase`. Entries stay in the reflog for at least 30–90 days by default.

**How to rescue lost work step by step:**

```bash
# 1. View the reflog to find the hash of your lost commit
git reflog

# Example output:
# d4e5f6a HEAD@{0}: reset: moving to HEAD~2
# 9a8b7c6 HEAD@{1}: commit: feat: completed payment webhook

# 2. Create a recovery branch at that commit hash (or reset back to it)
git branch rescue-work 9a8b7c6
git switch rescue-work
```

### `git clean`

**What it does:** Deletes untracked files and directories from your working tree.

> **SAFETY WARNING:** `git clean -fd` permanently deletes untracked files (which Git has never committed, so `reflog` cannot recover them). Always run `git clean -nd` (dry run) first.

**Syntax and useful flags:**

```bash
git clean [flags]
```

- `-n` (`--dry-run`): Shows what would be deleted without deleting anything.
- `-f`: Force deletion (required by Git).
- `-d`: Also removes untracked directories.
- `-x`: Also removes `.gitignore`d files (like `node_modules` or build artifacts).

**Real-world example:**

```bash
git clean -nd      # Preview first
git clean -fd      # Delete untracked files and folders
```

---

## 8. Debugging, Tagging, and Advanced Commands

### `git bisect`

**What it does:** Uses binary search to automatically pinpoint the exact commit that introduced a bug. Instead of checking 1,000 commits one by one, `git bisect` finds the culprit in ~10 steps.

**Step-by-step workflow:**

```bash
git bisect start
git bisect bad                 # Tell Git the current commit is broken
git bisect good v1.0.0         # Tell Git an older commit/tag was working

# Git checks out the midpoint commit. Test it, then run either:
git bisect good                # If this commit works
git bisect bad                 # If this commit is broken

# Repeat until Git prints: "<hash> is the first bad commit"
git bisect reset               # Exit bisect mode and return to your original branch
```

You can also automate it with a test script:

```bash
git bisect start HEAD v1.0.0
git bisect run npm test
git bisect reset
```

### `git tag`

**What it does:** Marks a specific commit with a human-readable version label (e.g., `v1.4.0`).

**Syntax and useful flags:**

```bash
git tag                        # List all tags
git tag -a v1.4.0 -m "Release 1.4.0"  # Create an annotated tag (recommended for releases)
git tag -d v1.4.0              # Delete a local tag
git push origin v1.4.0         # Push a specific tag to remote
git push origin --delete v1.4.0 # Delete a remote tag
```

### `git worktree`

**What it does:** Lets you check out multiple branches simultaneously into separate folders, all sharing the same `.git` database. Ideal for reviewing a PR or fixing an urgent bug without stashing your current work.

**Syntax and subcommands:**

```bash
git worktree add ../aura-hotfix hotfix/urgent   # Check out branch in a sibling folder
git worktree list                               # List all active worktrees
git worktree remove ../aura-hotfix              # Remove a worktree when finished
```

### `git submodule`

**What it does:** Embeds another Git repository inside a subdirectory of your repository, pinned to a specific commit.

**Essential commands:**

```bash
git submodule add https://github.com/org/lib.git vendor/lib
git submodule update --init --recursive   # Clone and check out submodules after cloning a repo
git submodule update --remote             # Pull latest commits for submodules
```

### `git archive`

**What it does:** Exports a clean `.zip` or `.tar.gz` snapshot of a commit or tag without the `.git` folder.

**Real-world example:**

```bash
git archive --format=zip --output=release-v1.0.zip v1.0.0
```

### `git gc` and `git fsck`

**What they do:** Repository maintenance and integrity verification.
- `git gc` (Garbage Collect): Compresses repository objects, packs loose files, and prunes unreachable objects past their grace period. (`git gc --prune=now` removes unreachable objects immediately—use with caution.)
- `git fsck` (File System Check): Verifies the integrity and connectivity of all objects in `.git/` to detect corruption.

**Real-world example:**

```bash
git fsck --full
git gc --auto
```
