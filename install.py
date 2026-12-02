#!/usr/bin/env python3
"""Cross-platform installer for Rishi's Harness Skills (Python 3 stdlib only)."""

import argparse
import os
import platform
import shutil
import stat
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent
SKILLS_SRC = REPO_ROOT / "skills"


def on_rm_error(func, path, _exc_info):
    try:
        os.chmod(path, stat.S_IWRITE | stat.S_IREAD)
        func(path)
    except Exception:
        pass


def copy_skill(src: Path, dst: Path, dry_run: bool = False):
    if dry_run:
        print(f"  [dry-run] {src.name} -> {dst}")
        return
    if dst.exists() or dst.is_symlink():
        if dst.is_symlink():
            dst.unlink()
        else:
            shutil.rmtree(dst, onerror=on_rm_error)
    shutil.copytree(
        src,
        dst,
        symlinks=False,
        ignore=shutil.ignore_patterns(".git", "__pycache__", "*.pyc", ".DS_Store", "Thumbs.db"),
    )


def detect_targets(master_only: bool = False) -> list[Path]:
    home = Path.home()
    master = home / ".agents" / "skills"
    if master_only:
        return [master]

    targets = [master]
    candidates = [
        home / ".claude" / "skills",
        home / ".codex" / "skills",
        home / ".factory" / "skills",
        home / ".pi" / "agent" / "skills",
    ]
    if platform.system() == "Windows":
        local_app = Path(os.environ.get("LOCALAPPDATA", home / "AppData" / "Local"))
        candidates.append(local_app / "hermes" / "skills")
        profiles_dir = local_app / "hermes" / "profiles"
        if profiles_dir.exists():
            for prof in profiles_dir.iterdir():
                if prof.is_dir() and not prof.name.startswith("."):
                    candidates.append(prof / "skills")
    else:
        candidates.append(home / ".hermes" / "skills")

    for c in candidates:
        if c.parent.exists():
            targets.append(c)
    return targets


def main():
    parser = argparse.ArgumentParser(description="Install Rishi's Harness Skills to local agent harnesses.")
    parser.add_argument("--only", nargs="+", help="Install only the named skill folder(s).")
    parser.add_argument("--target", type=Path, help="Install only to a specific target directory.")
    parser.add_argument("--master-only", action="store_true", help="Install only to ~/.agents/skills.")
    parser.add_argument("--dry-run", action="store_true", help="Print actions without copying files.")
    args = parser.parse_args()

    available = sorted(p.name for p in SKILLS_SRC.iterdir() if p.is_dir() and (p / "SKILL.md").exists())
    if args.only:
        missing = sorted(set(args.only) - set(available))
        if missing:
            print(f"Error: unknown skill(s): {', '.join(missing)}", file=sys.stderr)
            sys.exit(1)
        selected = sorted(args.only)
    else:
        selected = available

    targets = [args.target.expanduser().resolve()] if args.target else detect_targets(args.master_only)

    print(f"Installing {len(selected)} skill(s) to {len(targets)} destination(s):")
    for target in targets:
        print(f"\n-> {target}")
        if not args.dry_run:
            target.mkdir(parents=True, exist_ok=True)
        for name in selected:
            copy_skill(SKILLS_SRC / name, target / name, dry_run=args.dry_run)

    print("\nDone.")


if __name__ == "__main__":
    main()
