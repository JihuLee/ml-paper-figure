# Reader check: does the figure explain the method?

The lint and the visual checklist judge how the figure looks. The steps here judge whether it explains the right
thing. They apply to any ML/AI paper: model, training method, inference algorithm, dataset or benchmark, agent system,
theory.

Run them once the figure is lint-clean: the source check first, because its fixes can change the drawing, then the claim
read and the cold read on the corrected figure. None of them counts as one of the three critique rounds, and the renders needed for their
fixes are allowed after round 3.

## Contents
1. Reader questions (Phase 1)
2. Source check (Phase 3)
3. Claim read (Phase 3)
4. Cold read (Phase 3)
5. Without subagents

---

## 1. Reader questions (Phase 1)

Write the questions and their expected answers in the blueprint **before** drawing. They never appear in the figure.
The common questions stay the same for every paper:

| | Question | Read it as, when the paper has no model |
|---|---|---|
| Q1 | What goes in and what comes out? | raw sources and the finished dataset; the task and the score; the assumptions and the guarantee |
| Q2 | Which part is new, and how does it differ from the usual way? (Drop the second half if the source describes no usual way; do not invent a baseline.) | the new construction, protocol or analysis step |
| Q3 | What does the new part do to what it receives? | how one item is built, filtered, judged or bounded |
| Q4 | What happens only in training, and what also runs at inference? | drop it unless the paper has both and the difference matters |

Add **one question for this paper**. Start from "How does [contribution] produce [claimed effect]?" and fill it from the
abstract and the method section:

| Paper type | Example of a filled-in question |
|---|---|
| mixture of experts | Which experts process a token, and what decides that? |
| retrieval-augmented generation | At which step do retrieved passages enter generation? |
| conditional diffusion | Where does the condition act during denoising? |
| new objective or training scheme | What is pulled together and what is pushed apart? |
| benchmark or dataset | How is one item made, and how is an answer scored? |
| agent or tool use | What makes the loop continue, and what makes it stop? |

These rows show the pattern. Do not copy one because the topic sounds close; derive the question from the paper's own
claim. Write each expected answer in one or two sentences, using only what the paper says. If you cannot answer a
question from the source, the figure cannot either: reread the source or ask the user.

## 2. Source check (Phase 3, after the first round with 0 lint errors)

A wrong operator or a reversed arrow passes every lint, and whoever misread the source tends to misread it again. Give
the comparison to a subagent that did not draw the figure. If the source exists only in the conversation, save it to a
temporary file first. Send this prompt and nothing about what you already verified:

> Compare a figure with its source. Report differences only; do not edit files, and do not comment on style or layout.
> Figure: `<name>.png`. Caption: `<name>.caption.tex`. Blueprint: `<name>.blueprint.md`. Source: `<paper or code paths>`.
> For each item, find it in the source first, then look at the figure:
> (1) every arrow: what it connects, its direction, and whether it is data, loss or conditioning;
> (2) every operator and formula: the operation, its operands, signs, and terms such as 1 − x;
> (3) every symbol, subscript, shape, count and module name;
> (4) what is frozen, trained, training-only or inference-only;
> (5) mini pictures of an operation: does the drawn output follow from the drawn input?
> (6) every number, bar, example or output presented as real: does it match the file or table it is said to come from?
> (7) anything drawn or claimed in the caption that the source does not state, and any step of the main path that is missing.
> Answer with two tables, "contradictions" and "omissions", with the columns: element | figure or caption says |
> source says | where in the source | certain or unsure. Write "none" for an empty table. List only omissions on the main path or
> in the contribution. Then list what you could not check.

Look up every reported row in the source yourself. An omission is often deliberate, because a Figure 1 leaves details to the
text; add it only if a reader question depends on it. For contradictions, fix the ones that are right everywhere the item appears (figure,
caption, blueprint), ignore the ones that are wrong, and tell the user about the ones you cannot settle. Run it once.

## 3. Claim read (Phase 3, after the source check)

Reviewers look at the picture before they read its caption. This check asks what the picture alone tells them.

1. Write a view with the method's name hidden (every text of class `t-ours` becomes "Ours"), because a telling name gives the claim away:
   ```bash
   python3 "$SKILL_DIR/scripts/render_svg.py" <name>.svg --target <venue> --claim-view <temp dir>/view.png
   ```
2. Give it to a fresh subagent with only this prompt:
   > Open the image `<temp dir>/view.png`. Open no other file and do not search. It is the first figure of a machine-learning paper you have not read;
   > the caption is missing. In one or two sentences each: (1) What problem or usual way does the paper react to? (2) What does it change? (3) What
   > follows from the change, so why does it matter? After each answer name the drawn element that told you, or write GUESS. If you recognise
   > a published method, say which.
3. Compare with the `takeaway`. The change must be right and come from a drawn element. The problem and the consequence must be right too, unless the source does not state them.

If it fails, fix in this order: delete what competes with the hero, enlarge the hero, make the outcome visible, change the opening. Do not add a sentence. Then
repeat once with another fresh subagent, and report what still fails. An answer given because the reader knew the method does not count as a pass.

An AI reader has no gaze and no time limit. Do not ask it where the eye lands or how fast it understood; it would guess.

## 4. Cold read (Phase 3, after the claim read)

The author of a figure cannot see what is missing from it. Give the figure to a **fresh subagent that has not seen the
paper, the blueprint or this conversation**.

1. Render a sharper preview and copy it to a neutral path, so that the file name gives nothing away:
   ```bash
   python3 "$SKILL_DIR/scripts/render_svg.py" <name>.svg --target <venue> --preview-dpi 200
   cp <name>.preview.png <temp dir>/figure.png
   ```
2. Start one subagent with only the prompt below. Fill in the path, the caption text and the questions. Word the
   questions so they do not contain the answer ("What decides when it stops?", not "How does the threshold stop the
   loop?"). Add no hints, and do not say what you are unsure about.
   > Open the image `<temp dir>/figure.png`. Open no other file and do not search. It is Figure 1 of a machine-learning
   > paper you have not read. Its caption is: "<caption text>".
   > Answer each question in one or two sentences: <questions>.
   > After each answer write where it came from: PICTURE, CAPTION or GUESS (your general knowledge, or not shown).
   > Then list anything that was ambiguous, that you read twice, or that seemed to contradict something else.
3. Compare the answers with the expected ones in the blueprint.

| Result | What to do |
|---|---|
| right, from PICTURE | pass |
| right, from CAPTION | fine for Q4, for Q1 when the opening is not a pipeline, for the comparison with the usual way in Q2, and for details. Otherwise change the drawing so that it carries the main point |
| right, by GUESS | not shown: treat it as missing |
| wrong or partial | a defect. Find the element that misled the reader and change it: relabel, regroup, reroute, or unfold the operation (design-system.md §6.1) |
| reported as ambiguous | fix it if a reviewer could trip on it too |

Fix the drawing before the caption (Q4 may be settled in the caption), and do not answer a failed question by adding a sentence to the figure. After the
fixes, repeat the cold read **once** with another fresh subagent. If a question still fails, report it to the user.

## 5. Without subagents

- **Source check**: do it yourself, item by item with the source open.
- **Claim read and cold read**: the author cannot do them, because knowing the paper fills every gap. Do not grade your own answers.
  Cover the caption, list what the picture alone leaves open, and fix that. Then report both as **not done** and
  give the user the filled-in prompts from §3 and §4 with the images, to run in a new conversation or to hand to a colleague.
