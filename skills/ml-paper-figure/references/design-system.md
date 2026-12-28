# Design system: ML paper Figure 1

These are defaults, not laws. Start here, then deviate when the content calls for it, and note the reason in the
blueprint. The goal is the quiet, structured look of strong NeurIPS/CVPR overview figures: one focal point, a
legible flow, nothing decorative.

## Contents
1. Tone, takeaway and hero
2. Canvas & scale
3. Layout & containers
4. Colour palette
5. Typography
6. Shapes & ML conventions
7. Connectors
8. Badges, legend, annotations
9. Information density
10. Adapting the defaults
11. Anti-patterns
12. Caption

---

## 1. Tone, takeaway and hero

- **One focal point.** A reviewer should find "what is new" in about three seconds. The hero (§1.2) is the only strongly accented element; frozen and standard parts recede.
- **Flat vector.** No drop shadows, glows, bevels or decorative gradients. Use 3D only as a tensor metaphor (stacks, cuboids). No clip-art.
- **Pure white canvas (`#FFFFFF`)**, light neutral cards for grouping, pastel role fills, and dark role inks for lines, text accents and arrowheads.

### 1.1 Takeaway and opening

A mechanism drawing answers "how does it work?". A reviewer also asks "why bother?". Decide what sentence the figure must
leave behind, then the kind of figure, then the layout. Reaching for a left-to-right pipeline first is the usual mistake.

| The paper's claim is mainly | Opening | What it looks like |
|---|---|---|
| it differs from a usual way the source describes: simpler, cheaper, fixes a failure | `contrast` | the same input through both; the difference is visible **at the outcome**, not only in the middle |
| a new behaviour, dataset or benchmark | `worked-item` | one concrete item followed through the steps |
| a new operation whose working is the news | `mechanism` | the operation unfolded (§6.1), little else |
| a benefit the user can document | `mechanism+evidence` | the operation, plus one small panel from the user's data (§6.2) |
| a new capability | `teaser` | real inputs and outputs, large |

- **Contrast, then subtract.** Drop every step that is identical on both sides, or draw it once. If the contrast and the full
  process do not both fit, the process moves to Figure 2.
- Show what goes wrong in the usual way as the source states it: wasted work, a wrong answer, a missed target. Two neutral diagrams
  side by side are not a contrast.
- Subtraction has a floor. Keep the path from the input through the new part to the output unbroken, and show where every ingredient of the new part comes from,
  if only as a small label or operator. State a comparison the reader would otherwise have to count (`2 on average` on both sides).
- Never invent a usual way, a failure or a gain. Without a usual way in the source, use another opening.
- A toy example may show the outcome the source claims in words (the average ends nearer the target). Compute it from the method's own steps with
  ordinary values, do not search for values that make the gain look large, and let the caption say that the **outcome**, not only the data, is illustrative.
- Any opening may carry a small grey panel with the usual way when the source states one and the two share no input (a benchmark next to
  earlier benchmarks), and an evidence panel (§6.2).
- If the source names a closest earlier method and you draw a different one as the usual way, tell the user. That is a note for the user,
  not a verdict on novelty and not text for the figure.

### 1.2 Hero

The hero is the one drawn object that **is** the takeaway: the rows of cells where the cut falls at different places, the arrows that now reach the target,
the table cell that was edited. A card, a title or a box with a name cannot be the hero.

- It is the largest drawn object, clearly larger than the next one. No fixed share of the canvas: that depends on the paper.
- It alone carries the solid accent, `proposed.vivid` (or `proposed.ink` for lines). In a contrast, the same items may appear again at the outcome in the
  middle tone `proposed.glyph`, so the eye can follow them. The pale `proposed.fill` hardly differs from
  a card (contrast about 1.1:1), so use it only for areas around the hero.
- If the point is one small thing in a large field, the hero is the field with that thing in the accent, enlarged if needed (say so in the caption).
- Label it directly, so that the eye needs no legend.
- If the contribution is a whole process, the hero is the **item that travels through it**, repeated in the accent at each stage.
- Do not wrap the hero's arrows and labels in `data-lint="ignore"`: nothing would check them. Keep it for cells and pictures.
- Making the hero stand out means making other things smaller, greyer or absent, before making it louder.

## 2. Canvas & scale

Design at **2 user units (u) per printed point**: `viewBox` width = 2 × the figure's printed width in pt. Every size in
these references assumes this scale, so a 15u label prints at 7.5pt. `render_svg.py --target <venue>` reports the exact pt
value of every font size in the file.

| Venue (environment) | Printed width | pt | `viewBox` width | `--target` |
|---|---|---|---|---|
| NeurIPS / ICLR / COLM (`figure`, full text width) | 5.5 in | 396 | **800** | `neurips` / `iclr` |
| ICML (`figure*`) | 6.75 in | 486 | 970 | `icml` |
| ICML (`figure`, one column) | 3.25 in | 234 | 470 | `icml-col` |
| CVPR / ICCV / WACV (`figure*`) | 6.875 in | 495 | **1000** | `cvpr` |
| CVPR / ICCV (`figure`, one column) | 3.28 in | 236 | 470 | `cvpr-col` |
| ECCV / LNCS (`figure`) | 12.2 cm | 346 | 700 | `eccv` |
| ACL / EMNLP (`figure*`) | 16 cm | 454 | 900 | `acl` |
| ACL / EMNLP (`figure`, one column) | 7.7 cm | 218 | 440 | `acl-col` |
| AAAI (`figure*`) | 7 in | 504 | 1000 | `aaai` |

- **Height.** A full-width Figure 1 is usually 0.3–0.45 × its width (aspect 2.2:1 to 3.3:1). Keep it ≤ 0.5 × width so it does not eat the first page. Column-width figures run 0.6–1.0 × width.
- Set `width`/`height` on the root `<svg>` equal to the `viewBox` size.
- **Grid.** Put coordinates on a 4u grid (8u for major spacing). Use half units only for text baselines.
- Unknown venue: default to `neurips` (the narrowest common full width), which then holds up everywhere.

## 3. Layout & containers

**Reading order.** Pipelines read left → right (default). Use top → bottom for column figures and deep stacks. For more
than ~6 sequential steps use two rows (row 1 left→right, a down-turn, row 2 left→right) and avoid right→left backtracking.

**Stage cards** ((a), (b), (c)) group the 2–4 stages of the method:
- fill `#F7F8FA`, stroke `#E2E6EC` 1u, `rx` 10–12;
- title inside, top-left: `(a) Stage Name` in T1, x = card.x + 14, baseline = card.y + 25;
- the card holding the contribution may be wider (≈ 40–50 % of the canvas, more next to a small prior-work panel); keep context stages compact;
- skip cards entirely for a single-stage figure, where they add nothing.

**Spacing** (in u; the lint enforces the numbers marked ✓):

| Gap | Default | Notes |
|---|---|---|
| canvas margin | ≥ 12 | ✓ warns below 6 |
| card padding (sides, bottom) | 14–16 | title band ≈ 36 at the top |
| between cards | 14–20 | equal everywhere |
| between modules joined by an arrow | ≥ 28 | 2u start + ≥ 10u shaft + 8u head + 2u tip overshoot + slack |
| …if the arrow carries a label | ≥ 40 | label sits above the shaft |
| text padding inside a module | ≥ 8 horizontal, ≥ 5 vertical (`friendly`: 10 and 7) | ✓ warns below 3 |
| between separate text items | ≥ 2 | ✓ |

**Alignment.**
- The main data path (the *spine*) is one straight horizontal line wherever possible, at the same y across cards.
- Branches (heads, losses, conditioning) sit symmetrically above or below the spine.
- Siblings of the same type share width and height. Boxes in a row share their centre y; columns share their centre x.
- Near misses of 1–3u look careless at print scale, and the lint flags them.

## 4. Colour palette

Colours belong to **roles**; a **style preset** gives each role its values (`style.py list`, files in `assets/styles/`).
What a role, an arrow or a dashed line means is the same in every preset. The table shows `soft-pastel`, the default:
low-saturation pastels derived from the Okabe–Ito colour-blind-safe hues. For another preset take the values from
`style.py show <style>`, and read every hex code, radius and line weight in this file as the `soft-pastel` one.

| Preset | Look | Suits |
|---|---|---|
| `soft-pastel` | muted fills, thin outlines, rounded cards, orange accent | most papers |
| `textbook` | black, white and grey, fine lines, square corners, one blue accent | theory, optimization, algorithms; black-and-white print |
| `friendly` | strong navy outlines, bright flat fills, large corners | agents, LLMs, systems, demos |

When a whole panel is the contribution, give the card the `proposed.wash` fill with the `proposed` stroke, and keep the modules inside it white or grey.

Never mix two presets in one figure, and use one preset for all schematic figures of a paper. Each role has a **fill** (box interior),
a **stroke** (box outline) and an **ink** (text accents, icons, and the arrows allowed in §7).

| Role | Use for | Fill | Stroke | Ink |
|---|---|---|---|---|
| `card` | stage containers | `#F7F8FA` | `#E2E6EC` | `#1F2933` (title) |
| `data` | inputs, outputs, tensors, tokens, prompts | `#EEF1F5` | `#A3AEBD` | `#4B5768` |
| `frozen` | pretrained / fixed backbone, teacher | `#E4EEF8` | `#8DB0D6` | `#3A6A9E` |
| `proposed` | **your contribution** (accent; one per figure) | `#FDEBDC` | `#E79A5D` | `#B5602A` |
| `train` | trainable standard parts: heads, decoders, adapters | `#E3F2ED` | `#86C0AA` | `#3B806A` |
| `loss` | objectives, supervision, ground truth | `#F9E6EA` | `#D9909F` | `#A84B61` |
| `aux` | memory, retrieval, optional / inference-only paths | `#EEEAF6` | `#A99BCB` | `#6A5A9B` |
| `highlight` | callouts, zoom-in frames (sparingly) | `#FBF3D6` | `#DDBF5F` | `#8C6D12` |

Text colours: primary `#1F2933` (module names, titles), secondary `#4B5563` (sub-labels, legend), muted `#6B7280`
(tensor shapes, notes). Never use pure black.

Rules:
- **One accent.** The `proposed` colour (orange; blue in `textbook`) appears only on the contribution (and the trainable flame badge).
- **Arrow colour means the kind of flow, not the module it leaves.** All forward arrows use the `data` ink; only the arrows that the contribution adds may use the `proposed` ink (put "added by ours" in the legend if they mix with ordinary ones). Loss and supervision paths use the `loss` ink, conditioning the `aux` ink. Readers look for a meaning in every extra arrow colour, so do not add one per role.
- **One style, one meaning.** Within a figure, a dashed outline, a fade or a tint always says the same thing. Outlines and arrows are read separately, so a dashed ghost box and a dashed loss arrow do not clash. If dashed outlines mark removed items in one panel, do not use them for items that are merely left out of the loss in another.
- The proposed module also gets a thicker outline (1.6u vs 1.2u, times the preset's factor), so it stays the focal point in grayscale print.
- **Never encode meaning by colour alone.** Pair it with a label, line style (solid vs dashed), badge or shape. Blue vs orange is the primary contrast and is safe for all common colour-vision deficiencies. In `textbook` all roles but one are grey, so `frozen`, `train` and `loss` need a badge, a label or a line style every time.
- **Two levels of accent.** `proposed.fill` marks the area of the contribution; the solid `proposed.vivid` belongs to the hero alone. Text on `proposed.vivid`: `text.primary`, but white in `textbook`.
- Use at most 4–5 roles in one figure. Mini visualisations (thumbnails, heatmaps) may be slightly more saturated but stay soft.

## 5. Typography

Root font stack (system fonts, no web fonts): `font-family="Inter, 'Helvetica Neue', Helvetica, Arial, 'Liberation Sans', sans-serif"`.
Math is real LaTeX: write it between `$…$` in a `<text>` and the render script typesets it in the paper's math font
(Computer Modern unless the paper loads another math package) with the paper's macros (svg-primitives.md §2). If Inter
is missing the figure falls back to Helvetica/Arial, which run about 5 % narrower, so a layout planned with Inter
widths stays safe.

| Tier | Class | Size | Printed (2u/pt) | Weight | Colour | Use |
|---|---|---|---|---|---|---|
| T1 | `.t-stage` | 17u | 8.5pt | 600 | `#1F2933` | stage titles `(a) …` |
| T2 | `.t-mod` | 15u | 7.5pt | 600 | `#1F2933` | module names |
| T3 | `.t-sub`, `.t-dim` | 13u | 6.5pt | 400 | `#4B5563` / `#6B7280` | sub-labels, tensor shapes, edge labels, legend |
| floor | — | 12.5u | 6.2pt | 400 | `#6B7280` | tiny tags (`×N`) only |
| scripts | (LaTeX) | — | ≥ 5pt | — | as the line | sub/superscripts inside `$…$`: LaTeX's script size for the base (6pt → 5pt, 8pt → 6pt), never set by hand |

- At most 4 sizes per figure (3 is typical). Captions print at ~9pt, so figure text stays at or below that. On an 800u NeurIPS canvas 1u = 0.495pt, so 12u would print at 5.9pt; hence the 12.5u floor.
- **Module names** are nouns in Title Case, ≤ 2 lines, ~14 characters per line (`Vision Encoder`, `Cross-Attn`). Use exactly the paper's names.
- **Tensor shapes** take the form `(B, C, H, W)`, with comma + space; use `×` (U+00D7) for products such as `H/16×W/16`. Show them at stage boundaries and wherever the shape changes, not on every edge.
- **Symbols** follow the paper's notation exactly, as LaTeX in `$…$`: `$x$`, `$\hat{y}$`, `$\mathcal{L}_{\text{task}}$`, `$w_{ij}$`. Render with `--paper main.tex` so the paper's macros and math font are used. Math in a line counts toward the size of that line's tier, not as an extra tier.
- **Emphasis inside the figure.** Set the proposed method's name in bold (`class="t-mod t-ours"`, weight 700) where it
  names the method's box, panel or column, once per figure. This is a figure-only device that gives the eye its
  target; it does not change how the paper's text styles the name.
- **Notation contract with the paper.**
  - Every symbol in the figure is defined in the caption or in text before the figure.
  - One name per entity: a module is not "encoder" in the figure and "backbone" in the caption.
  - Same notation as the body, including upright vs italic subscripts (`\lambda_{\text{KL}}` vs `\lambda_{KL}`). Copy it from the
    paper instead of retyping it.
- **Glyph coverage.** A character the figure font lacks (Inter has no `∗` U+2217, `⊙` or `∇`) is drawn in a fallback
  font with a different design; the lint reports `glyph-fallback`. Write such symbols as `$…$` math, or give that
  `<tspan>` a font that has them.
- Line height is 1.25 × size. Avoid all-caps, underline and italics for emphasis.

## 6. Shapes & ML conventions

Readers of ML papers recognise components by shape before they read labels. Draw each **model component** with its
conventional shape: a pretrained model, a head or a feature vector shown as a plain text box reads as a placeholder,
and the lint flags it (`plain-component`). Keep plain rounded rectangles for generic operations that have no
convention (fusion, pooling, sampling), and use an operator symbol when the step is one. Beyond that, 1–3 metaphors
per figure is the sweet spot.

| Component | Conventional shape (template in svg-primitives.md) |
|---|---|
| generic operation (fusion, pooling, sampling) | rounded rect, `rx` 6–8 |
| pretrained / frozen large model (VLM, LLM, vision encoder) | layer stack: block of 3–5 slabs crossing the flow (§5.6), or an encoder trapezoid, + frozen badge |
| encoder (compresses) | trapezoid, wide side toward the input. If it keeps the number of tokens (ViT, BERT), a layer stack is more faithful |
| UNet | hourglass: two trapezoids meeting at a narrow waist; one glyph per drawn step when it runs repeatedly |
| weight matrix, low-rank factors | cell grids in true proportions; for a product, one factor on top, one at the left and the result in the corner between them |
| decoder / upsampler / generator | inverted trapezoid, wide side toward the output |
| small trainable head (linear, logistic, MLP, classifier, probe) | small trapezoid narrowing to its output, with its function inside: sigmoid glyph, `$\sigma$`, `$\mathrm{softmax}$` (§5.8) |
| feature / embedding vector | bar split into 6–8 cells, optionally shaded like values (§5.7) |
| input views / augmentations | 2×2 grid of small thumbnails showing each transform (flip, colour, mask); 1–2 word label |
| feature map / latent tensor | isometric cuboid, or a 3-card stack |
| multi-head, ensemble, ×N layers | 3-card stack + `×N` tag |
| token sequence / embeddings | row of small rounded squares |
| image in / out, ViT patchify | image thumbnail / thumbnail + patch grid |
| noise, sampling ε, diffusion step | Gaussian noise patch |
| attention / affinity / similarity | attention-matrix thumbnail |
| uncertainty, saliency, confidence map | heatmap thumbnail; distribution → bell glyph |
| segmentation / dense prediction | segmentation-map thumbnail |
| add / multiply / element-wise product / concatenate | vector operator circles ⊕ ⊗ ⊙ ∥, matching the paper's symbol (never Unicode glyphs) |
| loss / objective | pill (`rx` = h/2) in the `loss` palette, label `ℒ_name` |
| data table, chart or document as an item | small real example: 2–4 rows, 3 bars or a few lines, with the relevant cell or line highlighted |
| prompt, document, tool, user | chat bubble, page with a folded corner, terminal or magnifier, person outline (svg-primitives.md §5.10) |
| document index, dataset, memory bank | stack of thin rows, retrieved ones filled and the rest ghosted (§6.1); feed the query into it, not out of it |
| human annotator, user | simple head-and-shoulders glyph in `data` ink |
| check outcome | vector tick in `train` ink, cross in `loss` ink, always with the value or word next to it |
| text prompt | `data` chip with the prompt in quotes |

### 6.1 Show what the operation does

A named box tells its name only to readers who already know the method. Unfold **one** operation, the one the
contribution rests on, and let the reader follow a few values through it. Choose the treatment by the **kind** of
operation, not by the topic of the paper (templates in svg-primitives.md §5.9):

| Kind | Occurs in, for example | Draw |
|---|---|---|
| select / route / filter | top-k routing, retrieval, pruning, data filtering | all candidates; the chosen ones in the role colour, the others kept as dashed ghosts |
| weight / gate / mask | attention, confidence weighting, loss masking | the same cells before and after, with the weight as shade; what is suppressed fades |
| merge / split / reshape | patch merging, token fusion, chunking | the same pieces in the same colours on both sides; length stands for size |
| combine / correct | residual or guidance terms, control variates, momentum, steering vectors | the terms as small arrows or bars with `+`, `−`, `=` between them; the result drawn with its uncorrected version ghosted |
| match / contrast | assignment, contrastive loss, alignment | the pairs, matched ones highlighted; or the points before and after the objective |
| iterate / refine | denoising, decoding, agent loops, self-training | the first, a middle and the last state, plus the loop arrow with its stop condition |

If the contribution is a dataset, benchmark or protocol, unfold **one item**: carry a single concrete example through
the construction or scoring steps, and show one case that passes and one that fails.

A method often combines two kinds. Unfold the one that answers the paper-specific question (reader-check.md §1) and
reduce the other to a label, an operator or a plain loop arrow.

- Keep identity: a value that survives the operation has the same colour, position or letter on both sides.
- Be consistent: compute the drawn output from the drawn inputs (`svg_geom.py grid … --values`). A random grid after an
  operator teaches the wrong thing.
- A drawn prediction must be possible from the drawn input: do not let a model restore something it never saw.
- When a panel zooms into one item of the panel before it, title it as an inside view ("Inside one task"), so the arrow does not read as the next step.
- 3–6 values are enough. Do not print numbers that could pass for results; the small data of one example item is fine.
  If shades, counts or items are made up, the caption says "illustrative".
- In an unfolded selection the chosen candidates may take the `proposed` accent even when the candidates themselves are
  standard modules, because the choice is the contribution.
- **Ghost** = present but not used: white fill, dashed `3 2.5` outline in the `ghost` stroke (`#A8B1BF`), muted label. Do not delete the
  unused candidates, because without them there is no visible choice.
- Unfold only what the paper describes. Everything else stays a compact shape, so the figure keeps one focal point.

### 6.2 Real material and the evidence panel

Real examples persuade more than invented ones. Order of preference: an item, output or image from the user or the source; then a shortened version of
it, marked as shortened; then an invented one, which the caption calls illustrative.

**Evidence panel** (optional, at most one, at most a third of the width unless the output itself is the contribution):
- Only from a file the user supplied or a table in the source. No material, no panel, and never a placeholder.
- Compute the marks from the file with a few lines of code. Do not type numbers in from memory.
- One comparison, at most 5 values, with unit and baseline named. Bars start at zero. Show the spread if the file has it.
- The caption gives dataset, setting and source, and how an example was chosen (`first test item`, `selected by us`).
- Do not pick the one setting that wins if the others lose; ask the user which one the paper leads with, or, if
  nobody can answer, take the one in the abstract. If the source contradicts itself, use neither wording as a claim ("best"), state the setting, and report it.
- **Real images** (photos, model outputs, screenshots) go in as `<image>` with a `data:` URI, `data-real="<where it comes from>"` and at least 200 dpi
  at printed size. Crop to what matters. Without `data-real` the lint treats an image as a pasted raster.

## 7. Connectors

- **Routing.** Rounded orthogonal paths with corner radius 6–8u. Prefer straight segments. Use diagonals only inside a tight fan-in/fan-out cluster.
- **Ports.** Attach at side midpoints. Several edges on one side spread evenly (⅓, ⅔). Leave the source and enter the target perpendicular to the border.
- **Arrowheads.** One per edge, at the target, using the standard markers (tip overshoots the path end by 2u). The last straight run before a head is ≥ 12u.

| Flow | Style | Width | Colour |
|---|---|---|---|
| forward data | solid + arrowhead | 1.6u, times the preset's arrow factor | `data` ink (`proposed` ink for what the contribution adds) |
| loss / supervision | dashed `5 3.5` + arrowhead | 1.4u | `loss` ink |
| gradient / feedback (optional) | dotted `2 2.5` + arrowhead | 1.2u | `loss` ink |
| skip / residual | solid, routed above the spine | 1.2u | `data` ink |
| comparison, equality check | solid line without arrowheads, `=` or `≠` operator circle in the middle | 1.2u | `data` ink |
| conditioning / auxiliary / inference-only | dashed `5 3.5` | 1.4u | `aux` ink |

- **Crossings.** Avoid them by reordering modules first. If one is unavoidable, cross at 90°, away from corners. Never let two edges share a segment unless it is a deliberate fan-out from one port.
- **Edge labels.** T3, centred 6u above a horizontal segment or 6u right of a vertical one. A label never sits on the line, except with a white halo marked `class="on-edge"`.
- **Decisions.** Leave the decision from separate ports, one per outcome, and label each branch with its condition (`below threshold`, `mismatch`). Never let a branch start without a condition.
- **Control loops** (agents, decoding, self-training). One return arrow below the main flow, labelled with what repeats and when it stops (`next step, until solved`). Put the loop in its own container; a result that accumulates over the loop leaves the container, not the last step inside it. If you unroll the loop instead (step 1, 2, 3 side by side), the last output of each step feeds the next one, and no return arrow is drawn.
- **Feedback paths** (loss → earlier module) run outside the main flow, through the gap below the cards.

## 8. Badges, legend, annotations

- **Frozen / trainable badges.** A vector icon in a white circle (r = 7.5u) straddling the top-right corner of the module (centre = corner + (−2, +2)). Add them only when the frozen vs trained split matters to the story, and then badge every relevant module, not some. Leave them out when everything is trained or nothing is; this overrides the badge in the §6 table.
- **Legend.** Include it only for encodings a reader cannot guess: line styles, badges, the accent swatch. Put it in one row along the bottom (or in a genuinely empty corner) in T3 text, with ≥ 20u between items. Order: line styles, badges, swatches.
- **Callouts / zoom-ins.** `highlight` palette, 1u dashed frame, and a thin connector to the enlarged panel.
- **Step numbers.** Small circles (`r` 11.5–12) with T3 digits. Do not use Unicode enclosed numerals (①), which depend on the font.

## 9. Information density

- Most one-idea figures need 5–8 objects and about 20 labels. The ceiling for a full-width Figure 1 is ~12 modules, ~15 edges and ~40 text items; it is not a target. Anything beyond belongs in a later figure or an inset. A greyed prior-work panel and the cells of one example table do not count.
- **Labels are names, not sentences**: ≤ 3 words and ≤ 2 lines per box. The lint warns when one box holds more than 8
  words or 3 lines (`verbose-label`).
- **Show, don't describe.** Input and preprocessing blocks are where sentences creep in ("resize to 224×224, normalise
  and split into 16×16 patches"). Draw the result instead (patch grid, views grid) with a 1–2 word label, and put the
  description in the caption.
- Every symbol and shape must come from the paper or code. If you had to assume something, say so in the report.

## 10. Adapting the defaults

- **Prior work vs ours:** same items, same order and same scale in both panels (if both show the same picture, the prior one may be reduced as a whole); grey out the prior method and put the accent only on what changed. The prior panel may drop every step that is not part of the contrast, so it is usually the smaller one (20–35 % of the canvas).
- **Problem → method → effect:** when the point is what the method fixes, show the problem in (a), the mechanism in (b) and the same picture as (a) with the fix in (c). Panels (a) and (c) share scale and layout, and the caption says if the improvement drawn in (c) is illustrative.
- **Several parties** (server and clients, agents, teacher and student sites): one container per party, a card stack for many identical ones. Draw what each party keeps inside its container and label every crossing arrow with what is sent. A cycle between two rows is fine: one direction on the left, the other on the right.
- **Training vs inference:** separate panels (a)/(b), or a dashed `aux` region labelled "training only".
- **Column-width figure:** top → bottom flow, viewBox ≈ 470 wide, and fewer elements rather than smaller text.
- **Existing house style:** if the user shares earlier figures or a palette, match them and keep the role semantics.
- **Very dense method:** show the overview in Figure 1 and move the internals of the proposed module to a zoom-in panel or Figure 2.

## 11. Anti-patterns

- Rainbow or saturated palettes; gradients, glows, drop shadows (filters also rasterise in PDFs).
- Labels touching box borders; more than 4 font sizes; text smaller than 6pt printed.
- Arrows through modules, diagonal spaghetti, arrowheads floating short of or piercing their target.
- Emoji or Unicode pictographs as icons, which render as bitmaps or tofu in camera-ready PDFs.
- Sentences inside the figure; every module a different colour; boxes misaligned by 1–3u.
- Cards and (a)/(b)/(c) titles around parts that are not separate stages, parties or alternatives.
- The contribution as a named box between two arrows, with nothing that shows what it does.
- Model components as text boxes: an "LLM" or "Linear Head" rectangle instead of a layer stack or a small head shape.
- Raster screenshots pasted into a vector schematic. Use vector thumbnails, or real crops as §6.2 describes.

## 12. Caption

The figure shows the mechanism; the caption says how to read it. Draft `<name>.caption.tex` (the text that goes inside
`\caption{}`) while drawing. Most captions need 40–100 words, up to about 170 when the drawing uses words for symbols because LaTeX is missing. Order:

1. **Claim.** One bold sentence with the point of the figure, not its topic: "**X does A by B**", not "Overview of X".
2. **Walk-through.** The main path in reading order, using the panel letters and the exact names drawn in the figure.
   Spend most of the words on the new part.
3. **Encodings and symbols.** Every symbol that the text before the figure does not define, and only those line styles
   and colours that the legend leaves out. Say when shades, items or numbers are illustrative.

Write in the paper's own terms and notation. Claim nothing the paper does not claim, and leave results out unless the
figure has an evidence panel or the user asks for them. The lint reports `caption-symbol` and `caption-panel` for symbols and panels that the caption never
mentions, and `caption-empty` for a placeholder.
