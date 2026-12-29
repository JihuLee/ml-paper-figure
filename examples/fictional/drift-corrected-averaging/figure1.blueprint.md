# Blueprint: figure1

```yaml
figure: figure1
target: icml                  # figure*, 6.75 in = 486 pt; viewBox 970 x 416 (2u = 1pt)
flow: left-to-right across cards (problem -> method -> effect); card (b) is a server/client cycle (down left, up right)
source: "method.md (one paragraph; sentences numbered S1..S10 in order: S1 clients hold data ... S10 raw data never sent)"
questions:
  - {q: "What goes in and what comes out?", a: "In: private data on K clients and the current global model (with control vectors). Out: an updated global model after each round; raw data stay on the clients.", source: "S1, S2, S8, S10", shown_by: "Private Data with lock, Global Model, up/down arrows"}
  - {q: "Which part is new, and how does it differ from the usual way?", a: "The control vectors (one at the server, one per client) and the correction they give in every local step. Plain averaging lets each client follow its own gradient and averages only the models.", source: "S3-S6", shown_by: "orange Correction frame and orange arrows; legend; (a) vs (c)"}
  - {q: "What does the new part do to what it receives?", a: "It adds server control minus client control to the client's gradient, which turns the step from the client's own direction to the direction shared by all clients.", source: "S6", shown_by: "row of vector tiles in (b)"}
  - {q: "What does each client send back, and what does the server do with it?", a: "The model change and the control change. The server adds the mean of each to the global model and to the server control. This doubles the traffic of plain averaging.", source: "S7-S9", shown_by: "two up arrows, Add Mean Change, two return arrows"}
  - {q: "Paper question: why does the average of the client models miss the global optimum in plain averaging, and how does the method avoid that?", a: "Client data differ, so local models drift toward their own optima and their average lands elsewhere. The correction removes the client-specific direction in every local step, so clients move together.", source: "S3, S4, S6", shown_by: "(a) and (c), same optima and start"}
  # Q4 of reader-check (training vs inference) dropped: the source describes training only.
unfold: {module: correction, kind: "merge (vector sum); no exact kind in 6.1", shows: "gradient + server control - client control = corrected step, drawn as arrows; output computed from inputs"}
stages:
  - id: a
    title: "(a) Plain Averaging"
    box: [12, 12, 186, 368]
    modules:
      - {id: start-a, kind: dot, at: [105, 322], label: "Global Model", source: S2}
      - {id: opt1-a, kind: ring, at: [54, 206], label: "Client 1|Optimum", source: "S3 (w_1*)"}
      - {id: opt2-a, kind: ring, at: [156, 230], label: "Client 2|Optimum", source: "S3 (w_2*)"}
      - {id: gopt-a, kind: star, at: [112, 98], label: "Global Optimum", source: S3}
      - {id: avg-a, kind: diamond, at: "mean of path ends", label: "Average", source: S3}
  - id: b
    title: "(b) One Round of Drift-Corrected Averaging"   # accent card, method name
    box: [212, 12, 546, 368]
    modules:
      - {id: server, kind: container, box: [226, 46, 512, 84], label: "Server", source: S2}
      - {id: gmodel, kind: layers, role: train, box: [272, 78, 56, 36], label: "Global|Model", source: "S2 (w)"}
      - {id: scontrol, kind: vector-tile, role: proposed, box: [460, 68, 56, 56], label: "Server|Control", source: "S5 (c)"}
      - {id: mean, kind: rect, role: data, box: [562, 78, 156, 36], label: "Add Mean Change", source: S8}
      - {id: client, kind: container-stack, box: [226, 186, 512, 174], label: "Clients", source: "S1 (K clients)"}
      - {id: lmodel, kind: layers, role: train, box: [272, 212, 56, 36], label: "Local Model", source: "S3 (w_k)"}
      - {id: pdata, kind: rows+lock, role: data, box: [276, 278, 48, 32], label: "Private Data", source: "S1, S10"}
      - {id: grad, kind: vector-tile, role: data, box: [362, 226, 56, 56], label: "Gradient", source: "S6 (g_k)"}
      - {id: correction, kind: frame, role: proposed, box: [450, 194, 178, 128], label: "Correction", source: "S6 (c - c_k)"}
      - {id: ctile, kind: vector-tile, role: proposed, box: [460, 226, 56, 56], label: "Server|Control", source: "S5 (c)"}
      - {id: cktile, kind: vector-tile, role: proposed, box: [562, 226, 56, 56], label: "Client|Control", source: "S5 (c_k)"}
      - {id: step, kind: vector-tile, role: proposed, box: [658, 226, 56, 56], label: "Corrected|Step", source: S6}
  - id: c
    title: "(c) Drift Corrected"
    box: [772, 12, 186, 368]
    modules: "same objects and coordinates as (a); own directions ghosted, corrected paths in accent; source S4, S6"
edges:
  - {from: gmodel.bottom, to: lmodel.top, style: forward, role: data, label: "model", source: S2}
  - {from: scontrol.bottom, to: ctile.top, style: forward, role: proposed, label: "control", source: "assumed: implied by S6 (client uses c) and S9 (twice the traffic)"}
  - {from: lmodel.right, to: grad.left, style: forward, role: data, source: "S2, S6"}
  - {from: pdata.right, to: grad.left, style: forward, role: data, source: S2}
  - {from: step.right, to: lmodel.left, style: loop, role: data, label: "next local step", source: "S2, S6"}
  - {from: cktile.top, to: mean.bottom, style: forward, role: proposed, label: "control|change", source: "S7 (Delta c_k)"}
  - {from: step.top, to: mean.bottom, style: forward, role: data, label: "last|step; model|change", source: "S7 (Delta w_k)"}
  - {from: mean.top, to: gmodel.top, style: forward, role: data, source: S8}
  - {from: mean.left, to: scontrol.right, style: forward, role: proposed, source: S8}
colors: {gmodel: train, lmodel: train, correction: proposed, scontrol: proposed, pdata: data, mean: data}
legend: ["dark arrow: also in plain averaging", "orange arrow: added by our method"]
notes: "(b) 56% of width. Model lanes on the outside and control lanes inside, so the four transfers do not cross."
```

## Assumptions
- The server sends its control vector to the clients. The excerpt says so only indirectly (edge marked `assumed`).
- How a client updates its own control vector is not in the excerpt, so the figure does not show it.
- Two clients, the positions of the optima and all directions are illustrative. Arrows are drawn downhill, i.e. along the step (minus the gradient).
- (c) shows the intended effect of S4 and S6. The excerpt does not claim that the average reaches the optimum, so a small distance remains.

## Labels to swap for `$...$` when TeX is available
Global Model `$w$`; Local Model `$w_k$`; Client 1/2 Optimum `$w_1^*$`, `$w_2^*$`; Gradient `$g_k$`; Server Control `$c$`;
Client Control `$c_k$`; Correction `$c - c_k$`; model change `$\Delta w_k$`; control change `$\Delta c_k$`.
(Corrected Step has no symbol in the source: `$g_k + c - c_k$`. `w_k` for the local model is inferred from `$\Delta w_k$`.)
