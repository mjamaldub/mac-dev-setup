import glob
import json
import os
import re
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
USER = os.path.join(ROOT, "User")


def load(name):
    with open(os.path.join(USER, name), encoding="utf-8") as f:
        return json.load(f)


def passed_rows(path):
    """Names with a PASS verdict, plus names the Owner waivers section marks WAIVED."""
    with open(os.path.join(ROOT, path), encoding="utf-8") as f:
        text = f.read()
    rows = {}
    for line in text.splitlines():
        cells = [c.strip() for c in line.strip().strip("|").split(" | ")]
        if line.startswith("|") and len(cells) == 8 and cells[6] in ("PASS", "FAIL"):
            rows[cells[0]] = (cells[6], cells[7])
    ok = {n for n, (v, _) in rows.items() if v == "PASS"}
    waived = text.split("## Owner waivers", 1)[-1]
    for line in waived.splitlines():
        if not line.startswith("- WAIVED:"):
            continue
        for n in rows:
            if re.search(r"(?<![\w+-])" + re.escape(n) + r"(?![\w-])", line):
                ok.add(n)
        if "every LSP-*" in line:  # wrappers that fail only through the Jinja2 dependency
            ok |= {n for n, (v, note) in rows.items() if n.startswith("LSP-") and "Jinja2" in note}
    return ok


class TestSettings(unittest.TestCase):
    def test_all_user_files_are_strict_json(self):
        files = glob.glob(os.path.join(USER, "*.sublime-*"))
        self.assertTrue(files)
        for p in files:
            with open(p, encoding="utf-8") as f:
                json.load(f)

    def test_manual_saves_only(self):
        p = load("Preferences.sublime-settings")
        self.assertIs(p["save_on_focus_lost"], False)
        self.assertEqual(p["trim_trailing_white_space_on_save"], "none")
        self.assertIs(p["ensure_newline_at_eof_on_save"], False)
        self.assertIn("Monokai", p["color_scheme"])

    def test_sidebar_uses_a_file_icon_theme(self):
        # "" is Sublime's plain built-in set; the theme ships inside the A File Icon package
        p = load("Preferences.sublime-settings")
        self.assertEqual(p["file_icon_theme"], "A File Icon.sublime-file-icons")
        self.assertIn("A File Icon", load("Package Control.sublime-settings")["installed_packages"])

    def test_installed_packages_all_passed_vetting(self):
        pk = load("Package Control.sublime-settings")
        self.assertIs(pk["remove_orphaned"], True)
        self.assertIs(pk["auto_upgrade"], True)  # owner waiver 2026-10-24 in vetting.md
        allowed = passed_rows("docs/vetting.md") | {"Package Control"}
        self.assertLessEqual(set(pk["installed_packages"]), allowed)
        for gone in ("Emmet", "SqlBeautifier", "SQLTools", "SideBarEnhancements",
                     "Laravel Blade Highlighter"):
            self.assertNotIn(gone, pk["installed_packages"])

    def test_intelephense_php_version(self):
        if "LSP-intelephense" not in passed_rows("docs/vetting.md"):
            self.skipTest("LSP-intelephense not PASS/WAIVED")
        s = load("LSP-intelephense.sublime-settings")["settings"]
        self.assertEqual(s["intelephense.environment.phpVersion"], "8.4.0")

    def test_laravel_lsp_boots_neo_with_php_8_5(self):
        s = load("LSP-Laravel.sublime-settings")
        self.assertEqual(s["server_path"], "auto")  # owner chose auto-updates (vetting.md waivers)
        self.assertEqual(s["initialization_options"]["phpCommand"], ["/opt/homebrew/opt/php@8.5/bin/php"])

    def test_gitsavvy_never_fetches(self):
        g = load("GitSavvy.sublime-settings")
        self.assertIs(g["fetch_new_remotes"], False)
        self.assertIs(g["commit_on_close"], False)

    def test_lsp_utils_uses_system_node(self):
        self.assertEqual(load("lsp_utils.sublime-settings")["nodejs_runtime"], ["system"])

    def test_markdown_preview_markdown_parser_only(self):
        self.assertEqual(load("MarkdownPreview.sublime-settings")["enabled_parsers"], ["markdown"])

    def test_keymap_has_no_duplicate_keys(self):
        seen = []
        for b in load("Default (OSX).sublime-keymap"):
            k = (tuple(b["keys"]), json.dumps(b.get("context"), sort_keys=True))
            self.assertNotIn(k, seen)
            seen.append(k)

    def test_project_folders(self):
        with open(os.path.join(ROOT, "projects", "neo-crm.sublime-project"), encoding="utf-8") as f:
            folders = json.load(f)["folders"]
        self.assertEqual([x["path"] for x in folders], ["neo", "spectre"])
        self.assertEqual([x["name"] for x in folders], ["neo (API)", "spectre (Frontend)"])


if __name__ == "__main__":
    unittest.main()
