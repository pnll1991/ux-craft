#!/usr/bin/env python3
"""Small dependency-free integrity checks for UX Craft."""
from pathlib import Path
import json
import re
import sys

ROOT = Path(__file__).resolve().parents[1]
REQUIRED = [
    "README.md",
    "LICENSE",
    "skills/ux-craft/SKILL.md",
    "skills/ux-craft/agents/openai.yaml",
    "skills/ux-craft/references/principles.md",
    "skills/ux-craft/references/principles.json",
    "skills/ux-craft/references/playbooks.md",
    "skills/ux-craft/references/accessibility.md",
    "skills/ux-craft/references/conflicts-and-evidence.md",
    "skills/ux-craft/references/interaction-and-performance.md",
    "skills/ux-craft/references/sources.md",
    "skills/ux-craft/references/verification.md",
    "skills/ux-craft/assets/audit-report.md",
    "skills/ux-craft/assets/brief.md",
    "skills/ux-craft/assets/decision-log.md",
]
KEBAB_RE = re.compile(r"^[a-z0-9]+(?:-[a-z0-9]+)*$")


def validate() -> list[str]:
    errors: list[str] = []
    for rel in REQUIRED:
        if not (ROOT / rel).is_file():
            errors.append(f"Missing required file: {rel}")
    openai_yaml = ROOT / "skills/ux-craft/agents/openai.yaml"
    if openai_yaml.is_file():
        ytext = openai_yaml.read_text(encoding="utf-8")
        if not re.search(r"^interface:\s*$", ytext, re.M):
            errors.append("agents/openai.yaml must nest metadata under top-level 'interface:'")
        for key in ("display_name:", "short_description:", "default_prompt:"):
            if f"  {key}" not in ytext:
                errors.append(f"agents/openai.yaml missing interface.{key.rstrip(':')}")
    catalog = ROOT / "skills/ux-craft/references/principles.json"
    if catalog.is_file():
        try:
            data = json.loads(catalog.read_text(encoding="utf-8"))
            if not isinstance(data, list):
                errors.append("principles.json must be a JSON array")
            else:
                if len(data) != 30:
                    errors.append(f"Expected 30 principles, found {len(data)}")
                ids = []
                for idx, item in enumerate(data):
                    if not isinstance(item, dict):
                        errors.append(f"Principle #{idx} must be an object")
                        continue
                    pid = item.get("id")
                    name = item.get("name")
                    if not isinstance(pid, str) or not KEBAB_RE.match(pid):
                        errors.append(f"Principle #{idx} has invalid kebab-case id: {pid!r}")
                    if not isinstance(name, str) or not name.strip():
                        errors.append(f"Principle #{idx} has empty name")
                    ids.append(pid)
                if len(ids) != len(set(ids)):
                    errors.append("Principle IDs must be unique")
        except Exception as exc:
            errors.append(f"Invalid principles.json: {exc}")
    skill = ROOT / "skills/ux-craft/SKILL.md"
    if skill.is_file():
        text = skill.read_text(encoding="utf-8")
        for heading in ["## 1. Identify the work", "## 6. Verify against the real task", "## 7. Deliver the result"]:
            if heading not in text:
                errors.append(f"Missing SKILL section: {heading}")
    return errors


def main() -> int:
    errors = validate()
    if errors:
        print("Validation failed:")
        for error in errors:
            print(f"- {error}")
        return 1
    print("UX Craft validation passed")
    return 0


if __name__ == "__main__":
    sys.exit(main())
