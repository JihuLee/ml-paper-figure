"""Tests for scripts/style.py, the presets in assets/styles/ and the --style option of svg_geom.py."""
import contextlib
import io
import json
import re
import subprocess
import sys
import tempfile
import unittest
import xml.etree.ElementTree as ET
from pathlib import Path

SKILL = Path(__file__).resolve().parents[1] / "skills" / "ml-paper-figure"
sys.path.insert(0, str(SKILL / "scripts"))
import style  # noqa: E402
import svg_geom  # noqa: E402

BASE = style.load(style.BASE)
OTHERS = [n for n in style.names() if n != style.BASE]


def luminance(h):
    v = [int(h[i:i + 2], 16) / 255 for i in (1, 3, 5)]
    r, g, b = [c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4 for c in v]
    return 0.2126 * r + 0.7152 * g + 0.0722 * b


def contrast(a, b):
    hi, lo = sorted((luminance(a), luminance(b)), reverse=True)
    return (hi + 0.05) / (lo + 0.05)


def geom(*argv):
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        svg_geom.main(list(argv))
    return buf.getvalue()


class Presets(unittest.TestCase):
    def test_text_is_legible_on_its_ground(self):
        for n in style.names():
            c = style.load(n)["colors"]
            for t in ("primary", "secondary", "muted"):
                self.assertGreaterEqual(contrast(c[f"text.{t}"], "#FFFFFF"), 4.5, (n, t))
                self.assertGreaterEqual(contrast(c[f"text.{t}"], c["card.fill"]), 4.45, (n, t))
            for role in ("data", "frozen", "proposed", "train", "loss", "aux", "highlight"):
                self.assertGreaterEqual(contrast(c["text.primary"], c[f"{role}.fill"]), 7, (n, role))
                self.assertGreaterEqual(contrast(c[f"{role}.ink"], c[f"{role}.fill"]), 3.8, (n, role))

    def test_textbook_has_one_hue(self):
        for key, h in style.load("textbook")["colors"].items():
            grey = len({h[1:3], h[3:5], h[5:7]}) == 1
            self.assertEqual(grey, not key.startswith("proposed."), key)

    def test_arrowheads_reach_two_units_past_the_path(self):
        for n in style.names():
            m = style.load(n)["geometry"].get("marker")
            if m:
                _, _, vw, _ = map(float, m["viewBox"].split())
                self.assertAlmostEqual((vw - m["refX"]) * m["markerWidth"] / vw, svg_geom.ARROW_TIP)

    def test_incomplete_or_ambiguous_preset_is_refused(self):
        with tempfile.TemporaryDirectory() as d:
            p = Path(d) / "mine.json"
            mine = json.loads((style.STYLES / "friendly.json").read_text(encoding="utf-8"))
            for change in ({"loss.ink": None}, {"loss.ink": "red"}, {"loss.ink": mine["colors"]["aux.ink"]}):
                bad = json.loads(json.dumps(mine))
                for k, v in change.items():
                    bad["colors"].pop(k) if v is None else bad["colors"].update({k: v})
                p.write_text(json.dumps(bad), encoding="utf-8")
                with self.assertRaises(ValueError):
                    style.load(str(p))
            p.write_text(json.dumps(mine), encoding="utf-8")
            self.assertEqual(style.load(str(p))["name"], "mine")
        with self.assertRaises(ValueError):
            style.load("no-such-style")


class Restyle(unittest.TestCase):
    def test_reference_snippets_use_only_known_colours(self):
        """A new hex in the references needs a token, or every other style would show the base colour."""
        text = (SKILL / "references" / "svg-primitives.md").read_text(encoding="utf-8")
        self.assertEqual(style.other_colours(text, BASE), {})
        for n in OTHERS:
            st = style.load(n)
            out = style.restyle(text, BASE, st)
            left = {h.upper() for h in style.HEX.findall(out)} & {v.upper() for v in BASE["colors"].values()}
            self.assertEqual(left, set(), n)

    def test_primitives_speak_of_their_own_style(self):
        for n in OTHERS:
            out = style.primitives(style.load(n))
            self.assertIn(f'data-style="{n}"', out)
            self.assertNotIn("soft-pastel", out)

    def test_only_the_look_changes(self):
        text = (SKILL / "assets" / "example-figure1.svg").read_text(encoding="utf-8")
        strip = re.compile(r'''\s(?:fill|stroke|stroke-width|rx|data-style)=(?:"[^"]*"|'[^']*')|<marker.*?</marker>''', re.S)
        for n in OTHERS:
            out = style.apply_file(text, style.load(n))
            ET.fromstring(out)
            self.assertEqual(strip.sub("", out), strip.sub("", text), n)
            self.assertEqual(style.style_of(out), n)
            self.assertEqual(style.foreign_tokens(out), {}, n)

    def test_colours_survive_a_round_trip(self):
        text = (SKILL / "assets" / "example-figure1.svg").read_text(encoding="utf-8")
        back = text
        for n in OTHERS + [style.BASE]:
            back = style.apply_file(back, style.load(n))
        self.assertEqual([h.upper() for h in style.HEX.findall(back)], [h.upper() for h in style.HEX.findall(text)])

    def test_math_signature_ignores_the_restyle(self):
        for n in OTHERS:
            ink = style.load(n)["colors"]["loss.ink"]
            svg = f'<svg data-style="{n}">'
            self.assertEqual(style.to_base(f'x="1" fill="{ink}"', svg), 'x="1" fill="#A84B61"')
            rgb = "rgb(%d, %d, %d)" % tuple(int(ink[i:i + 2], 16) for i in (1, 3, 5))
            self.assertEqual(style.to_base(rgb, svg), "rgb(168, 75, 97)")
        self.assertEqual(style.to_base('fill="#A84B61"', "<svg>"), 'fill="#A84B61"')

    def test_restyled_math_is_still_valid_when_rendered(self):
        with tempfile.TemporaryDirectory() as d:
            for n in OTHERS:
                p = Path(d) / f"{n}.svg"
                p.write_text(style.apply_file((SKILL / "assets" / "example-figure1.svg").read_text(encoding="utf-8"),
                                              style.load(n)), encoding="utf-8")
                r = subprocess.run([sys.executable, str(SKILL / "scripts" / "render_svg.py"), str(p), "--target", "neurips",
                                    "--check", "--no-browser"], capture_output=True, text=True)
                self.assertIn("RESULT", r.stdout, r.stderr)
                self.assertNotIn("math-stale", r.stdout)
                self.assertNotIn("style-mix", r.stdout)

    def test_pills_and_hairlines(self):
        fr = style.load("friendly")
        pill = style.restyle('<rect x="0" y="0" width="60" height="22" rx="11" stroke-width="1.2"/>', BASE, fr)
        self.assertIn('rx="11"', pill)
        box = style.restyle('<rect x="0" y="0" width="60" height="22" rx="7" stroke-width="1.2"/>', BASE, fr)
        self.assertIn('rx="9.9"', box)      # never a full pill, which means loss
        thin = style.restyle('<rect x="0" y="0" width="60" height="22" rx="6" stroke-width="1.1"/>', BASE, style.load("textbook"))
        self.assertIn('stroke-width="1"', thin)     # 0.5pt floor

    def test_left_over_base_colour_is_found(self):
        svg = '<svg data-style="textbook"><rect fill="#E79A5D"/><rect fill="#D2A679"/></svg>'
        self.assertEqual(style.foreign_tokens(svg), {"#E79A5D": "proposed.stroke"})
        self.assertEqual(style.foreign_tokens(svg.replace(' data-style="textbook"', "")), {})


class Geometry(unittest.TestCase):
    def test_every_shape_follows_the_style(self):
        shapes = (["trapezoid", "0", "0", "88", "96"], ["stack", "0", "0", "30", "30"], ["cuboid", "0", "0", "30", "30"],
                  ["layers", "0", "0", "80", "60"], ["vector", "0", "0", "16", "80"], ["bell", "0", "0", "40", "20"],
                  ["elbow", "0,0", "80,40", "--arrow"], ["label", "0", "0", "96", "36", "Mean"],
                  ["grid", "0", "0", "40", "40", "--mode", "seg"])
        base = {v.upper() for v in BASE["colors"].values()}
        for n in OTHERS:
            for s in shapes:
                out = {h.upper() for h in style.HEX.findall(geom(*s, "--style", n))}
                self.assertEqual(out & base, set(), (n, s[0]))

    def test_label_padding_follows_the_style(self):
        self.assertIn("[OK: want x>=8, y>=5]", geom("label", "0", "0", "58", "30", "Mean", "--fs", "15"))
        self.assertIn("[TIGHT: want x>=10, y>=7]", geom("label", "0", "0", "58", "30", "Mean", "--fs", "15", "--style", "friendly"))

    def test_coordinates_stay(self):
        self.assertEqual(re.findall(r' d="[^"]*"', geom("elbow", "0,0", "80,40", "--arrow")),
                         re.findall(r' d="[^"]*"', geom("--style=friendly", "elbow", "0,0", "80,40", "--arrow")))


if __name__ == "__main__":
    unittest.main()
