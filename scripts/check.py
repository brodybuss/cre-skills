#!/usr/bin/env python3
"""Repository check: the plugin and marketplace files parse, their names agree, and every skill has valid frontmatter."""
import json, pathlib, re, sys

root = pathlib.Path(__file__).resolve().parent.parent
errors = []
plugin = json.loads((root / ".claude-plugin/plugin.json").read_text())
market = json.loads((root / ".claude-plugin/marketplace.json").read_text())
if plugin["name"] not in [p["name"] for p in market["plugins"]]:
    errors.append("marketplace.json does not list the plugin named in plugin.json")
skills = sorted((root / "skills").glob("*/SKILL.md"))
if not skills:
    errors.append("no skills found")
for path in skills:
    text = path.read_text()
    m = re.match(r"---\n(.*?)\n---\n", text, re.S)
    if not m:
        errors.append(f"{path}: missing frontmatter"); continue
    front = m.group(1)
    name = re.search(r"^name:\s*\"?([a-z0-9-]+)\"?\s*$", front, re.M)
    if not name or name.group(1) != path.parent.name:
        errors.append(f"{path}: frontmatter name must equal the folder name")
    desc = re.search(r"^description:\s*(.+)$", front, re.M)
    if not desc or len(desc.group(1)) < 40:
        errors.append(f"{path}: description is missing or too short")
    elif len(desc.group(1)) > 1024:
        errors.append(f"{path}: description is over 1024 characters")
for e in errors:
    print("ERROR", e)
print(f"checked {len(skills)} skill(s)")
sys.exit(1 if errors else 0)
