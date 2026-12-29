#!/usr/bin/env python3
"""revise.py - change a finished figure without disturbing the rest of it (references/revise.md).

  python revise.py snapshot fig.svg paper/method.tex ...   remember the source text the figure was drawn from
  python revise.py stale    fig.svg                        what changed in that text since, and which blueprint entries cite it
  python revise.py start    fig.svg                        keep a copy of the figure, blueprint and caption in fig.before/
  python revise.py diff     fig.svg --expect gate "enc->gate" [--no-image]
                                                           what differs from that copy, and what changed that was not expected;
                                                           writes fig.before-after.png
  python revise.py done     fig.svg                        accept: refresh the snapshot, remove fig.before/

snapshot writes fig.sources.json next to the figure (a local copy of the text; do not publish it with the figure).
--expect takes module ids, arrows ("from->to") and label texts. A module also covers its arrows and what lies in or
next to it. Exit status of stale: 0, or 2 = no snapshot or source file missing. Of diff: 0 = only expected changes, 1 = others too, 2 = cannot compare.
"""
from __future__ import annotations

import argparse
import difflib
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import xml.etree.ElementTree as ET
from collections import defaultdict
from pathlib import Path

SCRIPT_DIR = Path(__file__).resolve().parent
sys.path.insert(0, str(SCRIPT_DIR))
import blueprint_check  # noqa: E402
import render_svg as rs  # noqa: E402

COPIED = (".svg", ".blueprint.md", ".caption.tex")
NEAR = (12.0, 26.0)      # labels and marks this close (sideways, above or below) to an expected module belong to it (user units)
PAINT = ("fill", "stroke", "stroke-width", "stroke-dasharray", "opacity", "fill-opacity", "class", "style", "font-size",
         "font-weight", "font-style", "text-anchor", "marker-end", "marker-start", "href", "{http://www.w3.org/1999/xlink}href")


def sibling(svg, suffix):
    return svg.with_name(svg.stem + suffix)


# ---------------------------------------------------------------- source text


def units(path, text, counters):
    """[(section, sentence or code line)]; sections carry the number LaTeX would give them, counted over all files."""
    out, sec = [], ""
    if path.endswith(".py"):
        for ln in text.splitlines():
            m = re.match(r"\s*(?:async\s+)?(?:def|class)\s+(\w+)", ln)
            sec = m.group(1) if m else sec
            if ln.strip():
                out.append((sec, ln.strip()))
        return out
    text = re.sub(r"(?<!\\)%.*", "", text) if path.endswith(".tex") else text
    head = re.compile(r"\\(section|subsection|subsubsection)(\*?)\s*\{([^{}]*(?:\{[^{}]*\}[^{}]*)*)\}|^(#{1,6})\s+(.+)$", re.M)
    pos, chunks = 0, []
    for m in head.finditer(text):
        chunks.append((sec, text[pos:m.start()]))
        pos = m.end()
        if m.group(1):
            lvl = {"section": 0, "subsection": 1, "subsubsection": 2}[m.group(1)]
            num = ""
            if not m.group(2):
                counters[lvl] += 1
                counters[lvl + 1:] = [0] * (2 - lvl)
                num = ".".join(str(c) for c in counters[:lvl + 1]) + " "
            sec = num + m.group(3).strip()
        else:
            sec = m.group(5).strip()
        chunks.append((sec, sec))
    chunks.append((sec, text[pos:]))
    for s, chunk in chunks:
        for sent in re.split(r"(?<=[.!?])\s+(?=[^a-z])|\n\s*\n", chunk):
            sent = re.sub(r"\s+", " ", sent).strip()
            if sent:
                out.append((s, sent))
    return out


def source_changes(old, new):
    """[(file, section, removed text, added text)] between two {file: text} maps in the same order."""
    out, ca, cb = [], [0, 0, 0], [0, 0, 0]
    for f in old:
        a, b = units(f, old[f], ca), units(f, new.get(f, ""), cb)
        sm = difflib.SequenceMatcher(None, [t for _, t in a], [t for _, t in b], autojunk=False)
        for op, i0, i1, j0, j1 in sm.get_opcodes():
            if op != "equal":
                sec = (b[j0:j1] or a[i0:i1])[0][0]
                out.append((f, sec, " ".join(t for _, t in a[i0:i1]), " ".join(t for _, t in b[j0:j1])))
    return out


def cites(entry, section):
    """Does a blueprint line name this section, by number (one inside the other counts) or by title?"""
    m = re.match(r"([\dA-Z](?:\.\d+)*)\s+(.*)", section)
    num, title = (m.group(1), m.group(2)) if m else ("", section)
    for n in re.findall(r"(?:Sec(?:tion|\.)?|§)\s*(\d+(?:\.\d+)*)", entry):
        if num and (n == num or n.startswith(num + ".") or num.startswith(n + ".")):
            return True
    return len(title) > 3 and title.lower() in entry.lower()


COMMON = set("""about after again against also although because been before being between both cannot could does each either every first
from have here hers into itself just like many might more most much must only other over same second should since some such than that
their them then there these they this those through under until upon very were what when where which while will with within without
would your apply added adds given called used uses using method model output input""".split())


def changed_words(changes):
    """Words of the changed sentences that appear on one side only: the names of what went away or came in."""
    out = set()
    for _, _, a, b in changes:
        wa, wb = ({w.lower() for w in re.findall(r"[A-Za-z][A-Za-z-]{3,}", t)} for t in (a, b))
        out |= (wa ^ wb) - COMMON
    return out


def cmd_snapshot(svg, sources):
    dst = sibling(svg, ".sources.json")
    if sources:
        paths = [Path(s).resolve() for s in sources]
    elif dst.exists():
        paths = [(svg.parent / f).resolve() for f in json.loads(dst.read_text(encoding="utf-8"))["files"]]
    else:
        print("error: name the source files the figure was drawn from", file=sys.stderr)
        return 2
    lost = [str(p) for p in paths if not p.is_file()]
    if lost:
        print(f"error: not found: {', '.join(lost)}", file=sys.stderr)
        return 2
    files = {os.path.relpath(p, svg.parent): p.read_text(encoding="utf-8", errors="replace") for p in paths}
    dst.write_text(json.dumps({"figure": svg.name, "files": files}, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"wrote {dst.name}: {', '.join(files)}")
    return 0


def cmd_stale(svg):
    snap = sibling(svg, ".sources.json")
    if not snap.exists():
        print(f"no {snap.name}: the text the figure was drawn from was not kept. Ask what changed, or compare with the version "
              "control history.")
        return 2
    old = json.loads(snap.read_text(encoding="utf-8"))["files"]
    new, gone = {}, []
    for f in old:
        p = svg.parent / f
        if p.is_file():
            new[f] = p.read_text(encoding="utf-8", errors="replace")
        else:
            gone.append(f)
    for f in gone:
        print(f"missing now: {f} (moved or renamed? run snapshot with the new path after the revision)")
    changes = [c for c in source_changes(old, new) if c[0] not in gone]
    if not changes:
        print("no text changed" + ("" if gone else ": the figure matches the version it was drawn from"))
        return 2 if gone else 0
    for n, (f, sec, a, b) in enumerate(changes, 1):
        print(f"[{n}] {f}" + (f", {sec}" if sec else ""))
        print(f"    - {a}" if a else "    (added)")
        print(f"    + {b}" if b else "    (removed)")
    bp = sibling(svg, ".blueprint.md")
    if bp.exists():
        lines = [ln.strip() for ln in bp.read_text(encoding="utf-8").splitlines() if "source:" in ln]
        in_line = [set(re.findall(r"[a-z][a-z-]{3,}", ln.lower())) for ln in lines]
        words = {w for w in changed_words(changes) if sum(w in s for s in in_line) <= max(3, len(lines) // 6)}   # not the paper's everyday words
        hits = [ln for ln, has in zip(lines, in_line) if any(cites(ln[ln.rindex("source:"):], c[1]) for c in changes if c[1])
                or words & has]
        if not hits:
            print(f"\nno blueprint entry names these sections or words: go through all {len(lines)} entries that have a source")
            return 0
        print(f"\nblueprint entries that cite these places or share a changed word ({len(hits)} of {len(lines)}):")
        for ln in hits:
            print(f"  {ln[:200]}")
        print("This is a starting point: locators such as \"Eq. 4\" are not resolved, and entries that depend on the changed ones are not listed.")
    return 0


# ---------------------------------------------------------------- what differs between two drawings


def num(v, default=0.0):
    try:
        return float(re.sub(r"(px|pt)$", "", str(v).strip()))
    except ValueError:
        return default


def own_box(el, tag, M):
    if tag in ("rect", "image", "use"):
        x, y, w, h = (num(el.get(k, 0)) for k in ("x", "y", "width", "height"))
        pts = [(x, y), (x + w, y), (x, y + h), (x + w, y + h)]
    elif tag in ("circle", "ellipse"):
        x, y = num(el.get("cx", 0)), num(el.get("cy", 0))
        rx, ry = num(el.get("r") or el.get("rx", 0)), num(el.get("r") or el.get("ry", 0))
        pts = [(x - rx, y - ry), (x + rx, y + ry), (x - rx, y + ry), (x + rx, y - ry)]
    elif tag == "line":
        pts = [(num(el.get("x1", 0)), num(el.get("y1", 0))), (num(el.get("x2", 0)), num(el.get("y2", 0)))]
    elif tag in ("polygon", "polyline"):
        v = [float(t) for t in re.split(r"[\s,]+", (el.get("points") or "").strip()) if t]
        pts = list(zip(v[0::2], v[1::2]))
    elif tag == "path":
        pts = rs.path_points(el.get("d"))
    elif tag == "text":
        x, y = (num((el.get(k) or "0").split()[0]) for k in ("x", "y"))
        fs = num(el.get("font-size"), 14)
        w = max((rs._text_width(t, fs, 400) if rs._text_width else 0.55 * fs * len(t)) for t in ["".join(el.itertext()).strip()])
        x -= {"middle": w / 2, "end": w}.get(el.get("text-anchor"), 0)
        pts = [(x, y - 0.75 * fs), (x + w, y + 0.2 * fs)]
    else:
        return None
    pts = [M.ap(x, y) for x, y in pts]
    if not pts:
        return None
    xs, ys = [p[0] for p in pts], [p[1] for p in pts]
    return (min(xs), min(ys), max(xs), max(ys))


def join(a, b):
    return b if a is None else a if b is None else (min(a[0], b[0]), min(a[1], b[1]), max(a[2], b[2]), max(a[3], b[3]))


def read_figure(root):
    """{(kind, name): [item]}: modules (elements with an id), arrows, texts, and shapes that belong to none of them."""
    found = defaultdict(list)

    def walk(el, M, paint, owner):
        if not isinstance(el.tag, str):
            return
        tag = rs.local(el.tag)
        if tag in ("defs", "marker", "symbol", "clipPath", "mask", "pattern", "metadata", "title", "desc", "style") or el.get("data-tex") == "out":
            return
        M = M * rs.parse_transform(el.get("transform"))
        mine = {k: el.get(k) for k in PAINT if el.get(k) is not None}
        paint = {**paint, **{k: v for k, v in mine.items() if k != "class"}}
        look = (tag, tuple(sorted({**paint, "class": mine.get("class", "")}.items())))
        if tag == "text":
            box = own_box(el, tag, M)
            name = re.sub(r"\s+", " ", "".join(el.itertext())).strip()
            found["text", name].append({"box": box, "looks": [look], "shape": []})
            return
        cls = (el.get("class") or "").split()
        if tag != "g" and ("edge" in cls or el.get("marker-end") or el.get("data-from")) and owner is None:
            name = f"{el.get('data-from')}->{el.get('data-to')}" if el.get("data-from") else f"#{el.get('id')}" if el.get("id") else "(unnamed)"
            found["arrow", name].append({"box": own_box(el, tag, M), "looks": [look], "shape": [el.get("d") or ""]})
            return
        if el.get("id"):
            owner = {"box": None, "looks": [], "shape": []}
            found["module", el.get("id")].append(owner)
        box = own_box(el, tag, M)
        if box is not None:
            if owner is None:
                found["shape", f"{tag} at ({box[0]:g},{box[1]:g})"].append({"box": box, "looks": [look], "shape": [el.get("d") or el.get("points") or ""]})
            else:
                owner["box"] = join(owner["box"], box)
                owner["looks"].append(look)
                owner["shape"].append((tuple(round(v, 1) for v in box), el.get("d") or el.get("points") or ""))
        for ch in el:
            walk(ch, M, paint, owner)

    for ch in root:
        walk(ch, rs.Mat(), {}, None)
    return found


def same(a, b, tol=0.15):
    return a == b or (a is not None and b is not None and all(abs(x - y) <= tol for x, y in zip(a, b)))


def describe(a, b):
    out = []
    if not same(a["box"], b["box"]) and a["box"] and b["box"]:
        d = [y - x for x, y in zip(a["box"], b["box"])]
        if abs(d[0] - d[2]) < 0.2 and abs(d[1] - d[3]) < 0.2:
            out.append(f"moved by ({d[0]:g},{d[1]:g})")
        else:
            w = [b["box"][2] - b["box"][0], b["box"][3] - b["box"][1]]
            out.append(f"resized to {w[0]:g} x {w[1]:g}")
    if a["looks"] != b["looks"]:
        out.append("restyled" if len(a["looks"]) == len(b["looks"]) else f"redrawn ({len(a['looks'])} -> {len(b['looks'])} parts)")
    elif not out and a["shape"] != b["shape"]:
        out.append("redrawn")
    return ", ".join(out)


def compare(old, new):
    """[{'kind', 'name', 'what', 'boxes'}]"""
    A, B, out = read_figure(old), read_figure(new), []
    for key in list(dict.fromkeys([*A, *B])):
        a, b = list(A.get(key, [])), list(B.get(key, []))
        pairs = []
        for x in list(a):                                  # unchanged ones first, then the closest
            y = next((y for y in b if not describe(x, y)), None)
            if y is not None:
                a.remove(x)
                b.remove(y)
        while a and b:
            x, y = min(((x, y) for x in a for y in b),
                       key=lambda p: sum(abs(u - v) for u, v in zip(p[0]["box"] or (0,) * 4, p[1]["box"] or (0,) * 4)))
            a.remove(x)
            b.remove(y)
            pairs.append((x, y))
        kind, name = key
        out += [{"kind": kind, "name": name, "what": describe(x, y), "boxes": [x["box"], y["box"]]} for x, y in pairs]
        out += [{"kind": kind, "name": name, "what": "removed", "boxes": [x["box"], None]} for x in a]
        out += [{"kind": kind, "name": name, "what": "added", "boxes": [None, y["box"]]} for y in b]
    return out


def expected_names(expect):
    """Spacing in "a -> b" does not matter; an arrow that has only an id may be given with or without the #."""
    names = {re.sub(r"\s*->\s*", "->", e.strip()) for e in expect}
    return names | {f"#{n}" for n in names if n}


def unexpected(changes, expect, old, new):
    """The changes that no expected module, arrow or text accounts for."""
    expect = expected_names(expect)
    areas = [i["box"] for fig in (read_figure(old), read_figure(new)) for (kind, name), its in fig.items() for i in its
             if kind in ("module", "arrow") and name in expect and i["box"]]

    def inside(box):
        cx, cy = (box[0] + box[2]) / 2, (box[1] + box[3]) / 2
        return any(a[0] <= cx <= a[2] and a[1] <= cy <= a[3] for a in areas)

    def close(box):
        return any(a[0] - NEAR[0] <= box[2] and box[0] <= a[2] + NEAR[0] and a[1] - NEAR[1] <= box[3] and box[1] <= a[3] + NEAR[1] for a in areas)

    out = []
    for c in changes:
        ends = re.split(r"->| ", c["name"]) if c["kind"] == "arrow" else []
        ok = c["name"] in expect or any(e in expect for e in ends)
        if not ok and (c["kind"] in ("text", "shape") or c["name"] == "(unnamed)"):
            ok = all(close(b) for b in c["boxes"] if b)
        elif not ok and c["kind"] == "module":
            ok = all(inside(b) for b in c["boxes"] if b)
        if not ok:
            out.append(c)
    return out


def outlines(changes, odd, side):
    """Boxes to draw: loose shapes that touch each other share one, and none is drawn inside a changed module."""
    here = [(c, c["boxes"][side]) for c in changes if c["boxes"][side]]
    out = [(b, c in odd) for c, b in here if c["kind"] != "shape" or c in odd]
    loose = [b for c, b in here if c["kind"] == "shape" and c not in odd]
    while loose:
        b = loose.pop()
        hit = next((o for o in loose if b[0] - 6 <= o[2] and o[0] <= b[2] + 6 and b[1] - 6 <= o[3] and o[1] <= b[3] + 6), None)
        if hit:
            loose.remove(hit)
            loose.append(join(b, hit))
        elif not any(o[0] - 1 <= b[0] and o[1] - 1 <= b[1] and o[2] + 1 >= b[2] and o[3] + 1 >= b[3] for o, _ in out):
            out.append((b, False))
    return out


def before_after(svg, before, changes, odd):
    """fig.before-after.png: both versions at the same scale, changed places outlined."""
    try:
        from PIL import Image, ImageDraw, ImageFont
    except ImportError:
        return "image not written: needs Pillow"
    with tempfile.TemporaryDirectory(prefix="mlfig_rev_") as td:
        jobs = []
        for n, p in (("before", before), ("after", svg)):
            (Path(td) / n).mkdir()
            shutil.copy(p, Path(td) / n / "f.svg")
            jobs.append(subprocess.Popen([sys.executable, str(SCRIPT_DIR / "render_svg.py"), str(Path(td) / n / "f.svg"), "--no-typeset"],
                                         stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL))
        for j in jobs:
            j.wait()
        ims = []
        for n in ("before", "after"):
            p = Path(td) / n / "f.png"
            if not p.exists():
                return "image not written: no working renderer (try render_svg.py --list-backends)"
            ims.append(Image.open(p).convert("RGB"))
    bar = 44
    try:
        font = ImageFont.load_default(26)
    except TypeError:
        font = ImageFont.load_default()
    out = Image.new("RGB", (max(i.width for i in ims), sum(i.height + bar for i in ims)), "#FFFFFF")
    dr, y = ImageDraw.Draw(out), 0
    for side, (im, title) in enumerate(zip(ims, ("Before", "After"))):
        dr.rectangle([0, y, out.width, y + bar], fill="#E5E7EB")
        dr.text((12, y + 7), title, fill="#111827", font=font)
        out.paste(im, (0, y + bar))
        root = ET.parse(before if side == 0 else svg).getroot()
        vb = [float(v) for v in re.split(r"[\s,]+", root.get("viewBox").strip())]
        k = im.width / vb[2]
        for b, wrong in outlines(changes, odd, side):
            r = [(b[0] - vb[0] - 4) * k, (b[1] - vb[1] - 4) * k + y + bar, (b[2] - vb[0] + 4) * k, (b[3] - vb[1] + 4) * k + y + bar]
            dr.rectangle(r, outline="#D1007A" if wrong else "#0F9D8A", width=4 if wrong else 2)
        y += im.height + bar
    dst = sibling(svg, ".before-after.png")
    out.save(dst)
    return f"wrote {dst.name} (green: expected change, pink: not expected)"


def cmd_start(svg, force):
    d = sibling(svg, ".before")
    if d.exists() and not force:
        print(f"error: {d.name}/ exists from an unfinished revision. Finish it with `done`, or start over from the current files with --force", file=sys.stderr)
        return 2
    d.mkdir(exist_ok=True)
    for s in COPIED:
        src, dst = sibling(svg, s), d / (svg.stem + s)
        if src.exists():
            shutil.copy(src, dst)
        elif dst.exists():
            dst.unlink()
    print(f"kept {', '.join(p.name for p in sorted(d.iterdir()))} in {d.name}/ (PDF and PNG can be exported again from these)")
    root = ET.parse(svg).getroot()
    if not blueprint_check.tagged(root):
        print("note: the arrows carry no data-from/data-to. Add ids and tags first (no visible change), then run start --force (revise.md §1)")
    return 0


def cmd_diff(svg, expect, image):
    before = sibling(svg, ".before") / svg.name
    if not before.exists():
        print(f"error: no {before.parent.name}/ to compare with; run `start` before editing", file=sys.stderr)
        return 2
    old, new = ET.parse(before).getroot(), ET.parse(svg).getroot()
    changes = compare(old, new)
    odd = unexpected(changes, expect, old, new)
    if old.get("viewBox") != new.get("viewBox"):
        print(f"canvas  {old.get('viewBox')} -> {new.get('viewBox')}")
    known = {n for f in (read_figure(old), read_figure(new)) for k, n in f if k != "shape"}
    for e in expect:
        if not expected_names([e]) & known:
            print(f"note    '{e}' is neither a module id, an arrow nor a label in either version")
    for title, its in (("CHANGED as expected", [c for c in changes if c not in odd]), ("CHANGED, NOT EXPECTED", odd)):
        print(f"{title} ({len(its)})")
        loose = [c for c in its if c["kind"] == "shape"] if its is not odd else []
        its = [c for c in its if c not in loose]
        for c in its[:40]:
            print(f"  {c['kind']:7s} {c['name'][:60]}: {c['what']}")
        if loose:
            n = {w: sum(c["what"] == w for c in loose) for w in ("added", "removed")}
            print(f"  shapes  without an id in or next to the expected parts: {n['added']} added, {n['removed']} removed, "
                  f"{len(loose) - n['added'] - n['removed']} changed")
        if len(its) > 40:
            print(f"  ... {len(its) - 40} more")
    for s, label in ((".blueprint.md", "blueprint"), (".caption.tex", "caption")):
        a, b = before.with_name(svg.stem + s), sibling(svg, s)
        if a.exists() and b.exists():
            print(f"{label:9s} {'unchanged: is that right?' if a.read_bytes() == b.read_bytes() else 'changed'}")
    if image:
        print(before_after(svg, before, changes, odd))
    print("RESULT    " + (f"{len(odd)} change(s) that were not expected: undo them, or name them with --expect and say why" if odd else
                          f"{len(changes)} change(s), all expected"))
    return 1 if odd else 0


def cmd_done(svg):
    d = sibling(svg, ".before")
    if sibling(svg, ".sources.json").exists() and cmd_snapshot(svg, []):
        return 2
    if d.exists():
        for s in COPIED:
            (d / (svg.stem + s)).unlink(missing_ok=True)
        try:
            d.rmdir()
            print(f"removed {d.name}/")
        except OSError:
            print(f"kept {d.name}/: it holds files this script did not write")
    return 0


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    for name in ("snapshot", "stale", "start", "diff", "done"):
        p = sub.add_parser(name)
        p.add_argument("svg")
        if name == "snapshot":
            p.add_argument("sources", nargs="*")
        if name == "start":
            p.add_argument("--force", action="store_true", help="replace the copy of an unfinished revision")
        if name == "diff":
            p.add_argument("--expect", nargs="+", default=[], metavar="NAME")
            p.add_argument("--no-image", action="store_true")
    a = ap.parse_args(argv)
    svg = Path(a.svg).resolve()
    if not svg.is_file():
        print(f"error: {svg} not found", file=sys.stderr)
        return 2
    return {"snapshot": lambda: cmd_snapshot(svg, a.sources), "stale": lambda: cmd_stale(svg), "start": lambda: cmd_start(svg, a.force),
            "diff": lambda: cmd_diff(svg, a.expect, not a.no_image), "done": lambda: cmd_done(svg)}[a.cmd]()


if __name__ == "__main__":
    sys.exit(main())
