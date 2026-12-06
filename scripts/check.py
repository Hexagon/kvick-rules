#!/usr/bin/env python3
"""Checks the packs against triggers.toml, and triggers.toml against the base branch.

  python3 scripts/check.py                 # packs and registry agree
  python3 scripts/check.py --base main     # also: nothing in the registry removed or changed since main

Needs Python 3.11+ (tomllib) and, with --base, git.
"""
import subprocess
import sys
import tomllib
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
FIELDS = ("pack", "meaning", "since")
errors = []


def load_registry(text):
    return tomllib.loads(text).get("triggers", {})


registry = load_registry((ROOT / "triggers.toml").read_text())

# 1. Every entry is complete.
for name, t in registry.items():
    for f in FIELDS:
        if not t.get(f):
            errors.append(f"triggers.toml: '{name}' has no {f}")
    if name != name.lower() or not name.isascii() or " " in name:
        errors.append(f"triggers.toml: '{name}' must be one lowercase ASCII word")

# 2. Every trigger used in a pack is registered to that pack, and is not retired.
packs = {}
setting_keys = {}
for path in sorted((ROOT / "packs").glob("*.toml")):
    data = tomllib.loads(path.read_text())
    pack = data.get("pack", {}).get("name")
    if pack != path.stem:
        errors.append(f"{path.name}: [pack] name must be '{path.stem}'")
    packs[path.stem] = data
    for rule in data.get("rule", []):
        trig = rule.get("trigger", "").lower()
        reg = registry.get(trig)
        if reg is None:
            errors.append(f"{path.name}: trigger '{trig}' is not in triggers.toml")
        elif reg.get("pack") != path.stem:
            errors.append(f"{path.name}: trigger '{trig}' belongs to pack '{reg.get('pack')}'")
        elif reg.get("retired"):
            errors.append(f"{path.name}: trigger '{trig}' is retired")
        if not rule.get("description"):
            errors.append(f"{path.name}: a '{trig}' rule has no description")
        if not rule.get("examples"):
            errors.append(f"{path.name}: a '{trig}' rule has no examples")
    for st in data.get("setting", []):
        key = st.get("key", "")
        if key in setting_keys:
            errors.append(f"{path.name}: setting '{key}' is already in packs/{setting_keys[key]}.toml")
        setting_keys[key] = path.stem
        if not st.get("title"):
            errors.append(f"{path.name}: setting '{key}' has no title")
    if "alias" in data:
        errors.append(f"{path.name}: packs have no aliases; aliases are the user's")

# 3. Every registered, active trigger is used by its pack.
for name, t in registry.items():
    if t.get("retired"):
        continue
    used = any(r.get("trigger", "").lower() == name for r in packs.get(t.get("pack"), {}).get("rule", []))
    if not used:
        errors.append(f"triggers.toml: '{name}' is not used in packs/{t.get('pack')}.toml (retire it instead)")

# 4. The "Suggest a command" issue form offers every pack.
form = ROOT / ".github" / "ISSUE_TEMPLATE" / "command.yml"
if form.exists():
    text = form.read_text()
    for name in packs:
        if f"        - {name}\n" not in text:
            errors.append(f"{form.name}: the Pack dropdown does not list '{name}'")

# 5. Append only: compared with the base branch, nothing is removed or changed, only `retired = true` added.
if "--base" in sys.argv:
    base = sys.argv[sys.argv.index("--base") + 1]
    old_text = subprocess.run(["git", "-C", str(ROOT), "show", f"{base}:triggers.toml"],
                              capture_output=True, text=True)
    if old_text.returncode == 0:
        old = load_registry(old_text.stdout)
        for name, t in old.items():
            new = registry.get(name)
            if new is None:
                errors.append(f"triggers.toml: '{name}' was removed; triggers are never removed (retire it)")
                continue
            for f in FIELDS:
                if t.get(f) != new.get(f):
                    errors.append(f"triggers.toml: '{name}' changed {f}; registered triggers do not change")
            if t.get("retired") and not new.get("retired"):
                errors.append(f"triggers.toml: '{name}' was retired and cannot come back")

if errors:
    print("\n".join(errors))
    sys.exit(1)
print(f"OK: {len(registry)} triggers, {len(packs)} packs")
