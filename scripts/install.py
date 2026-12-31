"""Install or upgrade the framework in another repository, copying only framework files.

    python3 -I scripts/install.py TARGET            show what would change
    python3 -I scripts/install.py TARGET --apply    do it, then review with `git diff` and commit

Run it from a clone of the framework at the version you want. Files you changed are never overwritten: the new version is
written next to yours as NAME.framework-new for you to merge. `.agents/framework.json` records what was installed.
"""

import argparse
import hashlib
import json
import os
import shutil
import subprocess
import sys
from pathlib import Path

SOURCE = Path(__file__).resolve().parent.parent
MANIFEST = ".agents/framework.json"
INCLUDE = (
    ".agents/", ".claude/", ".cursor/", ".grok/", ".kiro/", "docs/", "AGENTS.md", "GEMINI.md",
    ".github/copilot-instructions.md", ".github/pull_request_template.md", ".github/workflows/govern-check.yml",
    "scripts/README.md", "scripts/agent_hook.py", "scripts/govern_check.py", "scripts/tests/test_govern_check.py",
)
RENAMED = {"LICENSE.md": ".agents/LICENSE.md"}  # the MIT notice must travel with the files


def framework_files(source: Path) -> dict[str, Path]:
    listed = subprocess.run(["git", "-C", str(source), "ls-files", "-z"], capture_output=True, text=True, check=True)
    names = [name for name in listed.stdout.split("\0") if name]
    files = {name: source / name for name in names if name.startswith(INCLUDE)}
    return files | {new: source / old for old, new in RENAMED.items() if old in names}


def fingerprint(path: Path) -> str | None:
    if path.is_symlink():
        return f"link:{os.readlink(path)}"
    if path.is_dir():
        return "directory"
    return hashlib.sha256(path.read_bytes()).hexdigest() if path.exists() else None


def behind_symlink(target: Path, name: str) -> bool:
    """Writing below a symlinked folder would change files somewhere else."""
    return any((target / parent).is_symlink() for parent in Path(name).parents)


def plan(files: dict[str, Path], target: Path, installed: dict[str, str]) -> dict[str, str]:
    actions = {}
    for name, path in files.items():
        new, old, current = fingerprint(path), installed.get(name), fingerprint(target / name)
        if behind_symlink(target, name):
            actions[name] = "blocked"
        elif current == new:
            actions[name] = "same"
        elif current is None:
            actions[name] = "add" if old is None else "deleted by you"
        elif current == old:
            actions[name] = "update"
        else:
            actions[name] = "changed by you" if old == new else "merge"
    for name in installed.keys() - files.keys():
        if not behind_symlink(target, name) and (current := fingerprint(target / name)) is not None:
            actions[name] = "remove" if current == installed[name] else "retired, changed by you"
    return actions


def copy(source: Path, destination: Path) -> None:
    destination.parent.mkdir(parents=True, exist_ok=True)
    if destination.is_symlink() or destination.exists():
        destination.unlink()
    shutil.copy2(source, destination, follow_symlinks=False)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Install or upgrade the framework in another repository.")
    parser.add_argument("target", type=Path, help="root of the git repository to install into")
    parser.add_argument("--apply", action="store_true", help="write the changes (default: only show them)")
    args = parser.parse_args(argv)
    target = args.target.resolve()
    if not (target / ".git").exists() or target == SOURCE:
        print(f"install: {target} must be the root of another git repository", file=sys.stderr)
        return 2
    manifest = target / MANIFEST
    installed = json.loads(manifest.read_text(encoding="utf-8"))["files"] if manifest.exists() else {}
    files = framework_files(SOURCE)
    actions = plan(files, target, installed)
    for name, action in sorted(actions.items(), key=lambda item: (item[1], item[0])):
        if action != "same":
            print(f"{action:>24}  {name}")
    version = (SOURCE / "VERSION").read_text(encoding="utf-8").strip()
    if not args.apply:
        print(f"Version {version}: nothing written. Run again with --apply.")
        return 0
    for name, action in actions.items():
        if action in ("add", "update"):
            copy(files[name], target / name)
        elif action == "merge":
            copy(files[name], target / f"{name}.framework-new")
        elif action == "remove":
            (target / name).unlink()
    recorded = {name: fingerprint(path) for name, path in files.items() if actions[name] != "blocked"}
    manifest.write_text(json.dumps({"version": version, "files": recorded}, indent=2, sort_keys=True) + "\n",
                        encoding="utf-8")
    print(f"Version {version} installed. Review with `git diff`, merge and delete any *.framework-new file, then commit.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
