# Blueprint: figure1 (Retrieve When Unsure)

```yaml
figure: figure1
target: acl                   # viewBox 900 x 380 (2u = 1pt), figure*
flow: left-to-right           # (a) prior work as a grey strip on top, (b) ours below; (b) has two lanes and a loop
questions:
  - {q: "What goes in and what comes out?", a: "A question goes in; an answer comes out, built sentence by sentence.", source: "sentences 1, 3"}
  - {q: "Which part is new, and how does it differ from the usual way?", a: "Retrieval happens during generation and only when the model is unsure; standard RAG retrieves once, from the question, before generation.", source: "sentences 1-2"}
  - {q: "What does the new part do to what it receives?", a: "It checks the lowest token probability of a draft sentence against a threshold. At or above: the draft is accepted. Below: the draft is discarded, its low-probability tokens are masked out, and the masked draft becomes the retrieval query.", source: "sentences 4-6"}
  - {q: "After passages are retrieved, what happens to the sentence before it reaches the answer?", a: "The top-3 passages are added to the prompt, the model regenerates the sentence, and it is accepted without a second check.", source: "sentences 6-7"}
  # Q4 (training vs inference) dropped: nothing is trained.
unfold: {module: check, kind: "select", shows: "tokens of a draft against the threshold; those below it are ghosted in the masked draft, the others keep position and colour"}
stages:
  - id: a
    title: "(a) Standard RAG"
    box: [12, 12, 876, 88]
    modules:                  # all grey; centre y = 46
      - {id: a-q, kind: page, box: [300, 26, 40, 40], label: "Question", source: "sentence 1"}
      - {id: a-ret, kind: trapezoid-encoder, box: [408, 24, 88, 44], label: "Retriever", source: "sentence 1"}
      - {id: a-pas, kind: passage list, box: [564, 24, 46, 44], label: "Passages", source: "sentence 1"}
      - {id: a-lm, kind: layer stack, box: [678, 22, 48, 48], label: "LM", source: "sentence 1 (generation)"}
      - {id: a-ans, kind: token rows, box: [794, 24, 76, 44], label: "Answer", source: "assumed: output of generation"}
  - id: b
    title: "(b) Retrieve When Unsure (ours)"
    box: [12, 112, 876, 256]  # lanes: y1 = 219 (accept), y2 = 287 (retrieve); LM on y = 253
    modules:
      - {id: q, kind: page, box: [32, 231, 40, 44], label: "Question", source: "sentence 1"}
      - {id: lm, kind: layer stack, role: frozen, box: [100, 229, 48, 48], label: "Frozen LM", source: "sentence 3"}
      - {id: check, kind: two bar charts with threshold, role: proposed, box: [178, 185, 156, 136], label: "Draft sentence / token probabilities; None below threshold, or, Some below threshold", source: "sentences 4-5"}
      - {id: masked, kind: token row with ghosts, role: proposed, box: [364, 269, 72, 36], label: "Masked draft", source: "sentence 6"}
      - {id: ret, kind: trapezoid-encoder, role: frozen, box: [464, 263, 84, 48], label: "Retriever", source: "sentences 6, 9"}
      - {id: index, kind: select list 3 of 5, role: aux, box: [576, 261, 46, 52], label: "Top-3 passages / document index", source: "sentence 6"}
      - {id: prompt, kind: page, role: data, box: [650, 265, 42, 44], label: "Prompt", source: "sentence 6"}
      - {id: lm2, kind: layer stack, role: frozen, box: [720, 263, 48, 48], label: "Same LM / regenerates", source: "sentence 7"}
      - {id: ans, kind: token rows, role: data, box: [798, 185, 76, 136], label: "Answer", source: "sentences 5, 7"}
edges:
  - {from: a-q, to: a-ret, style: forward, source: "sentence 1"}
  - {from: a-ret, to: a-pas, style: forward, source: "sentence 1"}
  - {from: a-pas, to: a-lm, style: forward, source: "assumed (standard RAG)"}
  - {from: a-lm, to: a-ans, style: forward, source: "sentence 1"}
  - {from: q.right, to: lm.left, style: forward, source: "sentence 3"}
  - {from: lm.right, to: check.left, style: forward, source: "sentence 4"}
  - {from: check.right@y1, to: ans.left@y1, style: forward, label: "accept the draft", source: "sentence 5"}
  - {from: check.right@y2, to: masked.left, style: forward, source: "sentence 6"}
  - {from: masked, to: ret, style: forward, label: "query (under masked)", source: "sentence 6"}
  - {from: ret, to: index, style: forward, source: "sentence 6"}
  - {from: index, to: prompt, style: forward, source: "sentence 6"}
  - {from: prompt, to: lm2, style: forward, source: "sentence 7"}
  - {from: lm2.right, to: ans.left@y2, style: forward, source: "sentence 7: no second check"}
  - {from: ans.bottom, to: lm.bottom, style: forward, label: "next sentence, until end of sequence", source: "sentences 3, 8"}
colors: {check: proposed, masked: proposed, lm: frozen, ret: frozen, index: aux, a-*: data (grey)}
legend: []                    # only one line style; colours explained by labels and caption
notes: |
  14 pictured modules, over the ~12 budget: (a) repeats five shapes of (b) in grey because "how does it differ" needs the usual way next to ours.
  No frozen badges: nothing is trained, so there is no frozen/trained split to mark.
  No math in the drawing: TeX is not installed; the words "threshold" and "token probabilities" carry it. s_k, c_k, delta appear only in the caption.
  Regeneration uses a second drawing of the same LM, so that no arrow returns to the check.
```
