```yaml
figure: figure1               # SWE-bench (Jimenez et al., ICLR 2024); drawn from the text only
target: neurips               # viewBox 800 x 320
flow: left-to-right           # (a) runs top-to-bottom, then right into (b) and (c)
questions:
  - {q: "What does the model receive, and what must it output?", a: "The issue text and the complete codebase (at the PR's base commit); it outputs a patch.", source: "Sec. 2.2 Model input; A.4", shown: "(b) top box -> LM -> Patch A / Patch B"}
  - {q: "How is one task instance made from a pull request?", a: "A merged PR that resolves an issue and changes test files is kept if it installs and runs and has at least one fail-to-pass test. The issue, base-commit codebase, tests and code change become the instance.", source: "Sec. 2.1 Stages I-III; A.2; Table 9", shown: "(a) gates, (b) pieces"}
  - {q: "What are the PR's tests and its code change used for?", a: "The tests judge the model's patch. The code change is held back as the reference solution and is used to find each test's status before and after it. The model sees neither.", source: "A.2 Solution, Test Patches; Table 9 (unseen tests, reference solution); A.3 (c)-(f)", shown: "(b) lower half"}
  - {q: "Which tests must change and which must stay the same?", a: "Fail-to-pass tests fail before the reference change and must pass with the model's patch; pass-to-pass tests pass before and must keep passing.", source: "Sec. 2.1 Stage III; A.4 metrics; A.5", shown: "test table, before -> after"}
  - {q: "What decides whether an answer is resolved, and why does one of the two patches fail?", a: "The patch must apply and all fail-to-pass and pass-to-pass tests must pass. Patch B passes both fail-to-pass tests but breaks one pass-to-pass test.", source: "Sec. 2.2 Evaluation metrics; A.4", shown: "(c) table and All pass? row"}
unfold: {module: test table, kind: item, shows: "four tests of one instance: status before/after the reference change, then after each of two model patches"}
stages:
  - id: a
    title: "(a) Filter PRs"
    box: [12, 10, 144, 300]
    modules:
      - {id: pr-me-1, kind: 8 PR tiles, box: [22, 79, 124, 14], label: "≈90,000 PRs / 12 repositories", source: "Sec. 2.1 Stage I"}
      - {id: gate-1, kind: filter, box: [22, 109, 124, 38], label: "resolves an issue|changes test files", source: "Sec. 2.1 Stage II"}
      - {id: pr-me-2, kind: PR tiles + ghosts, box: [22, 163, 124, 14]}
      - {id: gate-2, kind: filter, box: [22, 193, 124, 38], label: "installs and runs|fixes ≥1 test", source: "Sec. 2.1 Stage III"}
      - {id: pr-me-3, kind: PR tiles + ghosts, box: [38, 247, 92, 14], label: "SWE-bench / 2,294 instances", source: "Sec. 2.1"}
  - id: b                     # accent: the followed item, i.e. the task instance
    title: "(b) Inside One Task Instance"
    box: [168, 10, 326, 300]
    modules:
      - {id: input, kind: data, box: [182, 46, 298, 56], label: "Issue + Codebase", source: "Sec. 2.2; A.2"}
      - {id: code, kind: diff tile, box: [182, 132, 112, 42], label: "Code change", source: "A.2; Table 9 patch"}
      - {id: tests, kind: diff tile, box: [182, 197, 112, 74], label: "Test files", source: "A.2; Table 9 test patch"}
      - {id: tab-b, kind: table, box: [322, 180, 158, 91], label: "before | after", source: "A.3 (c)-(f)"}
  - id: c
    title: "(c) Score a Model Patch"
    box: [506, 10, 282, 300]
    modules:
      - {id: lm, kind: layers, box: [526, 46, 56, 56], label: "Language|Model", source: "Sec. 2.2"}
      - {id: patch-a, kind: diff tile, box: [611, 98, 62, 42], label: "Patch A"}
      - {id: patch-b, kind: diff tile, box: [697, 98, 62, 42], label: "Patch B"}
      - {id: tab-c, kind: table, box: [518, 180, 260, 120], label: "fail-to-pass | pass-to-pass | All pass?", source: "A.4"}
edges:
  - {from: pr-me-1, to: gate-1, source: "Sec. 2.1"}
  - {from: gate-1, to: pr-me-2, source: "Sec. 2.1"}
  - {from: pr-me-2, to: gate-2, source: "Sec. 2.1"}
  - {from: gate-2, to: pr-me-3, source: "Sec. 2.1"}
  - {from: pr-me-3, to: card-b, source: "A.2"}
  - {from: input, to: lm, source: "Sec. 2.2; A.4"}
  - {from: lm, to: [patch-a, patch-b], source: "A.4; two alternative outputs, illustrative"}
  - {from: [patch-a, patch-b], to: tab-c, label: "apply, run tests", source: "Sec. 2.2; A.4 steps 4-7"}
  - {from: code, to: tab-b, label: "applied as reference", source: "A.3 (e)"}
  - {from: tests, to: tab-b, source: "A.3 (c)-(d)"}
  - {from: tab-b, to: tab-c, count: 2, source: "A.4 metrics: FAIL_TO_PASS and PASS_TO_PASS lists"}
colors: {followed PR and task instance: proposed, inputs: data, LM: frozen blue without badge, pass: train ink, fail: loss ink}
legend: [pass tick, fail cross]
illustrative: [issue text, test names, test counts, number of PR tiles and how many each filter drops, both patches]
math: none in the drawing (no TeX here); the caption needs no symbols, so there is nothing to swap in later
left_out_on_purpose: [hints text, automatic patch repair, executable contexts per version, removal of ImportError/AttributeError cases, resolved percentage]
```
