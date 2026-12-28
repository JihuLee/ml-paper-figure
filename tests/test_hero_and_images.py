"""Tests for the hero, real-image and claim-view parts of scripts/render_svg.py."""
import base64
import io
import sys
import unittest
import xml.etree.ElementTree as ET
from pathlib import Path

SKILL = Path(__file__).resolve().parents[1] / "skills" / "ml-paper-figure"
sys.path.insert(0, str(SKILL / "scripts"))
import render_svg as r  # noqa: E402
import style  # noqa: E402


def svg(body, name="soft-pastel"):
    return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 800 300" data-style="{name}">{body}</svg>'


def hero(body, name="soft-pastel"):
    t = svg(body, name)
    return [i["code"] for i in r.hero_lint(ET.fromstring(t), t)]


class Hero(unittest.TestCase):
    def test_solid_accent_passes_and_pale_fill_fails_in_every_preset(self):
        for n in style.names():
            c = style.load(n)["colors"]
            for part in ("vivid", "ink"):
                self.assertEqual(hero(f'<g data-hero=""><rect fill="{c["proposed." + part]}"/></g>', n), [], (n, part))
            self.assertEqual(hero(f'<rect data-hero="" fill="{c["proposed.fill"]}"/>', n), ["hero-weak"], n)

    def test_dark_grey_outline_is_not_an_accent(self):
        self.assertEqual(hero('<g data-hero=""><rect fill="#FDEBDC" stroke="#4B5768"/></g>'), ["hero-weak"])

    def test_accented_label_alone_does_not_count(self):
        self.assertEqual(hero('<g data-hero=""><rect fill="#FDEBDC"/><text fill="#B5602A">x</text></g>'), ["hero-weak"])

    def test_figure_without_a_marked_hero_is_left_alone(self):
        self.assertEqual(hero('<rect fill="#FDEBDC"/>'), [])


class RealImages(unittest.TestCase):
    def image(self, px, attr):
        try:
            from PIL import Image
        except ImportError:
            self.skipTest("Pillow is not installed")
        buf = io.BytesIO()
        Image.new("RGB", (px, px), "#888888").save(buf, "PNG")
        uri = "data:image/png;base64," + base64.b64encode(buf.getvalue()).decode()
        return svg(f'<image {attr} width="144" height="144" href="{uri}"/>')     # 144u = 1 inch at 2u per pt

    def test_resolution_is_measured_at_printed_size(self):
        for px, want in ((100, ["image-resolution"]), (300, [])):
            root = ET.fromstring(self.image(px, 'data-real="our test set, item 1"'))
            self.assertEqual([i["code"] for i in r.image_lint(root, 2.0)], want)

    def test_only_a_named_source_is_accepted(self):
        import tempfile
        for attr, warned in (("", True), ('data-real="photo by the authors"', False)):
            with tempfile.TemporaryDirectory() as td:
                p = Path(td) / "f.svg"
                p.write_text(self.image(300, attr), encoding="utf-8")
                codes = [i["code"] for i in r.static_lint(p)[0]]
            self.assertEqual("raster-image" in codes, warned)


class ClaimView(unittest.TestCase):
    def test_method_name_is_hidden_and_the_rest_stays(self):
        out = r.claim_view(svg('<text class="t-stage t-ours" x="1">(b) Smart <tspan>Router</tspan></text>'
                               '<text class="t-stage">(a) Usual way</text><text class="t-mod t-ours">Smart Router</text>'))
        self.assertNotIn("Smart", out)
        self.assertIn(">(b) Ours</text>", out)
        self.assertIn(">Ours</text>", out)
        self.assertIn("(a) Usual way", out)

    def test_name_inside_a_line(self):
        out = r.claim_view(svg('<text class="t-stage">(b) <tspan class="t-ours">SmartRouter</tspan> at test time</text>'))
        self.assertIn('(b) <tspan class="t-ours">Ours</tspan> at test time', out)


if __name__ == "__main__":
    unittest.main()
