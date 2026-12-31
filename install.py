#!/usr/bin/env python3
"""Cross-platform single-source-of-truth installer for Rishi's Harness Skills.

Uses Python 3 stdlib only (Windows, macOS, Linux).

Default mode (--link):
  1. Links ~/.agents/skills -> <repo>/skills (NTFS junction on Windows, symlink on POSIX)
     so `git pull` updates every harness immediately.
  2. Links Antigravity (~/.gemini/config/skills), Pi (~/.pi/agent/skills), and Factory
     (~/.factory/skills) -> ~/.agents/skills.
  3. Leaves Codex (~/.codex/skills) clean because Codex discovers ~/.agents/skills natively
     (warns if duplicate copies exist in ~/.codex/skills).
  4. Configures Hermes Agent (default + all non-hidden profiles) to mount ~/.agents/skills via
     `skills.external_dirs` and write Hermes-native skills to `<hermes_root>/personal-skills`.
  5. Ensures OpenCode (~/.config/opencode/opencode.jsonc) includes `~/.agents/skills`.
"""

import argparse
import datetime
import json
import os
import platform
import re
import shutil
import stat
import subprocess
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent
SKILLS_SRC = REPO_ROOT / "skills"
IS_WINDOWS = platform.system() == "Windows"


def on_rm_error(func, path, _exc_info):
    try:
        os.chmod(path, stat.S_IWRITE | stat.S_IREAD)
        func(path)
    except Exception:
        pass


def is_link_or_junction(path: Path) -> bool:
    if path.is_symlink():
        return True
    if IS_WINDOWS and path.exists():
        try:
            attrs = os.lstat(path).st_file_attributes
            return bool(attrs & stat.FILE_ATTRIBUTE_REPARSE_POINT)
        except Exception:
            return False
    return False


def same_resolved_target(link_path: Path, target: Path) -> bool:
    try:
        return link_path.exists() and link_path.resolve() == target.resolve()
    except OSError:
        return False


def create_dir_link(link_path: Path, target: Path, backup_root: Path, dry_run: bool = False):
    """Point link_path -> target via NTFS junction (Windows) or symlink (POSIX)."""
    if same_resolved_target(link_path, target) and is_link_or_junction(link_path):
        print(f"  [ok] already linked: {link_path} -> {target}")
        return

    if dry_run:
        action = "replace & link" if (link_path.exists() or is_link_or_junction(link_path)) else "link"
        print(f"  [dry-run] {action}: {link_path} -> {target}")
        return

    link_path.parent.mkdir(parents=True, exist_ok=True)
    if is_link_or_junction(link_path):
        if IS_WINDOWS:
            os.rmdir(link_path)
        else:
            link_path.unlink()
    elif link_path.exists():
        children = list(link_path.iterdir())
        if children:
            backup_dest = backup_root / link_path.parent.name / link_path.name
            backup_dest.parent.mkdir(parents=True, exist_ok=True)
            shutil.move(str(link_path), str(backup_dest))
            print(f"  [backup] moved existing {link_path} -> {backup_dest}")
        else:
            link_path.rmdir()

    if IS_WINDOWS:
        subprocess.run(
            ["cmd", "/c", "mklink", "/J", str(link_path), str(target)],
            check=True,
            capture_output=True,
            text=True,
        )
    else:
        os.symlink(target, link_path, target_is_directory=True)
    print(f"  [linked] {link_path} -> {target}")


def copy_skill(src: Path, dst: Path, dry_run: bool = False):
    if dry_run:
        print(f"  [dry-run] copy {src.name} -> {dst}")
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


def posix_path(p: Path) -> str:
    return p.resolve().as_posix()


def wire_hermes_config(cfg_path: Path, skills_dir: Path, personal_dir: Path, dry_run: bool = False):
    """Add skills_dir to skills.external_dirs and set skills.create_dir without clobbering YAML."""
    ext_val = posix_path(skills_dir)
    create_val = posix_path(personal_dir)

    if not cfg_path.exists():
        return

    text = cfg_path.read_text(encoding="utf-8")
    has_ext = ext_val in text
    has_create = f"create_dir: {create_val}" in text
    if has_ext and has_create:
        print(f"  [ok] Hermes config already wired: {cfg_path}")
        return

    if dry_run:
        print(f"  [dry-run] update Hermes config: {cfg_path} (external_dirs+={ext_val}, create_dir={create_val})")
        return

    lines = text.splitlines(keepends=True)
    new_lines: list[str] = []
    in_skills = False
    found_skills = False
    wrote_ext = has_ext
    wrote_create = has_create

    for i, line in enumerate(lines):
        if re.match(r"^skills:\s*(#.*)?$", line):
            found_skills = True
            in_skills = True
            new_lines.append(line)
            continue

        if in_skills and line and not line[0].isspace() and not line.startswith("#"):
            if not wrote_ext:
                new_lines.append(f"  external_dirs:\n    - {ext_val}\n")
                wrote_ext = True
            if not wrote_create:
                new_lines.append(f"  create_dir: {create_val}\n")
                wrote_create = True
            in_skills = False

        if in_skills:
            if not wrote_ext and re.match(r"^\s+external_dirs:\s*\[\s*\]\s*$", line):
                new_lines.append(f"  external_dirs:\n    - {ext_val}\n")
                wrote_ext = True
                continue
            if not wrote_ext and re.match(r"^\s+external_dirs:\s*$", line):
                new_lines.append(line)
                new_lines.append(f"    - {ext_val}\n")
                wrote_ext = True
                continue
            if not wrote_create and re.match(r"^\s+create_dir:\s*.*$", line):
                new_lines.append(f"  create_dir: {create_val}\n")
                wrote_create = True
                continue

        new_lines.append(line)

    if in_skills:
        if not wrote_ext:
            new_lines.append(f"  external_dirs:\n    - {ext_val}\n")
        if not wrote_create:
            new_lines.append(f"  create_dir: {create_val}\n")
    elif not found_skills:
        if new_lines and not new_lines[-1].endswith("\n"):
            new_lines[-1] += "\n"
        new_lines.append(f"\nskills:\n  external_dirs:\n    - {ext_val}\n  create_dir: {create_val}\n")

    cfg_path.write_text("".join(new_lines), encoding="utf-8")
    print(f"  [updated] Hermes config: {cfg_path}")


def wire_opencode(skills_dir: Path, dry_run: bool = False):
    oc_dir = Path.home() / ".config" / "opencode"
    if not oc_dir.exists():
        return

    ext_val = posix_path(skills_dir)
    cfg = oc_dir / "opencode.jsonc"
    if not cfg.exists():
        cfg_json = oc_dir / "opencode.json"
        if cfg_json.exists():
            cfg = cfg_json

    if cfg.exists():
        content = cfg.read_text(encoding="utf-8")
        if ext_val in content or str(skills_dir) in content:
            print(f"  [ok] OpenCode already configured: {cfg}")
        else:
            print(f"  [note] Add to {cfg}:")
            print(f'         "skills": {{ "paths": ["{ext_val}"] }}')
        return

    if dry_run:
        print(f"  [dry-run] create {cfg} with skills.paths = [{ext_val}]")
        return

    payload = {
        "$schema": "https://opencode.ai/config.json",
        "skills": {"paths": [ext_val]},
    }
    cfg.write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")
    print(f"  [created] {cfg}")


def warn_duplicate_skills(folder: Path, skill_names: list[str], label: str):
    if not folder.exists() or is_link_or_junction(folder):
        return
    dups = sorted(n for n in skill_names if (folder / n).is_dir())
    if dups:
        print(
            f"  [warn] {label} ({folder}) contains {len(dups)} duplicate skill folder(s) "
            f"that may double-load or shadow ~/.agents/skills."
        )


def main():
    parser = argparse.ArgumentParser(
        description="Wire Rishi's Harness Skills to local AI harnesses from a single source of truth."
    )
    parser.add_argument("--copy", action="store_true", help="Copy skills into ~/.agents/skills instead of linking to this repo.")
    parser.add_argument("--only", nargs="+", help="Copy only the named skill folder(s) (implies --copy).")
    parser.add_argument("--target", type=Path, help="Copy skills only into a specific target directory.")
    parser.add_argument("--master-only", action="store_true", help="Only set up ~/.agents/skills; skip wiring harnesses.")
    parser.add_argument("--dry-run", action="store_true", help="Preview actions without modifying files.")
    args = parser.parse_args()

    available = sorted(p.name for p in SKILLS_SRC.iterdir() if p.is_dir() and (p / "SKILL.md").exists())
    if args.only:
        missing = sorted(set(args.only) - set(available))
        if missing:
            print(f"Error: unknown skill(s): {', '.join(missing)}", file=sys.stderr)
            sys.exit(1)
        selected = sorted(args.only)
        use_copy = True
    else:
        selected = available
        use_copy = args.copy

    if args.target:
        target = args.target.expanduser().resolve()
        print(f"Copying {len(selected)} skill(s) to {target}:")
        if not args.dry_run:
            target.mkdir(parents=True, exist_ok=True)
        for name in selected:
            copy_skill(SKILLS_SRC / name, target / name, dry_run=args.dry_run)
        print("\nDone.")
        return

    home = Path.home()
    master = home / ".agents" / "skills"
    stamp = datetime.date.today().isoformat()
    backup_root = home / ".agents" / f"_install-backup-{stamp}"

    print(f"1. Canonical skill pool ({len(selected)} skills) -> {master}")
    if use_copy:
        if not args.dry_run:
            master.mkdir(parents=True, exist_ok=True)
        for name in selected:
            copy_skill(SKILLS_SRC / name, master / name, dry_run=args.dry_run)
        if not args.dry_run:
            print(f"  [copied] {len(selected)} skill(s) into {master}")
    else:
        create_dir_link(master, SKILLS_SRC, backup_root, dry_run=args.dry_run)

    if args.master_only:
        print("\nDone (master only).")
        return

    print("\n2. Wiring detected harnesses to single source of truth:")

    # Antigravity (+ T3 Code Antigravity provider, which junctions to ~/.gemini/config/skills)
    gemini_cfg = home / ".gemini" / "config"
    if gemini_cfg.exists():
        create_dir_link(gemini_cfg / "skills", master, backup_root, dry_run=args.dry_run)

    # Pi Agent
    pi_agent_dir = home / ".pi" / "agent"
    if pi_agent_dir.exists():
        create_dir_link(pi_agent_dir / "skills", master, backup_root, dry_run=args.dry_run)

    # Factory
    factory_dir = home / ".factory"
    if factory_dir.exists():
        create_dir_link(factory_dir / "skills", master, backup_root, dry_run=args.dry_run)

    # Codex (native ~/.agents/skills discovery)
    codex_skills = home / ".codex" / "skills"
    if (home / ".codex").exists():
        print(f"  [ok] Codex discovers {master} natively (no copies needed)")
        warn_duplicate_skills(codex_skills, selected, "Codex")

    # OpenCode
    wire_opencode(master, dry_run=args.dry_run)

    # Hermes Agent (default + all non-hidden profiles)
    if IS_WINDOWS:
        local_app = Path(os.environ.get("LOCALAPPDATA", home / "AppData" / "Local"))
        hermes_root = local_app / "hermes"
    else:
        hermes_root = home / ".hermes"

    if hermes_root.exists():
        personal_dir = hermes_root / "personal-skills"
        if not args.dry_run:
            personal_dir.mkdir(parents=True, exist_ok=True)
        wire_hermes_config(hermes_root / "config.yaml", master, personal_dir, dry_run=args.dry_run)
        warn_duplicate_skills(hermes_root / "skills", selected, "Hermes default")

        profiles_dir = hermes_root / "profiles"
        if profiles_dir.exists():
            for prof in sorted(profiles_dir.iterdir()):
                if prof.is_dir() and not prof.name.startswith("."):
                    wire_hermes_config(prof / "config.yaml", master, personal_dir, dry_run=args.dry_run)
                    warn_duplicate_skills(prof / "skills", selected, f"Hermes profile '{prof.name}'")

    print("\nDone. Run `git pull` in this repo anytime to update all harnesses.")


if __name__ == "__main__":
    main()
