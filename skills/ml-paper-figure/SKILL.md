---
name: ml-paper-figure
license: MIT
description: 'Design publication-ready Figure 1 diagrams for ML/AI papers (NeurIPS, ICML, ICLR, CVPR, ECCV, ACL, AAAI): framework overviews, model-architecture schematics, method/pipeline and teaser figures. Produces one self-contained SVG plus a vector PDF for LaTeX \includegraphics and a high-res PNG, using a render-and-critique loop with an offline lint script. Use this skill whenever the user wants to draw, redesign or polish an overview/architecture/pipeline/method figure for a paper, poster or rebuttal, or hands over a Methods section, LaTeX/Markdown text or PyTorch model code and wants it turned into a diagram — even if they only say "make Figure 1", "draw my model" or "visualize this architecture", in any language. Not for stand-alone plots of experimental results (bar/line charts, tables) or cloud-infrastructure diagrams.'
---

# ML Paper Figure 1

Build the figure as hand-written SVG in four gated phases: **Plan → Draft → Render & Critique (≤ 3 rounds) → Export**.
Do not start writing SVG before the blueprint exists. Coordinates chosen ad hoc are the main cause of overflowing
labels and arrows through boxes, and the lint and the visual review only work well against a plan.

`SKILL_DIR` below means this skill's base directory. Scripts run offline; check the renderer once per session:

```bash
python3 "$SKILL_DIR/scripts/render_svg.py" --list-backends
```

The script picks Chromium (Playwright), rsvg-convert, inkscape, cairosvg or resvg, whichever is installed. Exact geometry
lint needs Chromium. Without it the checks are approximate, so lean harder on the visual review.

## Reference files (read when the phase says so)

| File | Read it when |
|---|---|
| `references/design-system.md` | Phase 1. It covers canvas size per venue, layout spacing, palette roles, type tiers, shape metaphors, connector styles. These are defaults; adapt them when the content calls for it. |
| `references/reader-check.md` | Phases 1 and 3. It covers the reader questions to answer before drawing, and the checks by fresh readers: source check, claim read and cold read. |
| `references/svg-primitives.md` | Phase 2. It holds the copy-paste `<defs>` (markers, badges, thumbnails), text-centering and connector formulas, and ML shape templates. |
| `assets/primitives-gallery.png` | Optional. A rendered view of every primitive, useful for picking metaphors. |
| `assets/example-figure1.svg` (+ `.png`) | Optional. A complete, lint-clean Figure 1 (frozen encoder → proposed module → decoder + dashed losses) to copy structure from. |
| `scripts/svg_geom.py` | Use it any time you need exact coordinates. It prints connector paths, trapezoids, stacks, grids and centred labels with a fit check. |
| `scripts/style.py` | Phase 1 to choose the look, Phase 2 to get its values. `list` names the presets, `show <style>` prints one, `primitives <style>` prints `svg-primitives.md` in that style, `apply` restyles a finished figure. |
| `assets/styles/preview.png` | Phase 1. One figure in every preset, to show the user when asking for a style. |
| `scripts/tex_math.py` | Used by `render_svg.py` for `$…$` math. Run `--paper main.tex --show` to see the math setup and macros taken from the paper, `--test 'w_{ij}' --pt 6` to typeset one snippet. |

## Phase 1: Plan (blueprint before any SVG)

1. **Extract the structure** from whatever the user gave (prose, Methods LaTeX/Markdown, PyTorch `nn.Module` code):
   - stages (2–4 groups that become cards (a), (b), (c)), and the modules inside each;
   - which module(s) are the paper's **contribution** (gets the accent colour), which are **frozen/pretrained**, which are **trainable**;
   - tensors on the main path with shapes, e.g. `(B, 3, H, W) → (B, N, D)`, using the paper's own symbols;
   - flows: forward data (solid), losses/supervision (dashed), gradients/feedback, skip connections, inference-only vs training-only paths;
   - the conventional shape of each component (`design-system.md` §6): a pretrained model is a layer stack or trapezoid, a head a small trapezoid with its function, a feature vector a segmented bar, input views a thumbnail grid. Model components are never plain text boxes.
   For a paper without a trained network at its centre (dataset, benchmark, agent, algorithm, theory), extract instead: the sources, one item or state, what is
   done to it at each step, who holds what and what is sent between parties, the decisions with their conditions, the loops with their stop rule, and what is measured or guaranteed.
   From code: `__init__` lists modules, `forward()` gives the order and shapes, `requires_grad_(False)`/`.eval()`/`torch.no_grad()` mark frozen parts, and loss terms come from the training step.
2. **Write the takeaway and pick the opening** (`design-system.md` §1.1). The takeaway is the sentence a reviewer should repeat to a colleague:
   the problem, what the paper changes, and what follows from it, each with its place in the source. The opening is the kind of figure that carries
   this sentence: `contrast`, `worked-item`, `mechanism`, `mechanism+evidence` or `teaser`. Note two one-line ideas of different kinds and why you
   chose one. If the source gives no consequence, write "not stated" and tell the user; do not make one up.
3. **Settle the style, and ask what is missing in one go.** The style preset fixes colours, outline weight, corners and padding, so it
   has to be known before boxes are placed. **Do not ask about the style** if the user named one, if you are editing a figure that already has one
   (`data-style` on its root; none means `soft-pastel`), or if nobody can answer (unattended run): then use that style, or your own pick, and say so. A settled style does not settle the other
   points below: ask about those that are still open, unless the run is unattended.
   **Otherwise ask**: run `style.py list`, pick the preset that suits the paper, and ask once, before drawing, with your question tool if you have one:
   - **Style**: the presets with a few words each, your pick first with the reason ("Textbook: your paper is a convergence proof").
     Show or link `assets/styles/preview.png` if the user can see images. If the paper already has figures made elsewhere, look at them first and pick the closest preset.
   - **Venue** (only if neither the request nor the paper's class file tells): it decides the width.
   - **What is new or frozen** (only if the source does not say).
   - **Real material**: a real example item, model outputs or images, or a result file that shows the benefit. Look through the project first and
     offer what you found. Without an answer, go on without it: no material, no evidence panel (`design-system.md` §6.2).

   Never ask about anything the source, the request or a default settles, and never ask a second round. For everything else, state your assumption and go on.
   A user with house colours can copy a file from `assets/styles/`, change its values and pass the path wherever a style name goes.
4. **Write the reader questions** (`reader-check.md` §1): the common questions that apply to every paper, plus one drawn from this
   paper's own claim, each with the answer the source gives. They decide what the figure must show, and Phase 3 tests them on a fresh reader.
5. **Pick the one operation to unfold** (`design-system.md` §6.1): the step inside the contribution that a name alone does not explain.
   Classify it (select, weight, combine, merge/split, match, iterate, or one item for a dataset or benchmark) and draw what happens to the values, not a box with its name. Everything else stays compact.
   Then name the **hero**: the one drawn object that carries the takeaway (`design-system.md` §1.2). It is never a card, a title or a named box.
6. **Fix the canvas**: target venue and width, and `viewBox` from the table in `design-system.md` §2. The default is 2 units per printed pt, e.g. NeurIPS `800 × ~300`.
7. **Write the blueprint** to `<name>.blueprint.md` next to the figure, and summarise it to the user in a few lines. Files go where the user keeps
   paper figures (default: `figures/` in their project):

```yaml
figure: figure1_overview      # file stem
target: neurips               # render_svg.py --target value; viewBox 800 x 300 (2u = 1pt)
style: soft-pastel            # preset from style.py list; decides colours, outlines, corners, padding
flow: left-to-right           # or top-to-bottom / two-row snake
takeaway:                     # design-system.md §1.1; one short sentence each, from the source
  problem: {text: "...", source: "abstract"}
  change: {text: "...", source: "Sec. 3.2"}
  consequence: {text: "...", source: "abstract"}      # or "not stated"
opening: contrast             # contrast | worked-item | mechanism | mechanism+evidence | teaser
opening_why: "...; runner-up: worked-item, because ..."
evidence: none                # or {file: results.csv, shows: "...", setting: "...", selected: "how the example was chosen"}
questions:                    # reader-check.md §1; expected answers come from the source
  - {q: "What goes in and what comes out?", a: "...", source: "Sec. 3, first paragraph"}
  - {q: "Which part is new, and how does it differ from the usual way?", a: "...", source: "Sec. 1"}
  - {q: "What does the new part do to what it receives?", a: "...", source: "Sec. 3.2, Eq. 4"}
  - {q: "<how the contribution produces its claimed effect>", a: "...", source: "abstract; Sec. 3.2"}
unfold: {module: <id>, kind: "select | weight | combine | merge | match | iterate | item", shows: "what the reader sees change"}   # design-system.md §6.1
hero: {id: <id>, why: "shows the change without its label"}   # design-system.md §1.2; largest drawn object, solid accent
stages:                       # card x-ranges tile the width with gaps; cards share one y-range
  - id: a
    title: "(a) Frozen Encoder"
    box: [12, 12, 186, 240]   # x, y, w, h
    modules:
      - {id: img, kind: thumb-patches, box: [28, 120, 40, 40], label: "x", dims: "3×H×W"}
      - {id: enc, kind: trapezoid-encoder, role: frozen, badge: frozen, box: [96, 90, 88, 100], inset: 18, label: "Vision|Encoder", source: "Sec. 3.1"}
  - id: b
    # ...
edges:
  - {from: img.right, to: enc.left, style: forward, role: data, source: "Sec. 3.1"}
  - {from: dec.bottom, to: loss.top, style: loss, label: "ŷ", source: "Eq. 6"}
colors: {enc: frozen, uam: proposed, dec: train, loss: loss}   # palette roles from design-system.md §4
legend: [forward, loss, frozen, trainable]                    # only encodings that need explaining
notes: "proposed card ~45% of width; spine at y = 140"
```

Blueprint checks before moving on: the hero shows the change and its consequence, not only a component; everything that neither the takeaway nor a question needs is gone; every question has an answer from the source and an element that shows it; every module and edge names where the source states it (section, equation or code line), or `assumed`; every module has a box and its conventional shape; boxes inside a card leave ≥ 14u card padding; neighbours that an arrow joins are ≥ 28u apart (≥ 40u if the arrow carries a label); label widths fit their boxes (`svg_geom.py label …` reports padding); box labels are names of ≤ 3 words and ≤ 2 lines, with any description moved to the caption; every symbol is defined in the caption or earlier text; and the spine (main path) is one straight line where possible.

## Phase 2: Draft (one self-contained SVG)

Read `references/svg-primitives.md`, then write `<name>.svg`. For any other style than `soft-pastel`, read the output of
`style.py primitives <style>` instead of that file: the same snippets with the preset's colours, outlines, corners and
arrowheads. Also run `style.py show <style>` for the role table and the preset's own rules, pass `--style <style>` to every `svg_geom.py` call, and
put `data-style="<style>"` on the root `<svg>`, which lets the lint find colours left over from the base style.


- Start from the skeleton and core `<defs>` there (font stack, typography classes, one arrowhead per palette role, vector badges). Add optional thumbnail defs only when used.
- **Self-contained**: no external images, no web fonts or `@import`, no `<foreignObject>`, no scripts, no emoji. Use the vector badges instead of ❄️/🔥, because emoji become bitmaps or tofu in PDFs.
- Draw order: background → cards → edges → modules → labels → badges → legend. Edges sit under modules so their ends tuck under borders.
- Give modules ids (`id="enc"`), connectors `class="edge"` and `fill="none"`, and mini visuals `data-lint="ignore"`. Lint messages then name elements you can find.
- Put `data-hero=""` on the hero (or its `<g>`) and draw what matters in it in `proposed.vivid` or `proposed.ink`; the lint reports a hero too pale to stand out.
- Give every `<text>` that names the method the class `t-ours`; the claim read hides it. If the name is only part of a line, put the class on its `<tspan>`.
- Compute coordinates with the formulas or `svg_geom.py`, not by eye. Text centre baseline is `cy + 0.35 × font-size`. Paths end **2u before** the target border, since the standard arrowhead tip overshoots by 2u.
- **Math is LaTeX**: write symbols between `$…$` inside a `<text>` (`weights $w_{ij}$`, `$\mathcal{L}_{\text{KL}}$`) in the paper's notation. The render script typesets them in the paper's math font and macros (`--paper main.tex`) and writes the result into the SVG. Edit only the source `<text>`; never fake math with italic serif text or `<tspan dy>` subscripts (svg-primitives.md §2); the lint flags those as `fake-math`.
  **Without TeX**, `$…$` cannot be typeset and stays a lint error. Then use words in the drawing ("threshold"; single plain letters such as A, B and shapes such as H×W×3 are fine), keep the symbols in the caption and say
  there which word each one belongs to, and list the `$…$` labels to swap in later in the blueprint. Tell the user.
- **Caption**: draft `<name>.caption.tex` together with the figure (`design-system.md` §12). It is half of the explanation, and the lint compares
  its symbols and panels with the drawing.

## Phase 3: Render & critique (loop, max 3 rounds)

Each round:

1. Render and lint:
   ```bash
   python3 "$SKILL_DIR/scripts/render_svg.py" <name>.svg --target <venue> [--paper main.tex]   # venue: neurips (default), icml, cvpr, …-col, or 5.5in
   ```
   With `--paper` (needed once; the setup is stored in the SVG) `$…$` math uses the paper's math font and macros.
   This writes `<name>.png`, `<name>.debug.png` (coordinate grid plus numbered boxes around each issue `E#`/`W#`) and
   `<name>.preview.png` (the figure at printed size), and prints errors and warnings with coordinates.
2. **Look at the images yourself.** Read `<name>.debug.png` first, then `<name>.preview.png`. The lint cannot judge composition, so the visual pass is required.
3. Walk the checklist and write a short critique: one line per defect, with the fix in coordinates.
   - [ ] **Text fit**: no label touches or crosses its box border; module labels have ≥ 8u side padding.
   - [ ] **Arrows**: none pass through a module or label; arrowheads touch target borders (no gap, no piercing); no avoidable crossings; flow direction is obvious.
   - [ ] **Spacing & alignment**: equal gaps between siblings, rows share centre lines, same-type boxes share sizes, card padding is uniform, and no corner is crowded while another sits empty.
   - [ ] **Print legibility** (`preview.png`): smallest text still readable; script reports min ≥ 6pt at the target width; strokes visible; roles distinguishable.
   - [ ] **Hero**: it is the largest drawn object and the only one in solid accent; squint at the preview and it still stands out; the problem or usual way is visible next to it if the opening is a contrast.
   - [ ] **Subtraction**: for each label, arrow and frame, ask which takeaway part or question would fail without it. If none, delete it and give the space to the hero.
   - [ ] **Then the careful reviewer**: ask "but where does this come from, and how does it reach the output?" about the new part. Put back the one or two
         missing links in compact form (a source, a combining operator, what is hidden or sent, whose output it is). A picture that lands but skips a step costs trust.
   - [ ] **Hierarchy**: the proposed method's name is bold in the figure; stage titles (a)/(b)/(c) are scannable; one accent colour.
   - [ ] **Component shapes**: pretrained models, heads and feature vectors use their conventional shapes, not text boxes; input blocks show their content as a picture, not a sentence.
   - [ ] **Semantics**: every blueprint module and edge is present and correct; solid = forward, dashed = loss; badges and legend match what is drawn.
   - [ ] **Mechanism**: with the labels covered, the unfolded operation still shows what changes; the drawn output follows from the drawn input.
   - [ ] **Notation**: every symbol is defined in the caption or earlier text; each entity has one name across figure, caption and text; sub/superscripts match the body (italic vs upright).
4. **Reader check** (`reader-check.md`), once a round ends with 0 lint errors, with fresh subagents that did not draw the figure. A figure can pass every item above and still explain nothing.
   - *Source check* first: a checker compares arrows, operators, symbols and claims with the paper or code.
   - *Claim read* next: a reader who sees only the image, without caption and with the method's name hidden, writes what the paper claims. If it misses the takeaway, remove or enlarge things; do not add text.
   - *Cold read* last: a reader who sees only the printed-size image and the caption answers the blueprint questions. A wrong or guessed answer is a defect of the figure.
   The checks and the renders for their fixes do not count toward the three rounds. If you cannot start subagents, follow `reader-check.md` §5 and report the claim read and the cold read as not done.
5. Fix, then re-render. Stop when there are **0 errors**, every checklist item passes and the reader questions are answered from the picture, or a remaining warning is a deliberate choice you can justify (say which, and why). Lint warnings are hints, not verdicts: a warning you have inspected and judged fine needs no change.

After round 3, stop iterating even if minor issues remain, and list them in the report.

## Phase 4: Export

```bash
python3 "$SKILL_DIR/scripts/render_svg.py" <name>.svg --target <venue> --export
```

This produces `<name>.pdf` (vector, page size equals the printed width, so its text sizes are the real printed sizes), a high-res `<name>.png` (3 px/u, or `--dpi 300`), and PDF checks: single page, fonts embedded, only Type 1 / TrueType fonts (Type 3 is an error), no rasterised content, and the PDF matching the PNG. If the renderer would embed Type 3 fonts for the sans text (Chromium does this for CFF fonts such as Inter `.otf` or TeX Gyre `.otf`, and NeurIPS/ICML-style checkers reject them), that text is converted to vector outlines automatically (`--pdf-text auto|fonts|outline`; needs pdftocairo or PyMuPDF). To keep real fonts, pass TrueType versions of the figure fonts with `--font-dir` (svg-primitives.md §9). `$…$` math is stamped in afterwards from pdflatex output, so the PDF carries the real Type 1 math fonts (e.g. CMMI6 with CMMI5 scripts); the report lists the fonts and their printed sizes. It also removes the review images, so finish the reader check first or pass `--keep-review`. Then give the user:

- the files (`.svg` source, `.pdf` for LaTeX, `.png` for slides/preview, `.caption.tex` for the caption draft);
- a LaTeX snippet matching the target width, with the caption draft filled in:
  ```latex
  \begin{figure*}[t]   % use figure + \linewidth for single-column venues (NeurIPS/ICLR) or column-width figures
    \centering
    \includegraphics[width=\textwidth]{figures/<name>.pdf}
    \caption{<text of <name>.caption.tex>}\label{fig:overview}
  \end{figure*}
  ```
- a short report: the target and smallest printed font size (and the math base/script sizes, if any), critique rounds run and what changed, what the source check, the claim read and the cold read found (and who did them), and any accepted warnings.

## Quality bar (what "done" means)

- A reader who sees only the figure, without the caption, can say what changes and why it matters.
- A reader who has not seen the paper can say from the figure and its caption what goes in and out, what is new, and what the new part does.
- Readable at the printed width: text ≥ 6pt, at most 4 font sizes, line weights ≥ 0.5pt.
- Zero lint errors. No text overflow, overlaps, out-of-canvas elements, broken refs or emoji.
- Every arrow starts and ends on a border, never runs through a module or label, and follows rounded orthogonal routes.
- One style preset throughout, chosen before drawing.
- One clear focal point (the hero, which shows the contribution at work), consistent role colours, and a legend only for non-obvious encodings.
- Faithful to the paper: module names, symbols and tensor shapes match the text or code. Nothing is invented. Mark anything assumed. Results appear only from the user's files, with their setting.
- Math is typeset by LaTeX in the paper's math font and notation, with LaTeX script sizes (≥ 5pt printed).
- Deliverables are a single self-contained SVG, a vector PDF (Type 1/TrueType or outlined fonts, never Type 3), a PNG and a caption draft, all rendered locally with no cloud APIs.
