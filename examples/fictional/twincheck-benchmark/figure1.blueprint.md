# Blueprint: figure1 (TwinCheck)

```yaml
figure: figure1
target: neurips               # viewBox 800 x 364
flow: left-to-right; two lanes (original above, edited below); (c) runs top-to-bottom
questions:
  - {q: "What goes in and what comes out?", a: "In: charts with their data tables from public reports. Out: 2,400 twin pairs; a model evaluated on them gets a pair accuracy and a prior-error rate.", source: "Construction (1), (4); Evaluation"}
  - {q: "Which part is new, and how does it differ from the usual way?", a: "Every item is a pair of twin charts with the same question but different answers, instead of one chart. The source does not describe the usual way, so only the first half is testable.", source: "Intro; Construction (3)"}
  - {q: "What does the new part do to what it receives?", a: "Edits one cell of the data table so the answer to the same question changes, and re-renders the chart in the same style; two annotators answer both charts and the pair is dropped on any disagreement.", source: "Construction (3), (4)"}
  - {q: "How is an answer scored, and how does the benchmark tell reading from guessing?", a: "The model answers each chart separately. The pair counts only if both answers are right. The original answer given on the edited chart is a prior error.", source: "Evaluation"}
  # Q4 of reader-check.md (training vs inference) dropped: the paper trains nothing
unfold: {module: twin pair, kind: "one item (dataset rule in 6.1)", shows: "one table cell changes, one bar shrinks, the answer flips from Jul to Oct; then three possible answer pairs are scored"}
stages:
  - id: a
    title: "(a) Build a TwinCheck pair"
    box: [12, 12, 354, 340]
    modules:
      - {id: report, kind: page frame with table and bar chart, role: data, box: [24, 50, 260, 98], label: "Public report / Original chart", source: "Construction (1)"}
      - {id: q, kind: prompt chip, role: data, box: [137, 179, 182, 26], label: "Which month is warmest?", source: "Construction (2); wording assumed"}
      - {id: table2, kind: data table, role: proposed, box: [32, 234, 80, 68], source: "Construction (3)"}
      - {id: chart2, kind: bar chart, role: proposed, box: [180, 234, 96, 68], label: "Edited chart", source: "Construction (3)"}
      - {id: ans1/ans2, kind: answer chips, box: [314, 93, 40, 26], label: "Jul / Oct", source: "Construction (2), (3); values assumed"}
  - id: b
    title: "(b) Verify"
    box: [382, 12, 120, 340]
    modules:
      - {id: annot, kind: two annotator columns by two chart rows, role: data, box: [396, 76, 92, 212], label: "2 annotators", source: "Construction (4)"}
      - {id: drop, kind: ghost pill, box: [396, 316, 92, 26], label: "Drop pair", source: "Construction (4)"}
  - id: c
    title: "(c) Evaluate"
    box: [518, 12, 270, 340]
    modules:
      - {id: pairs, kind: twin thumbnails, box: [530, 52, 112, 52], label: "2,400 kept pairs", source: "Construction, last sentence"}
      - {id: vlm, kind: layer stack, role: frozen, box: [530, 134, 112, 40], label: "Vision-language model", source: "Intro; Evaluation"}
      - {id: score, kind: outcome table, box: [530, 204, 244, 128], label: "answers to each chart; Pair accuracy; Prior-error rate", source: "Evaluation"}
edges:
  - {from: report.bottom, to: table2.top, label: "edit one cell", role: proposed, source: "Construction (3)"}
  - {from: table2.right, to: chart2.left, label: "re-render", role: proposed, source: "Construction (3)"}
  - {from: q.top, to: report.bottom, role: data, source: "Construction (2)"}
  - {from: q.bottom, to: chart2.top, role: data, source: "Construction (3), same question"}
  - {from: report.right, to: ans1.left, role: data, source: "Construction (2)"}
  - {from: chart2.right, to: ans2.left, role: proposed, source: "Construction (3)"}
  - {from: card-a.right, to: annot.left, note: "the pair goes to the annotators", role: data, source: "Construction (4)"}
  - {between: "ans1/ans2 and the annotators' answers", kind: "'=' comparison, no arrowhead: annotators are not shown a or a'", source: "Construction (4)"}
  - {from: annot.bottom, to: drop.top, label: mismatch, role: data, source: "Construction (4)"}
  - {from: annot.right, to: pairs.left, role: data, source: "Construction (4)"}
  - {from: pairs.bottom, to: vlm.top, count: 2, source: "Evaluation, separately"}
  - {from: vlm.bottom, to: score.top, count: 2, source: "Evaluation"}
colors: {edited twin: proposed, report/question/annotators: data, vlm: frozen palette without badge, prior error: loss}
legend: none                  # the drawing uses one line style; orange is named by "edit one cell" / "Edited chart"
notes: >
  Example item (months, temperatures, question, answers) is invented; the caption says illustrative.
  July is chosen because general knowledge gives the original answer, so the prior error is visible.
  No symbols are drawn: LaTeX is not installed, and concrete answers replace a and a'. The caption ties them to a and a'.
```
