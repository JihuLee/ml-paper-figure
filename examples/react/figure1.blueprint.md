```yaml
figure: figure1
target: iclr                  # 5.5 in; viewBox 800 x 368 (2u = 1pt). Source: page header "ICLR 2023"
style: friendly               # LLM agent paper with a prompt, a tool and steps
flow: left-to-right, three steps; two lanes (LLM above, environment below)
questions:
  - {q: "What goes in and what comes out?", a: "A question (plus few-shot example trajectories in the prompt) goes in; an answer comes out.", source: "Sec. 2 par. 4; Sec. 3.2"}
  - {q: "Which part is new, and how does it differ from the usual way?", a: "Thoughts interleaved with actions. CoT only reasons, without actions or observations; Act only acts, without thoughts.", source: "Sec. 1; Sec. 2 par. 2; Sec. 3.2 Baselines"}
  - {q: "What does the new part do to what it receives?", a: "A thought reasons over the context so far (question, earlier observations) and picks what to do next; it gets no observation back and does not touch the environment.", source: "Sec. 2 par. 2"}
  - {q: "How do reasoning and acting help each other, and what ends the run?", a: "The thought sets the next action; the observation it returns feeds the next thought. The finish action ends the task with the answer.", source: "Sec. 1 (reason to act / act to reason); Sec. 3.1 Action Space"}
  # Q4 (training vs inference) dropped: the main setup is prompting a frozen model; finetuning is a side experiment
unfold: {module: thoughts/actions, kind: iterate, shows: "one question followed through all three steps, the first observation lacks the answer and changes the next action"}
stages:
  - id: a
    title: "(a) Baselines"
    box: [12, 12, 148, 344]
    modules:   # 3x3 mini grids on the same rows as (b): T, A, O; cells 26x24
      - {id: cot, kind: grid, box: [24, 74, 124, 100], label: "Reason only, CoT", source: "Sec. 3.2 Baselines (b)"}
      - {id: act, kind: grid, box: [24, 214, 124, 100], label: "Act only, Act", source: "Sec. 3.2 Baselines (c)"}
  - id: b
    title: "(b) ReAct: thoughts and actions in turn"
    box: [174, 12, 614, 344]
    modules:
      - {id: question, kind: chat bubble, role: data, box: [186, 76, 100, 64], source: "App. C.1, Milhouse exemplar"}
      - {id: examples, kind: card stack, role: data, box: [191, 174, 90, 40], label: "Few-shot|examples", source: "Sec. 2 par. 3; Sec. 3.2"}
      - {id: llm, kind: lane + layer stack, role: frozen, badge: frozen, box: [314, 48, 462, 196], label: "Frozen LLM", source: "Sec. 2 par. 3"}
      - {id: [t1, t2, t3], kind: bubble, role: proposed, box: [324|483|642, 76, 124, 64], source: "Sec. 2 par. 2; App. C.1"}
      - {id: [a1, a2, a3], kind: chip, role: data, box: [324|483|642, 168, 124, 64], source: "Sec. 3.1; App. C.1"}
      - {id: env, kind: lane + search icon, role: aux, box: [186, 256, 446, 88], label: "Environment|Wikipedia API", source: "Sec. 3.1"}
      - {id: [o1, o2], kind: page, role: data, box: [324|483, 268, 124, 64], source: "App. C.1"}
      - {id: answer, kind: bubble, role: data, box: [642, 268, 124, 64], source: "Sec. 3.1 finish[answer]"}
edges:
  - {from: question.right, to: llm.left, style: forward, source: "Sec. 3.1 Domains"}
  - {from: examples.right, to: llm.left, style: forward, source: "Sec. 2 par. 3"}
  - {from: t1.bottom, to: a1.top, style: forward, source: "Sec. 1 reason to act"}
  - {from: t2.bottom, to: a2.top, style: forward, source: "Sec. 1 reason to act"}
  - {from: t3.bottom, to: a3.top, style: forward, source: "Sec. 1 reason to act"}
  - {from: a1.bottom, to: o1.top, style: forward, source: "Sec. 2 par. 1; Sec. 3.1"}
  - {from: a2.bottom, to: o2.top, style: forward, source: "Sec. 2 par. 1; Sec. 3.1"}
  - {from: o1.right, to: t2.left, style: forward, source: "Sec. 1 act to reason"}
  - {from: o2.right, to: t3.left, style: forward, source: "Sec. 1 act to reason; Sec. 3.2 thought-action-observation steps"}
  - {from: a3.bottom, to: answer.top, style: forward, source: "Sec. 3.1 finish"}
colors: {thoughts: proposed, llm: frozen, environment: aux, everything else: data}
legend: [dashed cell = left out]
math_labels_to_swap_in: []    # no $...$ in the drawing; T, A, O are plain letters defined in the caption
notes: "The example is a human-written prompt exemplar (App. C.1), shortened; the caption says so. The full context (all earlier items) is in the caption, the arrows show only the newest input."
```

## Independent checks
- Source check by a reader who did not draw the figure: the caption said that every action goes to the environment; `finish` does not, now corrected.
- Cold read: all four questions answered correctly. Afterwards the caption was reworded: arrows show only the newest input, thoughts are sparse in decision-making tasks, and the run shown is one of the prompt examples.
