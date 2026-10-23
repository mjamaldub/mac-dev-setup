"""Keybinding checks against the keymaps Sublime actually loaded.

A test cannot press a physical key (Sublime has no key-injection API), so this checks every
link after the keypress: our key resolves to our command (User keymap loads last and wins),
it shadows no default or package binding, it is not a macOS system shortcut, and the
command it names exists. The commands' behaviour is covered in test_integration.py.
"""
import re
from unittest import TestCase

import sublime
import sublime_plugin

USER_KEYMAP = "Packages/User/Default (OSX).sublime-keymap"
KEYMAP_NAMES = ("Default.sublime-keymap", "Default (OSX).sublime-keymap")
CHAR_NAMES = {".": "period", "-": "minus", "`": "backquote", ",": "comma", "/": "forward_slash",
              "\\": "backslash", ";": "semicolon", "'": "quote", "=": "equals", "[": "open_bracket",
              "]": "close_bracket", " ": "space"}
MODIFIERS = ("ctrl", "alt", "shift", "super")
MOD_ALIASES = {"primary": "super", "command": "super", "cmd": "super", "option": "alt", "control": "ctrl"}
# macOS takes these before any app sees them
MACOS_RESERVED = {"super+backquote", "super+tab", "super+space", "ctrl+space", "super+h", "super+alt+h",
                  "super+m", "super+q", "super+alt+d", "super+alt+escape", "super+ctrl+f", "super+ctrl+q",
                  "super+shift+3", "super+shift+4", "super+shift+5", "ctrl+up", "ctrl+down",
                  "ctrl+left", "ctrl+right", "super+ctrl+space", "super+shift+q"}
LSP_CLASSES = {"lsp_symbol_definition": "LspSymbolDefinitionCommand",
               "lsp_symbol_references": "LspSymbolReferencesCommand",
               "lsp_symbol_rename": "LspSymbolRenameCommand",
               "lsp_code_actions": "LspCodeActionsCommand"}


def norm(key):
    parts = key.split("+")
    if parts[-1] == "":  # "ctrl++"
        parts = parts[:-2] + ["plus"]
    *mods, last = parts
    mods = [MOD_ALIASES.get(m, m) for m in mods]
    last = CHAR_NAMES.get(last, last)
    return "+".join(sorted(mods, key=MODIFIERS.index) + [last])


def keys_of(binding):
    return tuple(norm(k) for k in binding.get("keys", []))


def command_names():
    names = set()
    for cls in (sublime_plugin.application_command_classes + sublime_plugin.window_command_classes
                + sublime_plugin.text_command_classes):
        name = "_".join(p.lower() for p in sublime_plugin.split_identifier(cls.__name__))
        names.add(name[:-8] if name.endswith("_command") else name)
    return names


class TestKeybindings(TestCase):
    @classmethod
    def setUpClass(cls):
        cls.ours = sublime.decode_value(sublime.load_resource(USER_KEYMAP))
        cls.others = {}
        for res in sublime.find_resources("*.sublime-keymap"):
            if res == USER_KEYMAP or res.rsplit("/", 1)[-1] not in KEYMAP_NAMES:
                continue
            for b in sublime.decode_value(sublime.load_resource(res)):
                cls.others.setdefault(keys_of(b), []).append((res, b.get("command")))

    def test_keymaps_loaded(self):
        self.assertGreater(len(self.others), 300)  # guards against a parse/lookup regression
        self.assertIn((norm("super+shift+f"),), self.others)  # Find in Files is still there

    def test_user_keymap_is_the_one_sublime_loads(self):
        self.assertIn(USER_KEYMAP, sublime.find_resources("Default (OSX).sublime-keymap"))
        self.assertGreater(len(self.ours), 0)

    def test_every_key_is_one_press(self):
        for b in self.ours:
            self.assertEqual(len(b["keys"]), 1, b)

    def test_no_key_bound_twice_in_user_keymap(self):
        seen = [keys_of(b) for b in self.ours]
        self.assertEqual(len(seen), len(set(seen)))

    def test_no_conflict_with_default_or_package_bindings(self):
        for b in self.ours:
            k = keys_of(b)
            hits = [h for h in self.others.get(k, []) if h[1] != b["command"]]
            self.assertEqual(hits, [], "{} -> {} shadows {}".format(k, b["command"], hits))
            chords = [o for o in self.others if len(o) > len(k) and o[:len(k)] == k]
            self.assertEqual(chords, [], "{} blocks chords {}".format(k, chords))

    def test_not_a_macos_system_shortcut(self):
        for b in self.ours:
            self.assertNotIn(keys_of(b)[0], {norm(k) for k in MACOS_RESERVED}, b)

    def test_no_function_keys(self):
        # F1-F12 are brightness/volume/media keys on a Mac unless fn is held
        for b in self.ours:
            self.assertNotRegex(keys_of(b)[0], r"(^|\+)f[0-9]+$", b)

    def test_key_names_are_valid(self):
        valid_last = re.compile(r"^([a-z0-9]|f([1-9]|1[0-9]|20)|" + "|".join(CHAR_NAMES.values())
                                + r"|plus|up|down|left|right|enter|escape|tab|backspace|delete)$")
        for b in self.ours:
            *mods, last = keys_of(b)[0].split("+")
            self.assertTrue(set(mods) <= set(MODIFIERS), b)
            self.assertRegex(last, valid_last)

    def test_setup_commands_exist(self):
        names = command_names()
        for b in self.ours:
            if b["command"].startswith("setup_"):
                self.assertIn(b["command"], names)

    def test_ask_agent_kinds(self):
        kinds = sorted(b["args"]["kind"] for b in self.ours if b["command"] == "setup_ask_agent")
        self.assertEqual(kinds, ["claude", "gemini"])

    def test_terminus_commands_exist_in_terminus_package(self):
        src = "".join(sublime.load_resource(r) for r in sublime.find_resources("*.py")
                      if r.startswith("Packages/Terminus/"))
        bound = [b for b in self.ours if b["command"].startswith("terminus_")]
        self.assertTrue(bound)
        for b in bound:
            cls = "".join(p.title() for p in b["command"].split("_")) + "Command"
            self.assertIn("class " + cls + "(", src)

    def test_lsp_commands_and_context_exist_in_lsp_package(self):
        src = "".join(sublime.load_resource(r) for r in sublime.find_resources("*.py")
                      if r.startswith("Packages/LSP/"))
        for b in self.ours:
            if b["command"].startswith("lsp_"):
                self.assertIn("class " + LSP_CLASSES[b["command"]] + "(", src)
                for ctx in b.get("context", []):
                    self.assertIn(ctx["key"], src)
