# Blueprint: Figure 1, SAM

```yaml
figure: figure1
target: iclr                  # paper header says ICLR 2021; viewBox 800 x 284 (2u = 1pt)
style: textbook               # optimization paper: small plots, contours and arrows in space
flow: left-to-right; (a) what is minimised, (b) how one update is computed
questions:
  - {q: "What goes in and what comes out?", a: "The current weights and a mini-batch go in; updated weights come out, repeated until convergence.", source: "Algorithm 1"}
  - {q: "Which part is new, and how does it differ from the usual way?", a: "The objective is the worst training loss within a radius of the weights, not the loss at the weights themselves.", source: "Sec. 2, Eq. 1"}
  - {q: "What does one update do?", a: "It moves the weights uphill to the edge of the neighbourhood, takes the gradient there, and applies that gradient to the original weights.", source: "Sec. 2, Eq. 2-3; Algorithm 1"}
  - {q: "How does SAM avoid sharp minima?", a: "Around a sharp minimum the worst nearby loss is high, around a flat one it stays low, so the SAM loss is lowest at the flat one.", source: "Sec. 1, contribution 1; Sec. 2, sharpness term and text under Eq. 1"}
unfold: {module: update, kind: "iterate / combine", shows: "one point on one loss map through climb, gradient, step; the same arrow is carried from the perturbed point back to the start"}
stages:
  - id: card-a
    title: "(a) SAM Objective"
    box: [12, 12, 268, 260]
    modules:
      - {id: plot-a, kind: 1-D loss plot, box: [30, 68, 236, 160], source: "Sec. 2, Eq. 1; sharpness = bracketed term below Theorem 1"}
  - id: card-b
    title: "(b) One SAM Update"
    role: proposed
    box: [294, 12, 494, 260]
    modules:
      - {id: f1, kind: contour map, box: [308, 76, 132, 120], label: "1 Climb to edge", source: "Eq. 2; footnote 2 (p = 2: step of length rho along the gradient)"}
      - {id: f2, kind: contour map, box: [475, 76, 132, 120], label: "2 Descent there", source: "Eq. 3"}
      - {id: f3, kind: contour map, box: [642, 76, 132, 120], label: "3 Step from start", source: "Algorithm 1, weight update"}
      - {id: batch, kind: data chip, box: [410, 212, 95, 24], label: "mini-batch", source: "Algorithm 1, sample batch"}
edges:
  - {from: f1.right, to: f2.left, style: forward, role: data, source: "Algorithm 1"}
  - {from: f2.right, to: f3.left, style: forward, role: data, source: "Algorithm 1"}
  - {from: batch.left, to: f1.bottom, style: forward, role: data, source: "Algorithm 1: gradient of the batch loss at w"}
  - {from: batch.right, to: f2.bottom, style: forward, role: data, source: "Algorithm 1: gradient of the same batch loss at the perturbed weights"}
  - {from: f3.bottom, to: f1.bottom, style: control loop, label: "new weights, until converged", source: "Algorithm 1, while loop"}
colors: {card-b: proposed, SAM loss curve: proposed, everything else: grey}
legend: none; lines are labelled directly
math_words:                   # no LaTeX here; swap in when it is available
  "weights": "$w$"
  "radius": "$\\rho$"
  "perturbed": "$w+\\hat{\\epsilon}(w)$"
  "training loss": "$L_{\\mathcal{S}}(w)$"
  "SAM loss": "$L^{SAM}_{\\mathcal{S}}(w)$"
assumed:
  - "Both landscapes are made-up functions. Curves, contours, gradients and arrows are computed from them (figure1_build.py), not drawn by hand."
  - "In (a) the two minima have equal training loss (Sec. 2 says minima may yield similar values)."
  - "SGD as base optimizer and p = 2, the paper's default case."
dashes: "only the SGD step, the usual way shown for comparison"
notes: "(b) is ~62% of the width; card gap 14; frames share one map, 35u apart"
```

## Rounds
1. Replaced the 2-D landscape: the climb crossed the ridge and lowered the loss. Added curve labels, radius mark; larger step circles.
2. "training loss" touched the curve: split in two lines. Loop label moved away from the corner.
3. Dashes were used for three things: neighbourhood circle and sharpness line are now solid, only the SGD step is dashed.

## Source check (by the author of the figure, no subagent)
| Item | Source | Result |
|---|---|---|
| SAM loss = max of training loss within radius | Eq. 1 | match |
| sharpness = rise from point loss to worst loss | bracketed term below Theorem 1 | match |
| climb along the gradient, length = radius | Eq. 2, footnote 2 (p = 2) | match |
| perturbed point is only an estimate of the worst point | first-order Taylor step before Eq. 2 | caption now says "an estimate" |
| gradient taken at the perturbed weights, same mini-batch | Eq. 3, Algorithm 1 | match |
| step applied to the original weights | Algorithm 1, w_{t+1} = w_t - eta g | match |
| two gradient computations per update | Sec. 3.1, Sec. 5 | match |
| loop until converged | Algorithm 1 | match |
Omitted on purpose: the L2 term of Eq. 1, the dropped second-order terms, m-sharpness, results.

## Independent checks
- Source check by a reader who did not draw the figure: no certain contradiction. The caption now says that the gradient approximates the gradient of the SAM loss and that the L2 penalty is left out.
- Cold read: all four questions answered correctly. Afterwards: step 2 renamed from "Gradient there", because its arrow points downhill; the SAM loss at each minimum is marked by a bar, because the filled dot means the perturbed weights; pale arrow explained in the caption.
