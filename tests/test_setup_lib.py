import os
import sys
import tempfile
import unittest
from urllib.parse import urlparse

sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "plugins"))

from setup_lib import build_env, default_branch, find_repo_root, parse_branches, rel_posix, run, terminal_cwd, selection_rows, agent_ref, terminal_tag, find_pint_root, formatter_for, format_blocker, gemini_url, nvm_default_bin  # noqa: E402


class FindRepoRootTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.base = os.path.realpath(self.tmp.name)

    def test_find_repo_root(self):
        repo = os.path.join(self.base, "a")
        os.makedirs(os.path.join(repo, ".git"))
        os.makedirs(os.path.join(repo, "b"))
        src = os.path.join(repo, "b", "c.php")
        open(src, "w").close()
        self.assertEqual(find_repo_root(src), repo)
        self.assertEqual(find_repo_root(os.path.join(repo, "b")), repo)

    def test_find_repo_root_gitfile(self):
        repo = os.path.join(self.base, "a")
        os.makedirs(os.path.join(repo, "b"))
        with open(os.path.join(repo, ".git"), "w") as f:
            f.write("gitdir: /elsewhere/.git/worktrees/a\n")
        src = os.path.join(repo, "b", "c.php")
        open(src, "w").close()
        self.assertEqual(find_repo_root(src), repo)

    def test_find_repo_root_none(self):
        nested = os.path.join(self.base, "x", "y")
        os.makedirs(nested)
        src = os.path.join(nested, "z.txt")
        open(src, "w").close()
        self.assertIsNone(find_repo_root(src))


class RelPosixTests(unittest.TestCase):
    def test_rel_posix(self):
        self.assertEqual(rel_posix("/r/app/X.php", "/r"), "app/X.php")


class TerminalCwdTests(unittest.TestCase):
    def test_terminal_cwd_fallback(self):
        self.assertEqual(terminal_cwd("/nogit/x.json", ["/nogit"]), "/nogit")

    def test_terminal_cwd_no_file(self):
        self.assertIsNone(terminal_cwd(None, []))


class BuildEnvTests(unittest.TestCase):
    def test_build_env_prepends_paths(self):
        base = {"PATH": "/usr/bin"}
        env = build_env(base, ["~/n/bin", "/opt/homebrew/bin"])
        self.assertEqual(env["PATH"], os.path.expanduser("~/n/bin") + ":/opt/homebrew/bin:/usr/bin")
        self.assertEqual(base, {"PATH": "/usr/bin"})

    def test_build_env_without_path(self):
        env = build_env({}, ["/opt/homebrew/bin"])
        self.assertEqual(env["PATH"], "/opt/homebrew/bin")

    def test_build_env_skips_entries_already_on_path(self):
        env = build_env({"PATH": "/opt/homebrew/bin:/usr/bin"}, ["/n/bin", "/opt/homebrew/bin"])
        self.assertEqual(env["PATH"], "/n/bin:/opt/homebrew/bin:/usr/bin")


class NvmDefaultBinTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.nvm = self.tmp.name
        for v in ("v22.1.0", "v24.9.0", "v24.22.1", "v25.6.0"):
            os.makedirs(os.path.join(self.nvm, "versions", "node", v, "bin"))
        os.makedirs(os.path.join(self.nvm, "alias", "lts"))

    def alias(self, name, value):
        with open(os.path.join(self.nvm, "alias", name), "w") as f:
            f.write(value + "\n")

    def bin(self, v):
        return os.path.join(self.nvm, "versions", "node", v, "bin")

    def test_major_picks_newest_patch(self):
        self.alias("default", "24")
        self.assertEqual(nvm_default_bin(self.nvm), self.bin("v24.22.1"))

    def test_exact_version(self):
        self.alias("default", "v22.1.0")
        self.assertEqual(nvm_default_bin(self.nvm), self.bin("v22.1.0"))

    def test_follows_lts_alias_chain(self):
        self.alias("default", "lts/*")
        self.alias("lts/*", "lts/krypton")
        self.alias("lts/krypton", "v24.22.1")
        self.assertEqual(nvm_default_bin(self.nvm), self.bin("v24.22.1"))

    def test_node_means_newest(self):
        self.alias("default", "node")
        self.assertEqual(nvm_default_bin(self.nvm), self.bin("v25.6.0"))

    def test_none_without_default_or_match(self):
        self.assertIsNone(nvm_default_bin(self.nvm))
        self.alias("default", "18")
        self.assertIsNone(nvm_default_bin(self.nvm))
        self.assertIsNone(nvm_default_bin(os.path.join(self.nvm, "missing")))


class RunTests(unittest.TestCase):
    def test_run_no_shell(self):
        self.assertEqual(run(["echo", "$HOME"], "/", {"PATH": "/bin"})[1].strip(), "$HOME")


class BranchTests(unittest.TestCase):
    def test_default_branch_main(self):
        self.assertEqual(default_branch(["dev", "main"], "dev"), "main")

    def test_default_branch_master(self):
        self.assertEqual(default_branch(["master", "x"], "x"), "master")

    def test_default_branch_fallback(self):
        self.assertEqual(default_branch(["feat", "dev"], "feat"), "dev")

    def test_default_branch_none(self):
        self.assertIsNone(default_branch(["solo"], "solo"))

    def test_parse_branches(self):
        self.assertEqual(parse_branches("*feat\n main\n"), (["feat", "main"], "feat"))

    def test_parse_branches_skips_blank_and_detached(self):
        out = "* (HEAD detached at abc)\n\n main\n"
        self.assertEqual(parse_branches(out), (["main"], ""))


class AgentTests(unittest.TestCase):
    def test_selection_rows_trailing_newline(self): self.assertEqual(selection_rows([(4, 9, 0)]), [(5, 9)])
    def test_selection_rows_single(self): self.assertEqual(selection_rows([(4, 4, 7)]), [(5, 5)])
    def test_agent_ref_whole_file(self): self.assertEqual(agent_ref("claude", "app/X.php", []), "@app/X.php ")
    def test_agent_ref_claude_range(self): self.assertEqual(agent_ref("claude", "a.ts", [(5, 9)]), "@a.ts#L5-9 ")
    def test_agent_ref_claude_one_line(self): self.assertEqual(agent_ref("claude", "a.ts", [(5, 5)]), "@a.ts#L5 ")
    def test_agent_ref_claude_multi(self): self.assertEqual(agent_ref("claude", "a.ts", [(1, 2), (8, 8)]), "@a.ts#L1-2 @a.ts#L8 ")
    def test_agent_ref_gemini(self): self.assertEqual(agent_ref("gemini", "a.ts", [(5, 9)]), "@a.ts (lines 5-9) ")
    def test_agent_ref_escapes_spaces(self): self.assertEqual(agent_ref("claude", "my dir/a.ts", []), "@my\\ dir/a.ts ")
    def test_terminal_tag(self): self.assertEqual(terminal_tag("claude", "/r/neo"), "claude:/r/neo")


class FormatTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.base = os.path.realpath(self.tmp.name)

    def test_find_pint_root(self):
        os.makedirs(os.path.join(self.base, "neo", "vendor", "bin"))
        os.makedirs(os.path.join(self.base, "neo", "app"))
        open(os.path.join(self.base, "neo", "vendor", "bin", "pint"), "w").close()
        self.assertEqual(find_pint_root(os.path.join(self.base, "neo", "app", "X.php")), os.path.join(self.base, "neo"))

    def test_find_pint_root_none(self):
        os.makedirs(os.path.join(self.base, "x"))
        self.assertIsNone(find_pint_root(os.path.join(self.base, "x", "X.php")))

    def test_formatter_for(self):
        self.assertEqual(formatter_for("a/X.php"), "pint")
        self.assertIsNone(formatter_for("v/x.blade.php"))
        self.assertEqual(formatter_for("C.tsx"), "prettier")
        self.assertEqual(formatter_for("m.py"), "ruff")
        self.assertIsNone(formatter_for("Makefile"))

    def test_format_blocker(self):
        self.assertEqual(format_blocker(True, "pint"), "Save the file first")
        self.assertEqual(format_blocker(True, "prettier"), "Save the file first")
        self.assertIsNone(format_blocker(True, "ruff"))
        self.assertEqual(format_blocker(False, None), "No formatter for this file")

    def test_gemini_url_plain(self):
        self.assertEqual(gemini_url(""), "https://gemini.google.com/app")

    def test_gemini_url_user(self):
        self.assertEqual(gemini_url("me@co.com"), "https://gemini.google.com/app?authuser=me%40co.com")

    def test_gemini_url_host(self):
        self.assertEqual(urlparse(gemini_url("x")).hostname, "gemini.google.com")


if __name__ == "__main__":
    unittest.main()
