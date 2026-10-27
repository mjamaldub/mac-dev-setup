# Sublime cheat sheet

All custom keys use Control ⌃ (not Command ⌘) unless shown as Cmd.

Open the workspace: `subl "$NEO_CRM_DIR/neo-crm.sublime-project"`. Saving and formatting are manual.

## Find your way

| Key | Does |
|---|---|
| Cmd+P | Go to file. Add `@` for a symbol, `:` for a line, `#` for a word in the file (`Contr@store`, `app.tsx:40`) |
| Cmd+Shift+R | Go to symbol across the project |
| Cmd+Shift+F | Search the whole project (skips node_modules, vendor, lockfiles, build output) |
| Cmd+D | Select the next match of the word (repeat for multi-cursor) |
| Cmd+Shift+P | Command palette (everything below is also there) |

## Code (LSP)

| Key | Does |
|---|---|
| Ctrl+Shift+J | Go to definition |
| Ctrl+- | Jump back |
| Ctrl+Shift+U | Find references |
| Ctrl+Shift+N | Rename symbol |
| Cmd+. | Code actions / quick fix |
| Ctrl+Shift+F | Format file: Pint (PHP), Prettier (JS/TS/CSS/JSON/MD), Ruff (Python). Save first for PHP and Prettier |

## Terminal and AI

| Key | Does |
|---|---|
| Ctrl+Shift+T | Toggle the terminal panel (opens in the file's git repo) |
| Ctrl+Shift+O | New terminal tab in the file's folder (press again for more; drag a tab to split) |
| Ctrl+Shift+L | Ask Claude: types `@file#Lx-y` into a Claude tab for this repo, not submitted |
| Ctrl+Shift+G | Ask Gemini: copies path, lines and code, opens gemini.google.com (account from `GEMINI_AUTHUSER`); paste with Cmd+V |

## Diffs (git stays in the terminal)

| Key / palette | Does |
|---|---|
| Ctrl+Shift+D | Side-by-side diff of this file vs HEAD (close either side to restore the layout) |
| Ctrl+Shift+B | Side-by-side diff vs a branch's merge-base (`main` preselected) |
| `git: diff current file inline` | Inline diff of this file |
| `git: diff` | All changes in the repo |
| `git: File History` | Commits touching this file |
| `git: Line History` | History of the selected lines |
| `git: blame current file` | Blame |

## Markdown

| Key / palette | Does |
|---|---|
| Ctrl+Shift+V | Preview this `.md` file in the browser (offline parser; press again after saving to refresh) |
| `Markdown Preview: Preview in Browser` | Same, from the palette |
| `MarkdownTOC:Insert TOC` | Insert a table of contents at the cursor |
