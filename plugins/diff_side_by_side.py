import os
from typing import Dict, List, Optional, Tuple

import sublime
import sublime_plugin

from .setup_lib import build_env, default_branch, find_repo_root, parse_branches, rel_posix, run

# window id -> {"layout", "left", "right"} (view ids) for the open diff pair
_PAIRS = {}  # type: Dict[int, dict]


def _git(window, args, cwd):
    # type: (sublime.Window, List[str], str) -> Optional[Tuple[int, str, str]]
    settings = sublime.load_settings("SublimeSetup.sublime-settings")
    env = build_env(dict(os.environ), settings.get("path_prepend", []))
    try:
        return run(["git"] + args, cwd, env)
    except FileNotFoundError:
        sublime.status_message("git not found")
    except Exception as e:  # includes subprocess.TimeoutExpired
        sublime.status_message("git failed: {}".format(type(e).__name__))
    return None


def _restore(window):
    pair = _PAIRS.pop(window.id(), None)
    if not pair:
        return
    for v in window.views():
        if v.id() == pair["left"]:
            v.set_scratch(True)
            v.close()
        elif v.id() == pair["right"]:
            v.reset_reference_document()
    window.set_layout(pair["layout"])


def _sync_scroll(window, left, right, last):
    pair = _PAIRS.get(window.id())
    if not (pair and pair["left"] == left.id() and left.is_valid() and right.is_valid()):
        return
    lw, rw = left.window(), right.window()
    if lw is None or rw is None or lw.id() != window.id() or rw.id() != window.id():
        _restore(window)
        # a view dragged to another window is outside _restore's reach
        if left.is_valid():
            left.set_scratch(True)
            left.close()
        if right.is_valid():
            right.reset_reference_document()
        return
    lp, rp = left.viewport_position(), right.viewport_position()
    if lp != last[0]:
        right.set_viewport_position(lp, False)
    elif rp != last[1]:
        left.set_viewport_position(rp, False)
    # re-read both: Sublime clamps to content height, so a longer view can scroll past the shorter one
    # shortcut: polling scroll sync, no padding for uneven blocks; upgrade if Sublime adds a scroll event
    last = (left.viewport_position(), right.viewport_position())
    sublime.set_timeout(lambda: _sync_scroll(window, left, right, last), 100)


def _open_pair(window, view, rel, ref, base_text):
    window.set_layout({"cols": [0.0, 0.5, 1.0], "rows": [0.0, 1.0], "cells": [[0, 0, 1, 1], [1, 0, 2, 1]]})
    window.set_view_index(view, 1, 0)
    window.focus_group(0)
    left = window.new_file()
    left.set_scratch(True)
    left.set_name("{} @ {}".format(rel, ref))
    left.run_command("append", {"characters": base_text})
    left.set_read_only(True)
    left.assign_syntax(view.settings().get("syntax"))
    window.focus_view(view)
    view.set_reference_document(base_text)
    _PAIRS[window.id()]["left"] = left.id()
    _sync_scroll(window, left, view, (left.viewport_position(), view.viewport_position()))


class _DiffBase(sublime_plugin.WindowCommand):
    def _start(self, pick_branch):
        window = self.window
        _restore(window)
        view = window.active_view()
        path = view.file_name() if view else None
        if not path:
            return sublime.status_message("Save the file first")
        root = find_repo_root(path)
        if not root:
            return sublime.status_message("Not in a git repo")
        rel = rel_posix(path, root)
        res = _git(window, ["ls-files", "--error-unmatch", "--", rel], root)
        if res is None:
            return
        if res[0] != 0:
            return sublime.status_message("Untracked file: nothing to compare")
        if not pick_branch:
            return self._show(view, root, rel, "HEAD", "HEAD")
        res = _git(window, ["branch", "--format=%(HEAD)%(refname:short)"], root)
        if res is None:
            return
        names, current = parse_branches(res[1])
        if not names:
            return sublime.status_message("No branches found")
        pre = default_branch(names, current)

        def on_select(i):
            if i < 0 or not view.is_valid() or not window.is_valid():
                return
            branch = names[i]
            mb = _git(window, ["merge-base", branch, "HEAD"], root)
            if mb is None:
                return
            if mb[0] != 0:
                return sublime.status_message("No common ancestor with {}".format(branch))
            self._show(view, root, rel, mb[1].strip(), branch)

        window.show_quick_panel(names, on_select, selected_index=names.index(pre) if pre else -1)

    def _show(self, view, root, rel, base, label):
        window = self.window
        res = _git(window, ["show", "{}:{}".format(base, rel)], root)
        if res is None:
            return
        if res[0] != 0:
            return sublime.status_message("{} doesn't exist at {}".format(rel, label))
        _PAIRS[window.id()] = {"layout": window.layout(), "left": -1, "right": view.id()}
        _open_pair(window, view, rel, label, res[1])
        if view.is_dirty():
            sublime.status_message("(comparing unsaved buffer)")


class SetupDiffVsHeadCommand(_DiffBase):
    def run(self):
        self._start(False)


class SetupDiffVsBranchCommand(_DiffBase):
    def run(self):
        self._start(True)


class SetupDiffListener(sublime_plugin.EventListener):
    def on_pre_close(self, view):
        window = view.window()
        pair = _PAIRS.get(window.id()) if window else None
        if pair and view.id() in (pair["left"], pair["right"]):
            sublime.set_timeout(lambda: _restore(window), 0)
