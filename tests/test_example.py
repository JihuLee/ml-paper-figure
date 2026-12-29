"""Values drawn from a real example have to be what the file says."""
import json
import sys
import tempfile
import unittest
import xml.etree.ElementTree as ET
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "skills" / "ml-paper-figure" / "scripts"))
import example_check as ex  # noqa: E402

REC = {"id": "s17", "question": "Which river does not flow through Vienna, the Rhine or the Danube?", "score": 0.7312, "n": 1200,
       "tests": [{"name": "test_a", "passed": True}, {"name": "test_b", "passed": False}], "probs": [0.8, 0.4, 0.1], "a.b": "dotted",
       "log": "first line\nsecond line is here"}
PLAN = """```yaml
example:
  - {id: task, file: d.jsonl, record: "id=s17", name: "s17"}
edges:
  - {from: a, to: b}
```"""


def codes(body, caption="The example is \\texttt{s17}.", rec=REC, plan=PLAN):
    with tempfile.TemporaryDirectory() as d:
        (Path(d) / "d.jsonl").write_text(json.dumps({"id": "x"}) + "\n" + json.dumps(rec) + "\n", encoding="utf-8")
        root = ET.fromstring(f'<svg xmlns="http://www.w3.org/2000/svg">{body}</svg>')
        res, stats, lost = ex.check(root, ex.read_example(plan), d, caption)
    return [c for _, c, _ in res], stats, lost


def text(s, src):
    return f'<text data-src="{src}">{s}</text>'


class Text(unittest.TestCase):
    def one(self, s, src):
        return codes(text(s, src))[0]

    def test_faithful(self):
        for s, src in ((REC["question"], "task:question"), (REC["question"], "question"), ("“Which river … Vienna, the Rhine or the Danube?”", "task:question"),
                       ("0.73", "score"), ("73%", "score"), ("1,200", "n"), ("test_a", "tests[0].name"), ("dotted", "a.b"), ("second line is here", "log")):
            self.assertEqual(self.one(s, src), [], s)

    def test_unfaithful(self):
        for s, src in (("Which river does flow through Vienna", "question"), ("Which river … Prague?", "question"), ("Danube … Rhine", "question"),
                       ("0.74", "score"), ("0.7", "n"), ("test_b", "tests[0].name"), ("river does not flow thro", "question")):
            self.assertEqual(self.one(s, src), ["example-mismatch"], s)
        for src in ("tests[5].name", "nothing", "other:question"):
            self.assertEqual(self.one("x", src), ["example-source"], src)

    def test_missing_line_in_a_shortened_text(self):
        cut = ["Which river does not flow", "through Vienna, …"]
        self.assertFalse(ex.shortened_silently(cut, REC["question"]))
        self.assertFalse(ex.shortened_silently(cut * 2, REC["question"]))
        self.assertTrue(ex.shortened_silently(["Which river", "through Vienna, …"], REC["question"]))
        self.assertTrue(ex.shortened_silently(cut[1:], REC["question"]))
        self.assertTrue(ex.shortened_silently(cut[:1], REC["question"]))
        self.assertFalse(ex.shortened_silently(["… Vienna,", "the Rhine … Danube?"], REC["question"]))

    def test_silent_cut(self):
        self.assertEqual(self.one("Which river does not flow through Vienna", "question"), ["example-cut"])
        self.assertEqual(self.one("Which river does not flow through Vienna…", "question"), [])
        lines = ("Which river does not flow through", "Vienna, the Rhine or the Danube?")
        self.assertEqual(codes("".join(text(x, "question") for x in lines))[0], [])
        self.assertEqual(codes("".join(text(x, "question") for x in lines * 2))[0], [])
        self.assertEqual(codes(text(lines[1], "question"))[0], ["example-cut"])


class Marks(unittest.TestCase):
    def test_tick(self):
        self.assertEqual(codes('<path data-src="tests[0].passed" data-value="true"/><path data-src="tests[1].passed" data-value="false"/>')[0], [])
        self.assertEqual(codes('<path data-src="tests[1].passed" data-value="true"/>')[0], ["example-mismatch"])
        self.assertEqual(codes('<path data-src="tests[1].passed"/>')[0], ["example-source"])

    def test_bars(self):
        def bars(*hs):
            return codes("".join(f'<rect data-src="probs[{i}]" data-length="height" height="{h}"/>' for i, h in enumerate(hs)))[0]
        self.assertEqual(bars(40, 20, 5), [])
        self.assertEqual(bars(40, 30, 5), ["example-scale"])

    def test_single_bar_and_index_base(self):
        got, stats, _ = codes('<rect data-src="score" data-length="width" width="73"/>')
        self.assertEqual((got, stats["matched"], len(stats["computed"])), ([], 0, 1))
        self.assertEqual(codes('<rect data-src="score" data-length="width" width="73" data-unit="100"/>')[0], [])
        self.assertEqual(codes('<rect data-src="score" data-length="width" width="83" data-unit="100"/>')[0], ["example-scale"])
        self.assertEqual(codes('<text data-src="n" data-base="1">1201</text>')[0], [])
        self.assertEqual(codes('<text data-src="n" data-base="1">1200</text>')[0], ["example-mismatch"])

    def test_tspan_label_computed_illustrative(self):
        body = ('<g data-example="task"><text data-src="label">Score</text><text>s = <tspan data-src="score">0.73</tspan></text>'
                '<text data-src="computed: passed tests">1 of 2</text><text data-src="illustrative">made up</text><text>loose</text></g>')
        got, stats, _ = codes(body)
        self.assertEqual(got, ["example-untraced", "example-caption"])
        self.assertEqual((stats["matched"], stats["illustrative"], len(stats["computed"])), (1, 1, 1))
        self.assertEqual(codes(body.replace("<text>loose</text>", ""), "\\emph{s17}; the last text is illustrative.")[0], [])


class Record(unittest.TestCase):
    def test_caption_private_unused_missing(self):
        t = text("test_a", "tests[0].name")
        self.assertEqual(codes(t, "No name here.")[0], ["example-caption"])
        self.assertEqual(codes("<text>test_a</text>")[0], ["example-unused"])
        self.assertEqual(codes(text("me@uni.edu", "mail"), rec={"id": "s17", "mail": "me@uni.edu"})[0], ["example-private"])
        got, _, lost = codes(t, plan=PLAN.replace("d.jsonl", "gone.jsonl"))
        self.assertEqual((got, len(lost)), ([], 1))
        self.assertEqual(len(codes(t, plan=PLAN.replace("s17\", name", "zz\", name"))[2]), 1)

    def test_formats(self):
        with tempfile.TemporaryDirectory() as d:
            d = Path(d)
            (d / "t.csv").write_text('id,q,s\na,"one, two",0.512\nb,three,7\n', encoding="utf-8")
            (d / "t.json").write_text(json.dumps({"runs": [REC]}), encoding="utf-8")
            (d / "t.py").write_text("def f(x):\n    return x\n", encoding="utf-8")
            row = ex.load(d / "t.csv", "id=a")
            self.assertEqual(row["q"], "one, two")
            self.assertTrue(ex.text_ok("0.51", row["s"]))
            self.assertEqual(ex.load(d / "t.json", "runs[0]")["n"], 1200)
            self.assertTrue(ex.text_ok("return x", ex.get(ex.load(d / "t.py"), "text")))
            self.assertEqual(ex.get(ex.load(d / "t.csv", "all"), "[1].q"), "three")
            self.assertFalse(ex.shortened_silently(["Filter", "Compare"], "filter,compare"))
            self.assertTrue(ex.shortened_silently(["Filter"], "filter,compare"))
            with self.assertRaises(ex.ExampleError):
                ex.load(d / "t.csv")


if __name__ == "__main__":
    unittest.main()
