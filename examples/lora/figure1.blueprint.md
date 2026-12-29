```yaml
figure: figure1
target: neurips               # viewBox 800 x 324 (2u = 1pt)
flow: left-to-right in each panel; (b) adds a weight-level merge that runs top-to-bottom
source_text: paper.txt (abstract, Sec. 1, Sec. 4.1); no rendering of the original figures was opened
questions:
  - {q: "What goes in and what comes out?", a: "The input vector x of a dense layer goes in; the layer's output vector h comes out.", source: "Sec. 4.1, Eq. 3"}
  - {q: "Which part is new, and how does it differ from the usual way?", a: "A low-rank update path (matrices A and B) next to the pre-trained weight. Only A and B are trained and the weight stays frozen; full fine-tuning updates all parameters.", source: "abstract; Sec. 1; Sec. 4.1"}
  - {q: "What does the new part do to what it receives?", a: "It multiplies the same input by A (r x k), then by B (d x r); the result is added coordinate-wise to the frozen weight's output.", source: "Sec. 4.1, text before Eq. 3"}
  - {q: "What changes between training and deployment?", a: "Training: two paths, W0 frozen, A and B trained. Deployment: BA is added into W0 and stored as one weight, so one path remains.", source: "Sec. 4.1, 'No Additional Inference Latency'"}
  - {q: "How does LoRA add no inference latency and still allow switching tasks?", a: "The product BA has the shape of W0, so W = W0 + BA is one ordinary weight. To switch, subtract BA and add another task's B'A'.", source: "Sec. 4.1, same paragraph; Sec. 1, bullets 1 and 3"}
unfold: {module: lora, kind: combine, shows: "two thin matrices give a full-size but striped (rank 2) product; the two output vectors, and later the two weights, add cell by cell"}
stages:
  - id: a
    title: "(a) Training: two paths"
    box: [12, 12, 362, 286]
    modules:
      - {id: in-a, kind: vector (12 cells = k), box: [38, 127, 11, 78], label: input, symbol: "x", source: "Eq. 3"}
      - {id: w0-a, kind: matrix 10x12, role: frozen, badge: frozen, box: [138.5, 68, 78, 65], label: "Pre-trained weight", symbol: "W_0", dims: "d x k", source: "Sec. 4.1"}
      - {id: lora-a, kind: container, role: proposed, badge: train, box: [100, 176, 155, 110], label: "LoRA update", symbol: "\\Delta W = BA", source: "Sec. 4.1"}
      - {id: A, kind: matrix 2x12, role: proposed, box: [114, 225, 78, 13], dims: "r x k", source: "Sec. 4.1"}
      - {id: B, kind: matrix 10x2, role: proposed, box: [226, 199, 13, 65], dims: "d x r", source: "Sec. 4.1"}
      - {id: out-w0, kind: vector (10 cells = d), box: [286.5, 68, 11, 65], symbol: "W_0 x", source: "Eq. 3"}
      - {id: out-ba, kind: vector (10 cells = d), box: [286.5, 199, 11, 65], symbol: "BAx", source: "Eq. 3"}
      - {id: sum-a, kind: op-add, at: [292, 166], source: "'summed coordinate-wise'"}
      - {id: out-a, kind: vector, box: [330, 133.5, 11, 65], label: output, symbol: "h", source: "Eq. 3"}
  - id: b
    title: "(b) Deployment: one path"
    box: [388, 12, 400, 286]
    modules:
      - {id: w0-b, kind: same matrix as w0-a, box: [404, 68, 78, 65]}
      - {id: lora-b, kind: B left, A on top, product in the corner, role: proposed, box: [631, 22, 143, 121], label: "LoRA update"}
      - {id: sum-b, kind: op-add, at: [516, 100.5], source: "W = W_0 + BA"}
      - {id: w-b, kind: matrix 10x12, box: [477, 199, 78, 65], label: "Merged weight", symbol: "W", source: "'explicitly compute and store W = W_0 + BA'"}
      - {id: [in-b, out-b], kind: vectors, label: input / output, source: "'perform inference as usual'"}
      - {id: other, kind: ghost box with B' and A', role: aux, box: [631, 184, 143, 102], label: "Another task", source: "'adding a different B'A''"}
edges:
  - {from: in-a, to: w0-a, role: data, source: "'multiplied with the same input'"}
  - {from: in-a, to: A, role: proposed, source: "same sentence"}
  - {from: A, to: B, role: proposed, source: "BAx: A acts first"}
  - {from: w0-a, to: out-w0, role: data}
  - {from: B, to: out-ba, role: proposed}
  - {from: [out-w0, out-ba], to: sum-a}
  - {from: sum-a, to: out-a, role: data}
  - {from: [w0-b, lora-b], to: sum-b}
  - {from: sum-b, to: w-b, label: "add and store"}
  - {from: in-b, to: w-b, role: data}
  - {from: w-b, to: out-b, role: data}
  - {from: lora-b, to: other, label: "subtract", source: "'subtracting BA'"}
  - {from: other, to: lora-b, label: "then add", source: "'and then adding a different B'A''"}
colors: {pre-trained weight: frozen, LoRA: proposed, other task: aux, vectors and arrows: data}
legend: [frozen, trained, added by LoRA]
values: >
  d = 10, k = 12, r = 2, illustrative. Drawn B, A, W0 and x are made up; BA, W = W0 + BA, W0 x, BAx and h are computed.
  Colour is linear in the value (white to blue for W0, white to orange for BA), and a sum cell adds the two colour
  contributions. The three vectors around the plus share one scale, and Wx in (b) equals h in (a).
latex_labels_to_swap_when_TeX_is_available:   # TeX is missing here, so the drawing uses words
  "input": "$x$"
  "output": "$h$"
  "Pre-trained weight": "Pre-trained weight $W_0$"
  "LoRA update": "LoRA update $\\Delta W = BA$ (name stays bold)"
  "Merged weight": "Merged weight $W$"
  "A, B, A′, B′": "$A$, $B$, $A'$, $B'$"
  "d × k, d × r, r × k": "$d \\times k$, $d \\times r$, $r \\times k$"
notes: >
  Omitted on purpose: the constant scaling alpha/r (stated in the caption), the initialisation, the choice of attention
  weights, all results. The matrices sit at the same height in both panels.
```
