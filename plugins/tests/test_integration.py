"""In-editor integration tests (run in real Sublime via UnitTesting).

Not covered: real prettier / ruff runs (they need node tooling / the LSP server in the
owner's environment and would make tests non-deterministic); only the dispatch is logic here.
"""
import os
import shutil
import subprocess
import tempfile
from unittest import mock
from urllib.parse import urlparse

import sublime
from unittesting import DeferrableTestCase

from SublimeSetup import agent_terminal, diff_side_by_side

SINGLE = {"cols": [0.0, 1.0], "rows": [0.0, 1.0], "cells": [[0, 0, 1, 1]]}


def git(root, *args):
    subprocess.run(
        ["git", "-c", "user.name=t", "-c", "user.email=t@t", "-c", "commit.gpgsign=false"] + list(args),
        cwd=root, check=True, capture_output=True,
    )


def lines(tag, n=200):
    return "".join("{} line {}\n".format(tag, i) for i in range(n))


class Base(DeferrableTestCase):
    def setUp(self):
        self.tmp = os.path.realpath(tempfile.mkdtemp(prefix="mac-dev-setup-test-"))
        self.addCleanup(shutil.rmtree, self.tmp, True)
        clip = sublime.get_clipboard()
        self.addCleanup(sublime.set_clipboard, clip)
        before = {w.id() for w in sublime.windows()}
        sublime.run_command("new_window")
        yield 300
        self.window = next(w for w in sublime.windows() if w.id() not in before)
        self.window.focus_group(0)

    def tearDown(self):
        w = self.window
        if w.is_valid():
            for v in w.views():
                v.set_scratch(True)
                v.close()
            yield 150  # let the diff listener's deferred restore run first
            w.run_command("close_window")
        yield 100

    def repo(self, files, name="repo"):
        root = os.path.join(self.tmp, name)
        os.makedirs(root)
        git(root, "init", "-q", "-b", "main")
        for rel, text in files.items():
            self.write(root, rel, text)
        git(root, "add", ".")
        git(root, "commit", "-q", "-m", "init")
        return root

    def write(self, root, rel, text):
        p = os.path.join(root, rel)
        os.makedirs(os.path.dirname(p), exist_ok=True)
        with open(p, "w") as f:
            f.write(text)
        return p

    def open(self, path):
        view = self.window.open_file(path)
        yield lambda: not view.is_loading()
        self.window.focus_view(view)
        return view

    def groups(self):
        return self.window.num_groups()


class TestDiffVsHead(Base):
    def test_split_scroll_sync_and_restore(self):
        root = self.repo({"a.txt": lines("old")})
        path = self.write(root, "a.txt", lines("new"))  # modified + saved on disk
        view = yield from self.open(path)
        before = self.window.layout()
        self.window.run_command("setup_diff_vs_head")
        yield 300
        self.assertEqual(self.groups(), 2)
        self.assertEqual(self.window.get_view_index(view)[0], 1)
        left = self.window.active_view_in_group(0)
        self.assertEqual(left.name(), "a.txt @ HEAD")
        self.assertTrue(left.is_read_only())
        self.assertTrue(left.is_scratch())
        self.assertEqual(left.substr(sublime.Region(0, left.size())), lines("old"))
        left.set_viewport_position((0, 600), False)
        yield 400
        self.assertGreater(left.viewport_position()[1], 0)
        self.assertEqual(view.viewport_position()[1], left.viewport_position()[1])
        left.close()
        yield 300
        self.assertEqual(self.groups(), 1)
        self.assertEqual(self.window.layout(), before)

    def test_untracked_file_no_change(self):
        root = self.repo({"a.txt": "x\n"})
        path = self.write(root, "new.txt", "y\n")
        yield from self.open(path)
        with mock.patch.object(sublime, "status_message") as sm:
            self.window.run_command("setup_diff_vs_head")
            yield 300
        self.assertEqual(self.groups(), 1)
        sm.assert_any_call("Untracked file: nothing to compare")

    def test_unsaved_buffer_no_change(self):
        self.window.new_file()
        yield 100
        with mock.patch.object(sublime, "status_message") as sm:
            self.window.run_command("setup_diff_vs_head")
            yield 200
        self.assertEqual(self.groups(), 1)
        sm.assert_any_call("Save the file first")


class TestDiffVsBranch(Base):
    def test_branch_list_default_and_diff_against_merge_base(self):
        root = self.repo({"a.txt": lines("base")})
        git(root, "checkout", "-q", "-b", "feature")
        path = self.write(root, "a.txt", lines("feat"))
        git(root, "commit", "-q", "-am", "feat")
        git(root, "checkout", "-q", "main")
        self.write(root, "other.txt", "o\n")
        git(root, "add", ".")
        git(root, "commit", "-q", "-m", "main moves on")
        git(root, "checkout", "-q", "feature")
        view = yield from self.open(path)
        shown = {}

        def fake_panel(win, items, on_select, flags=0, selected_index=-1, *a, **k):
            shown.update(items=list(items), on_select=on_select, selected=selected_index)

        # The quick panel can't be driven, so Window.show_quick_panel is faked and on_select
        # invoked by hand; branch listing, default and merge-base logic run for real.
        with mock.patch.object(sublime.Window, "show_quick_panel", new=fake_panel):
            self.window.run_command("setup_diff_vs_branch")
            yield 500
        self.assertEqual(sorted(shown["items"]), ["feature", "main"])
        self.assertEqual(shown["items"][shown["selected"]], "main")
        shown["on_select"](shown["items"].index("main"))
        yield 300
        self.assertEqual(self.groups(), 2)
        left = self.window.active_view_in_group(0)
        self.assertEqual(left.name(), "a.txt @ main")
        self.assertEqual(left.substr(sublime.Region(0, left.size())), lines("base"))
        shown["on_select"](-1)  # cancel is a no-op, must not raise


class TestAskAgent(Base):
    def _select(self, view, first, last):
        a = view.text_point(first, 0)
        b = view.line(view.text_point(last, 0)).end()
        view.sel().clear()
        view.sel().add(sublime.Region(a, b))
        return view.substr(sublime.Region(a, b))

    def test_gemini_browser_route(self):
        root = self.repo({"src/a.py": lines("g", 10)})
        view = yield from self.open(os.path.join(root, "src/a.py"))
        picked = self._select(view, 1, 2)
        with mock.patch("SublimeSetup.agent_terminal.run", return_value=(0, "", "")) as run, \
                mock.patch.dict(os.environ, {"GEMINI_AUTHUSER": ""}):
            self.window.run_command("setup_ask_agent", {"kind": "gemini"})
            yield 200
        self.assertEqual(sublime.get_clipboard(), "@src/a.py (lines 2-3)\n```\n{}\n```\n".format(picked))
        args, cwd = run.call_args[0][0], run.call_args[0][1]
        self.assertEqual(args[0], "open")
        self.assertEqual(len(args), 2)
        self.assertEqual(urlparse(args[1]).hostname, "gemini.google.com")
        self.assertTrue(args[1].startswith("https://gemini.google.com/app"))
        self.assertEqual(cwd, root)

    def _spy(self):
        calls = []
        orig = sublime.Window.run_command

        def spy(win, cmd, args=None):
            if cmd.startswith("terminus_"):
                calls.append((cmd, args))
                return
            return orig(win, cmd, args)

        p = mock.patch.object(sublime.Window, "run_command", new=spy)
        p.start()
        self.addCleanup(p.stop)
        return calls

    def test_claude_opens_then_reuses_terminal(self):
        root = self.repo({"a.py": lines("c", 10)})
        view = yield from self.open(os.path.join(root, "a.py"))
        self._select(view, 1, 2)
        calls = self._spy()  # terminus_* never reach Terminus, so the real `claude` CLI never starts
        tag = "claude:" + root
        self.window.run_command("setup_ask_agent", {"kind": "claude"})
        yield 1900
        opens = [a for c, a in calls if c == "terminus_open"]
        self.assertEqual(len(opens), 1)
        self.assertEqual(opens[0]["cmd"], ["claude"])
        self.assertEqual(opens[0]["cwd"], root)
        self.assertEqual(opens[0]["tag"], tag)
        sends = [a for c, a in calls if c == "terminus_send_string"]
        self.assertEqual(sends, [{"string": "@a.py#L2-3 ", "tag": tag}])
        self.assertFalse(sends[0]["string"].endswith("\n"))
        # simulate the terminal view Terminus would have created
        term = self.window.new_file()
        term.settings().set("terminus_view.tag", tag)
        term.set_scratch(True)
        self.window.focus_view(view)
        del calls[:]
        self.window.run_command("setup_ask_agent", {"kind": "claude"})
        yield 200
        self.assertEqual([c for c, _ in calls], ["terminus_send_string"])


class TestFormat(Base):
    def _run(self, view):
        with mock.patch.object(sublime, "status_message") as sm:
            view.run_command("setup_format_file")
        return sm

    def test_dirty_php_blocked(self):
        root = self.repo({"a.php": "<?php\n"})
        path = os.path.join(root, "a.php")
        view = yield from self.open(path)
        view.run_command("append", {"characters": "// x\n"})
        self.assertTrue(view.is_dirty())
        sm = self._run(view)
        sm.assert_called_with("Save the file first")
        yield 200
        with open(path) as f:
            self.assertEqual(f.read(), "<?php\n")

    def test_no_formatter_no_change(self):
        root = self.repo({"a.txt": "hi\n"})
        path = os.path.join(root, "a.txt")
        view = yield from self.open(path)
        sm = self._run(view)
        sm.assert_called_with("No formatter for this file")
        yield 200
        with open(path) as f:
            self.assertEqual(f.read(), "hi\n")
        self.assertEqual(view.substr(sublime.Region(0, view.size())), "hi\n")

    def test_pint_runs_and_buffer_reverts(self):
        php = sublime.load_settings("SublimeSetup.sublime-settings").get("php_binary", "php")
        if not os.path.exists(php):
            self.skipTest("php_binary {} not found".format(php))
        root = self.repo({
            "a.php": "<?php\n$a=1;\n",
            "vendor/bin/pint": "<?php file_put_contents($argv[1], '<?php' . \"\\n\" . '$a = 1;' . \"\\n\");\n",
        })
        os.utime(os.path.join(root, "a.php"), (1, 1))  # saved long ago
        view = yield from self.open(os.path.join(root, "a.php"))
        self.assertFalse(view.is_dirty())
        view.run_command("setup_format_file")
        yield lambda: view.substr(sublime.Region(0, view.size())) == "<?php\n$a = 1;\n"
        self.assertFalse(view.is_dirty())
