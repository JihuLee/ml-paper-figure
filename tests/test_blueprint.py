"""The drawing is compared with the blueprint: missing, reversed, detached and wrongly styled arrows are errors."""
import re
import subprocess
import sys
import tempfile
import unittest
import xml.etree.ElementTree as ET
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SKILL = ROOT / "skills" / "ml-paper-figure"
sys.path.insert(0, str(SKILL / "scripts"))
import blueprint_check  # noqa: E402
import render_svg  # noqa: E402

PLAN = """```yaml
target: neurips
stages:
  - id: a
    modules:
      - {id: enc, kind: rect, label: "Vision|Encoder, frozen", source: "Sec. 3 {a}"}
      - {id: [dec, other],
         kind: rect}
edges:   # main path
  - {from: enc.right, to: [dec.left, other], style: forward, note: B'A' is fine, source: "Eq. 1, 2"}
  - from: dec.bottom
    to: enc.bottom
    style: loss
colors: {enc: frozen}
```"""
A = '<path class="edge" data-from="enc" data-to="dec" d="M 200 130 L 398 130" fill="none" stroke="#4B5768" stroke-width="1.6" marker-end="url(#m)"/>'
FORK = '<path class="edge" data-from="enc" data-to="other" d="M 300 130 L 300 42 Q 300 34 308 34 L 398 34" fill="none" stroke="#4B5768" stroke-width="1.6" marker-end="url(#m)"/>'
LOSS = '<path class="edge" data-from="dec" data-to="enc" d="M 450 160 L 450 212 Q 450 220 442 220 L 158 220 Q 150 220 150 212 L 150 162" fill="none" stroke="#A84B61" stroke-width="1.4" stroke-dasharray="5 3.5" marker-end="url(#m)"/>'
BOXES = "".join(f'<rect id="{i}" x="{x}" y="{y}" width="100" height="{h}" fill="#EEF1F5" stroke="#4B5768"/>'
                for i, x, y, h in (("enc", 100, 100, 60), ("dec", 400, 100, 60), ("other", 400, 14, 40)))


def svg(body):
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="800" height="300" viewBox="0 0 800 300" font-family="Arial, sans-serif">
<defs><marker id="m" viewBox="0 0 10 8" refX="7.5" refY="4" markerWidth="8" markerHeight="6.4" markerUnits="userSpaceOnUse" orient="auto"><path d="M0 0L10 4L0 8Z"/></marker></defs>
<rect width="800" height="300" fill="#FFFFFF"/>{body}</svg>"""


def codes(body, plan=PLAN):
    return Counter(c for _, c, _ in blueprint_check.check(ET.fromstring(svg(body)), blueprint_check.read_plan(plan)))


class Plan(unittest.TestCase):
    def test_parser(self):
        p = blueprint_check.read_plan(PLAN)
        self.assertEqual(p["modules"], ["enc", "dec", "other"])
        self.assertEqual(dict(p["edges"]), {("enc", "dec"): 1, ("enc", "other"): 1, ("dec", "enc"): 1})
        self.assertEqual(p["styles"]["dec", "enc"], "loss")
        self.assertEqual(p["unreadable"], [])

    def test_unreadable_edges_are_reported(self):
        p = blueprint_check.read_plan("edges:\n  - {from: a, to: b -> c}\n  - {from: a, to: b, count: 2, style: wavy}\n")
        self.assertEqual(len(p["unreadable"]), 2)
        self.assertEqual(p["edges"]["a", "b"], 2)

    def test_complete_drawing(self):
        self.assertFalse(codes(BOXES + A + FORK + LOSS))

    def test_differences(self):
        self.assertEqual(codes(BOXES + A + FORK), {"edge-missing": 1})
        self.assertEqual(codes(BOXES.replace('id="other"', 'id="x"') + A + FORK + LOSS)["module-missing"], 1)
        self.assertEqual(codes(BOXES + A + FORK + LOSS + A), {"edge-unplanned": 1})
        self.assertEqual(codes(BOXES + A + FORK + LOSS + '<path class="edge" d="M 0 0 L 9 9"/>'), {"edge-untagged": 1})
        swapped = FORK.replace('data-from="enc" data-to="other"', 'data-from="other" data-to="enc"')
        self.assertEqual(codes(BOXES + A + swapped + LOSS), {"edge-reversed": 1})

    def test_examples_match_their_plans(self):
        for f in sorted((ROOT / "examples").glob("**/figure1*.blueprint.md")):
            fig = f.with_name(f.name.replace(".blueprint.md", ".svg"))
            plan = blueprint_check.read_plan(f.read_text(encoding="utf-8"))
            self.assertTrue(plan["edges"], f)
            self.assertEqual(blueprint_check.check(ET.fromstring(fig.read_bytes()), plan), [], f)


class Lint(unittest.TestCase):
    def run_it(self, body, *args, plan=PLAN):
        with tempfile.TemporaryDirectory() as d:
            p = Path(d) / "f.svg"
            p.write_text(svg(body), encoding="utf-8")
            if plan:
                (Path(d) / "f.blueprint.md").write_text(plan, encoding="utf-8")
            return subprocess.run([sys.executable, str(SKILL / "scripts" / "render_svg.py"), str(p), "--check", *args],
                                  capture_output=True, text=True).stdout

    def test_missing_arrow_fails_without_browser(self):
        out = self.run_it(BOXES + A + LOSS, "--no-browser")
        self.assertIn("edge-missing", out)
        self.assertIn("RESULT    FAIL", out)

    def test_untagged_figure_is_partial(self):
        out = self.run_it(BOXES + re.sub(r' data-(from|to)="\w+"', "", A + FORK + LOSS), "--no-browser")
        self.assertIn("needs data-from/data-to", out)
        self.assertIn("RESULT    PARTIAL", out)
        self.assertNotIn("edge-missing", out)

    @unittest.skipUnless(render_svg.detect_backends().get("chromium"), "needs Chromium")
    def test_geometry(self):
        ok = self.run_it(BOXES + A + FORK + LOSS)
        self.assertNotRegex(ok, r"edge-(reversed|detached|style|missing)")
        self.assertIn("RESULT    PASS", ok)
        for code, bad in (("edge-reversed", A.replace("M 200 130 L 398 130", "M 400 130 L 202 130")),
                          ("edge-detached", A.replace("L 398 130", "L 350 130")),
                          ("edge-style", A.replace(' marker-end="url(#m)"', "")),
                          ("edge-style", A.replace(" d=", ' stroke-dasharray="5 3.5" d='))):
            self.assertIn(code, self.run_it(BOXES + bad + FORK + LOSS), bad)
        self.assertIn("edge-style", self.run_it(BOXES + A + FORK + LOSS.replace(' stroke-dasharray="5 3.5"', "")))
        # without a plan the arrows must still touch the modules they name
        self.assertIn("edge-detached", self.run_it(BOXES + A.replace("L 398 130", "L 350 130"), plan=None))

    @unittest.skipUnless(render_svg.detect_backends().get("chromium"), "needs Chromium")
    def test_label_between_module_and_arrow(self):
        t = '<text x="450" y="178" font-size="14" text-anchor="middle" fill="#1F2937">3 x H x W</text>'
        low = LOSS.replace("M 450 160", "M 450 186")
        self.assertNotIn("edge-detached", self.run_it(BOXES + A + FORK + low + t))
        self.assertIn("edge-detached", self.run_it(BOXES + A + FORK + low))


if __name__ == "__main__":
    unittest.main()
