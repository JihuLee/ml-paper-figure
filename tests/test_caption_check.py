"""Tests for scripts/caption_check.py and the --values option of svg_geom.py.

Run from the repository root:  python3 -m unittest discover -s tests
"""
import contextlib
import io
import subprocess
import sys
import tempfile
import unittest
import xml.etree.ElementTree as ET
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "skills" / "ml-paper-figure" / "scripts"))
import caption_check as cc  # noqa: E402
import svg_geom  # noqa: E402


def fig(*texts, extra=""):
    body = "".join(f"<text>{t}</text>" for t in texts)
    return ET.fromstring(f'<svg xmlns="http://www.w3.org/2000/svg">{body}{extra}</svg>')


class Symbols(unittest.TestCase):
    def test_indices_are_dropped_and_named_subscripts_kept(self):
        self.assertEqual(cc.symbols(r"w_{ij} + \lambda_{\text{reg}} \mathcal{L}_{KL}"),
                         ["w", r"\lambda_reg", r"\mathcal{L}_KL"])

    def test_accents_make_a_different_symbol(self):
        self.assertEqual(cc.symbols(r"\hat{y} - y"), [r"\hat{y}", "y"])
        self.assertEqual(cc.symbols(r"\hat y"), [r"\hat{y}"])

    def test_operators_numbers_and_function_names_are_not_symbols(self):
        self.assertEqual(cc.symbols(r"\mathrm{softmax}(\frac{q \cdot k}{\sqrt{2}}) \in \mathbb{R}^{8}"), ["q", "k"])
        self.assertEqual(cc.symbols(r"\sum_{i=1}^{3} \|x\|_2"), ["x"])

    def test_malformed_math_does_not_hang_or_raise(self):
        for tex in ("\\", "x_", "x^{", "\\hat", "_", "{", "\\mathcal{"):
            cc.symbols(tex)


class Check(unittest.TestCase):
    def test_reports_only_what_the_caption_lacks(self):
        res = cc.check(fig("(a) Encode", "(b) Fuse", "$z$", "score $s_i$"),
                       r"(a) The encoder maps the input to $z_t$. % $s$ is only in this comment")
        self.assertEqual(res["missing_symbols"], ["s"])
        self.assertEqual(res["missing_panels"], ["b"])

    def test_generated_math_groups_are_ignored(self):
        out = '<g data-tex="out"><text>$q$</text></g>'
        self.assertEqual(cc.check(fig("$z$", extra=out), "The code $z$.")["missing_symbols"], [])

    def test_paper_macros_are_expanded_on_both_sides(self):
        pre = r"\newcommand{\feat}{\mathbf{h}}"
        self.assertEqual(cc.check(fig(r"$\feat_t$"), r"State $\mathbf{h}$.", pre)["missing_symbols"], [])
        self.assertEqual(cc.check(fig(r"$\mathbf{h}$"), r"State \(\feat\).", pre)["missing_symbols"], [])

    def test_paper_macros_in_the_caption_text(self):
        drawn = fig(r"$K_{\mathrm{enc}}$")
        for body in (r"$K_{\mathrm{enc}}$", r"\(K_{\mathrm{enc}}\)", r"\ensuremath{K_{\mathrm{enc}}}",
                     r"$K_{\mathrm{enc}}$\xspace", r"\ensuremath{\base_{\mathrm{enc}}}"):
            pre = rf"\newcommand{{\base}}{{K}}\newcommand{{\Kenc}}{{{body}}}"
            for use in (r"The encoder \Kenc selects.", r"The encoder \Kenc{} selects.", r"The encoder (\Kenc).", r"Encoder $\Kenc$."):
                self.assertEqual(cc.check(drawn, use, pre)["missing_symbols"], [], (body, use))

    def test_macros_do_not_hide_a_symbol_the_caption_lacks(self):
        pre = r"\newcommand{\Kenc}{$K_{\mathrm{enc}}$}\newcommand{\Kdec}{$K_{\mathrm{dec}}$}"
        drawn = fig(r"$K_{\mathrm{enc}}$", r"$K_{\mathrm{dec}}$", "$z$")
        self.assertEqual(cc.check(drawn, r"The encoder \Kenc{} selects.", pre)["missing_symbols"], ["K_dec", "z"])
        self.assertEqual(cc.check(drawn, r"The encoder \Kenc{} selects.")["missing_symbols"], ["K_enc", "K_dec", "z"])
        # a macro mentioned only in a comment does not count
        self.assertEqual(cc.check(fig("$z$"), "Text. % \\zz", r"\newcommand{\zz}{$z$}")["missing_symbols"], ["z"])

    def test_recursive_and_empty_macros_end(self):
        cc.check(fig("$x$"), r"\x and \e{} and \ensuremath{", r"\newcommand{\x}{\x \x}\newcommand{\e}{}")

    def test_render_script_reads_the_macros_of_the_paper(self):
        script = Path(cc.__file__).with_name("render_svg.py")
        with tempfile.TemporaryDirectory() as d:
            d = Path(d)
            (d / "main.tex").write_text("\\documentclass{article}\n\\newcommand{\\Kenc}{$K_{\\mathrm{enc}}$}\n"
                                        "\\begin{document}x\\end{document}\n", encoding="utf-8")
            (d / "f.svg").write_text('<svg xmlns="http://www.w3.org/2000/svg" width="800" height="200" viewBox="0 0 800 200">'
                                     r'<text x="100" y="100" font-size="15">$K_{\mathrm{enc}}$</text></svg>', encoding="utf-8")
            for caption, warned in ((r"The encoder \Kenc{} selects.", False), ("The encoder selects.", True)):
                (d / "f.caption.tex").write_text(caption, encoding="utf-8")
                for extra in ([], ["--no-macros"]):
                    r = subprocess.run([sys.executable, str(script), str(d / "f.svg"), "--paper", str(d / "main.tex"), "--check",
                                        "--no-browser", *extra], capture_output=True, text=True)
                    self.assertIn("RESULT", r.stdout, r.stderr)
                    self.assertEqual("caption-symbol" in r.stdout, warned, (caption, extra, r.stdout))

    def test_panel_ranges(self):
        self.assertEqual(cc.panels("(a)--(c) and (e, f)"), set("abcef"))
        self.assertEqual(cc.panels("(a-c)"), set("abc"))

    def test_placeholder_caption_has_no_words(self):
        self.assertEqual(cc.check(fig("x"), r"\caption{...}\label{fig:overview}")["words"], 0)


class GridValues(unittest.TestCase):
    def run_geom(self, *argv):
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            svg_geom.main(list(argv))
        return buf.getvalue()

    def test_given_shades_are_kept(self):
        out = self.run_geom("grid", "0", "0", "20", "20", "--values", "0.1,0.9;0.44,0.5", "--print-values")
        for shade in ("0.10", "0.90", "0.44", "0.50"):
            self.assertIn(f'fill-opacity="{shade}"', out)
        self.assertIn("values: 0.10,0.90;0.44,0.50", out)

    def test_bad_values_are_rejected(self):
        for bad in ("0.1,x", "0.1,0.2;0.3", "1.5"):
            with self.assertRaises(SystemExit):
                self.run_geom("grid", "0", "0", "20", "20", "--values", bad)


if __name__ == "__main__":
    unittest.main()
