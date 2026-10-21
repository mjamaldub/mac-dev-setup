# Vetting (spec section 6, checked 2026-10-22)

Rules: 1 free, 2 maintained (commit/release since ~2025-10, or stable and triaged), 3 reputable source, 4 no known advisories, 5 no surprise network activity, 6 readable when small.
"Advisories checked": GH = repo security-advisories API plus `gh api advisories?affects=`; audit = `npm audit --package-lock-only` on the plugin's own shipped lockfile (`--ignore-scripts`, scratch dir); PC = packagecontrol.io entry.
Rows marked WAIVER are strict rule-4 FAILs the owner may choose to accept; nothing installs them until then.

| Package | Kind | Version/commit | Last update | Source | Advisories checked | Verdict | Notes |
|---|---|---|---|---|---|---|---|
| toolchain | paths | node v22.22.0 | n/a | local | n/a | PASS | node `/Users/muhammadjamal/.nvm/versions/node/v22.22.0/bin/node`; git `/opt/homebrew/bin/git` (= `which git`); php `/opt/homebrew/opt/php@8.5/bin/php`; uv `/Users/muhammadjamal/.local/bin/uv`. All exist. |
| Package Control | package | 4.2.8 | 2026-05-19 | github.com/wbond/package_control (sublimehq) | GH, PC | PASS | MIT, 25.5M installs. |
| A File Icon | package | 4.0.1 | 2026-10-11 | github.com/SublimeText/AFileIcon | GH, PC | PASS | MIT, 516 py lines read, no network code. |
| DotENV | package | latest PC | 2024-03 | github.com/zaynali53/DotENV | GH, PC | PASS | MIT, syntax only, stable, 1 open issue. |
| Dockerfile Syntax Highlighting | package | latest PC | 2024-06-24 | github.com/asbjornenge/Docker.tmbundle | GH, PC | PASS | MIT, syntax only, stable. |
| Emmet | package | latest PC | 2024-12-09 | github.com/emmetio/sublime-text-plugin | GH, PC | FAIL | Rule 2: no commits since 2024-12, 50 open issues untriaged. Not needed; remove from installed_packages. |
| GitSavvy | package | 2.60.2 | 2026-10-13 | github.com/timbrel/GitSavvy | GH, PC | PASS | MIT. No auto fetch/push/commit setting or code; network only in user-invoked GitHub/GitLab commands (`common/interwebs.py`). |
| JsPrettier | package | 1.92.1 | 2026-04-14 | github.com/jonlabelle/SublimeJsPrettier | GH, PC | PASS | MIT, no network code (only `webbrowser.open` to its own repo). `auto_format_on_save` default false. Chosen over own `npx --no-install prettier`; pin `node_path`. |
| LSP | package | 4070-2.16.0 | 2026-10-18 | github.com/sublimelsp/LSP | GH, PC | PASS | MIT, 87 open issues, actively triaged. Depends on mdpopups, which pulls Jinja2 (see Jinja2 row). |
| LSP-eslint | package | 2.4.0 (server 3.0.34 prebuilt) | 2026-07-23 | github.com/sublimelsp/LSP-eslint | GH, audit (package.json deps: 0; no lockfile in repo) | PASS | Server ships prebuilt, no `npm ci`. |
| LSP-intelephense | package | v1.6.5 / intelephense 1.18.5 | 2026-06-22 | github.com/sublimelsp/LSP-intelephense | GH none; audit 14 findings (9 high, 5 moderate) | FAIL | Rule 1/4/6 and Jinja2 dep. Server is closed-source proprietary freeware ("SEE LICENSE IN LICENSE.txt"). Shipped lock: protobufjs, braces (GHSA-vfj7-8cjw-p6xm, high, no patched version), micromatch, fast-glob, basic-ftp/proxy-agent, @opentelemetry, applicationinsights. WAIVER candidate. Free tier shows no upgrade/licence prompt. |
| LSP-json | package | 1.23.0 | 2026-09-23 | github.com/sublimelsp/LSP-json | GH, audit 4 high | FAIL | Rule 4: braces, micromatch, find-yarn-workspace-root, patch-package (postinstall). Likely build-time only, unproven. WAIVER candidate. |
| LSP-tailwindcss | package | 0.2.16 / @tailwindcss/language-server 0.14.29 | 2026-08-03 | github.com/sublimelsp/LSP-tailwindcss | GH, audit 0 | PASS | npm latest is 0.16.0, plugin pins 0.14.29. |
| LSP-typescript | package | 3.2.2 / typescript-language-server 6.0.1 + typescript 6.0.3 | 2026-10-15 | github.com/sublimelsp/LSP-typescript | GH, audit 0 | PASS | Project TS via `tsserver.path` (per project). |
| LSP-yaml | package | 1.1.2 / yaml-language-server 2.0.0 | 2026-10-10 | github.com/sublimelsp/LSP-yaml | GH, audit 0 | PASS | GitHub licence NOASSERTION, LICENSE file present. |
| LSP-css | package | 1.3.0 | 2026-05-29 | github.com/sublimelsp/LSP-css | GH, audit 0 | PASS | |
| LSP-html | package | v1.5.0 | 2026-05-29 | github.com/sublimelsp/LSP-html | GH, audit 0 | PASS | |
| LSP-pyright | package | 1.5.6 / pyright 1.1.414 | 2026-09-13 | github.com/sublimelsp/LSP-pyright | GH, audit 0 | FAIL | Server clean. Fails only on Jinja2 dep (strict rule 4). WAIVER candidate; preferred over basedpyright (Microsoft vendor, 39.8k installs vs 3k). |
| LSP-basedpyright | package | 1.3.4 / basedpyright 1.40.2 | 2026-10-11 | github.com/sublimelsp/LSP-basedpyright | GH, audit 0 | FAIL | Same Jinja2 reason. Not chosen. |
| LSP-ruff | package | 3.2.16 / ruff 0.17.1 | 2026-10-21 | github.com/sublimelsp/LSP-ruff | GH none for ruff | PASS | ruff from PyPI via `uv sync --frozen`. |
| LSP-Laravel | package | tag-less, sublime-extension HEAD / laravel/lsp v0.0.32 | 2026-07-30 (lsp pushed 2026-10-15) | github.com/laravel/sublime-extension, github.com/laravel/lsp | GH none | PASS | MIT, official Laravel org. Conditions: downloads 55MB binary with no checksum, rechecks every 2h; set `server_path` to a sha256-verified manual binary. Source of lsp has no network/telemetry code, binary not verified against source. |
| LSP-file-watcher-chokidar | package | v1.1.6 / chokidar 3.6.0 | 2026-05-29 | github.com/sublimelsp/LSP-file-watcher-chokidar | GH, audit 2 high | FAIL | Rule 4: chokidar 3.6.0 via braces. WAIVER candidate; optional. |
| lsp_utils | library | 3.7.6 | 2026-06-04 | github.com/sublimelsp/lsp_utils | GH, PC | PASS | See Notes for Node strategy. |
| sublime_lib | library | 2.2.1 | 2025-12 | github.com/SublimeText/sublime_lib | PC, GH | PASS | |
| Jinja2 | library | 3.1.3 (py3.8/3.13/3.14) | 2024 | github.com/packagecontrol/jinja2 | GH advisories | FAIL | Rule 4: GHSA-q2x7-8rv6-6q7h (<=3.1.4, medium) applies, plus the older 2.10.1 build (py3.3) has GHSA-g3rq-g295-4j3m and GHSA-h5c8-rqwp-cp95. Template engine fed with plugin-owned templates. Already installed as a transitive dependency. WAIVER candidate. |
| jmespath | library | 1.1.0 | 2025 | github.com/jmespath/jmespath.py | GH | PASS | |
| markupsafe | library | 3.0.4 | 2025 | github.com/pallets/markupsafe | GH | PASS | |
| typing_extensions | library | 4.16.0 | 2026 | github.com/python/typing_extensions | GH | PASS | |
| more-itertools | library | 10.5.0 | 2024-10 | github.com/more-itertools/more-itertools | GH | PASS | Stable, no advisories. |
| ptyprocess | library | 0.7.0 | 2020 | github.com/pexpect/ptyprocess | GH | PASS | Stable, tiny. Terminus dep. |
| pyte | library | 0.8.2 | 2024 | github.com/selectel/pyte | GH | PASS | Terminus dep. |
| wcwidth | library | 0.2.14 | 2025 | github.com/jquast/wcwidth | GH | PASS | Terminus dep. |
| MarkdownPreview | package | 3.2.0 | 2026-03-21 | github.com/facelessuser/MarkdownPreview | GH, PC | PASS | Condition: `enabled_parsers: ["markdown"]`; default also enables github/gitlab parsers which send document text to api.github.com / gitlab.com. KaTeX/mermaid output pulls CDN assets when enabled. |
| MarkdownTOC | package | 4.3.1 | 2026-09-28 | github.com/naokazuterada/MarkdownTOC | GH, PC | PASS | MIT, 964 py lines read, no network code. |
| PostgreSQL Syntax Highlighting | package | 1.0.6 | 2024-12-13 | github.com/Rodolphe/sublime-postgresql | GH, PC | PASS | No LICENSE file; README says "BSD compatible license". Syntax only, free. |
| Terminus | package | 0.3.37 | 2025-12-16 | github.com/randy3k/Terminus | GH, PC | PASS | MIT, no network code. Commands: `terminus_open` (cmd, shell_cmd, cwd, tag, title, show_in_panel, panel_name, focus, auto_close), `toggle_terminus_panel` (panel_name, cycle, hide_active), `terminus_send_string` (string, tag, visible_only, bracketed). |
| Monokai++ | package | v2.0.4 | 2022-06-29 | github.com/dcasella/monokai-plusplus | GH, PC | PASS | MIT, data only (colour scheme), stable. File `themes/Monokai++.tmTheme`; no Sublime UI theme, keep built-in Adaptive. Confirm installed path after install. |
| Laravel Blade | package | HEAD | 2025-05-01 | github.com/SublimeText/Blade | GH, PC | PASS | MIT, syntax + completions. Replaces old name "Laravel Blade Highlighter" (remove it from installed_packages). |
| SqlBeautifier | package | 2014 release | 2017 | github.com/mtxr/SublimeText-SQL-Beautifier | GH, PC | FAIL | Rule 2: abandoned. |
| SQLTools | package | last release 2019 | 2020 | github.com/mtxr/SublimeText-SQLTools | GH, PC | FAIL | Rule 2: repo archived. |
| Color Highlight | package | latest PC | 2026-09-21 | github.com/Monnoroch/ColorHighlight | GH, PC | PASS | MIT, 2158 py lines, no network code. Optional; resource cost not measured. |
| SideBarEnhancements | package | latest PC | 2026-07-17 | github.com/titoBouzout/SideBarEnhancements | GH, PC | FAIL | Rule 1: no licence file; also not wanted by owner. |
| intelephense | server | 1.18.5 | 2026 | npmjs.com/package/intelephense | GH none; audit via LSP-intelephense lock | FAIL | See LSP-intelephense row. |
| typescript-language-server | server | 6.0.1 (+typescript 6.0.3) | 2026 | npmjs.com/package/typescript-language-server | GH none, audit 0 | PASS | |
| vscode-eslint server | server | 3.0.34 | 2026 | github.com/microsoft/vscode-eslint | GH none | PASS | Shipped prebuilt by LSP-eslint. |
| @tailwindcss/language-server | server | 0.14.29 | 2026 | npmjs.com/package/@tailwindcss/language-server | GH none, audit 0 | PASS | |
| pyright | server | 1.1.414 | 2026 | npmjs.com/package/pyright | GH none, audit 0 | PASS | Has fsevents install script (optional dep). Blocked only via wrapper (Jinja2). |
| basedpyright | server | 1.40.2 | 2026 | npmjs.com/package/basedpyright | GH none, audit 0 | PASS | As pyright. |
| ruff | server | 0.17.1 | 2026 | pypi.org/project/ruff | GH none | PASS | |
| laravel/lsp | server | v0.0.32 | 2026-10-15 | github.com/laravel/lsp | GH none | PASS | See LSP-Laravel row. Boots project PHP and reads `.env`. |
| chokidar | server | 3.6.0 (npm latest 6.0.0) | 2024 | npmjs.com/package/chokidar | GH none, audit 2 high via braces | FAIL | See LSP-file-watcher-chokidar row. |
| @google/gemini-cli | server | 0.65.0 | 2026-10-21 | github.com/google-gemini/gemini-cli | GH, audit 0 | PASS | Apache-2.0. GHSA-wpqr-6v78-jr5g (critical RCE) affects <0.39.1 only; 2025 prompt-injection flaw fixed in 0.1.14. Native deps @github/keytar, node-pty. |

## Notes

- **Intelephense free tier**: no startup or popup upgrade/licence prompt; licence UI messages fire only when a licence key is present. Premium requests (documentLink, codeLens, inlayHint, typeDefinition, declaration, implementation, typeHierarchy) return RequestFailed "Licence required"; rename and codeAction return null silently. So rename and code-action auto-import are unavailable; only completion `insertUseDeclaration` works. Telemetry default false; only phone-home endpoint is intelephense.com/activate, with a key. Verdict: no prompt-based FAIL, but the package FAILs on advisories and closed-source licence. https://intelephense.com/terms ; https://github.com/sublimelsp/LSP-intelephense
- **braces advisory** GHSA-vfj7-8cjw-p6xm has no patched version, so it cannot be fixed by waiting for an update. https://github.com/advisories/GHSA-vfj7-8cjw-p6xm
- **Jinja2** advisories: https://github.com/advisories/GHSA-q2x7-8rv6-6q7h , https://github.com/advisories/GHSA-g3rq-g295-4j3m , https://github.com/advisories/GHSA-h5c8-rqwp-cp95 . Channel build list: https://github.com/packagecontrol/channel/blob/main/repository.json
- **pyright vs basedpyright**: both servers audit clean; pick LSP-pyright (Microsoft vendor, far wider use) if the Jinja2 waiver is granted. https://packagecontrol.io/packages/LSP-pyright
- **JsPrettier vs npx prettier**: JsPrettier, with `node_path` pinned to the nvm node above and prettier resolved from project `node_modules/.bin`. https://github.com/jonlabelle/SublimeJsPrettier
- **lsp_utils Node under Finder launch**: `nodejs_runtime` supports only `system` and `local`. `system` uses Sublime's PATH, which lacks nvm node under Finder; `local` downloads a non-standard Node 24.15.0 build without checksum. Recommended: `["system"]` and expose PATH to GUI apps (LaunchAgent or `launchctl setenv PATH`), or override `command` per package with the absolute node path. uv is downloaded from github.com/astral-sh/uv if not on PATH, so expose `~/.local/bin` too. https://github.com/sublimelsp/lsp_utils
- **LSP-Laravel**: downloads `server-v0.0.32-arm64-darwin` from the latest release of laravel/lsp; sha256 `61574921e252f477151efc4c6b714bf8175d33e3a0da95ae9bc2a9fd02b69765` is published by GitHub for verification. PHP binary key is `initialization_options.phpCommand` (argv array, e.g. `["/opt/homebrew/opt/php@8.5/bin/php"]`). Applies only when `artisan` is in `workspace_folders[0]`, so `neo` must be the first project folder. https://github.com/laravel/sublime-extension , https://github.com/laravel/lsp/releases
- **MarkdownPreview** network behaviour: https://github.com/facelessuser/MarkdownPreview
- **Terminus** command names confirmed from `terminus/commands.py`: https://github.com/randy3k/Terminus
- **Monokai++** files: https://github.com/dcasella/monokai-plusplus/tree/master/themes
- **gemini-cli** advisory: https://github.com/advisories/GHSA-wpqr-6v78-jr5g
