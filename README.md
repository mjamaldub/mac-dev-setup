# mac-dev-setup

macOS dev setup for TypeScript/React/Next, Laravel/PHP and Python: Sublime Text 4 (language servers, formatters, git diffs, AI helpers, one-press Control shortcuts) plus a terminal stack (Ghostty, tmux, fzf, lazygit and friends). Free and open source only.

New here? Start with [docs/setup-guide.md](docs/setup-guide.md).

## What's in it

| Path | What |
|---|---|
| `User/` | Preferences, keymap and package settings, symlinked into Sublime's `Packages/User` |
| `plugins/` | Package `SublimeSetup`: terminal toggle, Ask Claude / Ask Gemini, side-by-side diffs, format file |
| `projects/neo-crm.sublime-project` | Workspace with `neo` (Laravel API) and `spectre` (React frontend) |
| `terminal/` | Ghostty, tmux, lazygit configs and a zsh snippet, symlinked into place |
| `scripts/install.sh` | Backs up `Packages/User`, then symlinks everything in |
| `docs/setup-guide.md` | Full guide: every tool, install from scratch, daily workflow, all shortcuts, troubleshooting |
| `docs/cheatsheet.md` | Every shortcut |
| `docs/vetting.md` | Licence and security check for every installed package, plus owner waivers |

## Install

1. Install [Sublime Text 4](https://www.sublimetext.com/) and [Package Control](https://packagecontrol.io/installation).
2. Clone and link:
   ```bash
   export SETUP_DIR="$HOME/project/mac-dev-setup"   # anywhere you like
   export NEO_CRM_DIR="$HOME/project/neo-crm"       # optional: folder holding neo + spectre
   git clone https://github.com/mjamaldub/mac-dev-setup.git "$SETUP_DIR"
   bash "$SETUP_DIR/scripts/install.sh"
   ```
   Put both exports in `~/.zprofile` so later commands and the zsh snippet find them. `install.sh` copies the current `Packages/User` to `~/sublime-user-backup-<timestamp>` first. It links the project file into `$NEO_CRM_DIR` (default `~/project/neo-crm`, skipped if missing) and never replaces a real file there.
3. Restart Sublime. Package Control installs the packages listed in `User/Package Control.sublime-settings`.

Don't move the clone after linking: the symlinks point at its path.

### Requirements

- Apple Silicon Mac with Homebrew in `/opt/homebrew`.
- Node 24 LTS via nvm (language servers, Prettier) and Homebrew `php@8.5` (Pint, Laravel server). On start Sublime puts `nvm alias default`'s Node on its PATH, so Node upgrades need no settings change.
- Ask Gemini opens gemini.google.com. Set `export GEMINI_AUTHUSER=<your google account email>` in `~/.zprofile` to pick the account; it stays out of git.

## Main keys

All use Control ⌃ unless shown as Cmd. Full list: [docs/cheatsheet.md](docs/cheatsheet.md).

| Key | Does |
|---|---|
| Ctrl+Shift+T / O | Toggle terminal / new terminal tab |
| Ctrl+Shift+L / G | Ask Claude / Ask Gemini about the selection |
| Ctrl+Shift+J / U / N | Definition / references / rename |
| Cmd+. | Code actions |
| Ctrl+Shift+F | Format file (Pint, Prettier, Ruff) |
| Ctrl+Shift+D / B | Diff vs HEAD / vs a branch |
| Ctrl+Shift+V | Preview Markdown in the browser |

Saving is manual only.

## Terminal

Tools: Ghostty, tmux, fzf, ripgrep, bat, zoxide, eza, lazygit, delta, posting, hurl (all Homebrew, vetted in `docs/vetting.md`). The prompt stays powerlevel10k.

| File | Linked to |
|---|---|
| `terminal/ghostty/config` | `~/.config/ghostty/config` |
| `terminal/tmux.conf` | `~/.tmux.conf` |
| `terminal/lazygit.yml` | `~/Library/Application Support/lazygit/config.yml` (delta as diff renderer) |
| `terminal/zshrc.zsh` | sourced at the end of `~/.zshrc` with `[[ -r $SETUP_DIR/terminal/zshrc.zsh ]] && source $SETUP_DIR/terminal/zshrc.zsh` (fzf keys, zoxide, eza, bat) |

tmux prefix is Ctrl+A: `|` splits side by side, `-` splits top and bottom, `r` reloads the config. Links are made by hand with `ln -s`; `install.sh` does not touch them. Under Claude Code (`$CLAUDECODE` set) `cd`, `ls` and `cat` stay stock.

## Tests

```bash
python3 -m unittest discover -s tests   # settings, helpers, vetting rules
bash tests/test_install.sh              # install.sh in a temp dir
bash scripts/sublime-test.sh            # in-editor tests (needs Sublime running + UnitTesting)
```
