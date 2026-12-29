#!/usr/bin/env python3
"""blueprint_check.py - compare the arrows and modules planned in <name>.blueprint.md with the drawn SVG.

  python blueprint_check.py fig.svg fig.blueprint.md

The blueprint lists `modules: - {id: enc, ...}` and `edges: - {from: enc.right, to: dec.left, style: forward}`.
In the SVG the module is the element with id="enc", and the arrow is a connector with data-from="enc" data-to="dec".
`from`/`to` take one id or a list, with an optional .left/.right/.top/.bottom; `count: 2` asks for two arrows.

render_svg.py runs this check when the blueprint lies next to the SVG, and with Chromium also checks that every arrow
really touches the modules it names, points the right way and has the planned line style.
"""
from __future__ import annotations

import re
import sys
import xml.etree.ElementTree as ET
from collections import Counter
from pathlib import Path

SOLID = {"forward", "skip", "loop", "compare"}
DASHED = {"loss", "gradient", "conditioning"}
STYLES = SOLID | DASHED
NAME = re.compile(r"([A-Za-z_][\w-]*)(?:\.(?:left|right|top|bottom))?$")


# ---------------------------------------------------------------- the small part of YAML that blueprints use


def _split(s, sep):
    """Split at `sep` outside quotes and brackets. A quote opens only at the start of a value (so B'A' is plain text)."""
    out, depth, quote, start = [], 0, None, 0
    for i, c in enumerate(s):
        if quote:
            if c == quote and s[i - 1] != "\\":
                quote = None
        elif c in "\"'" and (not s[:i].strip() or s[:i].rstrip()[-1] in ":,[{"):
            quote = c
        elif c in "[{":
            depth += 1
        elif c in "]}":
            depth -= 1
        elif c == sep and depth == 0 and (sep != ":" or s[i + 1:i + 2] in ("", " ")):
            out.append(s[start:i])
            start = i + 1
    return out + [s[start:]], depth, quote


def _value(s):
    s = s.strip()
    if len(s) > 1 and s[0] in "\"'" and s[-1] == s[0]:
        return s[1:-1]
    if s.startswith("[") and s.endswith("]"):
        return [_value(p) for p in _split(s[1:-1], ",")[0] if p.strip()]
    return re.split(r"\s+#", s)[0].strip()


def _pairs(parts):
    out = {}
    for p in parts:
        kv = _split(p, ":")[0]
        if len(kv) > 1:
            out[kv[0].strip()] = _value(p[len(kv[0]) + 1:])
    return out


def items(text, key):
    """Every `- {...}` or `- k: v` entry below each `key:` line, as dicts."""
    out, inside, item, buf = [], None, None, None
    for line in text.splitlines():
        bare = line.strip()
        if buf is not None:                       # a flow map that runs over several lines
            buf += " " + bare
        else:
            if not bare or bare.startswith("#"):
                continue
            indent = len(line) - len(line.lstrip())
            if re.match(rf"{key}:\s*(#.*)?$", bare):
                inside, item = indent, None
                continue
            if inside is None:
                continue
            if indent < inside or (indent == inside and not bare.startswith("-")):
                inside = item = None
                continue
            if bare.startswith("- {"):
                item, buf = None, bare[2:]
            elif bare.startswith("- "):
                item = _pairs([bare[2:]])
                out.append(item)
            elif item is not None:
                item.update(_pairs([bare]))
        if buf is not None:
            _, depth, quote = _split(buf, "\0")
            if depth <= 0 and not quote:
                out.append(_pairs(_split(buf[buf.index("{") + 1:buf.rindex("}")], ",")[0]))
                buf = None
    return out


def ids(v):
    """The module ids in a from/to value, or None when it is not made of plain ids."""
    got = [NAME.match(x.strip()) if isinstance(x, str) else None for x in (v if isinstance(v, list) else [v])]
    return [m.group(1) for m in got] if got and all(got) else None


def read_plan(text):
    """-> {'modules': [id], 'edges': Counter{(from, to): n}, 'styles': {(from, to): style}, 'unreadable': [str]}"""
    plan = {"modules": [], "edges": Counter(), "styles": {}, "unreadable": []}
    for m in items(text, "modules"):
        got = ids(m.get("id"))
        if got:
            plan["modules"] += got
        else:
            plan["unreadable"].append(f"module id '{m.get('id')}'")
    for e in items(text, "edges"):
        a, b = ids(e.get("from")), ids(e.get("to"))
        if not a or not b:
            plan["unreadable"].append(f"edge {e.get('from')} -> {e.get('to')}")
            continue
        style = str(e.get("style", "forward")).strip()
        if style not in STYLES:
            plan["unreadable"].append(f"style '{style}' of edge {a[0]} -> {b[0]} (use {', '.join(sorted(STYLES))})")
        n = int(e["count"]) if str(e.get("count", "")).isdigit() else 1
        for x in a:
            for y in b:
                plan["edges"][x, y] += n
                plan["styles"].setdefault((x, y), style)
    return plan


# ---------------------------------------------------------------- the drawing


def read_drawing(root):
    """-> (all ids, Counter of drawn (from, to), number of connectors that name no modules)"""
    names, drawn, untagged = set(), Counter(), 0

    def walk(el, off):
        nonlocal untagged
        if not isinstance(el.tag, str):
            return
        tag = el.tag.rsplit("}", 1)[-1]
        cls = (el.get("class") or "").split()
        if tag in ("defs", "marker", "symbol", "clipPath", "mask", "pattern", "metadata"):
            return
        if el.get("id"):
            names.add(el.get("id"))
        off = off or "legend" in cls or el.get("data-plan") == "ignore" or el.get("data-lint") == "ignore"
        a, b = (el.get("data-from") or "").split(), (el.get("data-to") or "").split()
        if a and b:
            # a shared trunk ("a" -> "b c") only carries its branches, which are counted themselves
            if len(a) == len(b) == 1:
                drawn[a[0], b[0]] += 1
        elif not off and ("edge" in cls or el.get("marker-end")):
            untagged += 1
        for ch in el:
            walk(ch, off)

    walk(root, False)
    return names, drawn, untagged


def tagged(root):
    return any(isinstance(el.tag, str) and el.get("data-from") for el in root.iter())


def check(root, plan):
    """-> [(severity, code, message)]"""
    names, drawn, untagged = read_drawing(root)
    planned, out = plan["edges"], []
    for m in dict.fromkeys(plan["modules"]):
        if m not in names:
            out.append(("error", "module-missing", f"the blueprint plans module '{m}', but no element has id=\"{m}\""))
    extra = drawn - planned
    for (a, b), n in (planned - drawn).items():
        if extra[b, a] >= n:
            extra[b, a] -= n
            out.append(("error", "edge-reversed", f"the blueprint plans {a} -> {b}, but the arrow is drawn as {b} -> {a}"))
        else:
            what = "is not drawn" if not drawn[a, b] else f"is drawn {drawn[a, b]} time(s) instead of {planned[a, b]}"
            out.append(("error", "edge-missing", f"the planned arrow {a} -> {b} {what} (no connector with data-from=\"{a}\" data-to=\"{b}\")"))
    for (a, b), n in extra.items():
        if n > 0:
            out.append(("warn", "edge-unplanned", f"arrow {a} -> {b} is not in the blueprint; add it there with its source, or remove it"))
    if untagged:
        out.append(("warn", "edge-untagged", f"{untagged} connector(s) without data-from/data-to are not compared with the blueprint "
                    "(data-plan=\"ignore\" for arrows inside a mini picture)"))
    for u in plan["unreadable"]:
        out.append(("warn", "blueprint-unreadable", f"{u} cannot be compared; use plain module ids"))
    return out


def main(argv=None):
    argv = sys.argv[1:] if argv is None else argv
    if len(argv) != 2 or argv[0].startswith("-"):
        print(__doc__)
        return 2
    root = ET.fromstring(Path(argv[0]).read_bytes())
    plan = read_plan(Path(argv[1]).read_text(encoding="utf-8"))
    if not tagged(root):
        print("not compared: the connectors carry no data-from/data-to")
        return 2
    res = check(root, plan)
    print(f"plan: {len(plan['modules'])} modules, {sum(plan['edges'].values())} arrows")
    for sev, code, msg in res:
        print(f"  {sev:5s} {code:20s} {msg}")
    print("RESULT " + ("FAIL" if any(s == "error" for s, _, _ in res) else "PASS"))
    return 1 if any(s == "error" for s, _, _ in res) else 0


if __name__ == "__main__":
    sys.exit(main())
