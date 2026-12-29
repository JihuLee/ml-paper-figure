#!/usr/bin/env python3
"""example_check.py - carry one real example through a figure, and prove that what is drawn is what the file says.

  python example_check.py show sample.json [--record 3 | --record id=sample_017]     fields of one record, with their paths
  python example_check.py check fig.svg fig.blueprint.md                             drawn values against the file

The blueprint names the files (paths relative to the blueprint):
  example:
    - {id: task, file: ../data/tasks.jsonl, record: "id=sample_017", name: "sample_017"}
    - {id: out, file: ../runs/ours.jsonl, record: "id=sample_017"}
In the SVG a <text>, <tspan> or shape says where its content comes from:
  data-src="task:question"                         the drawn text is this field, shortened with "…" or rounded if need be
  data-src="out:tests[2].passed" data-value="true"  a tick, colour or reworded label that stands for this value
  data-src="out:probs[0]" data-length="height"        a bar whose length is proportional to the value
                                                    (a bar alone: add data-unit="270", its length for the value 1)
  data-src="out:groups[0][1]" data-base="1"         an index the file counts from 0 and the figure from 1
  data-src="computed: top 2 of out:probs"           follows from the values; a reader has to check it
  data-src="illustrative"                           made up; the caption has to say so
The id may be left out when there is one file. Texts, code and logs are addressed as a whole: data-src="task:text".
Inside <g data-example="task">, a group around the drawn item only, every text needs a data-src, or data-src="label" for a heading.

render_svg.py runs the check when the blueprint has an `example:` list. JSON, JSONL, CSV and TSV are read as records, anything else as text.
"""
from __future__ import annotations

import argparse
import csv
import json
import re
import sys
import unicodedata
import xml.etree.ElementTree as ET
from collections import defaultdict
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import blueprint_check  # noqa: E402

NUM = re.compile(r"[-+]?(?:\d[\d,]*(?:\.\d+)?|\.\d+)(?:[eE][-+]?\d+)?")
PRIVATE = [("an e-mail address", re.compile(r"[\w.+-]+@[\w-]+\.[A-Za-z]{2,}")),
           ("a key or token", re.compile(r"\b(?:sk|ghp|gho|hf|xox[abp]|AKIA)[-_]?[A-Za-z0-9_-]{12,}")),
           ("a home folder", re.compile(r"(?:/home/|/Users/|C:\\Users\\)[\w.-]+"))]


class ExampleError(Exception):
    pass


# ---------------------------------------------------------------- the record


def load(path, record=None):
    """One record of a data file, or the whole text of any other file."""
    path = Path(path)
    ext = path.suffix.lower()
    try:
        raw = path.read_text(encoding="utf-8-sig")
        if ext == ".json":
            data = json.loads(raw)
        elif ext in (".jsonl", ".ndjson"):
            data = [json.loads(ln) for ln in raw.splitlines() if ln.strip()]
        elif ext in (".csv", ".tsv"):
            data = list(csv.DictReader(raw.splitlines(keepends=True), delimiter="\t" if ext == ".tsv" else ","))
        else:
            return {"text": raw}
    except OSError as e:
        raise ExampleError(f"cannot read {path}: {e.strerror}") from e
    except (UnicodeDecodeError, ValueError, csv.Error) as e:
        raise ExampleError(f"cannot read {path.name}: {e}") from e
    if record in (None, ""):
        if isinstance(data, list) and ext != ".json":
            raise ExampleError(f"{path.name} has {len(data)} records; name one, e.g. record: 0 or record: \"id=...\", or \"all\" for a small table")
        return data
    record = str(record).strip()
    if record == "all":
        return data
    m = re.match(r"([^=]+)=(.*)$", record)
    if m:
        if not isinstance(data, list):
            raise ExampleError(f"{path.name} is not a list of records")
        key, want = m.group(1).strip(), m.group(2).strip()
        hit = [r for r in data if isinstance(r, dict) and key in r and show(r[key]) == want]
        if len(hit) != 1:
            raise ExampleError(f"{len(hit)} records of {path.name} have {record}; exactly one is needed")
        return hit[0]
    if isinstance(data, list) and re.fullmatch(r"\d+", record):
        if int(record) >= len(data):
            raise ExampleError(f"{path.name} has only {len(data)} records")
        return data[int(record)]
    return get(data, record)


def get(data, path):
    """The value at a path such as tests[2].name; a key that itself contains dots is found too."""
    rest = path.strip()
    while rest:
        m = re.match(r"\[(\d+)\]\.?", rest)
        if m and isinstance(data, list):
            if int(m.group(1)) >= len(data):
                raise ExampleError(f"no '{path}' in the record: the list has {len(data)} entries")
            data, rest = data[int(m.group(1))], rest[m.end():]
            continue
        keys = [k for k in data if rest == k or rest.startswith((f"{k}.", f"{k}["))] if isinstance(data, dict) else []
        if not keys:
            raise ExampleError(f"no '{path}' in the record")
        k = max(keys, key=len)
        data, rest = data[k], rest[len(k):].removeprefix(".")
    return data


def show(v):
    if v is None or isinstance(v, bool):
        return {None: "null", True: "true", False: "false"}[v]
    return v if isinstance(v, str) else json.dumps(v, ensure_ascii=False)


def leaves(v, path=""):
    if isinstance(v, dict) and v:
        for k, x in v.items():
            yield from leaves(x, f"{path}.{k}" if path else k)
    elif isinstance(v, list) and v:
        for i, x in enumerate(v):
            yield from leaves(x, f"{path}[{i}]")
    else:
        yield path, v


# ---------------------------------------------------------------- does the drawn text say what the record says?


def norm(s):
    s = unicodedata.normalize("NFKC", s.replace("…", "\x00")).replace("...", "\x00")
    s = s.translate(str.maketrans({"“": '"', "”": '"', "‘": "'", "’": "'", "−": "-", "–": "-", "—": "-", "‑": "-"}))
    return re.sub(r"\s+", " ", s).strip()


def number(s):
    s = s.strip()
    return float(s.replace(",", "")) if NUM.fullmatch(s) else None


def same_number(drawn, value):
    """Drawn 0.73, 73% or 1,200 for a value 0.7312 or 1200: equal after rounding to the drawn digits."""
    pct = drawn.strip().endswith("%")
    text = drawn.strip().rstrip("%").strip().replace("−", "-")
    d = number(text)
    if d is None:
        return False
    digits = len(re.split(r"[eE]", text)[0].partition(".")[2])
    exp = re.search(r"[eE]([-+]?\d+)", text)
    half = 0.5 * 10.0 ** (-digits + (int(exp.group(1)) if exp else 0))
    return any(abs(d - v) <= half * (1 + 1e-9) + 1e-12 for v in ([value, value * 100] if pct else [value]))


def unquote(s):
    return s[1:-1].strip() if len(s) > 1 and s[0] == s[-1] and s[0] in "\"'" else s


def contains(drawn, value):
    """Every piece between the ellipses occurs in the value, whole words only and in order."""
    pos = 0
    for piece in (p.strip() for p in drawn.split("\x00")):
        if not piece:
            continue
        m = re.compile((r"(?<!\w)" if piece[0].isalnum() else "") + re.escape(piece) + (r"(?!\w)" if piece[-1].isalnum() else ""), re.I).search(value, pos)
        if not m:
            return False
        pos = m.end()
    return True


def text_ok(drawn, value):
    if isinstance(value, (int, float)) and not isinstance(value, bool):
        return same_number(drawn, value)
    v = show(value)
    if number(v) is not None and same_number(drawn, number(v)):      # CSV cells are strings
        return True
    d, v = norm(drawn), norm(v)
    return contains(d, v) or contains(unquote(d), v)


def shortened_silently(parts, value):
    """The drawn lines leave out words of the value at a place that has no ellipsis."""
    if not isinstance(value, str) or number(value) is not None:
        return False

    def plain(t):                                                      # list separators may become line breaks or arrows
        return re.sub(r"[\s,;|/]+", " ", unquote(norm(t))).strip().casefold()

    def found(t, whole):
        pieces = [re.escape(p.strip()) for p in t.split("\x00")]
        rx = r"(?:\b|\s|^).*?".join(pieces)
        return any(re.search(f"^{rx}$" if whole else rx, v, re.S) for v in wholes)

    wholes = [plain(v) for v in [value, *value.splitlines()] if v.strip()]
    runs = []                                                          # the value may be drawn at several places
    for ln in map(plain, parts):
        if runs and found(f"{runs[-1]} {ln}", False):
            runs[-1] += f" {ln}"
        else:
            runs.append(ln)
    return not all(found(r, True) for r in runs)


# ---------------------------------------------------------------- the figure


def read_example(text):
    return blueprint_check.items(text, "example")


def drawn_items(root):
    """-> (elements with a data-src as dicts, texts inside data-example groups without one)"""
    got, bare = [], []

    def words(el):
        return re.sub(r"\s+", " ", "".join(el.itertext())).strip()

    def walk(el, group):
        if not isinstance(el.tag, str) or el.get("data-tex") == "out":
            return
        tag = el.tag.rsplit("}", 1)[-1]
        if tag in ("defs", "marker", "symbol", "clipPath", "mask", "pattern", "metadata", "title", "desc"):
            return
        group = group or el.get("data-example") is not None
        src = el.get("data-src")
        if src is not None:
            got.append({"src": src.strip(), "tag": tag, "text": words(el) if tag in ("text", "tspan") else "", "el": el})
        elif tag == "text" and group and words(el) and not any(isinstance(c.tag, str) and c.get("data-src") for c in el.iter()):
            bare.append(words(el))
        for ch in el:
            walk(ch, group)

    walk(root, False)
    return got, bare


def length(el, side):
    try:
        return float(el.get(side))
    except (TypeError, ValueError):
        return None


def check(root, example, folder, caption=None):
    """-> ([(severity, code, message)], {'matched': n, 'computed': [src], 'illustrative': n}, [files that could not be read])"""
    out, lost, data, by_hand = [], [], {}, []
    for n, e in enumerate(example):
        eid = str(e.get("id") or n)
        try:
            data[eid] = load(Path(folder) / str(e.get("file", "")), e.get("record"))
        except ExampleError as err:
            data[eid] = None
            lost.append(str(err))
    drawn, bare = drawn_items(root)
    if not drawn:
        out.append(("error", "example-unused", "the blueprint names an example, but nothing in the drawing has a data-src"))
    matched, made_up, parts, bars = 0, 0, defaultdict(list), defaultdict(list)
    values, seen, rules = {}, set(), defaultdict(list)
    for it in drawn:
        src, el = it["src"], it["el"]
        name = it["text"][:50] or f"{it['tag']} {el.get('id') or ''}".strip()
        if src == "label":
            continue
        if src == "illustrative":
            made_up += 1
            continue
        if src.startswith("computed"):
            rules[src.partition(":")[2].strip() or "no rule given"].append(name)
            continue
        eid, _, path = src.partition(":")
        if eid not in data and len(data) == 1:
            eid, path = next(iter(data)), src
        if eid not in data:
            out.append(("error", "example-source", f"'{name}': data-src=\"{src}\" names no entry of the blueprint's example list ({', '.join(data)})"))
            continue
        seen.add(eid)
        if data[eid] is None:
            continue
        try:
            v = get(data[eid], path)
        except ExampleError as err:
            out.append(("error", "example-source", f"'{name}': {err} ({eid})"))
            continue
        side, stands = el.get("data-length"), el.get("data-value")
        if side:
            num, px = v if isinstance(v, (int, float)) else number(show(v)), length(el, side)
            if num is None or px is None:
                out.append(("error", "example-source", f"'{name}': data-length=\"{side}\" needs a number in the record and that attribute on the shape"))
                continue
            unit = length(el, "data-unit")
            if unit is None:
                bars[side, eid, re.sub(r"\[\d+\]", "[]", path)].append((num, px, name))
            elif abs(px - unit * abs(num)) > max(1.0, 0.03 * px):
                out.append(("error", "example-scale", f"{name}: {side} {px:g} for {src} = {num:g}; with {unit:g} per 1 it would be {unit * abs(num):.1f}"))
                continue
        elif stands is not None or it["text"]:
            if el.get("data-base") and isinstance(v, int) and not isinstance(v, bool):
                v += int(length(el, "data-base") or 0)
            if not text_ok(stands if stands is not None else it["text"], v):
                what = f"stands for '{stands}'" if stands is not None else f"says '{it['text'][:70]}'"
                out.append(("error", "example-mismatch", f"the figure {what}, but {src} is '{norm(show(v))[:90]}'"))
                continue
            if stands is None and path != "text":
                parts[src].append(it["text"])
                values[src] = v
        else:
            out.append(("error", "example-source", f"{name}: a shape with data-src needs data-value (what it stands for) or data-length (what its length shows)"))
            continue
        matched += 1
    for (side, eid, path), got in bars.items():
        # one scale for all bars of a series: length = k * value, from the largest
        big = max(got, key=lambda g: abs(g[0]))
        if len(got) < 2 or not big[0]:
            matched -= len(got)
            by_hand.append(f"{side} of {got[0][2]}: a single bar for {path} = {got[0][0]:g} (data-unit lets the lint check it)")
            continue
        k = big[1] / abs(big[0])
        for num, px, name in got:
            if abs(px - k * abs(num)) > max(1.0, 0.03 * big[1]):
                out.append(("error", "example-scale", f"{name}: {side} {px:g} for the value {num:g}; on the scale of the largest bar of {eid}:{path} it would be {k * abs(num):.1f}"))
    by_hand += [f"{', '.join(names)}: {rule}" for rule, names in rules.items()]
    for src, p in parts.items():
        if shortened_silently(p, values[src]):
            out.append(("warn", "example-cut", f"'{' '.join(p)[:60]}' leaves out part of {src} without \"…\""))
    for t in bare:
        out.append(("warn", "example-untraced", f"'{t[:50]}' lies in the example but has no data-src (data-src=\"label\" for a heading)"))
    for eid in data:
        if drawn and eid not in seen:
            out.append(("warn", "example-unused", f"nothing in the drawing comes from the example entry '{eid}'"))
    text = " ".join(it["text"] for it in drawn if it["src"] not in ("label", "illustrative"))
    for what, rx in PRIVATE:
        m = rx.search(text)
        if m:
            out.append(("warn", "example-private", f"the figure shows what looks like {what}: '{m.group(0)[:12]}…'. Replace it unless the user agreed to publish it"))
    if caption is not None:
        cap = norm(re.sub(r"\\([_&%#$])", r"\1", re.sub(r"\\(?:texttt|emph|textit|textbf)\{([^{}]*)\}", r"\1", caption))).casefold()
        for e in example:
            if e.get("name") and norm(str(e["name"])).casefold() not in cap:
                out.append(("warn", "example-caption", f"the caption does not name the example ('{e['name']}'), so readers cannot look it up"))
        honest = re.search(r"illustrat|invented|made.up|hypothetical|schematic", cap)
        if made_up and not honest:
            out.append(("warn", "example-caption", f"{made_up} drawn item(s) are marked illustrative, but the caption does not say so"))
    return out, {"matched": matched, "computed": list(dict.fromkeys(by_hand)), "illustrative": made_up}, lost


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    p = sub.add_parser("show")
    p.add_argument("file")
    p.add_argument("--record", help="number, field=value, or all")
    p = sub.add_parser("check")
    p.add_argument("svg")
    p.add_argument("blueprint")
    a = ap.parse_args(argv)
    try:
        if a.cmd == "show":
            if a.record is None and Path(a.file).suffix.lower() in (".jsonl", ".ndjson", ".csv", ".tsv"):
                recs = load(a.file, "all")
                print(f"{len(recs)} records; the fields of one: --record 0 or --record field=value")
                for i, r in enumerate(recs[:20]):
                    print(f"  {i}: {norm(show(r))[:150]}")
                return 0
            rec = load(a.file, a.record)
            for path, v in list(leaves(rec))[:80]:
                for what, rx in PRIVATE:
                    if rx.search(show(v)):
                        print(f"! {path or 'the file'} holds what looks like {what}")
                t = norm(show(v)).replace("\x00", "…")
                print(f"{path or '(whole file)'}  [{len(t)} chars]  {t[:110]}{'…' if len(t) > 110 else ''}")
            print("Read the texts for names and other personal details before drawing them; only addresses, keys and home folders are detected here.")
            return 0
        plan = Path(a.blueprint)
        example = read_example(plan.read_text(encoding="utf-8"))
        if not example:
            raise ExampleError("the blueprint has no example list")
        cap = Path(a.svg).with_suffix(".caption.tex")
        res, stats, lost = check(ET.fromstring(Path(a.svg).read_bytes()), example, plan.parent, cap.read_text(encoding="utf-8") if cap.exists() else None)
    except (ExampleError, OSError) as e:
        print(f"error: {e}", file=sys.stderr)
        return 2
    for sev, code, msg in res:
        print(f"  {sev:5s} {code:17s} {msg}")
    print(summary(stats))
    for s in lost:
        print(f"  not compared: {s}")
    bad = any(s == "error" for s, _, _ in res)
    print("RESULT " + ("FAIL" if bad else "PARTIAL" if lost else "PASS"))
    return 1 if bad else 2 if lost else 0


def summary(stats):
    hand = f"; computed, check by hand: {' | '.join(stats['computed'])}" if stats["computed"] else ""
    return f"example: {stats['matched']} drawn values match the file, {stats['illustrative']} marked illustrative{hand}"


if __name__ == "__main__":
    sys.exit(main())
