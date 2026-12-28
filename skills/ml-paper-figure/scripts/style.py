#!/usr/bin/env python3
"""Style presets: the look of a figure (colours, line weight, corners), kept apart from what its parts mean.

  python3 style.py list                                  # the presets and what they suit
  python3 style.py show textbook                         # colours per role, geometry and rules of one preset
  python3 style.py primitives textbook                   # references/svg-primitives.md with the preset filled in
  python3 style.py apply fig.svg --style textbook -o fig-textbook.svg    # restyle a finished figure

A preset is a JSON file in assets/styles/ (or a path to your own file with the same keys). soft-pastel is the base:
the snippets in references/ and the output of svg_geom.py are written in its colours and translated from there.
Python 3.8+, standard library only.
"""
import argparse
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
STYLES = ROOT / "assets" / "styles"
BASE = "soft-pastel"
HEX = re.compile(r"#[0-9A-Fa-f]{6}\b")
MIN_LINE = 1.0      # user units: 0.5pt at 2u = 1pt


def names():
    found = sorted(p.stem for p in STYLES.glob("*.json"))
    return [BASE] + [n for n in found if n != BASE]


def load(name):
    """A preset by name, or a JSON file by path. Missing colours or unknown keys are an error, not a silent fallback."""
    path = STYLES / f"{name}.json"
    if not path.is_file():
        path = Path(name)
        if path.suffix != ".json" or not path.is_file():
            raise ValueError(f"unknown style '{name}' (have: {', '.join(names())}, or a path to a .json file)")
    st = json.loads(path.read_text(encoding="utf-8"))
    st["name"] = path.stem
    if path != STYLES / f"{BASE}.json":
        want, got = set(load(BASE)["colors"]), set(st.get("colors", {}))
        if want != got:
            raise ValueError(f"{path.name}: missing colours {sorted(want - got)}, unknown colours {sorted(got - want)}")
    seen = {}
    for key, value in st["colors"].items():
        if not HEX.fullmatch(value):
            raise ValueError(f"{path.name}: {key} is not a #RRGGBB colour: {value}")
        other = seen.setdefault(value.upper(), key)
        if other != key:    # a figure could not be translated back
            raise ValueError(f"{path.name}: {key} and {other} share {value}; change one of them slightly")
    return st


def _luminance(h):
    v = [int(h[i:i + 2], 16) / 255 for i in (1, 3, 5)]
    r, g, b = [c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4 for c in v]
    return 0.2126 * r + 0.7152 * g + 0.0722 * b


def contrast(a, b):
    hi, lo = sorted((_luminance(a), _luminance(b)), reverse=True)
    return (hi + 0.05) / (lo + 0.05)


def is_coloured(value, style_name):
    """Is this one of the accent colours? A dark grey outline has contrast too, but it does not mark the hero."""
    if style_name not in names():
        return True
    return value.upper() in {v.upper() for k, v in load(style_name)["colors"].items() if k.startswith("proposed.")}


def style_of(svg_text):
    m = re.search(r"<svg\b[^>]*\bdata-style=\"([^\"]+)\"", svg_text)
    return m.group(1) if m else BASE


def _num(v):
    return f"{v:.2f}".rstrip("0").rstrip(".")


def _attr(tag, name):
    m = re.search(rf'(?<![\w-]){name}="([\d.]+)"', tag)
    return float(m.group(1)) if m else None


def _set(tag, name, value):
    return re.sub(rf'(?<![\w-]){name}="[\d.]+"', f'{name}="{_num(value)}"', tag, count=1)


def recolour(text, src, dst):
    table = {v.upper(): dst["colors"][k] for k, v in src["colors"].items()}
    return HEX.sub(lambda m: table.get(m.group(0).upper(), m.group(0)), text)


def to_base(value, svg_text):
    """A string with colours as the base style has them, so restyling a figure does not make its typeset math look changed."""
    name = style_of(svg_text)
    if name == BASE or name not in names():
        return value
    st, base = load(name), load(BASE)

    def rgb(m):
        h = recolour("#%02X%02X%02X" % tuple(int(v) for v in m.groups()), st, base)
        return "rgb(%d, %d, %d)" % tuple(int(h[i:i + 2], 16) for i in (1, 3, 5))
    return re.sub(r"rgb\((\d+), ?(\d+), ?(\d+)\)", rgb, recolour(value, st, base))


def _shape(tag, src, dst):
    """Corner radius and line weight of one start tag."""
    gs, gd = src["geometry"], dst["geometry"]
    rx, w, h = _attr(tag, "rx"), _attr(tag, "width"), _attr(tag, "height")
    if tag.startswith("<rect") and rx is not None and w and h:
        half = min(w, h) / 2
        if rx < 0.96 * half:    # a pill keeps its shape, it means "loss"
            tag = _set(tag, "rx", min(rx * gd["radius"] / gs["radius"], 0.9 * half))
    sw = _attr(tag, "stroke-width")
    if sw is not None and sw >= MIN_LINE:
        k = "edge" if re.search(r'class="[^"]*\bedge\b', tag) else "line"
        tag = _set(tag, "stroke-width", max(MIN_LINE, sw * gd[k] / gs[k]))
    return tag


def _markers(text, dst):
    base = {"viewBox": "0 0 10 8", "refX": 7.5, "refY": 4, "markerWidth": 8, "markerHeight": 6.4, "d": "M0 0L10 4L0 8L2.5 4Z"}
    g = dst["geometry"].get("marker", base)

    def one(m):
        fill = re.search(r'fill="([^"]+)"', m.group(3))
        return (f'<marker id="{m.group(1)}" viewBox="{g["viewBox"]}" refX="{g["refX"]}" refY="{g["refY"]}" '
                f'markerWidth="{g["markerWidth"]}" markerHeight="{g["markerHeight"]}" markerUnits="userSpaceOnUse" orient="auto">'
                f'<path d="{g["d"]}" fill="{fill.group(1) if fill else "#000000"}"/></marker>')
    return re.sub(r'<marker id="(ah-[\w-]+)"([^>]*)>(.*?)</marker>', one, text, flags=re.S)


def restyle(text, src, dst):
    """Translate SVG markup (a file, a snippet or a document with snippets). Coordinates and text stay as they are."""
    if src["name"] == dst["name"]:
        return text
    text = _markers(recolour(text, src, dst), dst)
    parts = re.split(r"(<g id=\"badge-.*?</g>|<marker .*?</marker>)", text, flags=re.S)    # small icons keep their line weight
    return "".join(p if i % 2 else re.sub(r"<(?:rect|path|circle|ellipse|line|polygon|polyline)\b[^>]*>",
                                          lambda m: _shape(m.group(0), src, dst), p) for i, p in enumerate(parts))


def primitives(st):
    text = (ROOT / "references" / "svg-primitives.md").read_text(encoding="utf-8")
    if st["name"] != BASE:
        text = re.sub(r"The colours, outlines and corners here are those of the default style.*?\n\n",
                      f"Colours, outlines, corners and arrowheads below are those of the style `{st['name']}`. "
                      f"Call `svg_geom.py` with `--style {st['name']}`.\n\n", text, count=1, flags=re.S)
        text = text.replace(f'data-style="{BASE}"', f'data-style="{st["name"]}"')
    return restyle(text, load(BASE), st)


def apply_file(text, dst):
    src = load(style_of(text))
    out = restyle(text, src, dst)
    if "<svg" in out:
        out = re.sub(r'(<svg\b[^>]*?)\s+data-style="[^"]*"', r"\1", out, count=1)
        out = re.sub(r"<svg\b", f'<svg data-style="{dst["name"]}"', out, count=1)
    return out


def other_colours(text, st):
    """Colours that are not part of the preset: pictures, or cells whose colour was computed."""
    known = {v.upper() for v in st["colors"].values()} | {"#FFFFFF"}
    count = {}
    for h in HEX.findall(re.sub(r'<g data-tex="out".*?</g>', "", text, flags=re.S)):
        if h.upper() not in known:
            count[h.upper()] = count.get(h.upper(), 0) + 1
    return count


def foreign_tokens(text):
    """Base colours left in a figure that declares another style: usually a snippet pasted without translation."""
    name = style_of(text)
    if name not in names() or name == BASE:     # a user's own preset cannot be looked up from its name
        return {}
    st, base = load(name), load(BASE)
    own = {v.upper() for v in st["colors"].values()}
    left = {v.upper(): k for k, v in base["colors"].items() if v.upper() not in own}
    return {h: left[h] for h in {x.upper() for x in HEX.findall(text)} if h in left}


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = p.add_subparsers(dest="cmd", required=True)
    sub.add_parser("list")
    for c in ("show", "primitives"):
        sub.add_parser(c).add_argument("style")
    sp = sub.add_parser("apply")
    sp.add_argument("svg")
    sp.add_argument("--style", required=True)
    sp.add_argument("-o", "--out", required=True, help="output file (the input is never overwritten)")
    a = p.parse_args(argv)
    try:
        if a.cmd == "list":
            for n in names():
                st = load(n)
                print(f"{n}{' (default)' if n == BASE else ''}\n  look:     {st['look']}\n  best for: {st['best_for']}")
            print(f"preview: {STYLES / 'preview.png'}")
            return 0
        st = load(a.style)
        if a.cmd == "show":
            g = st["geometry"]
            print(f"{st['title']}: {st['look']}\nbest for: {st['best_for']}\n")
            print(f'root element: <svg data-style="{st["name"]}" ...>')
            print(f"corners x{g['radius']}, outlines x{g['line']}, arrows {_num(max(MIN_LINE, 1.6 * g['edge']))}u, "
                  f"text padding >= {g['text_pad_x']}u sideways and >= {g['text_pad_y']}u above and below\n")
            roles = {}
            for k, v in st["colors"].items():
                r, part = k.split(".")
                roles.setdefault(r, []).append(f"{part} {v}")
            for r, parts in roles.items():
                print(f"{r:10} " + "  ".join(parts))
            print("\n" + "\n".join(f"- {n}" for n in st["notes"]))
        elif a.cmd == "primitives":
            print(primitives(st))
        else:
            src, out = Path(a.svg), Path(a.out)
            if src.resolve() == out.resolve():
                raise ValueError("write to a new file with -o, so the original stays available")
            text = apply_file(src.read_text(encoding="utf-8"), st)
            out.write_text(text, encoding="utf-8")
            print(f"{out}: {st['title']}. Run render_svg.py on it; outlines and padding changed.")
            rest = other_colours(text, st)
            if rest:
                top = ", ".join(sorted(rest, key=lambda h: -rest[h])[:6])
                print(f"{len(rest)} colour(s) are not part of the preset and were kept ({top}{', ...' if len(rest) > 6 else ''}). "
                      "Fine for pictures. Recompute cells whose shade was calculated from the old role colours.")
    except (ValueError, OSError) as e:
        print(f"error: {e}", file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())
