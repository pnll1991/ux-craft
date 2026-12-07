#!/usr/bin/env python3
"""Offline installer for UX Craft."""
from __future__ import annotations
import argparse
import shutil
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "skills" / "ux-craft"
DIRECTORIES = {
    "codex": Path(".agents"),
    "claude": Path(".claude"),
    "cursor": Path(".cursor"),
    "copilot": Path(".github"),
    "gemini": Path(".gemini"),
}


def install(
    agent: str,
    project: Path,
    dry_run: bool = False,
    force: bool = False,
) -> Path:
    if agent not in DIRECTORIES:
        raise ValueError(f"Unsupported agent: {agent}")
    project = project.expanduser().resolve()
    if not project.is_dir():
        raise ValueError(f"Project directory does not exist: {project}")
    destination = project / DIRECTORIES[agent] / "skills" / "ux-craft"
    if destination.exists() and not force:
        raise FileExistsError(f"Refusing to overwrite existing installation: {destination}")
    if dry_run:
        return destination
    destination.parent.mkdir(parents=True, exist_ok=True)
    if destination.exists() and force:
        shutil.rmtree(destination)
    shutil.copytree(
        SOURCE,
        destination,
        ignore=shutil.ignore_patterns("__pycache__", "*.pyc", ".DS_Store"),
    )
    return destination


def main() -> int:
    parser = argparse.ArgumentParser(description="Install UX Craft into an existing project or user home")
    parser.add_argument("--agent", choices=sorted(DIRECTORIES), required=True)
    parser.add_argument("--project", type=Path, help="Target project directory")
    parser.add_argument("--global", dest="global_install", action="store_true", help="Install into user home (~)")
    parser.add_argument("--force", action="store_true", help="Overwrite an existing installation")
    parser.add_argument("--dry-run", action="store_true")
    args = parser.parse_args()
    target = Path.home() if args.global_install else args.project
    if target is None:
        parser.error("one of --project or --global is required")
    try:
        destination = install(args.agent, target, dry_run=args.dry_run, force=args.force)
    except (ValueError, FileExistsError) as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 1
    print(("Would install to " if args.dry_run else "Installed to ") + str(destination))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
