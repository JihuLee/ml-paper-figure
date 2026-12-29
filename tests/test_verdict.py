"""PASS means every check ran: skipped checks give PARTIAL, and a missing PNG/PDF is never a success."""
import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

SKILL = Path(__file__).resolve().parents[1] / "skills" / "ml-paper-figure"
sys.path.insert(0, str(SKILL / "scripts"))
import render_svg  # noqa: E402

BACKENDS = render_svg.detect_backends()
OTHER = [b for b in BACKENDS if b != "chromium"]
SVG = """<svg xmlns="http://www.w3.org/2000/svg" width="800" height="300" viewBox="0 0 800 300" font-family="Arial, sans-serif">
<rect width="800" height="300" fill="#FFFFFF"/><rect x="100" y="100" width="200" height="60" fill="#EEF1F5" stroke="#4B5768"/>
<text x="200" y="135" font-size="16" text-anchor="middle" fill="#1F2937">{}</text></svg>"""


class Verdict(unittest.TestCase):
    def run_it(self, *args, label="Label", stale=()):
        with tempfile.TemporaryDirectory() as d:
            p = Path(d) / "f.svg"
            p.write_text(SVG.format(label), encoding="utf-8")
            for n in stale:
                (Path(d) / n).write_bytes(b"old")
            env = {k: v for k, v in os.environ.items() if k != "ML_FIG_CHROMIUM"}
            r = subprocess.run([sys.executable, str(SKILL / "scripts" / "render_svg.py"), str(p), "--json", str(Path(d) / "r.json"),
                                *args], capture_output=True, text=True, env=env)
            j = Path(d) / "r.json"
            return r, json.loads(j.read_text()) if j.exists() else None

    def test_no_browser_is_partial(self):
        r, j = self.run_it("--check", "--no-browser")
        self.assertIn("RESULT    PARTIAL: 0 error(s)", r.stdout)
        self.assertIn("SKIPPED", r.stdout)
        self.assertIn("arrows", r.stdout)
        self.assertEqual((r.returncode, j["result"]), (0, "PARTIAL"))
        self.assertTrue(j["skipped"])

    def test_strict_refuses_partial(self):
        r, _ = self.run_it("--check", "--no-browser", "--strict")
        self.assertIn("PARTIAL", r.stdout)
        self.assertEqual(r.returncode, 1)

    def test_errors_win_over_partial(self):
        r, j = self.run_it("--check", "--no-browser", label="A label that is far too long for its box, by a lot")
        self.assertIn("RESULT    FAIL", r.stdout)
        self.assertEqual((r.returncode, j["result"]), (1, "FAIL"))

    @unittest.skipUnless(BACKENDS.get("chromium"), "needs Chromium")
    def test_full_run_passes(self):
        r, j = self.run_it("--check")
        self.assertIn("RESULT    PASS", r.stdout)
        self.assertEqual((r.returncode, j["result"], j["skipped"]), (0, "PASS", []))

    @unittest.skipUnless(BACKENDS.get("chromium") and not OTHER, "needs Chromium as the only renderer")
    def test_broken_chromium_fails(self):
        for mode in ((), ("--export",)):
            r, j = self.run_it("--chromium-path", "/nonexistent/chromium", *mode, stale=("f.png",))
            self.assertIn("RESULT    FAIL", r.stdout)
            self.assertIn("f.png was not written", r.stdout)
            self.assertIn("earlier run", r.stdout)
            self.assertNotIn("Next: open", r.stdout)
            self.assertEqual((r.returncode, j["result"]), (2, "FAIL"))

    def test_missing_pdf_tools_are_listed(self):
        which, env = render_svg.shutil.which, render_svg.tex_math.tex_env
        render_svg.shutil.which, render_svg.tex_math.tex_env = (lambda *_: None), (lambda: {})
        try:
            s = render_svg.skipped_checks("exact (chromium)", {}, {"pdf": "f.pdf", "png": "f.png"}, {"pages": None, "size_pt": None})
        finally:
            render_svg.shutil.which, render_svg.tex_math.tex_env = which, env
        self.assertEqual(len(s), 4)
        ok = {"pages": 1, "size_pt": (396, 160), "raster_images": 0, "png_pdf_diff": 0.001}
        if which("pdffonts"):
            self.assertEqual(render_svg.skipped_checks("exact (chromium)", {}, {"pdf": "f.pdf", "png": "f.png"}, ok), [])


if __name__ == "__main__":
    unittest.main()
