import os
import subprocess
from urllib.parse import quote
from typing import Dict, List, Optional, Tuple


def find_repo_root(path: str) -> Optional[str]:
    d = os.path.dirname(path) if os.path.isfile(path) else path
    while True:
        if os.path.exists(os.path.join(d, ".git")):
            return d
        parent = os.path.dirname(d)
        if parent == d:
            return None
        d = parent


def rel_posix(path: str, root: str) -> str:
    return os.path.relpath(path, root).replace(os.sep, "/")


def terminal_cwd(file_path: Optional[str], folders: List[str]) -> Optional[str]:
    if file_path:
        root = find_repo_root(file_path)
        if root:
            return root
    return folders[0] if folders else None


def build_env(base: Dict[str, str], prepend: List[str]) -> Dict[str, str]:
    current = base.get("PATH", "").split(":")
    parts = [p for p in (os.path.expanduser(p) for p in prepend) if p not in current]
    if base.get("PATH"):
        parts.append(base["PATH"])
    env = dict(base)
    env["PATH"] = ":".join(parts)
    return env


def nvm_default_bin(nvm_dir: str) -> Optional[str]:
    # follows `nvm alias default` (e.g. "24", "lts/*", "node") to the newest matching install
    want = "default"
    for _ in range(5):
        alias = os.path.join(nvm_dir, "alias", want)
        if not os.path.isfile(alias):
            break
        with open(alias, encoding="utf-8") as f:
            want = f.read().strip()
    if want == "default":
        return None
    want = "" if want in ("node", "stable") else want.lstrip("v")
    versions = os.path.join(nvm_dir, "versions", "node")
    try:
        names = os.listdir(versions)
    except OSError:
        return None
    found = []
    for name in names:
        v = name.lstrip("v")
        if not want or v == want or v.startswith(want + "."):
            try:
                found.append((tuple(int(x) for x in v.split(".")), name))
            except ValueError:
                continue
    return os.path.join(versions, max(found)[1], "bin") if found else None


def run(args: List[str], cwd: str, env: Dict[str, str]) -> Tuple[int, str, str]:
    proc = subprocess.run(
        args, cwd=cwd, env=env, shell=False, capture_output=True, text=True, timeout=30
    )
    return proc.returncode, proc.stdout, proc.stderr


def parse_branches(git_branch_output: str) -> Tuple[List[str], str]:
    names, current = [], ""
    for line in git_branch_output.splitlines():
        line = line.strip()
        is_current = line.startswith("*")
        name = line.lstrip("*").strip()
        if not name or name.startswith("(HEAD detached"):
            continue
        names.append(name)
        if is_current:
            current = name
    return names, current


def default_branch(branches: List[str], current: str) -> Optional[str]:
    for name in ("main", "master"):
        if name in branches:
            return name
    return next((b for b in branches if b != current), None)


def selection_rows(regions: List[Tuple[int, int, int]]) -> List[Tuple[int, int]]:
    rows = []
    for start, end, end_col in regions:
        if end_col == 0 and end > start:
            end -= 1
        rows.append((start + 1, end + 1))
    return rows


def agent_ref(kind: str, rel: str, rows: List[Tuple[int, int]]) -> str:
    path = "@" + rel.replace(" ", "\\ ")
    if not rows:
        return path + " "
    out = []
    for a, b in rows:
        if kind == "gemini":
            out.append("{} (lines {}-{})".format(path, a, b) if a != b else "{} (line {})".format(path, a))
        else:
            out.append("{}#L{}-{}".format(path, a, b) if a != b else "{}#L{}".format(path, a))
    return " ".join(out) + " "


def gemini_url(authuser: str) -> str:
    url = "https://gemini.google.com/app"
    return url + "?authuser=" + quote(authuser) if authuser else url


def terminal_tag(kind: str, cwd: str) -> str:
    return kind + ":" + cwd


def find_pint_root(path: str) -> Optional[str]:
    d = os.path.dirname(path) if not os.path.isdir(path) else path
    while True:
        if os.path.isfile(os.path.join(d, "vendor", "bin", "pint")):
            return d
        parent = os.path.dirname(d)
        if parent == d:
            return None
        d = parent


_PRETTIER_EXTS = (".js", ".jsx", ".ts", ".tsx", ".css", ".json", ".md", ".mjs", ".cjs")


def formatter_for(file_name: str) -> Optional[str]:
    name = file_name.lower()
    if name.endswith(".blade.php"):
        return None
    if name.endswith(".php"):
        return "pint"
    if name.endswith(_PRETTIER_EXTS):
        return "prettier"
    if name.endswith(".py"):
        return "ruff"
    return None


def format_blocker(is_dirty: bool, kind: Optional[str]) -> Optional[str]:
    if kind is None:
        return "No formatter for this file"
    if is_dirty and kind in ("pint", "prettier"):
        return "Save the file first"
    return None
