"""Regression tests for scripts/tex_math.py.

Run from the repository root:  python3 -m unittest discover -s tests
Tests that need LaTeX are skipped when latex/pdflatex is not installed.
"""
import re
import shutil
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "skills" / "ml-paper-figure" / "scripts"))
import tex_math as tm  # noqa: E402


def _paper(td, main, files):
    for name, body in files.items():
        (td / name).write_text(body, encoding="utf-8")
    p = td / "main.tex"
    p.write_text(main, encoding="utf-8")
    return p


class PaperMacros(unittest.TestCase):
    def test_style_file_internals_are_not_copied(self):
        with tempfile.TemporaryDirectory() as d:
            td = Path(d)
            p = _paper(td, "\\documentclass{article}\n\\usepackage{times}\n\\usepackage{venue}\n\\input{macros}\n"
                           "\\newcommand{\\wij}{w_{ij}}\n\\begin{document}x\\end{document}\n",
                       {"venue.sty": "\\def\\@LN@col{1}\n\\newcommand\\@LN{2}\n\\newcommand{\\stylemacro}{3}\n",
                        "macros.tex": "\\newcommand{\\vecx}{\\mathbf{x}}\n"})
            pre, info = tm.paper_preamble(p)
            self.assertIn("venue.sty", info["sources"])      # still read, for math-package detection
            self.assertNotIn("@LN", pre)
            self.assertNotIn("stylemacro", pre)
            self.assertIn("\\wij", pre)
            self.assertIn("\\vecx", pre)

    def test_internal_names_in_the_paper_are_wrapped(self):
        with tempfile.TemporaryDirectory() as d:
            p = _paper(Path(d), "\\documentclass{article}\n\\makeatletter\n\\newcommand{\\@helper}{h}\n\\makeatother\n"
                                "\\begin{document}x\\end{document}\n", {})
            pre, _ = tm.paper_preamble(p)
            self.assertLess(pre.index("\\makeatletter"), pre.index("\\@helper"))
            self.assertLess(pre.index("\\@helper"), pre.index("\\makeatother"))


class SizeStrings(unittest.TestCase):
    def test_declaration_and_fontsize_use_the_same_string(self):
        # 13u on the ACL text width prints at 6.552pt: not a 2-decimal size
        doc = tm.build_document([{"tex": "w_{ij}", "pt": 6.552}], "")
        declared = re.findall(r"\\DeclareMathSizes\{([\d.]+)\}", doc)
        used = re.findall(r"\\tmsnip\{([\d.]+)\}", doc)
        self.assertEqual(used, ["6.552"])
        self.assertIn("6.552", declared)
        self.assertEqual(tm.effective_sizes(6.552, ""), (5.0, 5.0))

    def test_near_standard_sizes_snap_to_latex_sizes(self):
        self.assertEqual(tm.size_str(6.998), "7")
        doc = tm.build_document([{"tex": "x", "pt": 6.998}], "")
        self.assertEqual(re.findall(r"\\tmsnip\{([\d.]+)\}", doc), ["7"])
        self.assertNotIn("\\DeclareMathSizes{7}", doc)

    def test_user_declaration_is_honoured(self):
        pre = "\\DeclareMathSizes{6.552}{6.552}{5.5}{5}"
        self.assertEqual(tm.effective_sizes(6.552, pre), (5.5, 5.0))
        self.assertNotIn("\\DeclareMathSizes{6.552}{6.552}{5}{5}", tm.build_document([{"tex": "x", "pt": 6.552}], pre))


class SnippetDocument(unittest.TestCase):
    def test_math_sizes_are_set_before_they_are_logged(self):
        # LaTeX 2026-06-01 leaves \sf@size undefined until the first formula; it may also hold the previous size
        doc = tm.build_document([{"tex": "x", "pt": 6}], "")
        snip = doc[doc.index("\\newcommand\\tmsnip"):]
        self.assertLess(snip.index("\\selectfont"), snip.index("\\check@mathfonts"))
        self.assertLess(snip.index("\\check@mathfonts"), snip.index("\\sf@size"))


@unittest.skipUnless(shutil.which("latex") or shutil.which("pdflatex"), "LaTeX not installed")
class Typesetting(unittest.TestCase):
    def test_script_size_set_by_latex(self):
        r = tm.compile_snippets([{"tex": "w_{ij}", "pt": 6.552, "color": "000000"}], tm.paper_preamble()[0], svg=False)
        self.assertEqual(len(r["sizes"]), 1)
        fs, sc, ssc = r["sizes"][0]
        self.assertAlmostEqual(fs, 6.552, places=3)
        self.assertGreaterEqual(sc, tm.MIN_SCRIPT_PT)

    def check_sizes(self, *snippets):
        """Every snippet of one document must report the sizes that belong to its own text size."""
        pre = tm.paper_preamble()[0]
        r = tm.compile_snippets([{"tex": t, "pt": pt, "color": "000000"} for t, pt in snippets], pre, svg=False)
        self.assertEqual(len(r["sizes"]), len(snippets))
        for (tex, pt), (fs, sc, ssc) in zip(snippets, r["sizes"]):
            want = tm.effective_sizes(pt, pre)
            self.assertAlmostEqual(fs, pt, places=3, msg=tex)
            self.assertAlmostEqual(sc, want[0], places=2, msg=f"{tex} at {pt}pt")
            self.assertAlmostEqual(ssc, want[1], places=2, msg=f"{tex} at {pt}pt")

    def test_each_size_in_a_document_reports_its_own_scripts(self):
        self.check_sizes(("w_{ij}", 6.55), ("d_k", 7.56), ("d_k", 10), ("w_{ij}", 6.55))

    def test_first_snippet_without_a_script(self):
        self.check_sizes(("x", 6.55), ("d_k", 7.56))
        self.check_sizes(("x", 7.56), ("y", 6))


if __name__ == "__main__":
    unittest.main()
