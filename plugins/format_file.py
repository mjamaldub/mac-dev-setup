import os
import subprocess

import sublime
import sublime_plugin

from .setup_lib import build_env, find_pint_root, format_blocker, formatter_for, rel_posix, run

_PANEL = "setup_format"


class SetupFormatFileCommand(sublime_plugin.TextCommand):
    def run(self, edit):
        view = self.view
        path = view.file_name()
        kind = formatter_for(path) if path else None
        blocker = format_blocker(view.is_dirty(), kind)
        if blocker:
            return sublime.status_message(blocker)
        if kind == "ruff":
            return view.run_command("lsp_format_document")
        if kind == "prettier":
            return view.run_command("js_prettier")
        self._pint(path)

    def _pint(self, path):
        # type: (str) -> None
        view = self.view
        root = find_pint_root(path)
        if not root:
            return sublime.status_message("Pint not found")
        settings = sublime.load_settings("SublimeSetup.sublime-settings")
        env = build_env(dict(os.environ), settings.get("path_prepend", []))
        args = [settings.get("php_binary", "php"), "vendor/bin/pint", rel_posix(path, root)]
        try:
            code, out, err = run(args, root, env)
        except FileNotFoundError:
            return sublime.status_message("php not found")
        except subprocess.TimeoutExpired:
            return sublime.status_message("Pint timed out")
        except Exception as e:
            return sublime.status_message("Pint failed: {}".format(type(e).__name__))
        if code != 0:
            window = view.window()
            if window:
                panel = window.create_output_panel(_PANEL)
                panel.run_command("append", {"characters": err or out})
                window.run_command("show_panel", {"panel": "output." + _PANEL})
            return sublime.status_message("Pint failed")
        # revert inside the running TextCommand is often ignored; run it after the command returns
        sublime.set_timeout(lambda: view.run_command("revert"), 0)
