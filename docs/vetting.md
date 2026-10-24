# Vetting (spec section 6, checked 2026-10-22)

Rules: 1 free, 2 maintained (commit/release since ~2025-10, or stable and triaged), 3 reputable source, 4 no known advisories, 5 no surprise network activity, 6 readable when small.
"Advisories checked": GH = repo security-advisories API plus `gh api advisories?affects=`; audit = `npm audit --package-lock-only` on the plugin's own shipped lockfile (`--ignore-scripts`, scratch dir); PC = packagecontrol.io entry.
Dependency rule: a FAIL dependency makes every dependent FAIL. Licence rule: no licence file/metadata is a FAIL. Rows noting "WAIVER candidate" are FAILs the owner may accept; nothing installs them until then. Library dates are the Package Control channel build dates; versions are those installed under Lib/python314.

| Package | Kind | Version/commit | Last update | Source | Advisories checked | Verdict | Notes |
|---|---|---|---|---|---|---|---|
| toolchain | paths | node v22.22.0 | n/a | local | n/a | PASS | node `/Users/muhammadjamal/.nvm/versions/node/v22.22.0/bin/node`; git `/opt/homebrew/bin/git` (= `which git`); php `/opt/homebrew/opt/php@8.5/bin/php`; uv `/Users/muhammadjamal/.local/bin/uv`. All exist. |
| Package Control | package | 4.2.8 | 2026-05-19 | github.com/wbond/package_control (sublimehq) | GH, PC | PASS | MIT, 25.5M installs. |
| A File Icon | package | 4.0.1 | 2026-10-11 | github.com/SublimeText/AFileIcon | GH, PC | PASS | MIT, 516 py lines read, no network code. |
| DotENV | package | 2.0.7 | 2024-03 (GitHub); PC listing 2020-10 | github.com/zaynali53/DotENV | GH, PC | PASS | MIT, syntax only, stable, 1 open issue. |
| Dockerfile Syntax Highlighting | package | 1.6.5 | 2024-06-24 | github.com/asbjornenge/Docker.tmbundle | GH, PC | PASS | MIT, syntax only, stable. |
| Emmet | package | 2.4.5 | 2024-12-09 | github.com/emmetio/sublime-text-plugin | GH, PC | FAIL | Rule 2: no commits since 2024-12, 50 open issues untriaged. Not needed; remove from installed_packages. |
| GitSavvy | package | 2.60.2 | 2026-10-13 | github.com/timbrel/GitSavvy | GH, PC | PASS | MIT. No auto fetch/push/commit setting or code; network only in user-invoked GitHub/GitLab commands (`common/interwebs.py`). |
| JsPrettier | package | 1.92.1 | 2026-04-14 | github.com/jonlabelle/SublimeJsPrettier | GH, PC | PASS | MIT, no network code (only `webbrowser.open` to its own repo). `auto_format_on_save` default false. Chosen over own `npx --no-install prettier`; pin `node_path`. |
| LSP | package | 4070-2.16.0 | 2026-10-18 | github.com/sublimelsp/LSP | GH, PC | FAIL | Rule 4 via dependency: mdpopups needs Jinja2 3.1.3. MIT, 87 open issues, actively triaged. WAIVER candidate: Jinja2 GHSA-cpwx-vrp4-4pq7, GHSA-gmj6-6f8f-6699, GHSA-h75v-3vvj-5mfj, GHSA-q2x7-8rv6-6q7h. |
| LSP-eslint | package | 2.4.0 (server 3.0.34 prebuilt) | 2026-07-23 | github.com/sublimelsp/LSP-eslint | GH, audit (package.json deps: 0; no lockfile in repo) | FAIL | Server ships prebuilt, no `npm ci`. Rule 4 via dependency on LSP. WAIVER candidate: LSP (Jinja2 GHSA-cpwx-vrp4-4pq7, GHSA-gmj6-6f8f-6699, GHSA-h75v-3vvj-5mfj, GHSA-q2x7-8rv6-6q7h). |
| LSP-intelephense | package | v1.6.5 / intelephense 1.18.5 | 2026-06-22 | github.com/sublimelsp/LSP-intelephense | GH none; audit 14 findings (9 high, 5 moderate) | FAIL | Rules 4+6 (free tier accepted by spec 7.3). Closed-source server cannot be read; shipped lock has 14 findings: protobufjs, braces (GHSA-vfj7-8cjw-p6xm, high, stack-exhaustion DoS, no patched version, unreachable in practice: patterns come from owner config), micromatch, fast-glob, basic-ftp/proxy-agent, @opentelemetry, applicationinsights; plus Jinja2 dep. Free tier shows no upgrade/licence prompt. WAIVER candidate: braces GHSA-vfj7-8cjw-p6xm; WAIVER candidate: Jinja2 GHSA-cpwx-vrp4-4pq7, GHSA-gmj6-6f8f-6699, GHSA-h75v-3vvj-5mfj, GHSA-q2x7-8rv6-6q7h. |
| LSP-json | package | 1.23.0 | 2026-09-23 | github.com/sublimelsp/LSP-json | GH, audit 4 high | FAIL | Rule 4: braces, micromatch, find-yarn-workspace-root, patch-package (postinstall). Likely build-time only, unproven. WAIVER candidate. WAIVER candidate: braces GHSA-vfj7-8cjw-p6xm (stack-exhaustion DoS, no patch, unreachable); dependency on LSP: Jinja2 GHSA-cpwx-vrp4-4pq7, GHSA-gmj6-6f8f-6699, GHSA-h75v-3vvj-5mfj, GHSA-q2x7-8rv6-6q7h. |
| LSP-tailwindcss | package | 0.2.16 / @tailwindcss/language-server 0.14.29 | 2026-08-03 | github.com/sublimelsp/LSP-tailwindcss | GH, audit 0 | FAIL | npm latest is 0.16.0, plugin pins 0.14.29. Rule 4 via dependency on LSP. WAIVER candidate: LSP (Jinja2 GHSA-cpwx-vrp4-4pq7, GHSA-gmj6-6f8f-6699, GHSA-h75v-3vvj-5mfj, GHSA-q2x7-8rv6-6q7h). |
| LSP-typescript | package | 3.2.2 / typescript-language-server 6.0.1 + typescript 6.0.3 | 2026-10-15 | github.com/sublimelsp/LSP-typescript | GH, audit 0 | FAIL | Project TS via `tsserver.path` (per project). Rule 4 via dependency on LSP. WAIVER candidate: LSP (Jinja2 GHSA-cpwx-vrp4-4pq7, GHSA-gmj6-6f8f-6699, GHSA-h75v-3vvj-5mfj, GHSA-q2x7-8rv6-6q7h). |
| LSP-yaml | package | 1.1.2 / yaml-language-server 2.0.0 | 2026-10-10 | github.com/sublimelsp/LSP-yaml | GH, audit 0 | FAIL | GitHub licence NOASSERTION, LICENSE file present. Rule 4 via dependency on LSP. WAIVER candidate: LSP (Jinja2 GHSA-cpwx-vrp4-4pq7, GHSA-gmj6-6f8f-6699, GHSA-h75v-3vvj-5mfj, GHSA-q2x7-8rv6-6q7h). |
| LSP-css | package | 1.3.0 | 2026-05-29 | github.com/sublimelsp/LSP-css | GH, audit 0 | FAIL | Rule 4 via dependency on LSP. WAIVER candidate: LSP (Jinja2 GHSA-cpwx-vrp4-4pq7, GHSA-gmj6-6f8f-6699, GHSA-h75v-3vvj-5mfj, GHSA-q2x7-8rv6-6q7h). |
| LSP-html | package | v1.5.0 | 2026-05-29 | github.com/sublimelsp/LSP-html | GH, audit 0 | FAIL | Rule 4 via dependency on LSP. WAIVER candidate: LSP (Jinja2 GHSA-cpwx-vrp4-4pq7, GHSA-gmj6-6f8f-6699, GHSA-h75v-3vvj-5mfj, GHSA-q2x7-8rv6-6q7h). |
| LSP-pyright | package | 1.5.6 / pyright 1.1.414 | 2026-09-13 | github.com/sublimelsp/LSP-pyright | GH, audit 0 | FAIL | Server clean. FAIL only via Jinja2 dep. Preferred over basedpyright (Microsoft vendor, 39.8k installs vs 3k). WAIVER candidate: Jinja2 GHSA-cpwx-vrp4-4pq7, GHSA-gmj6-6f8f-6699, GHSA-h75v-3vvj-5mfj, GHSA-q2x7-8rv6-6q7h. |
| LSP-basedpyright | package | 1.3.4 / basedpyright 1.40.2 | 2026-10-11 | github.com/sublimelsp/LSP-basedpyright | GH, audit 0 | FAIL | Same Jinja2 reason; not chosen. WAIVER candidate: Jinja2 GHSA-cpwx-vrp4-4pq7, GHSA-gmj6-6f8f-6699, GHSA-h75v-3vvj-5mfj, GHSA-q2x7-8rv6-6q7h. |
| LSP-ruff | package | 3.2.16 / ruff 0.17.1 | 2026-10-21 | github.com/sublimelsp/LSP-ruff | GH none for ruff | FAIL | ruff from PyPI via `uv sync --frozen`. Rule 4 via dependency on LSP. WAIVER candidate: LSP (Jinja2 GHSA-cpwx-vrp4-4pq7, GHSA-gmj6-6f8f-6699, GHSA-h75v-3vvj-5mfj, GHSA-q2x7-8rv6-6q7h). |
| LSP-Laravel | package | v0.1.1 (files identical to vetted fa9c0ef) / laravel/lsp v0.0.32 | 2026-07-30 (lsp pushed 2026-10-15) | github.com/laravel/sublime-extension, github.com/laravel/lsp | GH none | FAIL | MIT, official Laravel org. Conditions: downloads 55MB binary with no checksum, rechecks every 2h; set `server_path` to a sha256-verified manual binary. Source of lsp has no network/telemetry code, binary not verified against source. Rule 4 via dependency on LSP. WAIVER candidate: LSP (Jinja2 GHSA-cpwx-vrp4-4pq7, GHSA-gmj6-6f8f-6699, GHSA-h75v-3vvj-5mfj, GHSA-q2x7-8rv6-6q7h). |
| LSP-file-watcher-chokidar | package | v1.1.6 / chokidar 3.6.0 | 2026-05-29 | github.com/sublimelsp/LSP-file-watcher-chokidar | GH, audit 2 high | FAIL | Rule 4: chokidar 3.6.0 via braces GHSA-vfj7-8cjw-p6xm (stack-exhaustion DoS on deeply nested globs, no patched version, unreachable: globs from owner config). Optional. WAIVER candidate: braces GHSA-vfj7-8cjw-p6xm. |
| lsp_utils | library | 3.7.6 | 2026-06-04 | github.com/sublimelsp/lsp_utils | GH, PC | PASS | See Notes for Node strategy. |
| sublime_lib | library | 2.2.1 | 2025-12 | github.com/SublimeText/sublime_lib | OSV (api.osv.dev) 0 vulns for installed version | PASS |  |
| Jinja2 | library | 3.1.3 (py3.8/3.13/3.14); also 2.10.1 (py3.3) | 2024-01-10 (channel build; packagecontrol/jinja2 repo last push 2019-07-11) | github.com/packagecontrol/jinja2 | OSV (api.osv.dev) + GH | FAIL | OSV for 3.1.3: GHSA-cpwx-vrp4-4pq7 (CVE-2025-27516, fixed 3.1.6), GHSA-gmj6-6f8f-6699 (CVE-2024-56201, fixed 3.1.5), GHSA-q2x7-8rv6-6q7h (CVE-2024-56326, fixed 3.1.5), GHSA-h75v-3vvj-5mfj (CVE-2024-34064, fixed 3.1.4). Default Package Control channel offers no build >=3.1.6 (only 3.1.3 and 2.10.1). Sandbox escapes need attacker-controlled templates; mdpopups/LSP render only plugin-owned templates. Fix needs a channel build >=3.1.6. WAIVER candidate. |
| jmespath | library | 1.1.0 | 2025 | github.com/jmespath/jmespath.py | OSV (api.osv.dev) 0 vulns for installed version | PASS |  |
| markupsafe | library | 3.0.4 | 2025 | github.com/pallets/markupsafe | OSV (api.osv.dev) 0 vulns for installed version | PASS |  |
| typing_extensions | library | 4.16.0 | 2026 | github.com/python/typing_extensions | OSV (api.osv.dev) 0 vulns for installed version | PASS |  |
| more-itertools | library | 10.5.0 | 2024-10 | github.com/more-itertools/more-itertools | GH | PASS | Stable, no advisories. |
| ptyprocess | library | 0.7.0 | 2020 | github.com/pexpect/ptyprocess | OSV (api.osv.dev) 0 vulns for installed version | PASS | Stable, tiny. Terminus dep. |
| pyte | library | 0.8.2 | 2024 | github.com/selectel/pyte | OSV (api.osv.dev) 0 vulns for installed version | PASS | Terminus dep. |
| wcwidth | library | 0.2.14 | 2025 | github.com/jquast/wcwidth | OSV (api.osv.dev) 0 vulns for installed version | PASS | Terminus dep. |
| bracex | library | 3.1 | 2026-10-11 | github.com/facelessuser/bracex | OSV (api.osv.dev) 0 vulns for this version | PASS | wcmatch dep. |
| markdown | library | 3.11.2 | 2026-10-19 | github.com/Python-Markdown/markdown | OSV (api.osv.dev) 0 vulns for this version | PASS | mdpopups dep. |
| mdpopups | library | 5.1.2 | 2026-04-02 | github.com/facelessuser/sublime-markdown-popups | OSV (api.osv.dev) 0 vulns for this version | PASS | LSP hover popups; depends on Jinja2, markdown, pygments, pymdown-extensions. |
| orjson | library | 3.13.0 | not given in channel for this build (channel carries 3.10.15 builds dated 2025-01-18) | github.com/ijl/orjson | OSV (api.osv.dev) 0 vulns for this version | PASS | Installed 3.13.0; Rust-compiled wheel. PASS on OSV clean for 3.13.0. |
| pygments | library | 2.21.0 | 2026-08-17 | github.com/pygments/pygments | OSV (api.osv.dev) 0 vulns for this version | PASS | mdpopups dep. |
| pymdown_extensions | library | 12.3 | 2026-10-14 | github.com/facelessuser/pymdown-extensions | OSV (api.osv.dev) 0 vulns for this version | PASS | mdpopups dep. |
| pyyaml | library | 6.0.3 | 2025-09-25 | github.com/yaml/pyyaml | OSV (api.osv.dev) 0 vulns for this version | PASS | Also provides `_yaml`. |
| wcmatch | library | 11.1 | 2026-10-10 | github.com/facelessuser/wcmatch | OSV (api.osv.dev) 0 vulns for this version | PASS | mdpopups dep. |
| MarkdownPreview | package | 3.2.0 | 2026-03-21 | github.com/facelessuser/MarkdownPreview | GH, PC | PASS | Condition: `enabled_parsers: ["markdown"]`; default also enables github/gitlab parsers which send document text to api.github.com / gitlab.com. KaTeX/mermaid output pulls CDN assets when enabled. |
| MarkdownTOC | package | 4.3.1 | 2026-09-28 | github.com/naokazuterada/MarkdownTOC | GH, PC | PASS | MIT, 964 py lines read, no network code. |
| PostgreSQL Syntax Highlighting | package | 1.0.6 | 2024-12-13 | github.com/tkopets/sublime-postgresql-syntax | GH, PC | FAIL | Rule 1: no LICENSE file, GitHub licence empty, README says "BSD compatible license". Syntax only, 0 issues. WAIVER candidate: no licence. |
| UnitTesting | package | 1.12.2 | 2026-10-22 | github.com/SublimeText/UnitTesting | GH, source read | PASS | MIT, 113★, used by LSP/GitSavvy CI. Runtime (`plugin.py`, `unittesting/`) has no network/subprocess code; `shell=True` only in CI scripts `sbin/`, `docker/` (never loaded). Deps: coverage (PyPI, OSV 0), sublime_aio (packagecontrol, MIT). Test-only. |
| Terminus | package | 0.3.37 | 2025-12-16 | github.com/randy3k/Terminus | GH, PC | PASS | MIT, no network code. Commands: `terminus_open` (cmd, shell_cmd, cwd, tag, title, show_in_panel, panel_name, focus, auto_close), `toggle_terminus_panel` (panel_name, cycle, hide_active), `terminus_send_string` (string, tag, visible_only, bracketed). |
| Monokai++ | package | v2.0.4 | 2022-06-29 | github.com/dcasella/monokai-plusplus | GH, PC | PASS | MIT, data only (colour scheme), stable. File `themes/Monokai++.tmTheme`; no Sublime UI theme, keep built-in Adaptive. Confirm installed path after install. |
| Laravel Blade | package | HEAD | 2025-05-01 | github.com/SublimeText/Blade | GH, PC | PASS | MIT, syntax + completions. Replaces old name "Laravel Blade Highlighter" (remove it from installed_packages). |
| SqlBeautifier | package | 1.1.3 | 2017 | github.com/zsong/SqlBeautifier | GH, PC | FAIL | Rule 2: abandoned. |
| SQLTools | package | 0.9.12 | 2020 | code.mteixeira.dev/SublimeText-SQLTools (mtxr repo archived) | GH, PC | FAIL | Rule 2: repo archived. |
| Color Highlight | package | 1.2.4 | 2026-09-21 | github.com/SublimeText/ColorHighlight | GH, PC | PASS | MIT, 2158 py lines, no network code. Optional; resource cost not measured. |
| SideBarEnhancements | package | 12.0.6 | 2026-07-17 | github.com/titoBouzout/SideBarEnhancements | GH, PC | FAIL | Rule 1: no licence file. WAIVER candidate: no licence. Also not wanted by owner. |
| intelephense | server | 1.18.5 | 2026 | npmjs.com/package/intelephense | GH none; audit via LSP-intelephense lock | FAIL | See LSP-intelephense row. |
| typescript-language-server | server | 6.0.1 (+typescript 6.0.3) | 2026 | npmjs.com/package/typescript-language-server | GH none, audit 0 | PASS |  |
| vscode-eslint server | server | 3.0.34 | 2026 | github.com/microsoft/vscode-eslint | GH none | PASS | Shipped prebuilt by LSP-eslint. |
| @tailwindcss/language-server | server | 0.14.29 | 2026 | npmjs.com/package/@tailwindcss/language-server | GH none, audit 0 | PASS |  |
| pyright | server | 1.1.414 | 2026 | npmjs.com/package/pyright | GH none, audit 0 | PASS | Server PASS while wrapper LSP-pyright is FAIL (Jinja2); installable only via the wrapper, so effectively blocked. fsevents install script (optional dep). |
| basedpyright | server | 1.40.2 | 2026 | npmjs.com/package/basedpyright | GH none, audit 0 | PASS | Server PASS, wrapper LSP-basedpyright FAIL via Jinja2. |
| ruff | server | 0.17.1 | 2026 | pypi.org/project/ruff | GH none | PASS |  |
| laravel/lsp | server | v0.0.32 | 2026-10-15 | github.com/laravel/lsp | GH none | PASS | See LSP-Laravel row. Boots project PHP and reads `.env`. |
| chokidar | server | 3.6.0 (npm latest 6.0.0) | 2024 | npmjs.com/package/chokidar | GH none, audit 2 high via braces | FAIL | See LSP-file-watcher-chokidar row. |
| @google/gemini-cli | server | 0.65.0 | 2026-10-21 | github.com/google-gemini/gemini-cli | GH, audit 0 | PASS | Apache-2.0. GHSA-wpqr-6v78-jr5g (critical RCE) affects <0.39.1 only; 2025 prompt-injection flaw fixed in 0.1.14. Native deps @github/keytar, node-pty. |
| tmux | terminal | 3.8 | 2026 | github.com/tmux/tmux (Homebrew) | GH | PASS | ISC. CVE-2026-11623 fixed after 3.6a. `allow-passthrough off`. |
| fzf | terminal | 0.74.5 | 2026 | github.com/junegunn/fzf (Homebrew) | GH | PASS | MIT. CVE-2026-53433 affects `--listen` in 0.73.1; `--listen` not used. |
| Ghostty | terminal | 1.3.1 | 2026 | ghostty.org (Homebrew cask) | GH | PASS | MIT. CVE-2026-26982 fixed in 1.3.0. clipboard-read = ask, paste protection on. |
| lazygit | terminal | 0.66.2 | 2026 | github.com/jesseduffield/lazygit (Homebrew) | GH | PASS | MIT. All listed fixes are in <=0.48. |
| bat | terminal | 0.26.1 | 2026 | github.com/sharkdp/bat (Homebrew) | GH | PASS | MIT/Apache-2.0. |
| zoxide | terminal | 0.10.0 | 2026 | github.com/ajeetdsouza/zoxide (Homebrew) | GH | PASS | MIT. |
| eza | terminal | 0.23.5 | 2026 | github.com/eza-community/eza (Homebrew) | GH | PASS | EUPL-1.2. |
| git-delta | terminal | 0.20.1 | 2026 | github.com/dandavison/delta (Homebrew) | GH | PASS | MIT. |
| hurl | terminal | 8.0.1 | 2026 | github.com/Orange-OpenSource/hurl (Homebrew) | GH | PASS | Apache-2.0. |
| posting | terminal | 2.11.2 | 2026 | github.com/darrenburns/posting (Homebrew) | GH | PASS | Apache-2.0. |
| ripgrep | terminal | 15.2.0 | 2026 | github.com/BurntSushi/ripgrep (Homebrew) | GH | PASS | MIT/Unlicense. Already installed. |

## Notes

- **Intelephense free tier**: no startup or popup upgrade/licence prompt; licence UI messages fire only when a licence key is present. Premium requests (documentLink, codeLens, inlayHint, typeDefinition, declaration, implementation, typeHierarchy) return RequestFailed "Licence required"; rename and codeAction return null silently. So rename and code-action auto-import are unavailable; only completion `insertUseDeclaration` works. Telemetry default false; only phone-home endpoint is intelephense.com/activate, with a key. Verdict: no prompt-based FAIL, but the package FAILs on advisories and closed-source licence. https://intelephense.com/terms ; https://github.com/sublimelsp/LSP-intelephense
- **braces advisory** GHSA-vfj7-8cjw-p6xm is a stack-exhaustion DoS on deeply nested glob patterns (vulnerable <=3.0.3, which is npm latest; no patched version). Unreachable in practice here: patterns come from the owner's own config. https://github.com/advisories/GHSA-vfj7-8cjw-p6xm
- **Jinja2** advisories: https://github.com/advisories/GHSA-cpwx-vrp4-4pq7 , https://github.com/advisories/GHSA-gmj6-6f8f-6699 , https://github.com/advisories/GHSA-h75v-3vvj-5mfj , https://github.com/advisories/GHSA-q2x7-8rv6-6q7h , OSV query https://api.osv.dev/v1/query , https://github.com/advisories/GHSA-g3rq-g295-4j3m , https://github.com/advisories/GHSA-h5c8-rqwp-cp95 . Channel build list: https://github.com/packagecontrol/channel/blob/main/repository.json
- **pyright vs basedpyright**: both servers audit clean and are PASS as servers, while the wrappers LSP-pyright/LSP-basedpyright are FAIL via Jinja2; pick LSP-pyright (Microsoft vendor, far wider use) if the Jinja2 waiver is granted. https://packagecontrol.io/packages/LSP-pyright
- **JsPrettier vs npx prettier**: JsPrettier, with `node_path` pinned to the nvm node above and prettier resolved from project `node_modules/.bin`. https://github.com/jonlabelle/SublimeJsPrettier
- **lsp_utils Node under Finder launch**: `nodejs_runtime` supports only `system` and `local`. `system` uses Sublime's PATH, which lacks nvm node under Finder; `local` downloads a non-standard Node 24.15.0 build without checksum. Recommended: `["system"]` and expose PATH to GUI apps (LaunchAgent or `launchctl setenv PATH`), or override `command` per package with the absolute node path. uv is downloaded from github.com/astral-sh/uv if not on PATH, so expose `~/.local/bin` too. https://github.com/sublimelsp/lsp_utils
- **LSP-Laravel**: downloads `server-v0.0.32-arm64-darwin` from the latest release of laravel/lsp; sha256 `61574921e252f477151efc4c6b714bf8175d33e3a0da95ae9bc2a9fd02b69765` is published by GitHub for verification. PHP binary key is `initialization_options.phpCommand` (argv array, e.g. `["/opt/homebrew/opt/php@8.5/bin/php"]`). Applies only when `artisan` is in `workspace_folders[0]`, so `neo` must be the first project folder. https://github.com/laravel/sublime-extension , https://github.com/laravel/lsp/releases
- **MarkdownPreview** network behaviour: https://github.com/facelessuser/MarkdownPreview
- **Terminus** command names confirmed from `terminus/commands.py`: https://github.com/randy3k/Terminus
- **Monokai++** files: https://github.com/dcasella/monokai-plusplus/tree/master/themes
- **gemini-cli** advisory: https://github.com/advisories/GHSA-wpqr-6v78-jr5g

## Waiver candidates

- Jinja2 (and so LSP and every LSP-* wrapper that depends on it: LSP-eslint, -typescript, -tailwindcss, -yaml, -css, -html, -ruff, -Laravel, -pyright, -basedpyright, -intelephense, -json): risk low. Sandbox breakouts need attacker-controlled templates; none exist. Clean fix is a channel build >=3.1.6.
- LSP-intelephense / intelephense: low-moderate. Closed-source binary is the real cost; braces DoS unreachable. PHP intelligence is core.
- LSP-json: low. braces/micromatch/patch-package are build-time.
- LSP-file-watcher-chokidar / chokidar: low. braces DoS needs crafted globs from the owner's own config; optional.
- PostgreSQL Syntax Highlighting: low. Syntax only; README says BSD-compatible, no licence file.
- SideBarEnhancements: low. No licence; unwanted, simply drop.
- Rejected terminal tools: kitty (six 2026 CVEs incl. render-time RCE), bruno (Electron), Yaak (paid for commercial use).
- Dropped, not waiver candidates: Emmet, SqlBeautifier, SQLTools.

## Owner waivers (2026-10-22)

Owner rule: open source + widely used + maintained + pinned version + no surprise network activity = acceptable for local single-user use, even with advisories not reachable locally. A row listed here as WAIVED may be installed as if it were PASS.

- WAIVED: Jinja2 3.1.3, LSP, and every LSP-* wrapper listed above (via Jinja2).
- WAIVED: LSP-intelephense / intelephense (closed source; explicit owner choice, already used in VS Code).
- WAIVED: LSP-json, LSP-file-watcher-chokidar / chokidar (braces DoS unreachable).
- WAIVED: PostgreSQL Syntax Highlighting (no licence file).
- WAIVED (owner, 2026-10-23): LSP-Laravel auto-download of laravel/lsp. Owner chose auto-updates over a pinned binary. Downloads come over HTTPS from laravel/lsp GitHub releases (same origin as the published sha256, so a manual check added little), recheck every 2h. Earlier condition (sha256-verified `server_path`) dropped.
- WAIVED (owner, 2026-10-24): Package Control `auto_upgrade` on for every package. Owner prefers fixes arriving on their own over staying on the vetted versions; new versions are not re-vetted.
- Not installed: Emmet, SqlBeautifier, SQLTools, SideBarEnhancements (remove from installed_packages).
