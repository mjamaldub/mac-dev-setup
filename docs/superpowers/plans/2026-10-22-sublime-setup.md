# Sublime Text Setup Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Turn Sublime Text 4 into the owner's daily editor for neo-crm and side projects. It should be faster than VS Code and use only vetted, free packages, plus four small plugins of our own.

**Architecture:**
- This repo is the source of truth.
- `User/` holds the settings files. `scripts/install.sh` backs up Sublime's `Packages/User`, then symlinks each repo file into it.
- `plugins/` is symlinked in as its own package, `Packages/SublimeSetup`.
- All plugin logic that can be tested lives in `plugins/setup_lib.py`. It has no `sublime` import and is unit-tested with system Python.
- The command files are thin glue around it and are checked by hand inside Sublime.

**Tech Stack:** Sublime Text 4 (build 4215, plugin host Python 3.8), Package Control, sublimelsp LSP packages, GitSavvy, Terminus, Python `unittest`, bash.

**Spec:** `docs/superpowers/specs/2026-10-22-sublime-setup-design.md` (approved 2026-10-22). Read it before starting any task.

## Global Constraints

- Install nothing before it has a PASS row in `docs/vetting.md`. That covers Sublime packages, language-server downloads and npm packages, and the row records name, version or commit, last-update date, source, advisories checked and verdict (spec §6).
- Free only: no licence, nag or trial. Sublime Text's own unregistered pop-up is accepted (§5).
- `save_on_focus_lost: false`. No format on save. `trim_trailing_white_space_on_save: "none"`. `ensure_newline_at_eof_on_save: false` (§7.2).
- No setting may reference a package, theme or syntax that isn't installed (§5).
- Plugins use only the Sublime API and the Python standard library. They call only local `git`, `vendor/bin/pint` (through the PHP below), `npx --no-install` and macOS `open`. Arguments are always passed as a list, never `shell=True`. Plugins make no network requests (§8).
- PHP for anything that boots neo is `/opt/homebrew/opt/php@8.5/bin/php`. Intelephense's PHP version is `8.4.0` (§7.3).
- Plugin code must run on Python 3.8. Don't use `match`, `str.removeprefix`, `list[str]` or `dict[...]` at runtime (use `typing.List`), or the `X | Y` union syntax.
- GitSavvy never commits, pushes or fetches on its own (§7.5).
- Gemini only ever targets `gemini.google.com`, never `gemini.com` (§8.4).
- Commits have no co-author lines (owner's global rule).
- Restarting Sublime: ask the owner to quit it with Cmd+Q, because `osascript quit` was cancelled earlier. Never force-kill it.

## Review Focus

1. **Sublime launched from Finder has a minimal PATH** (`/usr/bin:/bin:/usr/sbin:/sbin`). `git`, `npx`, `node` and language servers must still be found. Covered by `test_build_env_prepends_paths` (Task 3) and the Finder-launch check in Task 9.
2. **Formatting a file that has unsaved changes.** Pint and Prettier rewrite the file on disk and the buffer reloads, so the unsaved edits would be lost. The command must refuse with "Save the file first". Covered by `test_format_blocker_dirty` (Task 6).
3. **A file outside any git repo,** for example `neo-crm.sublime-project` at the neo-crm root, which isn't a repo. The diff shows a status message, and terminals fall back to the window's first folder. Covered by `test_find_repo_root_none` and `test_terminal_cwd_fallback` (Task 3).
4. **No `main` or `master` branch, or no merge-base with the chosen branch.** The default branch falls back to the first in the list, and a merge-base failure shows a status message instead of an empty diff. Covered by `test_default_branch_fallback` (Task 4).
5. **Paths with spaces** in the `@` reference typed into Claude or Gemini. Spaces are backslash-escaped. Covered by `test_agent_ref_escapes_spaces` (Task 5).

---

### Task 1: Vet every package and server

The deliverable is `docs/vetting.md`. Every later install depends on it. This task doesn't install anything.

**Files:**
- Create: `docs/vetting.md`

**Interfaces:**
- Produces: a markdown table with the header `| Package | Kind | Version/commit | Last update | Source | Advisories checked | Verdict | Notes |`. `Verdict` is exactly `PASS` or `FAIL`. Task 2's test parses the rows marked `PASS`.

- [ ] **Step 1: List the candidates.**
  - Every package in spec §9.
  - Every candidate in §7.3, §7.5, §7.6, §7.7 and §7.9, plus `Monokai++` and `Laravel Blade`.
  - What each LSP package downloads: `intelephense`, `typescript-language-server`, `vscode-eslint` server, `@tailwindcss/language-server`, `basedpyright` or `pyright`, `ruff`, `laravel/lsp`, and `chokidar` (for the file watcher).
  - `@google/gemini-cli`.
- [ ] **Step 2: Check each candidate against the six rules in spec §6.**
  - Use the GitHub repo page and its Security tab, packagecontrol.io, and `npm view <pkg> time.modified` or `npm audit --package-lock-only`, run in a scratch dir, for npm servers.
  - Read the code of small packages (under about 500 lines).
  - Record one row per candidate.
- [ ] **Step 3: Resolve the open choices in the Notes column.**
  - basedpyright vs pyright.
  - JsPrettier vs our own `npx --no-install prettier`.
  - Whether Intelephense's free tier shows any upgrade prompt. If it does, mark it `FAIL`.
  - The Monokai++ colour-scheme and theme resource file names.
  - The Terminus command names and arguments for opening a tagged tab with a `cwd`, toggling the panel and sending a string. Expected to be `terminus_open`, `toggle_terminus_panel` and `terminus_send_string`. Confirm them from the source.
  - The LSP-Laravel settings key for the PHP binary.
  - How `lsp_utils` should find Node when Sublime is started from Finder.
- [ ] **Step 4: Check the Node and PHP paths exist.**
  Run: `ls ~/.nvm/versions/node/v22.22.0/bin/node /opt/homebrew/bin/git /opt/homebrew/opt/php@8.5/bin/php` (find the real `git` with `which git`).
  Expected: all paths exist. Record them in the Notes of a `toolchain` row.
- [ ] **Step 5: Commit.**
  ```bash
  git add docs/vetting.md && git commit -m "docs: vet packages and servers"
  ```
- [ ] **Step 6: Show the owner every FAIL row and the Intelephense verdict, and wait for them to acknowledge before Task 2.**

### Task 2: Settings, packages and install script

**Files:**
- Create:
  - `User/Preferences.sublime-settings`
  - `User/Package Control.sublime-settings`
  - `User/LSP.sublime-settings`
  - `User/lsp_utils.sublime-settings`
  - one `User/LSP-<server>.sublime-settings` per server that passed vetting
  - `User/GitSavvy.sublime-settings`
  - `User/Terminus.sublime-settings`
  - `User/Default (OSX).sublime-keymap`
  - `scripts/install.sh`
- Test:
  - `tests/test_settings.py`
  - `tests/test_install.sh`

**Interfaces:**
- Consumes: the `PASS` rows of `docs/vetting.md` (Task 1).
- Produces:
  - `scripts/install.sh`. It honours `SUBLIME_PACKAGES` (default `~/Library/Application Support/Sublime Text/Packages`) and `BACKUP_ROOT` (default `$HOME`).
  - The keymap file. Tasks 4–7 add their bindings to it.

All `User/` files are **strict JSON** (no comments, no trailing commas), so the tests can use `json.load`.

- [ ] **Step 1: Write the failing tests in `tests/test_settings.py`.**
  ```python
  def test_all_user_files_are_strict_json(self): ...  # json.load every User/*.sublime-* file
  def test_manual_saves_only(self):
      p = load("Preferences.sublime-settings")
      assert p["save_on_focus_lost"] is False
      assert p["trim_trailing_white_space_on_save"] == "none"
      assert p["ensure_newline_at_eof_on_save"] is False
      assert "Monokai" in p["color_scheme"]
  def test_installed_packages_all_passed_vetting(self):
      assert set(load("Package Control.sublime-settings")["installed_packages"]) <= passed_rows("docs/vetting.md") | {"Package Control"}
  def test_intelephense_php_version(self):
      assert load("LSP-intelephense.sublime-settings")["settings"]["intelephense.environment.phpVersion"] == "8.4.0"
  def test_gitsavvy_never_fetches(self): ...  # keys found in Task 1 notes, e.g. fetch-on-status off
  ```
- [ ] **Step 2: Run the settings tests and confirm they fail.**
  Run: `python3 -m unittest tests.test_settings -v`
  Expected: FAIL (files missing).
- [ ] **Step 3: Write the settings files.**
  - Start from the current `~/Library/Application Support/Sublime Text/Packages/User/Preferences.sublime-settings`. Read it first, because it changes outside this work.
  - Apply §7.1, §7.2 and §7.4. Use the exact excludes from §7.4 as `folder_exclude_patterns` and `file_exclude_patterns`. Put `vendor/` in `binary_file_patterns`, not in the folder excludes, so it stays indexed but isn't searched.
  - In `Package Control.sublime-settings`, set `installed_packages` to exactly the `PASS` Sublime packages and set `"remove_orphaned": true`.
  - Keymap: Cmd+` runs `setup_toggle_terminal`, which is added in Task 5. Add an LSP key set (go to definition, back, references, rename, code actions) with no conflicts.
- [ ] **Step 4: Write the failing install test in `tests/test_install.sh`.**
  - Make a temp `SUBLIME_PACKAGES` containing `User/old.txt`, then run `scripts/install.sh`.
  - Assert that `$BACKUP_ROOT/sublime-user-backup-*/old.txt` exists.
  - Assert that `User/Preferences.sublime-settings` is a symlink into this repo.
  - Assert that `SublimeSetup` is a symlink to `plugins/`.
  - Run the script a second time, then assert that it exits 0 and the links are unchanged.
- [ ] **Step 5: Run the install test and confirm it fails.**
  Run: `bash tests/test_install.sh`
  Expected: FAIL (script missing).
- [ ] **Step 6: Implement `scripts/install.sh`.**
  - Use `set -euo pipefail`.
  - Copy all of `User/` to `sublime-user-backup-$(date +%Y%m%d-%H%M%S)` with `cp -R`.
  - Then `ln -sfn` each repo `User/*` file and `plugins` → `SublimeSetup`.
  - Never `rm -rf`.
- [ ] **Step 7: Run both test suites and confirm they pass.**
  Run: `bash tests/test_install.sh && python3 -m unittest tests.test_settings -v`
  Expected: PASS.
- [ ] **Step 8: Install for real and restart Sublime.**
  - Run `bash scripts/install.sh`.
  - Ask the owner to quit Sublime with Cmd+Q and reopen it, then wait about a minute for Package Control.
  - Check `View → Show Console`: no `error` lines, Monokai++ is applied, the failed packages are removed and `Laravel Blade` is present.
- [ ] **Step 9: Commit.**
  ```bash
  git add User scripts tests && git commit -m "feat: vetted settings, packages and install script"
  ```

### Task 3: Shared plugin library

**Files:**
- Create:
  - `plugins/.python-version` (contents `3.8`)
  - `plugins/setup_lib.py`
  - `plugins/SublimeSetup.sublime-settings`
- Test: `tests/test_setup_lib.py` (adds `plugins/` to `sys.path` and does `import setup_lib`)

**Interfaces:**
- Produces, in `setup_lib`:
  - `find_repo_root(path: str) -> Optional[str]`: the nearest ancestor containing `.git` (a directory or a file), or `None`.
  - `rel_posix(path: str, root: str) -> str`
  - `terminal_cwd(file_path: Optional[str], folders: List[str]) -> Optional[str]`: the file's repo root, else `folders[0]`, else `None`.
  - `build_env(base: Dict[str, str], prepend: List[str]) -> Dict[str, str]`: a copy of `base` with the `~`-expanded `prepend` dirs placed in front of `PATH`.
  - `run(args: List[str], cwd: str, env: Dict[str, str]) -> Tuple[int, str, str]`: `subprocess.run` with `shell=False`, captured text output and `timeout=30`.
- `SublimeSetup.sublime-settings` keys:
  - `"path_prepend"`: the Node bin dir and Homebrew bin dir found in Task 1.
  - `"php_binary": "/opt/homebrew/opt/php@8.5/bin/php"`
  - `"gemini_route"`: `"cli"` or `"browser"`, set in Task 7.
  - `"gemini_authuser": ""`

- [ ] **Step 1: Write the failing tests.**
  ```python
  def test_find_repo_root(self):            # tmp/a/.git dir, file tmp/a/b/c.php -> tmp/a
  def test_find_repo_root_gitfile(self):    # tmp/a/.git is a *file* (worktree) -> tmp/a
  def test_find_repo_root_none(self):       # no .git anywhere under tmp -> None
  def test_rel_posix(self):                 assert rel_posix("/r/app/X.php", "/r") == "app/X.php"
  def test_terminal_cwd_fallback(self):     assert terminal_cwd("/nogit/x.json", ["/nogit"]) == "/nogit"
  def test_terminal_cwd_no_file(self):      assert terminal_cwd(None, []) is None
  def test_build_env_prepends_paths(self):
      env = build_env({"PATH": "/usr/bin"}, ["~/n/bin", "/opt/homebrew/bin"])
      assert env["PATH"] == os.path.expanduser("~/n/bin") + ":/opt/homebrew/bin:/usr/bin"
  def test_run_no_shell(self):              assert run(["echo", "$HOME"], "/", {"PATH": "/bin"})[1].strip() == "$HOME"
  ```
- [ ] **Step 2: Run the tests and confirm they fail.**
  Run: `python3 -m unittest tests.test_setup_lib -v`
  Expected: FAIL with `ModuleNotFoundError: setup_lib`.
- [ ] **Step 3: Implement the functions above in `plugins/setup_lib.py`.** Use only the standard library and don't import `sublime`.
- [ ] **Step 4: Run the tests and confirm they pass.**
  Run: `python3 -m unittest tests.test_setup_lib -v`
  Expected: PASS.
- [ ] **Step 5: Commit.**
  ```bash
  git add plugins tests && git commit -m "feat: shared plugin library"
  ```

### Task 4: Side-by-side diff (spec §8.1)

**Files:**
- Modify: `plugins/setup_lib.py`
- Create:
  - `plugins/diff_side_by_side.py`
  - `plugins/Default.sublime-commands` (shared by Tasks 4–7)
- Modify: `User/Default (OSX).sublime-keymap`
- Test: `tests/test_setup_lib.py`

**Interfaces:**
- Consumes: `find_repo_root`, `rel_posix`, `build_env`, `run` (Task 3).
- Produces:
  - `default_branch(branches: List[str], current: str) -> Optional[str]`: `main`, else `master`, else the first branch that isn't `current`, else `None`.
  - `parse_branches(git_branch_output: str) -> Tuple[List[str], str]`: takes the output of `git branch --format=%(HEAD)%(refname:short)` and returns `(names, current)`.
  - Commands `setup_diff_vs_head` and `setup_diff_vs_branch`. Their palette captions are exactly "Diff: Side by Side vs HEAD" and "Diff: Side by Side vs Branch…".

- [ ] **Step 1: Write the failing tests.**
  ```python
  def test_default_branch_main(self):     assert default_branch(["dev", "main"], "dev") == "main"
  def test_default_branch_master(self):   assert default_branch(["master", "x"], "x") == "master"
  def test_default_branch_fallback(self): assert default_branch(["feat", "dev"], "feat") == "dev"
  def test_default_branch_none(self):     assert default_branch(["solo"], "solo") is None
  def test_parse_branches(self):          assert parse_branches("*feat\n main\n") == (["feat", "main"], "feat")
  ```
- [ ] **Step 2: Run the tests and confirm they fail.**
  Run: `python3 -m unittest tests.test_setup_lib -v`
  Expected: FAIL (names undefined).
- [ ] **Step 3: Implement both functions.**
- [ ] **Step 4: Run the tests and confirm they pass.**
  Run: `python3 -m unittest tests.test_setup_lib -v`
  Expected: PASS.
- [ ] **Step 5: Implement `plugins/diff_side_by_side.py`.**
  - **Base ref:**
    - vs HEAD, the base is `HEAD`.
    - vs branch, show a quick panel of the branches, pre-selecting `default_branch`. The base is the output of `git merge-base <branch> HEAD`.
    - A non-zero exit shows the status message "No common ancestor with <branch>".
  - **Messages instead of a diff:** show these status messages and stop.
    - "Not in a git repo" when `find_repo_root` returns `None`.
    - "Untracked file: nothing to compare" when `git ls-files --error-unmatch <rel>` fails.
    - "<rel> doesn't exist at <ref>" when `git show <base>:<rel>` fails.
    - If the view is dirty, add "(comparing unsaved buffer)" to the status after opening.
  - **Layout:**
    - Save `window.layout()`, then set two columns.
    - **Left:** a read-only scratch view in group 0, named `<file> @ <ref>`, with the right view's syntax and the `git show` text.
    - **Right:** the live view in group 1. Call `set_reference_document(base_text)` on it.
  - **Linked scroll:** poll every 100 ms with `sublime.set_timeout` while both views are alive, and copy `viewport_position` from whichever one moved. Add a comment: `# shortcut: polling scroll sync, no padding for uneven blocks; upgrade if Sublime adds a scroll event`.
  - **Restoring the layout:** an `EventListener.on_pre_close` on either view of the pair restores the saved layout and closes the scratch view. Running the command again restores the layout too.
  - Add the two palette entries, and keys `super+k, super+d` (vs HEAD) and `super+k, super+b` (vs branch).
- [ ] **Step 6: Check it by hand in Sublime.**
  - Edit `neo/app/...` controller, then run vs HEAD. Expect two columns, markers on the right, and scrolling that stays in sync. Close the left view and the layout comes back.
  - Run vs branch on a `spectre` file. The quick list shows `main` first.
  - Open a new untracked file and run the command. Expect the untracked status message.
- [ ] **Step 7: Commit.**
  ```bash
  git add plugins tests User && git commit -m "feat: side-by-side git diff"
  ```

### Task 5: Terminal toggle and Ask Claude (spec §7.6, §8.2)

**Files:**
- Modify: `plugins/setup_lib.py`
- Create: `plugins/agent_terminal.py`
- Modify:
  - `plugins/Default.sublime-commands`
  - `User/Default (OSX).sublime-keymap`
- Test: `tests/test_setup_lib.py`

**Interfaces:**
- Consumes: `terminal_cwd`, `find_repo_root`, `rel_posix`, `build_env` (Task 3). The Terminus command names come from the Task 1 notes.
- Produces:
  - `selection_rows(regions: List[Tuple[int, int, int]]) -> List[Tuple[int, int]]`. The input is `(start_row, end_row, end_col)`, 0-based, and only non-empty selections are passed. It returns 1-based inclusive line ranges. If `end_col == 0` and `end_row > start_row`, the last line is dropped.
  - `agent_ref(kind: str, rel: str, rows: List[Tuple[int, int]]) -> str`. `kind` is `"claude"` or `"gemini"`. Spaces in `rel` are escaped as `\ `. The result always ends with a single space.
  - `terminal_tag(kind: str, cwd: str) -> str`, returning `kind + ":" + cwd`.
  - The command `setup_ask_agent` with argument `kind`, and the command `setup_toggle_terminal`.

- [ ] **Step 1: Write the failing tests.**
  ```python
  def test_selection_rows_trailing_newline(self): assert selection_rows([(4, 9, 0)]) == [(5, 9)]
  def test_selection_rows_single(self):           assert selection_rows([(4, 4, 7)]) == [(5, 5)]
  def test_agent_ref_whole_file(self):            assert agent_ref("claude", "app/X.php", []) == "@app/X.php "
  def test_agent_ref_claude_range(self):          assert agent_ref("claude", "a.ts", [(5, 9)]) == "@a.ts#L5-9 "
  def test_agent_ref_claude_one_line(self):       assert agent_ref("claude", "a.ts", [(5, 5)]) == "@a.ts#L5 "
  def test_agent_ref_claude_multi(self):          assert agent_ref("claude", "a.ts", [(1, 2), (8, 8)]) == "@a.ts#L1-2 @a.ts#L8 "
  def test_agent_ref_gemini(self):                assert agent_ref("gemini", "a.ts", [(5, 9)]) == "@a.ts (lines 5-9) "
  def test_agent_ref_escapes_spaces(self):        assert agent_ref("claude", "my dir/a.ts", []) == "@my\\ dir/a.ts "
  def test_terminal_tag(self):                    assert terminal_tag("claude", "/r/neo") == "claude:/r/neo"
  ```
- [ ] **Step 2: Run the tests and confirm they fail.**
  Run: `python3 -m unittest tests.test_setup_lib -v`
  Expected: FAIL.
- [ ] **Step 3: Implement the three functions.**
- [ ] **Step 4: Run the tests and confirm they pass.**
  Run: `python3 -m unittest tests.test_setup_lib -v`
  Expected: PASS.
- [ ] **Step 5: Implement `plugins/agent_terminal.py`.**
  - **`setup_toggle_terminal`:** toggles the Terminus panel. If no plain shell terminal exists yet, it opens one in the panel with `cwd=terminal_cwd(...)`.
  - **`setup_ask_agent(kind)`:**
    - The working directory is the file's repo root, falling back as in `terminal_cwd`.
    - Look for an open terminal tagged `terminal_tag(kind, cwd)`. If there isn't one, open a Terminus tab with that tag, with `cmd` set to `["claude"]` or `["gemini"]` and `env` set to `build_env(os.environ, path_prepend)`, then wait about 1.5 s.
    - Send `agent_ref(...)` with `terminus_send_string`. Never send a newline.
  - Add palette entries "Ask Claude About This" and "Ask Gemini About This".
  - Keys: `super+shift+l` for Claude, `super+shift+g` for Gemini. Check neither conflicts with an existing binding.
- [ ] **Step 6: Check it by hand in Sublime.**
  - In neo-crm, press Cmd+` on a `neo` file. A shell opens in `.../neo`.
  - Select lines 10–14 in a `spectre` file and press the Claude key. A Claude tab opens in `.../spectre` with `@src/...#L10-14 ` typed and not submitted.
  - Press it again. The same tab is reused.
- [ ] **Step 7: Commit.**
  ```bash
  git add plugins tests User && git commit -m "feat: terminal toggle and Ask Claude"
  ```

### Task 6: On-demand formatting (spec §7.7, §8.3)

**Files:**
- Modify: `plugins/setup_lib.py`
- Create: `plugins/format_file.py`
- Modify:
  - `plugins/Default.sublime-commands`
  - `User/Default (OSX).sublime-keymap`
- Test: `tests/test_setup_lib.py`

**Interfaces:**
- Consumes: `build_env`, `run` (Task 3). The JsPrettier verdict comes from Task 1.
- Produces:
  - `find_pint_root(path: str) -> Optional[str]`: the nearest ancestor containing `vendor/bin/pint`.
  - `formatter_for(file_name: str) -> Optional[str]`. Returns `"pint"` for `.php` (but not `.blade.php`), `"prettier"` for `.js .jsx .ts .tsx .css .json .md .mjs .cjs`, `"ruff"` for `.py`, else `None`.
  - `format_blocker(is_dirty: bool, kind: Optional[str]) -> Optional[str]`. Returns `"Save the file first"` if the view is dirty and `kind` is `"pint"` or `"prettier"`, `"No formatter for this file"` if `kind` is `None`, else `None`.
  - The command `setup_format_file`.

- [ ] **Step 1: Write the failing tests.**
  ```python
  def test_find_pint_root(self):        # tmp/neo/vendor/bin/pint exists; tmp/neo/app/X.php -> tmp/neo
  def test_find_pint_root_none(self):   # -> None
  def test_formatter_for(self):
      assert formatter_for("a/X.php") == "pint"
      assert formatter_for("v/x.blade.php") is None
      assert formatter_for("C.tsx") == "prettier"
      assert formatter_for("m.py") == "ruff"
      assert formatter_for("Makefile") is None
  def test_format_blocker_dirty(self):  assert format_blocker(True, "pint") == "Save the file first"
  def test_format_blocker_ruff_dirty_ok(self): assert format_blocker(True, "ruff") is None
  def test_format_blocker_none(self):   assert format_blocker(False, None) == "No formatter for this file"
  ```
- [ ] **Step 2: Run the tests and confirm they fail.**
  Run: `python3 -m unittest tests.test_setup_lib -v`
  Expected: FAIL.
- [ ] **Step 3: Implement the three functions.**
- [ ] **Step 4: Run the tests and confirm they pass.**
  Run: `python3 -m unittest tests.test_setup_lib -v`
  Expected: PASS.
- [ ] **Step 5: Implement `plugins/format_file.py`.**
  - If `format_blocker` returns a message, show it in the status bar and stop.
  - **pint:** run `[php_binary, "vendor/bin/pint", rel]` with `cwd=find_pint_root(...)`. If there's no Pint root, show "Pint not found". If the command fails, show stderr in an output panel. Then `view.run_command("revert")`.
  - **prettier:** use the JsPrettier command if JsPrettier passed vetting. Otherwise run `["npx", "--no-install", "prettier", "--write", rel]` from the file's repo root, then revert.
  - **ruff:** `view.run_command("lsp_format_document")`. This uses LSP, so it works on the buffer, which is why a dirty view is allowed.
  - Palette entry "Format File". Key: `super+alt+f`.
- [ ] **Step 6: Check it by hand in Sublime.**
  - Make a messy edit in a neo PHP file, save it, and press Format. Pint fixes it, and `git -C neo diff` shows only that change.
  - Make an unsaved edit and press Format. The status bar says "Save the file first" and the file is unchanged.
  - Repeat the save-then-format check with a `spectre` `.tsx` file and Prettier.
- [ ] **Step 7: Commit.**
  ```bash
  git add plugins tests User && git commit -m "feat: on-demand format with Pint, Prettier, Ruff"
  ```

### Task 7: Ask Gemini route (spec §8.4)

**Files:**
- Modify:
  - `plugins/setup_lib.py`
  - `plugins/agent_terminal.py`
  - `plugins/SublimeSetup.sublime-settings`
- Test: `tests/test_setup_lib.py`

**Interfaces:**
- Consumes: `setup_ask_agent` (Task 5) and the `@google/gemini-cli` vetting row (Task 1).
- Produces: `gemini_url(authuser: str) -> str`. Returns `"https://gemini.google.com/app"`, with `"?authuser=" + urllib.parse.quote(authuser)` added when `authuser` isn't empty.

- [ ] **Step 1: Try the CLI route.**
  - If `@google/gemini-cli` passed vetting, install it with `npm install -g @google/gemini-cli@<vetted version>`, using nvm's Node v22.22.0.
  - Ask the owner to run `gemini` in a terminal and sign in with the work account. If asked for a project, they set `GOOGLE_CLOUD_PROJECT`.
  - Then confirm `/model` offers a Pro model.
  - Record the result in `docs/vetting.md`.
- [ ] **Step 2: Choose the route.**
  - If Step 1 worked, set `"gemini_route": "cli"`. Task 5's command already covers this, so go to Step 6.
  - Otherwise set `"browser"`, uninstall the CLI, and continue.
- [ ] **Step 3: Write the failing tests.**
  ```python
  def test_gemini_url_plain(self):  assert gemini_url("") == "https://gemini.google.com/app"
  def test_gemini_url_user(self):   assert gemini_url("me@co.com") == "https://gemini.google.com/app?authuser=me%40co.com"
  def test_gemini_url_host(self):   assert urlparse(gemini_url("x")).hostname == "gemini.google.com"
  ```
  Run: `python3 -m unittest tests.test_setup_lib -v`
  Expected: FAIL.
- [ ] **Step 4: Implement the browser route.**
  - Implement `gemini_url`.
  - In `setup_ask_agent`, when `kind == "gemini"` and the route is `browser`, put text on the clipboard with `sublime.set_clipboard` and run `["open", gemini_url(authuser)]`. The text is the relative path, the line ranges and the selected code in a fenced block, or the whole file if there's no selection.
  - Ask the owner for their work email for `gemini_authuser`, and confirm that `authuser` opens the work account.
- [ ] **Step 5: Run the tests and confirm they pass.**
  Run: `python3 -m unittest tests.test_setup_lib -v`
  Expected: PASS.
- [ ] **Step 6: Check it by hand in Sublime.**
  - Select code and press `super+shift+g`.
  - **CLI route:** the reference is typed into the Gemini tab and not submitted.
  - **Browser route:** gemini.google.com opens on the work account, and Cmd+V pastes the code.
- [ ] **Step 7: Commit.**
  ```bash
  git add plugins tests docs && git commit -m "feat: Ask Gemini"
  ```

### Task 8: neo-crm project file (spec §7.8)

**Files:**
- Create: `projects/neo-crm.sublime-project`
- Modify:
  - `scripts/install.sh`: also `ln -sfn` this file to `~/project/neo-crm/neo-crm.sublime-project`, if that path isn't already a regular file.
  - `tests/test_install.sh`
  - `tests/test_settings.py`

- [ ] **Step 1: Write the failing tests.**
  - Extend `test_settings.py` with `test_project_folders`. It loads the project file, asserts the folder paths are exactly `["neo", "spectre"]` and the names are exactly `["neo (API)", "spectre (Frontend)"]`.
  - Extend `test_install.sh`: with `NEO_CRM_DIR` set to a temp dir, the link gets created.
- [ ] **Step 2: Run the tests and confirm they fail.**
  Run: `python3 -m unittest tests.test_settings -v && bash tests/test_install.sh`
  Expected: FAIL.
- [ ] **Step 3: Write the project file and the install step.**
  - Relative folder paths, plus the excludes from §7.4.
  - `NEO_CRM_DIR` defaults to `~/project/neo-crm`.
- [ ] **Step 4: Run the tests, install, and check by hand.**
  Run: the Step 2 commands, which should now PASS. Then run `bash scripts/install.sh`.
  Then open `neo-crm.sublime-project`:
  - both folders appear in the sidebar;
  - Cmd+P `PatientCon` finds the controller quickly;
  - Cmd+Shift+F results never include `node_modules`, `storage/framework`, `vendor` or lockfiles.
- [ ] **Step 5: Commit.**
  ```bash
  git add projects scripts tests && git commit -m "feat: neo-crm project"
  ```

### Task 9: Acceptance pass and cheat sheet (spec §10)

**Files:**
- Create: `docs/cheatsheet.md`
- Modify: `docs/vetting.md`, adding a "Measurements" section.

- [ ] **Step 1: Ask the owner to quit Sublime and launch it from Finder.**
  - Open neo-crm.
  - In `View → Show Console`: no errors, and every LSP server starts. Check `LSP: Troubleshoot Server` for intelephense, LSP-Laravel and typescript.
- [ ] **Step 2: Go through every box in spec §10 on real files, and record pass or fail for each in the Measurements section.**
  - Fix any failure in the task that owns it, and re-run that task's tests.
  - Only completion through LSP-Laravel may be dropped, as §7.3 allows.
- [ ] **Step 3: Measure memory.**
  Run: `ps -axo rss,comm | grep -Ei 'sublime|node|php|intelephense' | awk '{s+=$1} END {print s/1024 " MB"}'` with neo-crm open and the servers running.
  Then ask the owner to open the same workspace in VS Code and run `ps -axo rss,comm | grep -Ei 'code|electron' | awk ...`.
  Record both numbers.
- [ ] **Step 4: Run all tests.**
  Run: `python3 -m unittest discover -s tests -v && bash tests/test_install.sh`
  Expected: all PASS.
- [ ] **Step 5: Write `docs/cheatsheet.md`, one page.**
  - Cmd+P (`@`, `:`, `#`), Cmd+Shift+R, Cmd+Shift+F, Cmd+D.
  - Cmd+` for the terminal, and the LSP keys from Task 2.
  - Diff keys, Claude and Gemini keys, Format.
  - GitSavvy palette commands: inline diff, diff view, file history, line history, blame.
- [ ] **Step 6: Commit.**
  ```bash
  git add docs && git commit -m "docs: acceptance results and cheat sheet"
  ```
