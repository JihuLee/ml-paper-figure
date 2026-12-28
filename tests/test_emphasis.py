"""The new part must stand out by darkness and line weight, not by hue alone: presets and the emphasis lint."""
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

SKILL = Path(__file__).resolve().parents[1] / "skills" / "ml-paper-figure"
sys.path.insert(0, str(SKILL / "scripts"))
import render_svg  # noqa: E402
import style  # noqa: E402
from test_style import contrast, luminance  # noqa: E402

ROLES = ("data", "frozen", "train", "loss", "aux", "highlight")


class Presets(unittest.TestCase):
    def test_accent_wins_in_grayscale(self):
        for n in style.names():
            c = style.load(n)["colors"]
            for r in ROLES:
                self.assertLess(luminance(c["proposed.fill"]), luminance(c[f"{r}.fill"]), (n, r))
            self.assertLess(luminance(c["proposed.mid"]), luminance(c["data.mid"]), n)
            self.assertLess(luminance(c["proposed.mid"]), luminance(c["proposed.fill"]), n)
            for ground in ("card.fill", "proposed.fill"):
                self.assertGreaterEqual(contrast(c["proposed.stroke"], c[ground]), 3, (n, ground))

    def test_coloured_text_is_legible(self):
        for n in style.names():
            c = style.load(n)["colors"]
            for r in ROLES + ("proposed",):
                self.assertGreaterEqual(contrast(c[f"{r}.ink"], c[f"{r}.fill"]), 4.5, (n, r))
            for t, ground in (("secondary", "proposed.fill"), ("primary", "proposed.mid"), ("primary", "data.mid")):
                self.assertGreaterEqual(contrast(c[f"text.{t}"], c[ground]), 4.5, (n, t, ground))


def lint(body):
    svg = f"""<svg xmlns="http://www.w3.org/2000/svg" width="800" height="300" viewBox="0 0 800 300" font-family="Arial, sans-serif">
<defs><marker id="m" viewBox="0 0 10 8" refX="7.5" refY="4" markerWidth="8" markerHeight="6.4" markerUnits="userSpaceOnUse" orient="auto"><path d="M0 0L10 4L0 8Z"/></marker></defs>
<rect width="800" height="300" fill="#FFFFFF"/>{body}</svg>"""
    with tempfile.TemporaryDirectory() as d:
        p = Path(d) / "f.svg"
        p.write_text(svg, encoding="utf-8")
        return subprocess.run([sys.executable, str(SKILL / "scripts" / "render_svg.py"), str(p), "--target", "neurips", "--check"],
                              capture_output=True, text=True).stdout


@unittest.skipUnless(render_svg.detect_backends().get("chromium"), "needs Chromium")
class Lint(unittest.TestCase):
    BOX = '<rect x="100" y="100" width="200" height="60" fill="#FBDFC8" stroke="#C8641F" stroke-width="2"/>'

    def test_text_contrast(self):
        t = '<text x="200" y="135" font-size="15" text-anchor="middle" fill="{}"{}>Label</text>'
        self.assertIn("text-contrast", lint(self.BOX + t.format("#6B7280", "")))
        self.assertNotIn("text-contrast", lint(self.BOX + t.format("#4B5563", "")))
        self.assertNotIn("text-contrast", lint(self.BOX + t.format("#6B7280", ' stroke="#FFFFFF" stroke-width="3" paint-order="stroke"')))
        # a box drawn after the text is not its ground
        self.assertNotIn("text-contrast", lint(t.format("#6B7280", "") + '<rect x="600" y="100" width="100" height="60" fill="#222222"/>'))

    def test_edge_colour(self):
        e = '<path class="edge" d="M 320 130 H 420" fill="none" stroke="{}" stroke-width="1.6" marker-end="url(#m)"{}/>'
        self.assertIn("edge-colour", lint(e.format("#35755F", "")))
        for ok in (("#4B5768", ""), ("#9C4A18", ""), ("#8A95A3", ""), ("#A84B61", ' stroke-dasharray="5 3.5"')):
            self.assertNotIn("edge-colour", lint(e.format(*ok)), ok)

    def test_frame_weight(self):
        frame = '<rect x="40" y="40" width="500" height="200" fill="#F7F8FA" stroke="#C8641F" stroke-width="{}"/>'
        self.assertIn("frame-weight", lint(frame.format(2) + self.BOX))
        self.assertNotIn("frame-weight", lint(frame.format(1.2) + self.BOX))
        self.assertNotIn("frame-weight", lint(frame.format(2)))


if __name__ == "__main__":
    unittest.main()
