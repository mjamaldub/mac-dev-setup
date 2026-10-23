import os
from typing import Optional

import sublime
import sublime_plugin

from .setup_lib import agent_ref, build_env, find_repo_root, rel_posix, selection_rows, terminal_cwd, terminal_tag

_PANEL = "Terminus"


def _settings():
    return sublime.load_settings("SublimeSetup.sublime-settings")


def _cwd(window, view):
    # type: (sublime.Window, Optional[sublime.View]) -> Optional[str]
    path = view.file_name() if view else None
    return terminal_cwd(path, window.folders())


def _has_tag(window, tag):
    # type: (sublime.Window, str) -> bool
    # "terminus_view.tag" is set by Terminus's terminus_initialize_view (verified in 0.3.37)
    return any(v.settings().get("terminus_view.tag") == tag for v in window.views())


class SetupToggleTerminalCommand(sublime_plugin.WindowCommand):
    def run(self):
        window = self.window
        if window.find_output_panel(_PANEL):
            return window.run_command("toggle_terminus_panel", {"panel_name": _PANEL})
        cwd = _cwd(window, window.active_view())
        if not cwd:
            return sublime.status_message("No folder or file for the terminal")
        window.run_command(
            "terminus_open",
            {"cwd": cwd, "show_in_panel": True, "panel_name": _PANEL, "focus": True},
        )


class SetupAskAgentCommand(sublime_plugin.WindowCommand):
    def run(self, kind):
        window = self.window
        view = window.active_view()
        path = view.file_name() if view else None
        if not path:
            return sublime.status_message("Save the file first")
        root = find_repo_root(path)
        cwd = root or _cwd(window, view)
        if not cwd:
            return sublime.status_message("No folder for the terminal")
        rel = rel_posix(path, root or cwd)
        rows = selection_rows([
            (view.rowcol(r.begin())[0], view.rowcol(r.end())[0], view.rowcol(r.end())[1])
            for r in view.sel() if not r.empty()
        ])
        tag = terminal_tag(kind, cwd)
        text = agent_ref(kind, rel, rows)

        def send():
            window.run_command("terminus_send_string", {"string": text, "tag": tag})

        if _has_tag(window, tag):
            return send()
        env = build_env(dict(os.environ), _settings().get("path_prepend", []))
        window.run_command("terminus_open", {"cmd": [kind], "cwd": cwd, "env": env, "tag": tag, "title": kind})
        # give the agent CLI time to start before typing into it
        sublime.set_timeout(send, 1500)
