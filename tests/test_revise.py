"""Revising a figure: find what changed in the source, and prove that nothing else changed in the drawing."""
import contextlib
import io
import json
import sys
import tempfile
import unittest
import xml.etree.ElementTree as ET
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "skills" / "ml-paper-figure" / "scripts"))
import render_svg  # noqa: E402
import revise  # noqa: E402

SVG = """<svg xmlns="http://www.w3.org/2000/svg" width="800" height="300" viewBox="0 0 800 300" font-family="Arial, sans-serif">
<rect id="bg" width="800" height="300" fill="#FFFFFF"/>
<path class="edge" data-from="enc" data-to="gate" d="M 200 130 L 298 130" fill="none" stroke="#4B5768" stroke-width="1.6"/>
<path class="edge" data-from="gate" data-to="dec" d="M 400 130 L 498 130" fill="none" stroke="#4B5768" stroke-width="1.6"/>
<rect id="enc" x="100" y="100" width="100" height="60" fill="#EEF1F5" stroke="#4B5768"/><text x="150" y="135" font-size="15">Encoder</text>
<g id="gate" transform="translate(300 100)"><rect width="100" height="60" fill="#FBDFC8" stroke="#C8641F"/><circle cx="50" cy="45" r="5" fill="#C8641F"/></g>
<text x="350" y="125" font-size="15">softmax</text>
<rect id="dec" x="500" y="100" width="100" height="60" fill="#EEF1F5" stroke="#4B5768"/><text x="550" y="135" font-size="15">Decoder</text>
<rect x="520" y="240" width="40" height="10" fill="#4B5768"/></svg>"""
TEX = r"""\section{Intro}
We do things. % a comment
\section{Method}
\subsection{Encoder}
The encoder is frozen.
\subsection{Gate}
The gate applies a softmax. It keeps every token.
"""
PLAN = """```yaml
stages:
  - id: a
    modules:
      - {id: enc, source: "Sec. 2.1"}
      - {id: gate, source: "Sec. 2.2, Eq. 3"}
edges:
  - {from: enc, to: gate, source: "Sec. 2"}
```"""


def changes(new, expect=()):
    a, b = ET.fromstring(SVG), ET.fromstring(new)
    c = revise.compare(a, b)
    return [(x["kind"], x["name"], x["what"]) for x in c], [x["name"] for x in revise.unexpected(c, expect, a, b)]


class Diff(unittest.TestCase):
    def test_no_change(self):
        self.assertEqual(changes(SVG), ([], []))
        self.assertEqual(changes(SVG.replace('x="100" y="100"', 'y="100.0" x="100"')), ([], []))

    def test_module_move_text_and_arrow(self):
        c, odd = changes(SVG.replace("translate(300 100)", "translate(310 100)").replace("softmax", "top-k")
                         .replace("L 298 130", "L 308 130"), ["gate"])
        self.assertIn(("module", "gate", "moved by (10,0)"), c)
        self.assertIn(("text", "softmax", "removed"), c)
        self.assertIn(("text", "top-k", "added"), c)
        self.assertEqual(len(c), 4)
        self.assertEqual(odd, [])           # its arrow and its label come with the module

    def test_side_effects_are_reported(self):
        new = SVG.replace('id="dec" x="500"', 'id="dec" x="503"').replace('x="520" y="240"', 'x="524" y="240"').replace("Encoder", "Backbone")
        c, odd = changes(new, ["gate"])
        self.assertEqual(sorted(odd), sorted(["dec", "Encoder", "Backbone", "rect at (520,240)", "rect at (524,240)"]))
        self.assertEqual(changes(new, ["gate", "dec", "Encoder", "Backbone"])[1], ["rect at (520,240)", "rect at (524,240)"])

    def test_restyle_reversal_and_removal(self):
        self.assertEqual(changes(SVG.replace('fill="#FBDFC8"', 'fill="#FFFFFF"'))[0], [("module", "gate", "restyled")])
        self.assertEqual(changes(SVG.replace("M 400 130 L 498 130", "M 498 130 L 400 130"))[0], [("arrow", "gate->dec", "redrawn")])
        gone = SVG.replace(SVG.splitlines()[3] + "\n", "")
        self.assertEqual(changes(gone, ["gate -> dec"]), ([("arrow", "gate->dec", "removed")], []))


    def test_arrow_with_only_an_id(self):
        old = SVG.replace("</svg>", '<path id="key" class="edge" d="M 700 20 L 740 20" stroke="#4B5768"/></svg>')
        a, b = ET.fromstring(old), ET.fromstring(old.replace("L 740 20", "L 750 20"))
        c = revise.compare(a, b)
        for name, left in (("key", 0), ("#key", 0), ("dec", 1)):
            self.assertEqual(len(revise.unexpected(c, [name], a, b)), left, name)

    def test_labels_and_unnamed_marks_belong_to_the_module_they_touch(self):
        new = SVG.replace("</svg>", '<text x="150" y="176" font-size="13" text-anchor="middle">a wide second line</text>'
                          '<path class="edge" d="M 120 110 L 140 110" stroke="#4B5768"/></svg>')
        self.assertEqual(changes(new, ["enc"])[1], [])
        self.assertEqual(sorted(changes(new, ["dec"])[1]), ["(unnamed)", "a wide second line"])


class Source(unittest.TestCase):
    def test_sections_and_locators(self):
        new = TEX.replace("a softmax", "a top-k rule").replace("a comment", "another comment")
        got = revise.source_changes({"m.tex": TEX}, {"m.tex": new})
        self.assertEqual(got, [("m.tex", "2.2 Gate", "The gate applies a softmax.", "The gate applies a top-k rule.")])
        for loc, hit in (("Sec. 2.2", True), ("Sec. 2", True), ("Section 2.2, Eq. 3", True), ("Sec. 2.1", False), ("Sec. 22", False), ("the Gate section", False)):
            self.assertEqual(revise.cites(f'source: "{loc}"', "2.2 Gate"), hit or "gate" in loc.lower(), loc)

    def test_python_source(self):
        a = "class Net:\n    def forward(self, x):\n        return self.a(x)\n"
        self.assertEqual(revise.source_changes({"m.py": a}, {"m.py": a.replace("self.a", "self.b")}),
                         [("m.py", "forward", "return self.a(x)", "return self.b(x)")])


class Commands(unittest.TestCase):
    def run_it(self, *args):
        out = io.StringIO()
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(out):
            code = revise.main([str(a) for a in args])
        return code, out.getvalue()

    def test_whole_revision(self):
        with tempfile.TemporaryDirectory() as d:
            d = Path(d)
            fig, tex = d / "figs" / "f.svg", d / "m.tex"
            fig.parent.mkdir()
            fig.write_text(SVG, encoding="utf-8")
            fig.with_name("f.blueprint.md").write_text(PLAN, encoding="utf-8")
            tex.write_text(TEX, encoding="utf-8")
            self.assertEqual(self.run_it("stale", fig)[0], 2)                      # no snapshot yet
            self.assertEqual(self.run_it("diff", fig)[0], 2)                       # nothing to compare with
            self.assertEqual(self.run_it("snapshot", fig, tex)[0], 0)
            self.assertEqual(self.run_it("stale", fig)[0], 0)
            tex.write_text(TEX.replace("a softmax", "a top-k rule"), encoding="utf-8")
            code, out = self.run_it("stale", fig)
            self.assertEqual(code, 0)
            self.assertIn("id: gate", out)
            self.assertIn("from: enc", out)
            self.assertNotIn("id: enc", out)
            self.assertEqual(self.run_it("start", fig)[0], 0)
            fig.write_text(SVG.replace("softmax", "top-k"), encoding="utf-8")
            self.assertEqual(self.run_it("start", fig)[0], 2)                      # never overwrite the kept version
            self.assertEqual((fig.parent / "f.before" / "f.svg").read_text(encoding="utf-8"), SVG)
            self.assertEqual(self.run_it("diff", fig, "--no-image", "--expect", "gate")[0], 0)
            self.assertEqual(self.run_it("diff", fig, "--no-image", "--expect", "dec")[0], 1)
            if render_svg.detect_backends().get("chromium"):
                self.run_it("diff", fig, "--expect", "gate")
                self.assertTrue(fig.with_name("f.before-after.png").exists())
            self.assertEqual(self.run_it("done", fig)[0], 0)
            self.assertFalse((fig.parent / "f.before").exists())
            self.assertIn("top-k", json.loads(fig.with_name("f.sources.json").read_text(encoding="utf-8"))["files"]["../m.tex"])
            self.assertEqual(self.run_it("stale", fig)[0], 0)


if __name__ == "__main__":
    unittest.main()
