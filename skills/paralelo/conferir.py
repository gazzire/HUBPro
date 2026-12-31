"""Is the folder free, and does each file of the plan have one owner? Read only.

    python conferir.py <project> [--plano plano.json]
"""
import argparse
import json
import pathlib
import subprocess


def clashes(plan):
    """(path, first task, second task) when two tasks own the same file or folder."""
    owned, found = [], []
    for task, paths in plan.items():
        for path in paths:
            clean = str(path).replace("\\", "/").removeprefix("./").lower()
            for other, owner in owned:
                same = clean == other or (other.endswith("/") and clean.startswith(other)) \
                    or (clean.endswith("/") and other.startswith(clean))
                if same and owner != task:
                    found.append((path, owner, task))
            owned.append((clean, task))
    return found


def git(project, *args):
    done = subprocess.run(["git", "-C", str(project), "-c", "core.fsmonitor=false", *args],
                          capture_output=True, encoding="utf-8", errors="replace", timeout=60)
    if done.returncode:
        raise ValueError(done.stderr.strip() or "git failed")
    return done.stdout


def busy(project):
    """Signs that someone else may be working here."""
    signs = []
    changed = [line[3:] for line in git(project, "status", "--porcelain").splitlines()]
    if changed:
        signs.append(f"{len(changed)} arquivo(s) sem commit: {', '.join(changed[:5])}")
    copies = [line[9:] for line in git(project, "worktree", "list", "--porcelain").splitlines()
              if line.startswith("worktree ")][1:]
    if copies:
        signs.append(f"{len(copies)} cópia(s) de trabalho extra: {', '.join(copies[:3])}")
    return signs


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("project")
    parser.add_argument("--plano", type=pathlib.Path)
    args = parser.parse_args(argv)
    try:
        signs = busy(args.project)
        plan = json.loads(args.plano.read_text(encoding="utf-8-sig")) if args.plano else {}
    except (OSError, ValueError, subprocess.TimeoutExpired) as error:
        print(f"Não deu para conferir: {error}")
        return 1
    print("Pasta livre." if not signs else "Atenção, pasta em uso:\n  " + "\n  ".join(signs))
    found = clashes(plan)
    for path, first, second in found:
        print(f"Dois donos: {path} ({first} e {second})")
    return 1 if signs or found else 0


if __name__ == "__main__":
    raise SystemExit(main())
