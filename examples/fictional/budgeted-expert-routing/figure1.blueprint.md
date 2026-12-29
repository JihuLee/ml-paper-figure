```yaml
figure: figure1
target: icml                  # figure*, 6.75in; viewBox 970 x 380
flow: left-to-right, two parallel rows (easy token / hard token), mirrored about y = 198
questions:
  - {q: "What goes in and what comes out?", a: "One hidden state h_t per token goes in; one layer output o_t per token comes out.", source: "sentences 3 and 8"}
  - {q: "Which part is new, and how does it differ from the usual way?", a: "The per-token number of experts, set by a cumulative-probability threshold; usual sparse MoE runs the same fixed number for every token.", source: "sentences 1-2, 5"}
  - {q: "What does the new part do to what it receives?", a: "Router probabilities over 8 experts are sorted and experts are kept until the cumulative probability reaches tau; only those run on h_t and their outputs are summed with renormalised probabilities.", source: "sentences 4-8"}
  - {q: "What happens only in training, and what also runs at inference?", a: "LM loss and budget loss only in training; the same threshold rule runs in both.", source: "last two sentences"}
  - {q: "What makes one token use more experts than another?", a: "How spread its router probabilities are: a peaked distribution reaches the threshold with one expert, a flat one needs several.", source: "sentences 5-6"}
unfold: {module: sel, kind: select, shows: "probabilities laid end to end on a 0-1 bar, cut by one shared threshold; the cut leaves 1 expert for the easy token, 4 for the hard one"}
stages:
  - id: a
    title: "(a) Standard MoE"
    box: [12, 12, 186, 326]
    modules:
      - {id: [a-tok-e, a-tok-h], kind: vector, box: [36, 106|246, 14, 44], label: "Easy|token / Hard|token", source: "s.3, s.6"}
      - {id: [a-exp-e, a-exp-h], kind: 2x4 expert cells, box: [84, 104|244, 100, 48], label: "8 experts / 2 kept", source: "s.1; the count 2 and which cells are assumed (illustrative)"}
  - id: b
    title: "(b) Budgeted Expert Routing"
    box: [212, 12, 746, 326]
    modules:
      - {id: [tok-e, tok-h], kind: vector, box: [243, 106|246, 14, 44], source: "s.3"}
      - {id: router, kind: head trapezoid, role: train, box: [296, 104, 72, 188], label: "Router / softmax", source: "s.4"}
      - {id: [sel-e, sel-h], kind: stacked 0-1 bar, role: proposed, box: [412, 114|254, 220, 28], source: "s.5"}
      - {id: [exp-e, exp-h], kind: 2x4 expert cells, role: proposed / ghost, box: [680, 104|244, 100, 48], source: "s.5-7"}
      - {id: [sum-e, sum-h], kind: op-add, at: [828, 128|268], label: "weighted sum", source: "s.8"}
      - {id: [out-e, out-h], kind: vector, box: [874, 106|246, 14, 44], label: "output", source: "s.8"}
      - {id: lbud, kind: loss pill, box: [674, 184, 112, 28], label: "Budget loss", source: "s.10"}
      - {id: llm, kind: loss pill, box: [841, 184, 80, 28], label: "LM loss", source: "s.10"}
edges:
  # easy token
  - {from: a-tok-e.right, to: a-exp-e.left, style: forward, role: data, source: "s.1"}
  - {from: tok-e.right, to: router.left, style: forward, role: data, source: "s.4"}
  - {from: router.right, to: sel-e.left, style: forward, role: train, source: "s.4-5"}
  - {from: sel-e.right, to: exp-e.left, style: forward, role: proposed, source: "s.5-7"}
  - {from: tok-e, to: exp-e, style: forward, role: data, source: "s.8, E_i(h_t)"}
  - {from: exp-e.right, to: sum-e.left, style: forward, role: proposed, source: "s.8"}
  - {from: sum-e.right, to: out-e.left, style: forward, role: data, source: "s.8"}
  - {from: exp-e, to: lbud, style: loss, label: "kept count", source: "s.10, mean |S_t|"}
  - {from: out-e, to: llm, style: loss, source: "s.10; assumed: the later layers between output and loss are not drawn"}
  # hard token
  - {from: a-tok-h.right, to: a-exp-h.left, style: forward, role: data, source: "s.1"}
  - {from: tok-h.right, to: router.left, style: forward, role: data, source: "s.4"}
  - {from: router.right, to: sel-h.left, style: forward, role: train, source: "s.4-5"}
  - {from: sel-h.right, to: exp-h.left, style: forward, role: proposed, source: "s.5-7"}
  - {from: tok-h, to: exp-h, style: forward, role: data, source: "s.8, E_i(h_t)"}
  - {from: exp-h.right, to: sum-h.left, style: forward, role: proposed, source: "s.8"}
  - {from: sum-h.right, to: out-h.left, style: forward, role: data, source: "s.8"}
  - {from: exp-h, to: lbud, style: loss, label: "kept count", source: "s.10, mean |S_t|"}
  - {from: out-h, to: llm, style: loss, source: "s.10; assumed: the later layers between output and loss are not drawn"}
colors: {router: train, sel: proposed, exp: proposed, losses: loss, tokens: data}
legend: [forward, loss (training only), kept expert, expert not run]
values: # illustrative, segment widths and cells follow from these; threshold 0.82
  easy: {5: .90, 2: .03, 8: .02, 1: .015, 7: .01, 3: .01, 6: .01, 4: .005}
  hard: {2: .27, 7: .22, 4: .19, 1: .18, 5: .05, 8: .04, 3: .03, 6: .02}
notes: |
  Two cards, card (b) 77 % of width: (a) is only the contrast (design-system.md 10, prior vs ours).
  Not drawn, said in caption: attention and residuals unchanged; renormalised weights.
  Math: no TeX on this machine. The figure uses words, symbols are tied to the words in the caption.
  With TeX, swap in: "Easy/Hard token" + $h_t$, "threshold" -> $\tau$, "N kept" -> $|S_t| = N$, "output" -> $o_t$, "Budget loss" -> $L_{\text{budget}}$.
```
