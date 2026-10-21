# Sublime Text Setup — Design

Date: 2026-10-22
Owner: Muhammad Jamal
Status: draft, awaiting approval

## 1. Intent

Replace VS Code with Sublime Text 4 as the daily editor. VS Code works, but it is slow and heavy on memory. The goal is not to clone VS Code. Sublime should end up **better overall**: faster and lighter, and it still has to cover everything the owner relies on (autocomplete, auto imports, jump to file and definition, search, git diffs, Claude).

The previous attempt broke because the settings referenced a theme package that never installed. That was reset on 2026-10-21. A full backup of the old Sublime data folder is at `~/sublime-text-backup-20261021`.

## 2. Who and what it serves

- **Day job, about 80% of the time: `~/project/neo-crm`**
  - `neo`: Laravel 12, `"php": "^8.4"`, Pint (`pint.json`), Docker Compose.
  - `spectre`: React 19 + Refine 5 + TypeScript (`typescript` is aliased to `@typescript/typescript6@6.0.2`), Vite 8, Tailwind 4, ESLint 10 (`eslint.config.mjs`), Prettier 3 (`.prettierrc`).
  - `laravel-rest-api`: Laravel. It isn't in the VS Code workspace.
  - The VS Code workspace `neo-crm/neo-crm.code-workspace` opens `neo` and `spectre` together.
  - The `neo-crm` root is **not** a git repo. Each sub-app is its own repo.
- **Side and freelance projects under `~/project`:**
  - Laravel, some with Filament: `filament-demo`, `instoc-series`, `patient-management`, `practice`, `toblerone`.
  - Next.js / React / TS: `ai-interview-dev`, `falcon`, `piano-learn`, `trinity`.
  - Python, FastAPI and CLIs, using `uv`: `dev-support-ai`, `pic-picker/backend`, `plandiff/cli`.
  - Docker Compose in several of these. Heavy PostgreSQL.

Local toolchain:
- Sublime Text build 4215, run from `~/Downloads/Sublime Text.app`.
- git 2.43.0.
- Node through nvm, with many versions installed; v22.22.0 was on PATH in this shell.
- PHP 8.3.29 (Homebrew `php@8.3`) and Composer.
- Python 3.12.4 and `uv`. No `ruff` on PATH.
- Fira Code font, installed in `~/Library/Fonts`.

## 3. Goals

1. Fast to open, fast to search, low memory, so it clearly beats VS Code on feel.
2. First-class editing for PHP/Laravel (including Blade), TypeScript/React/Next, Tailwind and Python: autocomplete, **auto imports**, go to definition and back, find references, rename, hover docs, diagnostics. *(Owner: PHP rename is dropped, because it's paid-only in Intelephense. Use multi-cursor or project find-and-replace instead. Rename stays in TS and Python.)*
3. **Find anything quickly:** jump to file (Cmd+P), to a symbol in the file or the project, to a line, and search across the whole project, skipping junk folders.
4. **Git inside the editor, for reading and reviewing only:**
   - changed-line markers in the margin;
   - inline diff;
   - an all-changes view for checking before a commit;
   - file and line history;
   - blame;
   - a **two-panel side-by-side diff** against the last commit or any branch.
5. **Claude inside the editor:** Claude Code running in a bottom terminal panel, plus a shortcut that sends the selected file and line range to it.
6. One window for all of neo-crm (`neo` + `spectre`), matching the VS Code workspace.
7. A dark, high-contrast theme: **Monokai++**.
8. A one-page shortcut cheat sheet.

## 4. Non-goals

- Doing git commits, pushes, branches or merges in the editor. The owner does all of that in the terminal and wants to keep it that way.
- Copying VS Code's keymap or UI. Sublime defaults stay, apart from the bindings listed in §7.4.
- Formatting on save. It was off in VS Code and stays off. Formatting is on demand.
- The Python/Jupyter/SSH/writing packages from the reference article (SendCode, Helium, SSH-Panel, Pandoc, Carbon and so on).

## 5. Anti-goals (failure even if it "works")

- **Anything paid, or anything that nags to be paid**, apart from Sublime Text's own unregistered pop-up, which the owner accepts. This rules out Sublime Merge (dark theme needs a licence), Sublimerge and Monokai Pro.
- **Anything with a known vulnerability, or abandoned and unmaintained.** See §6.
- **Sluggishness.** If the setup makes Sublime feel slow, it has failed. Prefer a few strong tools over many small ones.
- **Auto-saving.** Files save only on Cmd+S (`save_on_focus_lost: false` is already set).
- **Settings that point at packages that aren't installed.** That's what broke the last attempt.
- **Noise in shared repos.** Nothing should rewrite whitespace in files the owner didn't mean to change, because neo-crm is a team codebase.

## 6. Security and vetting rule (hard constraint)

Sublime packages are unsandboxed Python running with the user's full permissions. Language servers pull npm or other packages. Every third-party package, and every server binary or npm package a package downloads, must pass all of these:

1. **Free.** No licence, nag or trial.
2. **Maintained.** A commit or release within the last ~12 months, or clearly stable with open issues triaged. Abandoned packages fail. DiffView, for example, was last modified about 7 years ago and fails.
3. **Reputable source.** Open source on GitHub, listed on Package Control, preferably from the `sublimelsp` organisation or the tool's own vendor (for example `laravel/lsp`, Monokai++'s author), with a meaningful install count.
4. **No known advisories.** Check GitHub Security Advisories for the repo, and `npm audit` or the advisory database for downloaded server packages.
5. **No surprise network activity.** The package must not phone home, send telemetry, or download binaries from unclear hosts. Known downloads of official server releases (for example from npm or GitHub releases) are fine.
6. **Readable when small.** For small packages, skim the code before install.

Packages already installed (listed in §9) are **not grandfathered**. Each is re-vetted, and failures are removed. Record the vetting result for every package (name, version or commit, last-update date, source, advisories checked, verdict) in `docs/vetting.md` in this repo.

**Gap rule:** where no package passes, write a small plugin of our own (§8) rather than lowering the bar.

## 7. Decided configuration

### 7.1 Look

- Colour scheme and theme: **Monokai++** *(owner's pick from the mockup)*. Install it and confirm the exact resource names from inside the package before referencing them. If the package ships no UI theme, keep the built-in `Adaptive` theme with the Monokai++ colour scheme.
- Font: Fira Code with ligatures. Size about 13, with modest line padding. *(My call.)*
- File icons: A File Icon, if it passes vetting.
- Dark only.

### 7.2 Editing defaults *(my calls unless marked)*

- `save_on_focus_lost: false`. *(Owner.)*
- `hot_exit` kept, so unsaved buffers survive restarts. It never writes to disk.
- **Whitespace trimming and add-final-newline on save: OFF.** Formatters (Pint, Prettier, Ruff) own whitespace, which avoids noise in neo-crm diffs. This replaces the trim/newline-on-save settings in the current `Preferences.sublime-settings`.
- Spaces, not tabs; detect indentation per file.
- Ruler at 120.

### 7.3 Language intelligence

Pick the strongest vetted set. Starting candidates (each must pass §6):

| Area | Candidate | Notes |
|---|---|---|
| LSP client | `LSP` (sublimelsp) | Required by everything below |
| PHP | `LSP-intelephense` (free tier) | Auto-import through code actions and completion. No licence key and no premium features. Drop it if the free tier shows upgrade reminders (§6). No Phpactor *(owner)* |
| Laravel | `LSP-Laravel` + `laravel/lsp` server | Official Laravel. Routes, views, config, Blade. Runs alongside Intelephense, and the builder should confirm the two don't produce duplicate completions. *(My call: if either one doesn't exist as described or fails vetting, route, view and config completion is dropped. It is not rebuilt as a plugin of our own.)* |
| Blade syntax | `Laravel Blade` | Renamed from "Laravel Blade Highlighter" (that redirect is why it failed to install) |
| TS / React / Next | `LSP-typescript` | Must use the **project's** TypeScript where there is one (spectre aliases TS 6) |
| ESLint | `LSP-eslint` | Flat config (`eslint.config.mjs`) |
| Tailwind | `LSP-tailwindcss` | Tailwind 4 |
| JSON / YAML / CSS / HTML | `LSP-json`, `LSP-yaml`, `LSP-css`, `LSP-html` | Schemas for package.json, compose files and GitHub Actions |
| Python | `LSP-pyright` or `LSP-basedpyright`, plus `LSP-ruff` | Builder picks after vetting. Must find each project's `uv` virtualenv |
| File watching | `LSP-file-watcher-chokidar` | So the language servers notice files changed outside the editor (git checkout, Claude edits) |
| Env / Docker / SQL syntax | `DotENV`, a Dockerfile syntax, `PostgreSQL Syntax Highlighting` | Only if maintained. Drop any that fail |

- **PHP version:** neo requires `^8.4`. The `php` on PATH is Homebrew 8.3, but Homebrew `php@8.5` (8.5.1) is already installed, and it runs neo's `vendor/bin/pint` (verified: Pint 1.29.1). *(My call:)* Point Intelephense at 8.4 so it doesn't flag valid 8.4 syntax. Anything that has to boot neo (the `laravel/lsp` server and Pint) uses `/opt/homebrew/opt/php@8.5/bin/php` explicitly. That means no Docker exec and no toolchain change.
- **Node for language servers:** Sublime started from Finder doesn't see nvm's PATH. The servers must still start reliably, through a pinned Node path or `lsp_utils` settings. Verify by launching Sublime from Finder, not the terminal.
- **Cost of running servers:** only the servers relevant to the open project should start (the LSP default, per-syntax activation). Confirm that memory stays well under VS Code's with neo-crm open.

### 7.4 Navigation, search and keys

- Sublime defaults for Cmd+P (files, plus `@` for symbols and `:` for lines), Cmd+Shift+R (project symbols), Cmd+Shift+F (search across the project), Cmd+D (multi-cursor) and Cmd+S. *(Owner: Cmd+P and Cmd+S are muscle memory.)*
- LSP bindings: F12 go to definition, Ctrl+- jump back, plus find references, rename and code actions (for auto imports) on easy keys. The builder picks them, avoiding conflicts.
- **Cmd+` toggles the bottom terminal panel.** *(Owner.)* This takes over macOS's same-app window cycling inside Sublime; the owner has been told about this trade-off.
- Search, Goto Anything and indexing skip `node_modules/`, `public/build/`, `storage/framework/`, `.git/`, build output (`.next/`, `dist/`), Python caches and virtualenvs (`.venv/`, `__pycache__/`) and lockfiles. Search skips `vendor/`, but indexing **keeps** it so jump-to-definition into Laravel's framework code still works.

### 7.5 Git (read and review only)

- Built-in margin markers (`mini_diff`) and built-in git status in the sidebar.
- **GitSavvy** *(passes on first look; still re-vet)*:
  - inline diff;
  - all-changes diff view, with staging allowed but not required;
  - file and line history;
  - blame;
  - compare commits or branches.

  Configure it so it **never** commits, pushes or fetches on its own.
- **Two-panel side-by-side diff** → our own plugin (§8.1). *(The owner wants both the inline views and the two-panel view.)*

### 7.6 Terminal and Claude

- Bottom terminal panel: `Terminus`, if it passes vetting. Cmd+` toggles it. It opens in the git repo of the active file, falling back to the window's first folder. *(My call: the neo-crm root isn't a git repo, so the repo is the useful working directory.)*
- Claude Code (the `claude` CLI, already installed and used by the owner) runs in that panel, with a command or shortcut to open a Claude terminal tab. *(My call:)* There is one Claude tab per repo, reused when it's already open, and started in that repo so Claude sees the repo's CLAUDE.md and git context.
- **"Ask Claude about this"** → our own plugin (§8.2).
- If a community Claude-for-Sublime package exists and passes §6, the builder may propose it **instead of** §8.2, with the reasons. The default is our own plugin.

### 7.7 Formatting (on demand only)

- **JS/TS/CSS/JSON/MD:** Prettier, using the project's own Prettier and config (`.prettierrc`). Through the LSP if a vetted route exists, otherwise `JsPrettier` if it passes vetting, otherwise a tiny plugin of our own that runs `npx prettier --write` on the current file.
- **PHP:** Pint, using the project's `vendor/bin/pint` and `pint.json`. No Sublime package is known, so it's our own plugin (§8.3).
- **Python:** Ruff format, through LSP-ruff.
- One "Format file" key that picks the right formatter by file type.

### 7.8 Projects

- `neo-crm.sublime-project` in `~/project/neo-crm/`, next to the `.code-workspace`, with `neo` and `spectre` as folders (labels "neo (API)" and "spectre (Frontend)") and the excludes from §7.4. `laravel-rest-api` stays out unless the owner adds it.
- Side projects open as plain folders. No project files are needed.

### 7.9 Markdown and SQL extras (from the reference article; each must pass §6)

- Markdown preview (`MarkdownPreview`, or a lighter vetted alternative) and `MarkdownTOC`.
- `SqlBeautifier` for formatting SQL.
- `SQLTools` is optional. Include it only if it passes vetting, and never store database passwords in plain-text settings. If it can't avoid plain-text passwords, drop it.
- Not wanted: SideBarEnhancements (vet carefully; there's a history of concerns about it), `ImagePreview` (Sublime 4 already opens images), Guna/Gravity/ColorSublime, `Color Highlight` (include only if maintained and light on resources).

## 8. Our own plugins

All of these live in this repo (`~/project/sublime-setup/plugins/`) and get linked or copied into `Packages/User/`. Each one:
- uses only the Sublime API and the Python standard library;
- calls only local `git`, `vendor/bin/pint` (run with the PHP from §7.3), `npx` and macOS `open` (§8.4 fallback only), with arguments passed as a list and never through a shell;
- has no network access;
- is short enough to read in one sitting.

### 8.1 Side-by-side diff

- Command "Diff: Side by Side vs HEAD" and "Diff: Side by Side vs Branch…". The branch version offers a quick list of local branches, defaulting to `main` or `master`. *(My call:)* it compares against `git merge-base <branch> HEAD`, not the branch tip, so only your own changes show.
- Splits the window into two columns:
  - **Left:** a read-only scratch view of `git show <ref>:<path>`, with the same syntax highlighting, titled `<file> @ <ref>`.
  - **Right:** the live, editable file.
- Changes are marked on both sides using Sublime's reference-document API (`View.set_reference_document`), so the built-in markers and inline diff toggle work.
- **Linked scrolling** between the two panels.
- Closing either panel, or running the command again, restores the previous layout.
- Must handle these cleanly, with a status-bar message:
  - a new untracked file (nothing to compare);
  - a deleted or renamed file;
  - a file outside any git repo;
  - a file that isn't on the chosen branch;
  - unsaved changes, since the right side reflects the buffer.
- **Known limit (accepted):** no blank-line padding to keep long changed blocks level. Record that with a `shortcut:` comment.

### 8.2 Ask Claude about this

- Command plus shortcut: sends a reference to the current file and the selected line range (Claude Code's `@path#Lstart-end` form) to the Claude terminal tab for the file's repo (§7.6), opening one if none is open. The path is relative to that repo. It **types** the reference into the prompt; it doesn't submit it.
- No selection means the reference is to the whole file.

### 8.3 Format with Pint (and the formatter dispatcher)

- Runs the nearest `vendor/bin/pint <file>` from the file's Laravel root, then reloads the file.
- Shows a clear status message if Pint isn't found.
- The "Format file" dispatcher (§7.7) sends PHP to Pint, JS/TS to Prettier and Python to Ruff.

### 8.4 Ask Gemini about this

*(Owner: they have a company Google Workspace account with Gemini Pro on gemini.google.com, and company code may go to it.)*

- **Preferred: the Gemini CLI**, in its own Terminus tab per repo, with the same behaviour as §8.2: it types an `@path` reference plus the selected lines, and doesn't submit them.
  - Gemini CLI stopped serving personal Google AI Pro, Ultra and free accounts on 2026-06-18.
  - Organisation access still works, but it needs a Gemini Code Assist Standard or Enterprise licence, or Google Cloud access with `GOOGLE_CLOUD_PROJECT` set.
  - A Workspace Gemini **app** licence may not cover the CLI.
  - So the builder vets `@google/gemini-cli` (§6), then has the owner sign in with the work account.
  - It only goes in if the sign-in works and the Pro model is selectable.
- **Fallback: the browser.** If the CLI sign-in fails:
  - The command puts the question, the file path and the selected code on the clipboard.
  - It then opens `https://gemini.google.com/app` with the system `open` command, adding `authuser=<work email>` if that picks the work account (to be confirmed). The owner pastes it there.
  - The model can't be chosen from the URL, so the owner picks Pro in Gemini's own menu.
  - This uses no network access from the plugin, so §8's network rule holds.
- **Never** point it at `gemini.com`, which is a cryptocurrency exchange, or at any non-Google host.
- **Antigravity CLI is not used:** it installs by piping a remote script into bash, and its licence is unclear, which fails §6. Revisit it only if that changes.

### Tests

Each plugin's non-trivial logic gets a small test, for example ref and path resolution, building the Claude reference string, and finding the Pint root. Use plain `unittest` that runs outside Sublime, with the Sublime API stubbed. Also do one manual check per plugin inside Sublime on a real neo-crm file.

## 9. Current state to reconcile

Installed now (from the 2026-10-21 reset):
- A File Icon
- DotENV
- Dockerfile Syntax Highlighting
- Emmet
- GitSavvy
- JsPrettier (installed unpacked)
- LSP, LSP-eslint, LSP-intelephense, LSP-json, LSP-tailwindcss, LSP-typescript
- MarkdownPreview
- Package Control
- PostgreSQL Syntax Highlighting
- Terminus

`Laravel Blade Highlighter` is listed but never installed, because it was renamed to `Laravel Blade`.

Current user settings are in `~/Library/Application Support/Sublime Text/Packages/User/`:
- `Preferences.sublime-settings`
- `Package Control.sublime-settings`
- `LSP.sublime-settings`
- `lsp_utils.sublime-settings`

`Preferences.sublime-settings` was also edited by something else after it was written. Read it before changing it.

Emmet is installed but wasn't discussed. Keep it only if it passes vetting and doesn't fight LSP completions in JSX and Blade.

**Source of truth:** the final settings files live in this repo (`~/project/sublime-setup/User/`). They're installed into Sublime's `Packages/User/` by a small script that **backs up** whatever is there first. Package Control's `installed_packages` list is generated from the vetted list.

## 10. Done means

- [ ] `docs/vetting.md` lists every package and every downloaded server with its verdict. Nothing installed failed vetting.
- [ ] Sublime starts from Finder with no errors in the console (View → Show Console), and every theme or syntax referenced in the settings exists.
- [ ] In `neo` (PHP and Blade):
  - autocomplete;
  - auto-import of a class;
  - F12 into `vendor/laravel/framework`;
  - route-name and view-name completion (LSP-Laravel), unless it was dropped under §7.3;
  - Pint formats on demand.
- [ ] In `spectre` (TSX):
  - autocomplete;
  - auto-import of a component or hook;
  - go to definition;
  - ESLint diagnostics;
  - Tailwind class completion;
  - Prettier formats on demand using the project config.
- [ ] In one Python project: completion, go to definition, Ruff diagnostics and format, using the project's `uv` virtualenv.
- [ ] Cmd+P, Cmd+Shift+R and Cmd+Shift+F are fast on neo-crm and never show `node_modules`, `storage/framework` or lockfiles.
- [ ] Git:
  - margin markers;
  - GitSavvy inline diff and all-changes view;
  - file history;
  - blame;
  - the side-by-side diff vs HEAD and vs `main`, with linked scrolling.
- [ ] Cmd+` toggles the terminal. Claude starts there. "Ask Claude about this" types a correct `@path#L..` reference.
- [ ] "Ask Gemini about this" works through whichever route §8.4 ended up with: the CLI tab with the work account and Pro, or the clipboard plus gemini.google.com.
- [ ] No auto-save, no format on save, no whitespace changes on save.
- [ ] Memory with neo-crm open and the language servers running is noted, and compared with VS Code on the same workspace.
- [ ] `docs/cheatsheet.md`: one page of the shortcuts that matter, including the ones from §7.4 and the plugin commands.

## 11. Left to the builder

- Exact package choices where §7 gives alternatives, within §6.
- Exact keybindings for LSP actions, formatting and the plugins, as long as they don't conflict with Sublime defaults the owner uses.
- Exact font size and padding values.
- How the install script links or copies files.
- Whether DotENV, the Dockerfile syntax, PostgreSQL syntax, Color Highlight, MarkdownTOC, SQLTools and Emmet stay, decided purely on vetting and performance.
