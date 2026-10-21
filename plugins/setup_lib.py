import os
import subprocess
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
    parts = [os.path.expanduser(p) for p in prepend]
    if base.get("PATH"):
        parts.append(base["PATH"])
    env = dict(base)
    env["PATH"] = ":".join(parts)
    return env


def run(args: List[str], cwd: str, env: Dict[str, str]) -> Tuple[int, str, str]:
    proc = subprocess.run(
        args, cwd=cwd, env=env, shell=False, capture_output=True, text=True, timeout=30
    )
    return proc.returncode, proc.stdout, proc.stderr
