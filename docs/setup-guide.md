# Setup guide

This guide covers everything in this repo. It explains what each part does, how to install it on a new Mac, how to start each tool, and every shortcut. Read it top to bottom once. After that, use [Quick reference](#14-quick-reference) as a cheat sheet.

Nothing here costs money. Every tool is free and open source, and each one is vetted in [vetting.md](vetting.md).

## Contents

1. [The idea](#1-the-idea)
2. [What is in the setup](#2-what-is-in-the-setup)
3. [How to read keys in this guide](#3-how-to-read-keys-in-this-guide)
4. [Install on a new Mac](#4-install-on-a-new-mac)
5. [Check that everything works](#5-check-that-everything-works)
6. [Your first day: a full walkthrough](#6-your-first-day-a-full-walkthrough)
7. [Ghostty (terminal app)](#7-ghostty-terminal-app)
8. [tmux (sessions, windows, panes)](#8-tmux-sessions-windows-panes)
9. [The shell: zsh, prompt, aliases](#9-the-shell-zsh-prompt-aliases)
10. [Finding things: fzf, zoxide, ripgrep, eza, bat](#10-finding-things-fzf-zoxide-ripgrep-eza-bat)
11. [Git: lazygit and delta](#11-git-lazygit-and-delta)
12. [APIs: posting and hurl](#12-apis-posting-and-hurl)
13. [Sublime Text](#13-sublime-text)
14. [Quick reference](#14-quick-reference)
15. [Keeping it updated](#15-keeping-it-updated)
16. [Troubleshooting](#16-troubleshooting)
17. [Undo the setup](#17-undo-the-setup)

---

## 1. The idea

![Code is written in Sublime, commands run in Ghostty with tmux](assets/setup-guide-illustrations/01-two-hands.png)

There is one rule: **write code in the editor and run commands in the terminal.**

- **Sublime Text** is for writing and reading code. Saving is always manual, with Cmd+S. Nothing saves or formats by itself.
- **Ghostty** is the terminal window. Inside it, **tmux** holds your shells, so they keep running when you close the window.
- Everything else is a small command-line tool you run inside tmux. They help you find files, read diffs, use git and call APIs.

There are no Electron apps. Nothing in the setup is allowed to control your Mac: no Accessibility permission and no automation scripts.

---

## 2. What is in the setup

### Apps and tools

| Tool | Version | What it is | How you start it |
|---|---|---|---|
| Sublime Text 4 | 4.x | Code editor, with language servers, formatters and git diffs | `subl` in a folder, or open the app |
| Ghostty | 1.3.1 | Fast native terminal app | Open **Ghostty** from Applications or Spotlight (Cmd+Space, type `ghostty`) |
| tmux | 3.8 | Keeps shells alive and splits one window into panes | `tmux new -A -s main` |
| zsh + oh-my-zsh + powerlevel10k | — | The shell, its plugins and the prompt | Starts by itself in every Ghostty tab |
| fzf | 0.74.5 | Fuzzy finder: history, files, folders | Ctrl+R, Ctrl+T, Option+C at the prompt |
| zoxide | 0.10.0 | Smarter `cd` that remembers folders | `cd <part of a name>` |
| ripgrep (`rg`) | 15.2.0 | Very fast code search | `rg <text>` |
| eza | 0.23.5 | Replacement for `ls` | `ls`, `ll`, `la` |
| bat | 0.26.1 | Replacement for `cat`, with colours and line numbers | `cat <file>` |
| lazygit | 0.66.2 | Full-screen git interface | `lg` |
| delta | 0.20.1 | Coloured, readable git diffs | Runs by itself for `git diff`, `git show`, `git log -p` |
| posting | 2.11.2 | API client in the terminal (like Postman) | `posting` |
| hurl | 8.0.1 | Runs HTTP requests written in plain-text files | `hurl file.hurl` |
| Node | 24.22.1 LTS | JavaScript runtime, used by language servers and Prettier | Through nvm. Default alias `24` |
| PHP | 8.5 | Laravel and Pint | Homebrew `php@8.5` |

### Files in this repo and where they are linked

| File in repo | Linked to (symlink) | What it controls |
|---|---|---|
| `User/*` | `~/Library/Application Support/Sublime Text/Packages/User/` | Sublime preferences, keys, package settings |
| `plugins/` | `~/Library/Application Support/Sublime Text/Packages/SublimeSetup` | Custom Sublime commands: terminal toggle, Ask Claude/Gemini, diffs, format |
| `projects/neo-crm.sublime-project` | `$NEO_CRM_DIR/neo-crm.sublime-project` (skipped if that folder does not exist) | Workspace with `neo` and `spectre` |
| `terminal/ghostty/config` | `~/.config/ghostty/config` | Ghostty font, theme, clipboard safety |
| `terminal/tmux.conf` | `~/.tmux.conf` | tmux prefix, splits, mouse, copy |
| `terminal/lazygit.yml` | `~/Library/Application Support/lazygit/config.yml` | Makes lazygit show diffs through delta |
| `terminal/zshrc.zsh` | sourced by the last line of `~/.zshrc` | fzf keys, zoxide, `ls`→eza, `cat`→bat, `lg` |

Because these are symlinks, editing the file in the repo changes the live setup straight away. **Do not move the clone after linking.** The links point to `$SETUP_DIR`. If you move it, update `SETUP_DIR` in `~/.zprofile` and run steps 7 and 9 again.

### Settings outside the repo

| Where | What |
|---|---|
| `~/.zshrc` | oh-my-zsh, plugins, PATH, nvm, your aliases and functions, and the line that loads `terminal/zshrc.zsh` |
| `~/.zprofile` | `SETUP_DIR`, `NEO_CRM_DIR`, `GEMINI_AUTHUSER`. Machine-specific, kept out of git on purpose |
| `~/.p10k.zsh` | The powerlevel10k prompt look |
| `~/.gitconfig` (global git config) | delta as pager, zdiff3 conflicts, keychain credentials |
| `~/.local/bin/subl` | Small wrapper so a bare `subl` opens the current folder |

### Security choices that are on by default

| Setting | Effect |
|---|---|
| Ghostty `clipboard-read = ask` | A program must ask before it can read your clipboard |
| Ghostty `clipboard-paste-protection = true` | Ghostty warns before pasting text that would run commands, such as text with a newline |
| tmux `allow-passthrough off` | Programs inside tmux cannot send raw escape codes to Ghostty |
| fzf without `--listen` | fzf never opens a network port |
| git `credential.helper osxkeychain` | Git passwords and tokens live in the macOS Keychain, never in a plain file |
| Sublime saves manually | Nothing writes to disk unless you press Cmd+S |

---

## 3. How to read keys in this guide

- **Ctrl** is Control ⌃. **Cmd** is Command ⌘. **Option** is Option ⌥. **Shift** is ⇧.
- `Ctrl+R` means: hold Control, press R, let go of both.
- **`Ctrl+A` then `d`** is a tmux shortcut in two steps. Hold Control and press A. **Let go of both.** Then press `d` on its own. This guide writes it as **Prefix d**.
- Letter case matters in lazygit, posting and tmux. `c` and `C` (Shift+C) do different things.
- Function keys (F1–F12) are not used anywhere.

---

## 4. Install on a new Mac

Do the steps in order. Each step says what to run and what you should see afterwards. Run commands in **Terminal.app** until Ghostty is installed (step 3), and in Ghostty after that.

### Step 1: Command-line developer tools

```bash
xcode-select --install
```

A window pops up. Click **Install** and wait for it to finish. If it says the tools are already installed, go on to step 2.

### Step 2: Homebrew

Go to <https://brew.sh>, copy the one install command shown on that page, and run it. When it finishes, it prints two `Next steps` lines that add `brew` to your PATH. Run both of them. Check it worked:

```bash
brew --version        # prints: Homebrew 4.x or newer
```

### Step 3: Install every app and tool

```bash
brew install git gh jq tmux fzf ripgrep bat zoxide eza lazygit git-delta hurl posting php@8.5
brew install --cask ghostty sublime-text font-fira-code
```

From here on, close Terminal.app and use **Ghostty** (Cmd+Space, type `ghostty`, press Enter). The first time it opens, macOS asks whether to open an app downloaded from the internet. Click **Open**.

### Step 4: oh-my-zsh, the prompt, and the two plugins

1. Install oh-my-zsh with the command at <https://ohmyz.sh/#install>.
2. Install the prompt theme and the two plugins:

   ```bash
   C=${ZSH_CUSTOM:-$HOME/.oh-my-zsh/custom}
   git clone --depth=1 https://github.com/romkatv/powerlevel10k.git "$C/themes/powerlevel10k"
   git clone https://github.com/zsh-users/zsh-autosuggestions "$C/plugins/zsh-autosuggestions"
   git clone https://github.com/zsh-users/zsh-syntax-highlighting "$C/plugins/zsh-syntax-highlighting"
   ```

3. Open `~/.zshrc` in Sublime and set these two lines:

   ```bash
   ZSH_THEME="powerlevel10k/powerlevel10k"
   plugins=(git zsh-autosuggestions zsh-syntax-highlighting)
   ```

4. Open a new Ghostty tab with Cmd+T. The powerlevel10k wizard starts. Answer its questions; it writes `~/.p10k.zsh`. On this Mac that file already exists, so copy it over and the wizard won't start.

### Step 5: Node (with nvm) and PHP

1. Install nvm with the command in the official README: <https://github.com/nvm-sh/nvm#installing-and-updating>.
2. Install Node 24 LTS and make it the default:

   ```bash
   nvm install 24
   nvm alias default 24
   node -v               # prints v24.22.1 or a newer 24.x
   ```

3. In `~/.zshrc`, put PHP 8.5 first in PATH:

   ```bash
   export PATH="/opt/homebrew/opt/php@8.5/bin:$PATH"
   export PATH="/opt/homebrew/opt/php@8.5/sbin:$PATH"
   ```

Optional: nvm's installer adds a loader to `~/.zshrc` that takes about 0.37 s per new shell. This faster version takes about 0.10 s. Put it in place of the installer's lines:

```bash
export NVM_DIR="$HOME/.nvm"
# --no-use + default bin on PATH: ~40ms instead of ~200ms for a full `nvm use`
[ -s "$NVM_DIR/nvm.sh" ] && \. "$NVM_DIR/nvm.sh" --no-use
_nvm_default=($NVM_DIR/versions/node/v${$(<$NVM_DIR/alias/default 2>/dev/null)#v}(|.*)(N/nOn[1]))
if (( $#_nvm_default )); then export PATH="$_nvm_default/bin:$PATH"; else nvm use default --silent >/dev/null 2>&1; fi
unset _nvm_default
[ -s "$NVM_DIR/bash_completion" ] && \. "$NVM_DIR/bash_completion"
```

### Step 6: Get this repo

Pick where the clone lives and where your neo-crm folder is (the folder that holds `neo` and `spectre`; skip it if you do not have one). Add both to `~/.zprofile` in your editor, using your own paths:

```bash
export SETUP_DIR="$HOME/project/mac-dev-setup"
export NEO_CRM_DIR="$HOME/project/neo-crm"
```

Open a new Ghostty window so they load, then clone:

```bash
mkdir -p "$(dirname "$SETUP_DIR")"
git clone https://github.com/mjamaldub/mac-dev-setup.git "$SETUP_DIR"
```

Every command below uses `$SETUP_DIR` and `$NEO_CRM_DIR`, so nothing else needs editing.

### Step 7: Link the terminal configs

This block moves any real config file that is already in the way to `<name>.bak-<time>`, so nothing is lost, and then creates the links:

```bash
LG="$HOME/Library/Application Support/lazygit"
mkdir -p ~/.config/ghostty "$LG"
link() { [ -e "$2" ] && [ ! -L "$2" ] && mv "$2" "$2.bak-$(date +%Y%m%d%H%M%S)"; ln -sfn "$1" "$2"; }
link "$SETUP_DIR/terminal/ghostty/config" ~/.config/ghostty/config
link "$SETUP_DIR/terminal/tmux.conf"      ~/.tmux.conf
link "$SETUP_DIR/terminal/lazygit.yml"    "$LG/config.yml"
```

Then add these two lines to the **very end** of `~/.zshrc`. They must be last, because zoxide has to load after everything else:

```bash
# Terminal stack (mac-dev-setup repo)
[[ -r $SETUP_DIR/terminal/zshrc.zsh ]] && source $SETUP_DIR/terminal/zshrc.zsh
```

### Step 8: Git settings

```bash
git config --global user.name  "Your Name"
git config --global user.email "you@example.com"
git config --global core.pager delta
git config --global interactive.diffFilter "delta --color-only"
git config --global delta.navigate true
git config --global delta.syntax-theme "Monokai Extended"
git config --global merge.conflictStyle zdiff3
git config --global credential.helper osxkeychain
gh auth login            # choose GitHub.com → HTTPS → log in with a web browser
gh auth setup-git        # lets git use gh for github.com
```

Never keep tokens in `~/.git-credentials`. The Keychain and `gh` handle them.

### Step 9: Sublime Text

1. Open Sublime Text once and close it. This creates its settings folder.
2. Install Package Control. In Sublime, press Cmd+Shift+P, type `Install Package Control` and press Enter.
3. Link the repo into Sublime:

   ```bash
   bash "$SETUP_DIR/scripts/install.sh"
   ```

   It first copies your current Sublime `User` folder to `~/sublime-user-backup-<time>`, then creates the links. It links the workspace file into `$NEO_CRM_DIR`, or prints `skip: ... not found` if that folder does not exist. It prints `installed from ... into ...`.

4. Restart Sublime. Package Control installs the 26 packages listed in `User/Package Control.sublime-settings` by itself. The status bar shows progress. Wait until it stops, then restart Sublime once more.

5. Create the `subl` command. It opens the current folder, or its `.sublime-project` if there is exactly one:

   ```bash
   mkdir -p ~/.local/bin
   cat > ~/.local/bin/subl <<'EOF'
   #!/bin/zsh
   # subl like `code`: bare `subl` opens the current folder (or its .sublime-project)
   app="/Applications/Sublime Text.app"
   [[ -d "$app" ]] || app="$HOME/Downloads/Sublime Text.app"
   bin="$app/Contents/SharedSupport/bin/subl"
   if (( $# == 0 )); then
     projects=(*.sublime-project(N))
     if (( ${#projects} == 1 )); then exec "$bin" --project "$projects[1]"; fi
     exec "$bin" .
   fi
   exec "$bin" "$@"
   EOF
   chmod +x ~/.local/bin/subl
   ```

   `~/.local/bin` is already on PATH through `~/.zshrc`.

6. Optional, for Ask Gemini. Add this line to `~/.zprofile`, using the Google account you use for Gemini:

   ```bash
   export GEMINI_AUTHUSER="you@gmail.com"
   ```

   This file is not in git, so the address is never committed.

### Step 10: Reload

Quit Ghostty with Cmd+Q and open it again. Then go on to section 5.

---

## 5. Check that everything works

Run each line in a **new Ghostty window**. The right column shows what a working setup prints.

| Run | Expected |
|---|---|
| `type cd` | `cd is a shell function` (from zoxide) |
| `type ls cat lg` | `ls is an alias for eza`, `cat is an alias for bat`, `lg is an alias for lazygit` |
| `node -v` | `v24.x` (whatever `nvm alias default` points at) |
| `php -v \| head -1` | `PHP 8.5.x` |
| `tmux -V` | `tmux 3.8` |
| `rg --version \| head -1` | `ripgrep 15.x` |
| `git config core.pager` | `delta` |
| `/Applications/Ghostty.app/Contents/MacOS/ghostty +validate-config` | Prints nothing (no errors) |
| `tmux new -s check` then `Ctrl+A` then `\|` | Window splits into a left and right pane. Leave with `exit` twice |
| Press `Ctrl+R` at an empty prompt | A searchable list of past commands appears. Esc closes it |
| `cd "$SETUP_DIR" && python3 -m unittest discover -s tests` | Ends with `OK` |

If a line is wrong, look it up in [Troubleshooting](#16-troubleshooting).

---

## 6. Your first day: a full walkthrough

Follow these steps exactly once. After that the routine will feel natural.

1. **Open Ghostty.** Cmd+Space, type `ghostty`, press Enter.
2. **Start or rejoin your main tmux session:**
   ```bash
   tmux new -A -s main
   ```
   `-A` means: if `main` already exists, rejoin it; if not, create it. Use this same command every day. A green bar appears at the bottom; that is tmux.
3. **Go to the project.**
   ```bash
   cd "$NEO_CRM_DIR/neo"
   ```
   After the first visit, `cd neo` is enough, from any folder. zoxide remembers it.
4. **Open the code in Sublime:**
   ```bash
   subl "$NEO_CRM_DIR/neo-crm.sublime-project"
   ```
5. **Make a pane for a server.** Press `Ctrl+A`, let go, then press `-`. The window splits into top and bottom. The new pane opens in the same folder. Start the server there, for example `sail up` or `npm run dev`.
6. **Make a pane for Claude Code.** Press `Ctrl+A`, then `|`. Type `cc` to start Claude Code. Shift+Enter adds a new line in its input box; Enter sends.
7. **Move between panes.** Press `Ctrl+A`, then an arrow key. You can also click a pane with the mouse.
8. **Make a quick git change.** Edit a file in Sublime and press Cmd+S. In a pane, type `lg`. Press `2` to go to Files, `Space` to stage the file, `c` to commit, type a message, and press Enter. Press `q` to leave lazygit.
9. **Leave without stopping anything.** Press `Ctrl+A`, then `d`. tmux detaches. The server and Claude are still running. You can even quit Ghostty.
10. **Come back later.** Open Ghostty and run `tmux new -A -s main`. Everything is exactly where you left it.

![tmux keeps your panes running after you close the lid](assets/setup-guide-illustrations/02-tmux-box.png)

---

## 7. Ghostty (terminal app)

**What it does:** draws the terminal. It is native macOS, fast, and has no Electron.

**Start:** open the Ghostty app. **Quit:** Cmd+Q. Ghostty asks for confirmation if something is still running, because `confirm-close-surface = true`.

**Your config** (`terminal/ghostty/config`): Fira Code 13 (same as Sublime), Monokai Pro theme, hidden title bar, Option acts as Alt (needed for fzf's Option+C), zsh shell integration, and the clipboard safety settings from section 2.

**Change a setting:** press Cmd+, to open the config file. Save it, then press Cmd+Shift+, to reload it. Run `/Applications/Ghostty.app/Contents/MacOS/ghostty +list-themes` to see the theme names you can use.

### Ghostty shortcuts

| Key | Does |
|---|---|
| Cmd+N | New window |
| Cmd+T | New tab |
| Cmd+W | Close the current tab or split |
| Cmd+Shift+W | Close the window |
| Cmd+1 … Cmd+8 | Go to tab 1–8 |
| Cmd+Shift+[ / Cmd+Shift+] | Previous / next tab |
| Ctrl+Tab / Ctrl+Shift+Tab | Next / previous tab |
| Cmd+D / Cmd+Shift+D | Ghostty split right / down (prefer tmux splits, section 8) |
| Cmd+[ / Cmd+] | Previous / next Ghostty split |
| Cmd+Option+arrow | Go to the Ghostty split in that direction |
| Cmd+Ctrl+arrow | Resize a Ghostty split |
| Cmd+Ctrl+= | Make Ghostty splits equal |
| Cmd+Shift+Enter | Zoom the current Ghostty split |
| Cmd+C / Cmd+V | Copy / paste |
| Cmd+A | Select all |
| Cmd+K | Clear the screen |
| Cmd+F | Search the scrollback. Cmd+G next, Cmd+Shift+G previous, Esc to stop |
| Cmd+↑ / Cmd+↓ | Jump to the previous / next prompt (shell integration) |
| Cmd+Home / Cmd+End | Scroll to the top / bottom |
| Cmd+= or Cmd++ / Cmd+- / Cmd+0 | Bigger / smaller / reset font size |
| Cmd+Enter or Cmd+Ctrl+F | Full screen |
| Cmd+Shift+P | Ghostty command palette (search every action) |
| Cmd+, | Open the config |
| Cmd+Shift+, | Reload the config |
| Cmd+Z / Cmd+Shift+T | Undo closing a tab or split |
| Cmd+Option+I | Terminal inspector (debugging) |

To select text with the mouse while tmux is running, **hold Shift while you drag**, then press Cmd+C. Without Shift, the drag goes to tmux instead (section 8).

---

## 8. tmux (sessions, windows, panes)

**What it does:** runs your shells in the background. One **session** (for example `main`) holds several **windows** (like tabs, listed in the bottom bar), and each window can be split into **panes**. If you close Ghostty, everything keeps running.

![Press Ctrl+A, let go, then one key](assets/setup-guide-illustrations/03-prefix-bell.png)

**The prefix is Ctrl+A.** Every tmux shortcut is the prefix followed by one key. Press Ctrl+A, **let go**, then press the key. If you need a real Ctrl+A in the shell (jump to the start of the line), press Ctrl+A twice.

### Session commands (typed at the prompt)

| Command | Does |
|---|---|
| `tmux new -A -s main` | Rejoin session `main`, or create it. **Use this every day.** |
| `tmux new -s api` | Create another session called `api` |
| `tmux ls` | List sessions |
| `tmux attach -t api` | Rejoin session `api` |
| `tmux kill-session -t api` | Stop session `api` and everything in it |
| `tmux kill-server` | Stop **all** sessions (asks nothing, so be careful) |

### Prefix shortcuts (press Ctrl+A, let go, then the key)

| Key | Does |
|---|---|
| `\|` | Split side by side (new pane on the right, same folder) |
| `-` | Split top and bottom (new pane below, same folder) |
| arrow keys | Move to the pane in that direction |
| `o` | Go to the next pane |
| `;` | Go back to the previous pane |
| `q` | Show pane numbers. Press a number to jump to that pane |
| `z` | Zoom the pane to full window. Press again to unzoom |
| `x` | Close the pane (asks y/n) |
| `!` | Move the pane into its own window |
| `{` / `}` | Swap the pane with the previous / next one |
| `Space` | Cycle through layouts |
| Option+1 … Option+5 | Layouts: side by side, stacked, main on top, main on left, tiled |
| Option+arrow | Resize the pane by 5 cells. Keep pressing Option+arrow within about half a second to resize more without the prefix |
| `c` | New window (same folder) |
| `1` … `9` | Go to window 1–9. Numbering starts at 1 |
| `n` / `p` | Next / previous window |
| `l` | Go back to the last window used |
| `w` | Pick from all windows and sessions in a tree |
| `,` | Rename the window |
| `&` | Close the window (asks y/n) |
| `s` | Pick a session |
| `$` | Rename the session |
| `(` / `)` | Previous / next session |
| `d` | **Detach.** Leave tmux; everything keeps running |
| `[` | Enter copy mode, to scroll and copy (table below) |
| `]` | Paste the last tmux copy |
| `r` | Reload `~/.tmux.conf`. Shows "tmux.conf reloaded" |
| `:` | tmux command line, for example `:kill-pane` |
| `?` | List every key binding. Press `q` to leave |
| `t` | Show a big clock. Press any key to leave |

Don't use Ctrl+arrow for resizing. macOS takes Ctrl+arrow for switching Spaces. Use Option+arrow.

### Copy mode (Prefix `[`, or scroll up with the mouse)

| Key | Does |
|---|---|
| ↑ ↓ ← → or `k` `j` `h` `l` | Move the cursor |
| Ctrl+U / Ctrl+D | Half a page up / down |
| `g` / `G` | Top / bottom of history (50,000 lines are kept) |
| `/` then text, Enter | Search down. `n` next match, `N` previous |
| `?` then text, Enter | Search up |
| `v` | Start selecting |
| `y` | Copy the selection to the **macOS clipboard** and leave copy mode |
| `q` or Esc | Leave copy mode |

**Mouse:** clicking selects a pane, dragging a border resizes it, and the scroll wheel scrolls back through history. A plain drag selects text into tmux's own buffer; paste it with Prefix `]`. To copy to the macOS clipboard with the mouse, hold Shift while you drag, then press Cmd+C.

**Claude Code inside tmux:** Shift+Enter makes a new line, because the config turns on extended keys.

---

## 9. The shell: zsh, prompt, aliases

**What it does:** zsh is the shell. oh-my-zsh loads three plugins:

| Plugin | What you see | Keys |
|---|---|---|
| zsh-autosuggestions | Grey text after the cursor: a guess from your history | → or End accepts it all. Option+→ accepts one word |
| zsh-syntax-highlighting | Commands turn green when they exist and red when they don't | — |
| git | Dozens of short git aliases | `alias \| grep git` lists them |

The prompt is **powerlevel10k**. It shows the folder, git branch and state, how long the last command took, and its exit status. Run `p10k configure` to restyle it.

### Shell keys

| Key | Does |
|---|---|
| Tab | Complete a command, path or flag |
| Ctrl+A Ctrl+A | Start of the line (inside tmux; outside tmux a single Ctrl+A) |
| Ctrl+E | End of the line |
| Option+← / Option+→ | Jump one word left / right |
| Ctrl+W | Delete the word before the cursor |
| Ctrl+U | Delete the whole line |
| Ctrl+L | Clear the screen |
| Ctrl+C | Stop the running command |
| ↑ / ↓ | Previous / next command. Type a few letters first to filter |
| Ctrl+R / Ctrl+T / Option+C | fzf (section 10) |

### Your aliases and functions (from `~/.zshrc` and `terminal/zshrc.zsh`)

**Git**

| Type | Runs |
|---|---|
| `gs` | `git status` |
| `ga` | `git add .` (stages everything) |
| `gc "msg"` | `git commit -m "msg"` |
| `gca "msg"` | `git commit -am "msg"` |
| `gco <branch>` | `git checkout <branch>` |
| `gcb <name>` | `git checkout -b <name>` (new branch) |
| `gp` | `git push` |
| `gpl <branch>` | `git pull origin <branch>` |
| `gf` | `git fetch origin` |
| `gcp <sha>` | `git cherry-pick <sha>` |
| `gcpxt <sha>` | Cherry-pick, taking the incoming side on conflicts |
| `gl [n]` | Graph of the last n commits on all branches (default 15) |
| `gclean` | Fetch, prune, and delete **merged** local branches (keeps main, master, staging) |
| `gnuke` | **Force-deletes every local branch** except the current one and main, master, dev, staging. Unmerged work is lost, so run `gl` first |
| `gwork <args>` | Make a feature worktree with `gflow` and `cd` into it |
| `lg` | `lazygit` |

**Navigation and tools**

| Type | Runs |
|---|---|
| `ls`, `ll`, `la` | eza: list, long list with header, long list including hidden files |
| `cat <file>` | bat |
| `cd <name>` | zoxide jump (section 10) |
| `..` / `...` / `....` | Up 1 / 2 / 3 folders |
| `c` | Clear the screen |
| `reload` | Reload `~/.zshrc` |
| `ports` | List every program listening on a port |

**Laravel / PHP**

| Type | Runs |
|---|---|
| `sail <args>` | Laravel Sail (from the project root) |
| `pint` | `./vendor/bin/pint` (formatter) |
| `phpstan` | `./vendor/bin/phpstan` (static analysis) |
| `ecs-ssh staging` or `ecs-ssh live` | Pick a running neo ECS task and open a shell in it (needs AWS SSO login) |

**Claude**

| Type | Runs |
|---|---|
| `cc` | Claude Code |
| `cch` | Claude Code on Haiku 5.5 |
| `cco` | Claude Code on Opus 5.5 |
| `claude-mem <args>` | claude-mem worker, always from the newest installed version |

To run the original command behind an alias, put a backslash first: `\ls`, `\cat`. Or use `command cat file`.

Inside Claude Code's own shell (when `$CLAUDECODE` is set), `cd`, `ls` and `cat` stay as the stock commands, and zoxide is available as `z` and `zi`.

---

## 10. Finding things: fzf, zoxide, ripgrep, eza, bat

![fzf and zoxide find things from a few letters](assets/setup-guide-illustrations/04-fuzzy-net.png)

### fzf: fuzzy finder

**What it does:** turns any list into a searchable menu. You type a few letters in any order, and the best matches rise to the top.

| Key at the prompt | Does |
|---|---|
| Ctrl+R | Search your command history. Enter puts the command on the line; it does not run it. Press Ctrl+R again to switch between ranked and time order |
| Ctrl+T | Pick files or folders below the current one and paste their paths at the cursor |
| Option+C | Pick a folder below the current one and `cd` into it |
| `**` then Tab | Fuzzy-complete in the middle of any command: `subl **<Tab>`, `cd **<Tab>`, `kill -9 **<Tab>` (processes), `ssh **<Tab>` (hosts) |

| Key inside the fzf list | Does |
|---|---|
| Type text | Filter. Words separated by spaces must all match |
| ↑ ↓ or Ctrl+K / Ctrl+J or Ctrl+P / Ctrl+N | Move |
| Enter | Choose |
| Tab / Shift+Tab | Mark / unmark several items (Ctrl+T and `**`) |
| Esc or Ctrl+C | Cancel |

| Search syntax | Matches |
|---|---|
| `abc` | Fuzzy: a…b…c anywhere |
| `'abc` | Exactly `abc` |
| `^src` | Starts with `src` |
| `.php$` | Ends with `.php` |
| `!test` | Does **not** contain `test` |
| `vue \| tsx` | Either one |

You can also pipe any list into fzf: `git branch \| fzf`, or `rg -l TODO \| fzf`.

### zoxide: smarter cd

**What it does:** remembers every folder you visit and how often. `cd` then accepts part of a name.

| Type | Does |
|---|---|
| `cd "$NEO_CRM_DIR/neo"` | Normal cd, and zoxide remembers the folder |
| `cd neo` | Jumps to the best-ranked folder whose path matches `neo` |
| `cd crm neo` | Several words: the path must contain both, in that order |
| `cd -` | Back to the previous folder |
| `cdi` | Interactive: pick from the remembered folders with fzf |
| `cd neo<Space><Tab>` | Shows the matches before jumping |
| `zoxide query -l` | List remembered folders, best first |
| `zoxide remove <path>` | Forget a folder |

If a folder with that exact name exists in the current folder, `cd name` goes there first, as usual.

### ripgrep (rg): search code

**What it does:** searches file contents, very fast. It skips anything in `.gitignore` (so `node_modules`, `vendor` and the like) and binary files.

| Type | Does |
|---|---|
| `rg createOrder` | Every line containing `createOrder`, grouped by file, with line numbers |
| `rg -i order` | Ignore case |
| `rg -w id` | Whole word only |
| `rg -F 'a.b('` | Literal text, no regex |
| `rg -t php Route::` | Only PHP files. Other types: `-t ts`, `-t js`, `-t py`, `-t css`, `-t json` |
| `rg -g '*.tsx' useState` | Only files matching the glob |
| `rg -g '!tests/' foo` | Skip a folder |
| `rg -l TODO` | File names only |
| `rg -C 3 foo` | 3 lines of context around each match |
| `rg --hidden foo` | Include hidden files |
| `rg -uu foo` | Also search ignored files |

### eza: ls replacement

| Type | Does |
|---|---|
| `ls` | List the folder |
| `ll` | Long list with a header row (`eza -lh`) |
| `la` | Long list, hidden files too (`eza -lah`) |
| `ls -T -L 2` | Tree, 2 levels deep |
| `ls -l --git` | Long list with each file's git status |
| `ls -l -s modified` | Sort by modified time, newest last |
| `ls -D` | Folders only |
| `ls --icons` | File-type icons |

eza reads names from a pipe when one is given. Don't pipe into `ls` (`something | ls`); it would list what came through the pipe instead of the folder.

### bat: cat replacement

| Type | Does |
|---|---|
| `cat file.php` | Shows the file with colours, line numbers and git change markers. Long files open in a pager: `q` quits, `/` searches, Space pages down |
| `cat -p file` | Plain, with no line numbers or borders |
| `cat -r 40:60 file` | Only lines 40 to 60 |
| `cat -l json file` | Force a language |
| `cat -A file` | Show tabs, spaces and line endings |
| `cat file \| ...` | When piped, bat prints plain text exactly like real `cat` |
| `bat --list-themes` | Theme names. Set one with `BAT_THEME` in `terminal/zshrc.zsh` |

---

## 11. Git: lazygit and delta

![lazygit stages and commits; delta paints the diff](assets/setup-guide-illustrations/05-diff-strip.png)

### delta: readable diffs

**What it does:** every `git diff`, `git show`, `git log -p` and `git add -p` gets syntax colours, line numbers and word-level highlighting. Nothing to start; it is the git pager.

| Key inside a diff | Does |
|---|---|
| `n` / `N` | Jump to the next / previous file |
| Space / `b` | Page down / up |
| `/` text Enter | Search |
| `q` | Quit |

| Want | Type |
|---|---|
| Side-by-side for one diff | `git -c delta.side-by-side=true diff` |
| Diff of staged changes | `git diff --staged` |
| Changes in one commit | `git show <sha>` |

**Merge conflicts** use `zdiff3`. Between your side (`<<<<<<<`) and theirs (`>>>>>>>`) there is a `|||||||` section showing the original code. That makes it clear what each side changed.

### lazygit: git in one screen

**Start:** `lg` inside any git repo. **Quit:** `q`.

The screen has five panels on the left and a preview (diff via delta) on the right:

| # | Panel | Tabs (switch with `[` and `]`) |
|---|---|---|
| 1 | Status | — |
| 2 | Files | Files, Worktrees, Submodules |
| 3 | Branches | Local, Remotes, Tags |
| 4 | Commits | Commits, Reflog |
| 5 | Stash | — |

**Keys everywhere**

| Key | Does |
|---|---|
| `1`–`5` | Go to that panel |
| ← → or `h` `l` | Previous / next panel |
| ↑ ↓ or `k` `j` | Move in the list |
| Enter | Open the item (file hunks, a commit's files, …) |
| Esc | Back, or cancel |
| `/` | Filter the current list |
| `?` | **Every key for the current panel.** Use this when unsure |
| `P` | Push |
| `p` | Pull |
| `z` / Ctrl+Z | Undo / redo the last git action |
| `R` | Refresh |
| `:` | Run any shell command |
| `@` | Command log options |
| `q` | Quit |

**Files panel (2)**

| Key | Does |
|---|---|
| Space | Stage or unstage the file |
| `a` | Stage or unstage everything |
| Enter | Open the file to stage single lines or hunks. Space stages the line, `v` starts a range, Tab switches between staged and unstaged, Esc goes back |
| `c` | Commit: type the message, Enter |
| `C` | Commit using your git editor |
| `A` | Amend the last commit with what is staged |
| `d` | Discard changes to the file (asks first) |
| `s` | Stash all changes |
| `e` | Edit the file |
| `o` | Open the file with the default app |
| `i` | Add to `.gitignore` |

**Conflicts (in Files):** press Enter on a red file. Use ↑↓ to choose a conflict, ←→ to choose a side, Space to keep that side, `b` to keep both. When none are left, lazygit asks to continue.

**Branches panel (3)**

| Key | Does |
|---|---|
| Space | Check out the branch |
| `n` | New branch from the current one |
| `c` | Check out by typing a name |
| `M` | Merge this branch into the current one |
| `r` | Rebase the current branch onto this one |
| `f` | Fast-forward this branch from its remote |
| `R` | Rename |
| `d` | Delete (asks first) |

**Commits panel (4)**

| Key | Does |
|---|---|
| Enter | See the files in the commit |
| Space | Check out the commit |
| `r` | Reword the message |
| `s` | Squash into the commit below |
| `f` | Fixup into the commit below (drops this message) |
| `d` | Drop the commit |
| `e` | Stop at this commit to edit it (interactive rebase) |
| Ctrl+J / Ctrl+K | Move the commit down / up |
| `A` | Amend this commit with the staged changes |
| `C` then `V` | Copy commits, then paste (cherry-pick) them onto the current branch |
| `t` | Revert the commit |
| `g` | Reset to this commit (menu: soft / mixed / hard) |

**Stash panel (5)**

| Key | Does |
|---|---|
| Space | Apply |
| `g` | Pop (apply and remove) |
| `d` | Drop |

---

## 12. APIs: posting and hurl

![posting tries one request by hand; hurl runs a whole file](assets/setup-guide-illustrations/06-letters.png)

Use **posting** to explore an API by hand, like Postman. Use **hurl** for requests saved in a file and run again and again, such as smoke tests or checks before a release.

### posting

**Start:** `posting`, or `posting --collection ./api --env .env` to keep requests in a project folder and read variables from `.env`. Requests are saved as plain YAML files, so they can live in git (but `.env` must never be committed). To import an OpenAPI file: `posting import openapi.json`.

**Typical flow:**

1. Ctrl+L to focus the URL bar, then type the URL, for example `http://localhost/api/orders`.
2. Ctrl+T to open the method list. Pick GET, POST, PUT, PATCH or DELETE with ↑↓ and press Enter.
3. Press Ctrl+O, then the letter shown on a section (headers, body, query, auth) to jump there and fill it in.
4. Ctrl+J sends the request. The response appears below.
5. Ctrl+S saves it to the collection.

| Key | Does |
|---|---|
| Ctrl+J (or Option+Enter) | Send the request |
| Ctrl+L | Focus the URL bar |
| Ctrl+T | Change the method |
| Ctrl+O | Jump mode: press the letter shown on a section |
| Ctrl+N | New request |
| Ctrl+S | Save the request |
| Ctrl+H | Show or hide the collection browser |
| Ctrl+Shift+P | Search saved requests |
| Ctrl+P | Command palette |
| Ctrl+M | Expand the focused section |
| Ctrl+Shift+V | Show variables |
| Tab / Shift+Tab | Next / previous area |
| `j` `k` | Move in lists |
| `/` | Filter or search in lists |
| Esc | Close or step back |
| F1 | Help for the focused area |
| Ctrl+C | Quit |

Use variables in a URL or body with `$name` or `${name}`. They come from the `--env` file.

### hurl

**What it does:** runs plain-text request files and checks the answers. It works well in tests or CI.

Create `api.hurl`:

```hurl
# 1. Health check
GET {{base}}/api/health
HTTP 200

# 2. Log in and keep the token
POST {{base}}/api/login
Content-Type: application/json
{
  "email": "{{email}}",
  "password": "{{password}}"
}
HTTP 200
[Captures]
token: jsonpath "$.token"

# 3. Use the token
GET {{base}}/api/orders
Authorization: Bearer {{token}}
HTTP 200
[Asserts]
jsonpath "$.data" count > 0
```

Put the variables in a file that is **not** committed, for example `local.env` listed in `.gitignore`:

```text
base=http://localhost
email=test@example.com
password=test-password
```

| Run | Does |
|---|---|
| `hurl --variables-file local.env api.hurl` | Run the file and print the last response |
| `hurl --test --variables-file local.env api.hurl` | Test mode: prints pass or fail per file and exits non-zero on failure |
| `hurl --test --glob 'tests/**/*.hurl'` | Run every hurl file in a folder |
| `hurl --variable base=http://localhost api.hurl` | Set one variable on the command line |
| `hurl --very-verbose api.hurl` | Show full requests and responses (for debugging) |
| `hurl --test --report-html report api.hurl` | Also write an HTML report into `report/` |
| `hurl -i api.hurl` | Include response headers in the output |

---

## 13. Sublime Text

**Start:** `subl` in a folder (opens it, or its `.sublime-project`), `subl file.php`, or the neo-crm workspace with `subl "$NEO_CRM_DIR/neo-crm.sublime-project"`.

**What is set up:**

| Part | What you get |
|---|---|
| Look | Monokai++ colours, Fira Code 13, file icons, ruler at column 120, git change markers in the gutter |
| Saving | Manual only. No save on focus loss, no format on save, no trailing-space trimming |
| Language servers (LSP) | TypeScript/JavaScript, ESLint, Tailwind, CSS, HTML, JSON, YAML, PHP (Intelephense), Laravel, Python (Pyright + Ruff). They give errors, hover info, go to definition, rename and code actions |
| Formatting | One key: Pint for PHP, Prettier for JS/TS/CSS/JSON/Markdown, Ruff for Python |
| Git | GitSavvy commands in the palette and side-by-side diffs (git commands themselves stay in the terminal) |
| Terminal | Terminus panel inside Sublime |
| AI | Ask Claude (uses your Claude Code tab) and Ask Gemini (gemini.google.com in the browser) |
| Markdown | Ctrl+Shift+V shows the file formatted in your browser (offline, nothing sent to GitHub); table of contents from the palette |
| Other | Blade, Dockerfile, .env and PostgreSQL syntax |
| Search | Skips `.git`, `node_modules`, `vendor`, build output and lock files |

### Sublime shortcuts

All custom keys use **Control**, not Command, unless written as Cmd.

| Key | Does |
|---|---|
| Cmd+P | Go to a file. Add `@` for a symbol, `:` for a line, `#` for a word (`Contr@store`, `app.tsx:40`) |
| Cmd+Shift+R | Go to a symbol anywhere in the project |
| Cmd+Shift+F | Search the whole project |
| Cmd+Shift+P | Command palette (every command, including the custom ones below) |
| Cmd+D | Select the next match of the word (repeat for more cursors) |
| Cmd+S | Save |
| Ctrl+Shift+J | Go to definition |
| Ctrl+- | Jump back |
| Ctrl+Shift+U | Find references |
| Ctrl+Shift+N | Rename the symbol everywhere |
| Cmd+. | Code actions / quick fix |
| Ctrl+Shift+F | Format the file. Save first for PHP and Prettier |
| Ctrl+Shift+T | Show or hide the terminal panel (opens in the file's git repo) |
| Ctrl+Shift+O | New terminal tab in the file's folder |
| Ctrl+Shift+L | Ask Claude: types `@file#Lx-y` into the Claude tab for this repo. Does not send |
| Ctrl+Shift+G | Ask Gemini: copies the path, lines and code, then opens Gemini. Paste with Cmd+V |
| Ctrl+Shift+D | Side-by-side diff of this file against HEAD. Close either side to restore the layout |
| Ctrl+Shift+B | Side-by-side diff against a branch (`main` is preselected) |
| Ctrl+Shift+V | In a `.md` file: preview it in the browser. Save, then press again to refresh |

**Palette-only commands** (Cmd+Shift+P, then type): `git: diff current file inline`, `git: diff`, `git: File History`, `git: Line History`, `git: blame current file`, `MarkdownTOC:Insert TOC`, `MarkdownTOC:Update TOC`.

Full list: [cheatsheet.md](cheatsheet.md).

---

## 14. Quick reference

| I want to… | Do this |
|---|---|
| Start my day | Ghostty → `tmux new -A -s main` |
| Leave everything running | Ctrl+A then `d` |
| Split right / below | Ctrl+A then `\|` / `-` |
| Move between panes | Ctrl+A then an arrow |
| Full-screen one pane | Ctrl+A then `z` |
| New tmux window / go to window 2 | Ctrl+A then `c` / Ctrl+A then `2` |
| Scroll back and copy | Ctrl+A then `[`, `v` … `y` |
| Jump to a project | `cd neo` |
| Find an old command | Ctrl+R |
| Paste a file path | Ctrl+T |
| Search code | `rg text` |
| Read a file in the terminal | `cat file` |
| Git, visually | `lg` |
| Stage and commit in lazygit | `2`, Space, `c`, message, Enter |
| Look at my diff | `git diff` (then `n` for the next file, `q` to quit) |
| Try an API call | `posting` → Ctrl+L, URL, Ctrl+J |
| Run saved API checks | `hurl --test --variables-file local.env *.hurl` |
| Open code | `subl` |
| Format the file in Sublime | Cmd+S, then Ctrl+Shift+F |
| Ask Claude about selected code | Ctrl+Shift+L in Sublime |
| Read a Markdown file formatted | Ctrl+Shift+V in Sublime |
| Reload configs | tmux: Ctrl+A then `r`; Ghostty: Cmd+Shift+,; zsh: `reload` |

---

## 15. Keeping it updated

| What | How | How often |
|---|---|---|
| CLI tools and Ghostty | `brew update && brew upgrade` | Weekly |
| Sublime packages | Automatic (Package Control `auto_upgrade`) | — |
| Node | `nvm install 24 --reinstall-packages-from=current`, then `nvm alias default 24` | When a Node security release comes out |
| oh-my-zsh | `omz update` | Monthly |
| powerlevel10k and the plugins | `git -C <folder> pull` for each folder in `~/.oh-my-zsh/custom` | Monthly |

**After a Node update**, restart Sublime. On start it reads `nvm alias default` and puts that Node first on its PATH, so language servers and Prettier pick up the new version with no settings to edit.

Before adding a new tool, check its licence and its CVEs, and add a row to [vetting.md](vetting.md). Run the repo tests after any change:

```bash
cd "$SETUP_DIR" && python3 -m unittest discover -s tests
```

---

## 16. Troubleshooting

| Problem | Fix |
|---|---|
| Ctrl+A does nothing in the shell | You are in tmux, where Ctrl+A is the prefix. Press it twice |
| tmux keys do nothing | Check you are in tmux (green bar at the bottom). Release Ctrl+A before pressing the next key |
| Option+C types `ç` | Ghostty is not reading the config. Run `/Applications/Ghostty.app/Contents/MacOS/ghostty +validate-config` and make sure `~/.config/ghostty/config` is a link to the repo file |
| `cd neo` says "no match" | zoxide hasn't seen the folder yet. `cd` to its full path once |
| `ls` seems to hang | Something was piped into it. Press Ctrl+C and run `ls` without a pipe |
| Colours look wrong in tmux | Run `tmux kill-server`, then start tmux again. Old sessions keep the old settings |
| Shift+Enter sends instead of making a new line in Claude Code | Prefix `r` to reload tmux. If that doesn't help, `tmux kill-server` and start again |
| A tmux config change doesn't apply | Prefix `r`. Some options need `tmux kill-server` |
| `git diff` shows no colours | `git config --global core.pager` must print `delta` |
| lazygit diffs aren't coloured | `ls -l "$HOME/Library/Application Support/lazygit/config.yml"` must point to the repo |
| Sublime language server or Prettier fails | Check `cat ~/.nvm/alias/default` names an installed version (`ls ~/.nvm/versions/node`), then restart Sublime. See section 15 |
| Something runs the wrong PHP | `which php` must be under `/opt/homebrew/opt/php@8.5`. Open a new tab after editing `~/.zshrc` |
| Git asks for a password | `gh auth status`. If logged out, run `gh auth login` |
| Pasting asks for confirmation | Ghostty's paste protection: the text contains a newline and would run straight away. Check it, then confirm |
| A program asks to read the clipboard | That is `clipboard-read = ask`. Allow it only if you started that program yourself |

---

## 17. Undo the setup

Every change can be reversed. Backups made during setup:

| Backup | Of |
|---|---|
| `~/.zshrc.bak-<time>` | `~/.zshrc` before the terminal line was added |
| `~/sublime-user-backup-<time>` | Sublime's `User` folder before `install.sh` |
| `<file>.bak-<time>` next to each link | Any real config the link step replaced |

To remove the terminal part:

1. Delete the two `# Terminal stack` lines at the end of `~/.zshrc`.
2. Remove the links:
   ```bash
   rm ~/.config/ghostty/config ~/.tmux.conf "$HOME/Library/Application Support/lazygit/config.yml"
   ```
   `rm` on a link only removes the link. The repo files stay.
3. Put back any `.bak-<time>` file by renaming it to its original name.
4. Turn off delta in git:
   ```bash
   git config --global --unset core.pager
   git config --global --unset interactive.diffFilter
   ```

To remove the Sublime part, delete the links in `~/Library/Application Support/Sublime Text/Packages/User/` and `Packages/SublimeSetup`. Then copy the files back from `~/sublime-user-backup-<time>`.
