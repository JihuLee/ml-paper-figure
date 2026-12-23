#!/usr/bin/env python3
"""caption_check.py - compare a figure's symbols and panels with its caption draft.

render_svg.py runs this when <figure>.caption.tex sits next to the SVG (or with --caption FILE).

  python caption_check.py figure1.svg figure1.caption.tex

Reports symbols drawn in the figure as $...$ math that the caption never mentions, and panels such as (b) that the
caption never refers to. It matches notation only. Whether the caption explains a symbol correctly is for a reader.
"""
from __future__ import annotations

import re
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import tex_math  # noqa: E402

GREEK = set("""alpha beta gamma delta epsilon varepsilon zeta eta theta vartheta iota kappa lambda mu nu xi pi varpi rho
varrho sigma varsigma tau upsilon phi varphi chi psi omega Gamma Delta Theta Lambda Xi Pi Sigma Upsilon Phi Psi Omega
ell""".split())
# commands that wrap a symbol and make it a different symbol
WRAP = set("""hat tilde bar vec dot ddot check breve widehat widetilde overline underline mathcal mathbf mathbb mathfrak
mathscr mathsf bm boldsymbol""".split())
SAME = {"widehat": "hat", "widetilde": "tilde", "overline": "bar", "boldsymbol": "bm"}
WORDS = {"text", "mathrm", "textrm", "textsf", "textbf", "textit", "operatorname", "mathit", "mathop"}
MATH = re.compile(r"(?<!\\)\$(.+?)(?<!\\)\$|\\\((.+?)\\\)", re.S)      # $...$ or \(...\)
NUMBER_SETS = set("RNZQCE")          # \mathbb{R}, \mathbb{E}: standard, never defined in a caption


def _arg(s, i):
    """The TeX argument starting at s[i] -> (text, next index)."""
    while i < len(s) and s[i].isspace():
        i += 1
    if i >= len(s):
        return "", i
    if s[i] == "{":
        depth, j = 0, i
        while j < len(s):
            if s[j] == "\\":
                j += 2
                continue
            depth += (s[j] == "{") - (s[j] == "}")
            j += 1
            if depth == 0:
                return s[i + 1:j - 1], j
        return s[i + 1:], len(s)
    if s[i] == "\\":
        m = re.compile(r"\\([A-Za-z]+|.)", re.S).match(s, i)
        if not m:
            return "", len(s)
        if m.group(1) in WRAP | WORDS:
            inner, j = _arg(s, m.end())
            return f"{m.group(0)}{{{inner}}}", j
        return m.group(0), m.end()
    return s[i], i + 1


def _qualifier(script):
    """The part of a sub/superscript that names a different quantity (\\text{KL}, KL), or '' for an index (i, ij, t+1)."""
    m = re.search(r"\\(?:text|mathrm|textrm|operatorname)\s*\{([^{}]*)\}", script)
    if m:
        return m.group(1).strip()
    plain = script.strip()
    return plain if re.fullmatch(r"[A-Z]{2,}|[A-Za-z]{3,}", plain) else ""


def symbols(tex):
    """Symbols in a math snippet, in order: 'w', '\\hat{y}', '\\mathcal{L}_KL'. Indices, numbers and operators are dropped."""
    out, i = [], 0
    while i < len(tex):
        c, sym = tex[i], None
        if c == "\\":
            m = re.compile(r"\\([A-Za-z]+|.)", re.S).match(tex, i)
            if not m:
                break
            name, i = m.group(1), m.end()
            if name in GREEK:
                sym = "\\" + name
            elif name in WRAP:
                arg, i = _arg(tex, i)
                inner = symbols(arg)
                if not inner or (name == "mathbb" and inner[0] in NUMBER_SETS):
                    sym = None
                elif len(inner) > 1 and name in ("overline", "underline", "widehat", "widetilde"):
                    out += inner
                    continue
                else:
                    sym = f"\\{SAME.get(name, name)}{{{inner[0]}}}"
            elif name in WORDS:
                arg, i = _arg(tex, i)
                sym = arg.strip() if len(arg.strip()) == 1 and arg.strip().isalpha() else None
            elif name in ("begin", "end", "label", "tag"):
                _, i = _arg(tex, i)
                continue
        elif c.isalpha():
            sym, i = c, i + 1
        elif c in "_^":              # script of something that is not a symbol: ||x||_2, \sum_{i}
            _, i = _arg(tex, i + 1)
            continue
        else:
            i += 1
            continue
        quals = []
        while True:
            j = i
            while j < len(tex) and tex[j].isspace():
                j += 1
            if j < len(tex) and tex[j] in "_^":
                arg, i = _arg(tex, j + 1)
                quals.append(_qualifier(arg))
            elif j < len(tex) and tex[j] == "'":
                i = j + 1
            else:
                break
        if sym:
            out.append(sym + "".join("_" + q for q in quals if q))
    return out


def zero_arg_macros(preamble):
    """{'wij': 'w_{ij}'} from \\newcommand / \\renewcommand / \\def without arguments."""
    found = {}
    for m in re.finditer(r"\\(?:(?:re)?newcommand\*?|providecommand\*?|def)\s*\{?\\([A-Za-z]+)\}?\s*(?=\{)", preamble or ""):
        found[m.group(1)] = _arg(preamble, m.end())[0]
    return found


def expand(tex, macros):
    """Macros replaced inside math. A definition may bring its own $...$, which is dropped there."""
    macros = {k: re.sub(r"(?<!\\)\$|\\[()]", "", v) for k, v in macros.items()}
    for _ in range(5):
        new = re.sub(r"\\([A-Za-z]+)", lambda m: macros[m.group(1)] + " " if m.group(1) in macros else m.group(0), tex)
        if new == tex:
            break
        tex = new
    return re.sub(r"\\ensuremath\s*\{", "{", tex)


def _math_macros(text):
    """\\ensuremath{X} in running text -> $X$"""
    out, pos = [], 0
    for m in re.finditer(r"\\ensuremath\s*(?=\{)", text):
        if m.start() >= pos:
            arg, end = _arg(text, m.end())
            out += [text[pos:m.start()], "$" + arg.replace("$", "") + "$"]
            pos = end
    return "".join(out) + text[pos:]


def expand_text(text, macros, depth=5):
    """Macros replaced in a caption: \\Kenc or \\Kenc{} in running text may stand for a whole $...$."""
    out, pos = [], 0

    def running(t):
        new = _math_macros(re.sub(r"\\([A-Za-z]+)", lambda m: macros.get(m.group(1)) or m.group(0), t))
        return expand_text(new, macros, depth - 1) if new != t and depth else new
    for m in MATH.finditer(text):
        out += [running(text[pos:m.start()]), "$" + expand(m.group(1) or m.group(2), macros) + "$"]
        pos = m.end()
    return "".join(out) + running(text[pos:])


def caption_math(caption):
    return [a or b for a, b in MATH.findall(caption)]


def strip_comments(tex):
    return re.sub(r"(?<!\\)%.*", "", tex)


def panels(text):
    """Panel letters referred to in a text: (a), (a, b), (a)-(c), (a-c)."""
    got = set()
    dash = r"\s*(?:-{1,3}|\u2013|\u2014|to)\s*"
    for a, b in re.findall(rf"\(([a-z])(?:\)?{dash}\(?)([a-z])\)", text):
        got |= {chr(c) for c in range(ord(a), ord(b) + 1)}
    for grp in re.findall(r"\(([a-z](?:\s*(?:,|and|&|\\&|/)\s*[a-z])*)\)", text):
        got |= set(re.findall(r"\b[a-z]\b", grp))
    return got


def figure_content(root, macros=None):
    """(ordered unique symbols, sorted panel letters) drawn in the figure's source <text> elements."""
    syms, pans = [], set()

    def walk(el):
        if not isinstance(el.tag, str) or el.get("data-tex") == "out":
            return
        if el.tag.rsplit("}", 1)[-1] == "text":
            t = re.sub(r"\s+", " ", "".join(el.itertext())).strip()
            m = re.match(r"\(([a-z])\)", t)
            if m:
                pans.add(m.group(1))
            try:
                segs = tex_math.split_math(t)
            except tex_math.TexError:
                segs = []
            for seg, is_math in segs:
                if is_math:
                    syms.extend(symbols(expand(seg, macros or {})))
            return
        for ch in el:
            walk(ch)

    walk(root)
    return list(dict.fromkeys(syms)), sorted(pans)


def check(root, caption, preamble=""):
    """-> {'words', 'missing_symbols', 'missing_panels'}"""
    macros = zero_arg_macros(preamble)
    caption = strip_comments(caption)
    drawn, pans = figure_content(root, macros)
    known = set()
    for seg in caption_math(expand_text(caption, macros)):
        known |= set(symbols(seg))
    prose = re.sub(r"\$.+?\$|\\\(.+?\\\)", " x ", caption, flags=re.S)
    prose = re.sub(r"\\label\s*\{[^}]*\}|\\[A-Za-z]+\*?", " ", prose)
    words = re.findall(r"[A-Za-z0-9][\w'-]*", prose)
    return {"words": len(words),
            "missing_symbols": [s for s in drawn if s not in known],
            "missing_panels": [p for p in pans if p not in panels(caption)] if len(pans) > 1 else []}


def main(argv=None):
    argv = sys.argv[1:] if argv is None else argv
    if len(argv) != 2 or argv[0].startswith("-"):
        print(__doc__)
        return 2
    svg = Path(argv[0]).read_text(encoding="utf-8")
    m = re.search(r"<metadata id=\"tex-setup\"[^>]*>(.*?)</metadata>", svg, re.S)
    res = check(ET.fromstring(svg.encode("utf-8")), Path(argv[1]).read_text(encoding="utf-8"), m.group(1) if m else "")
    print(f"caption words: {res['words']}")
    print("symbols not in the caption: " + (", ".join(res["missing_symbols"]) or "none"))
    print("panels not in the caption: " + (", ".join(f"({p})" for p in res["missing_panels"]) or "none"))
    return 1 if res["missing_symbols"] or res["missing_panels"] or not res["words"] else 0


if __name__ == "__main__":
    sys.exit(main())
