#!/usr/bin/env python3
"""Turns a "Suggest a command" issue (.github/ISSUE_TEMPLATE/command.yml) into a rule.

  ISSUE_BODY=... python3 scripts/issue_rule.py draft    # Markdown for the issue: the rule as TOML, and problems
  ISSUE_BODY=... python3 scripts/issue_rule.py apply    # writes the rule into packs/ (and triggers.toml if new)
  ISSUE_BODY=... python3 scripts/issue_rule.py marker   # the draft's first line, which names the body it was made from
  python3 scripts/issue_rule.py failures <dir>          # the failed examples, from the engine's JUnit results

The body is the issue's text, written by anyone: it is only parsed here, every value is checked against a strict
pattern, and strings are written as escaped TOML strings. Exits 1 if there are problems (nothing is written then).
Used by .github/workflows/command-request.yml. Needs Python 3.11+.
"""
import datetime
import hashlib
import json
import os
import re
import sys
import tomllib
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

# The app's own words in the input box, which no pack may take (see "Shortcuts" in the syntax).
BUILT_IN = {"add", "lägg"}
TRACKING = re.compile(r"[?&](utm_[a-z]+|fbclid|gclid|mc_[a-z]+|igshid|si|ref|ref_src)=", re.I)
TRIGGER = re.compile(r"^[a-z][a-z0-9]{0,11}$")
PACK = re.compile(r"^[a-z][a-z0-9-]{1,23}$")
PLACEHOLDER = re.compile(r"\{([a-z_][a-z0-9_]*)(\.\.\.)?(?::[a-z]+)?\}")
URL = re.compile(r"^https://[^\s\"'<>\\]+$")
NEW_PACK = "A new pack"


def fields(body: str) -> dict[str, str]:
    """An issue form's answers, by label: `### Label` followed by the answer."""
    out, label, lines = {}, None, []
    for line in body.replace("\r\n", "\n").split("\n"):
        if line.startswith("### "):
            if label:
                out[label] = "\n".join(lines).strip()
            label, lines = line[4:].strip(), []
        else:
            lines.append(line)
    if label:
        out[label] = "\n".join(lines).strip()
    return {k: ("" if v == "_No response_" else v) for k, v in out.items()}


def plain(text: str) -> str:
    """One line of text, without Markdown code fences or backticks around it."""
    text = re.sub(r"^```[a-z]*\n?|\n?```$", "", text.strip()).strip()
    return text.strip("`").strip()


def code(text: str) -> str:
    """The issue's text as inline code in the bot's reply. A backtick or a blank line in it would end the code, and
    let the rest through as Markdown (mentions, links)."""
    text = " ".join(text.replace("`", "'").split())
    return f"`{text[:200] or '(empty)'}`"


def marker(body: str) -> str:
    """The first line of the bot's draft: finds the comment again, and tells whether the issue changed since."""
    digest = hashlib.sha256(body.encode("utf-8", "surrogateescape")).hexdigest()
    return f"<!-- kvick-command-request sha256:{digest} -->"


def toml_str(s: str) -> str:
    # A JSON string is a valid TOML basic string (\", \\, \n, \uXXXX).
    return json.dumps(s, ensure_ascii=False)


def build(body: str):
    f = fields(body)
    problems = []
    registry = tomllib.loads((ROOT / "triggers.toml").read_text()).get("triggers", {})

    trigger = plain(f.get("Trigger", "")).lower()
    if not TRIGGER.match(trigger):
        problems.append(f"The trigger {code(trigger)} must be one short word: lowercase letters and digits, starting with a letter, at most 12.")
    if trigger in BUILT_IN:
        problems.append(f"`{trigger}` is one of the app's own words.")

    pack = plain(f.get("Pack", ""))
    new_pack = pack == NEW_PACK
    if new_pack:
        pack = plain(f.get("New pack name", "")).lower()
        pack_description = plain(f.get("New pack description", ""))
        if not PACK.match(pack):
            problems.append("A new pack needs a name: lowercase letters, digits and `-`.")
        elif (ROOT / "packs" / f"{pack}.toml").exists():
            problems.append(f"There is already a pack `{pack}`: choose it in *Pack* instead.")
        if not pack_description:
            problems.append("A new pack needs a description.")
    elif pack not in {p.stem for p in (ROOT / "packs").glob("*.toml")}:
        # Compared with the files' names, never used as a path: `../triggers` is not a pack.
        problems.append(f"Unknown pack {code(pack)}.")

    registered = registry.get(trigger)
    if registered:
        if registered.get("retired"):
            problems.append(f"`{trigger}` is retired and stays reserved: pick another trigger.")
        elif registered.get("pack") != pack:
            problems.append(f"`{trigger}` already belongs to the `{registered.get('pack')}` pack ({registered.get('meaning')}). Add to that pack, or pick another trigger.")

    pattern = plain(f.get("Pattern", ""))
    if len(pattern) > 80 or any(c in pattern for c in "\"\\\n"):
        problems.append("The pattern must be one short line, without quotes.")
    names = [m.group(1) for m in PLACEHOLDER.finditer(pattern)]

    url = plain(f.get("Link", ""))
    if not URL.match(url):
        problems.append("The link must be one `https://` URL.")
    if TRACKING.search(url):
        problems.append("The link has a tracking parameter (`utm_…`, `ref`, `si` …): remove it.")
    used = [m.group(1) for m in re.finditer(r"\{([a-z_][a-z0-9_]*)", url)]
    for n in used:
        if n not in names:
            problems.append(f"The link uses `{{{n}}}`, which is not in the pattern.")

    description = plain(f.get("What it does", ""))
    if not description or len(description) > 80 or "\n" in description:
        problems.append("*What it does* must be one short line (at most 80 characters).")

    examples = []
    for line in f.get("Examples", "").split("\n"):
        line = plain(line)
        if not line:
            continue
        m = re.match(r"^(.+?)\s*(?:->|→)\s*(\S+)$", line)
        if not m:
            problems.append(f"An example is not `input -> link`: {code(line)}")
            continue
        given, opens = m.group(1).strip(), m.group(2)
        if given.split()[0].lower() != trigger:
            problems.append(f"The example {code(given)} does not start with {code(trigger)}.")
        if not URL.match(opens):
            problems.append(f"The example {code(given)} must open one `https://` URL.")
        examples.append((given, opens))
    if not examples:
        problems.append("Give at least one example, as `input -> link`.")

    rule = ["[[rule]]", f"trigger = {toml_str(trigger)}"]
    if pattern:
        rule.append(f"pattern = {toml_str(pattern)}")
    rule += [
        f"open = {toml_str(url)}",
        f"description = {toml_str(description)}",
        "examples = [",
        *[f"  {{ input = {toml_str(i)}, open = {toml_str(o)} }}," for i, o in examples],
        "]",
    ]
    header = None
    if new_pack:
        header = "\n".join([
            "[pack]",
            f"name = {toml_str(pack)}",
            f"description = {toml_str(pack_description)}",
            "tags = []",
        ])
    entry = None
    if not registered:
        meaning = plain(f.get("Meaning", "")) or description
        entry = "\n".join([
            f"[triggers.{trigger}]",
            f"pack = {toml_str(pack)}",
            f"meaning = {toml_str(meaning)}",
            f"since = {toml_str(datetime.date.today().isoformat())}",
        ])
    return {
        "trigger": trigger, "pack": pack, "new_pack": new_pack,
        "header": header, "rule": "\n".join(rule), "entry": entry, "problems": problems,
    }


def draft(r, body: str) -> str:
    out = [marker(body)]
    if r["problems"]:
        out += ["**Not ready yet.** Edit the issue to fix this, and this comment is updated:", ""]
        out += [f"- {p}" for p in r["problems"]]
        return "\n".join(out) + "\n"
    target = f"`packs/{r['pack']}.toml`" + (" (a new pack)" if r["new_pack"] else "")
    out += [f"**The rule, for {target}:**", "", "```toml"]
    if r["header"]:
        out += [r["header"], ""]
    out += [r["rule"], "```", ""]
    if r["entry"]:
        out += ["**A new trigger, for `triggers.toml`.** Triggers are permanent: once added, it means this for everyone, in every version.", "", "```toml", r["entry"], "```", ""]
    else:
        out += [f"`{r['trigger']}` is already a trigger of this pack: this adds a rule to it.", ""]
    return "\n".join(out)


def apply(r) -> None:
    path = ROOT / "packs" / f"{r['pack']}.toml"
    text = path.read_text().rstrip() + "\n\n" if path.exists() else r["header"] + "\n\n"
    path.write_text(text + r["rule"] + "\n")
    if r["entry"]:
        reg = ROOT / "triggers.toml"
        reg.write_text(reg.read_text().rstrip() + "\n\n" + r["entry"] + "\n")
    if r["new_pack"]:
        # The issue form offers the new pack from now on (check.py requires it).
        form = ROOT / ".github" / "ISSUE_TEMPLATE" / "command.yml"
        other = f"        - {NEW_PACK}\n"
        form.write_text(form.read_text().replace(other, f"        - {r['pack']}\n" + other, 1))
    # The result must parse.
    tomllib.loads(path.read_text())
    tomllib.loads((ROOT / "triggers.toml").read_text())


def failures(directory: str) -> int:
    import xml.etree.ElementTree as ET
    found = [x.get("message", "") for f in sorted(Path(directory).glob("*.xml")) for x in ET.parse(f).iter("failure")]
    print("\n".join(m.removeprefix("java.lang.AssertionError: ") for m in found))
    return 0 if found else 1


if __name__ == "__main__":
    mode = sys.argv[1] if len(sys.argv) > 1 else "draft"
    if mode == "failures":
        sys.exit(failures(sys.argv[2]))
    issue_body = os.environ.get("ISSUE_BODY", "")
    if mode == "marker":
        print(marker(issue_body))
        sys.exit(0)
    result = build(issue_body)
    if mode == "draft":
        print(draft(result, issue_body))
    elif mode == "apply" and not result["problems"]:
        apply(result)
        print(f"{result['trigger']} {result['pack']}")
    elif mode == "apply":
        print("\n".join(result["problems"]), file=sys.stderr)
    sys.exit(1 if result["problems"] else 0)
