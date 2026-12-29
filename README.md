# ml-paper-figure

An agent skill that draws **Figure 1** for ML papers (framework overviews, model architectures, method pipelines) as a
self-contained SVG, a vector PDF for LaTeX, and a high-res PNG. Instead of writing SVG in one shot, the agent plans a
blueprint, drafts, then renders and critiques its own output (up to three rounds) with an offline lint script. A fresh
reader who has not seen the paper then has to explain the method from the figure and its caption before it is exported.

![MAE redrawn by the skill: 75% of the patches are removed, the encoder sees the rest, mask tokens fill the gaps before a small decoder, and only the encoder is kept](examples/mae/figure1.png)

<sub>[Masked Autoencoders](https://arxiv.org/abs/2111.06377) (He et al., 2021), redrawn by the skill from the paper's text.
This is not the authors' figure. [More examples](#examples) below.</sub>

## Install

```bash
npx skills add JihuLee/ml-paper-figure -g
```

The [skills CLI](https://github.com/vercel-labs/skills) (Node.js 22.20+) detects your coding agents and links the
skill into each one, e.g. `~/.claude/skills/ml-paper-figure` for Claude Code. Add `-a claude-code` to target one
agent, or drop `-g` to install into the current project only.

| Task | Command |
|---|---|
| Update | `npx skills update -g` |
| List | `npx skills ls -g` |
| Remove | `npx skills remove --global ml-paper-figure` |

Without Node.js, copy `skills/ml-paper-figure/` into your agent's skills folder.

Then check which renderers the skill can use:

```bash
python3 ~/.claude/skills/ml-paper-figure/scripts/render_svg.py --list-backends
```

## Usage

Ask your agent for a figure in plain language. Paste or point to Methods text, LaTeX, Markdown or PyTorch code:

> Make Figure 1 for our NeurIPS paper from Section 3. The ViT encoder is frozen; our contribution is the gating module.

Before drawing, the agent asks once which style you want, with a recommendation, and adds the venue or what is new only if
the paper does not say. Name a style in your request to skip the question. The agent then writes `figure1.blueprint.md`, `figure1.svg`, `figure1.caption.tex`, then `figure1.pdf` and `figure1.png`,
and reports the smallest printed font size, what the readers found, and any accepted warnings.

For a dataset, benchmark, agent or language-model paper, one real item often explains more than placeholder shapes:

> Use record `sample_017` of `data/tasks.jsonl` as the running example.

The item is followed through the figure, and every text, tick and bar drawn from it is compared with the file.

To change a finished figure, say what changed or paste your co-authors' comments:

> Section 3.2 changed: the gate now keeps the top 5 passages. Update Figure 1.

The agent edits only the parts the change touches, updates the caption and blueprint with them, and shows the old and new version with every
change outlined. A comment that contradicts the paper is not applied; it comes back to you as a decision.

## Design philosophy

**A reader who has not seen the paper should be able to say, from the figure and its caption, what is new and how it works.**

| Principle | Why |
|---|---|
| One focal point: the accent color marks only the contribution | A reviewer looks for what is new first |
| Draw what the method does, not a box with its name | "Gating Module" does not tell what happens to the input |
| One mark, one meaning | Readers look for a meaning in every color and dashed line |
| Never color alone: the new part is also darker and heavier, bypass lines are thinner | Black-and-white print and color vision deficiency; the default palette starts from the Okabe–Ito hues |
| Sizes are set in printed points | Text that looks large on screen can print below 6pt |
| Whoever draws the figure does not grade it | Knowing the paper fills every gap, so a fresh reader checks it |

The meaning of colors and arrows is fixed; only the look changes with the style. The three looks match what
[PaperBanana](https://arxiv.org/abs/2601.23265) reports for NeurIPS 2025 figures: soft pastels overall, near-grayscale
with one accent for theory papers, and a friendly, narrative look for agent papers.

These are defaults, not laws. Exact colors, spacing and type sizes follow common practice and judgment, and the readers so far were
AI agents, not people.

## Styles

A style preset sets colors, outlines, corners and padding. What the parts mean stays the same in every preset: one accent for the
contribution, one arrow style per kind of flow, the same minimum text size and the same reader checks.

| Preset | Look | Suits |
|---|---|---|
| `soft-pastel` (default) | muted fills, thin outlines, orange accent | most papers |
| `textbook` | black, white and grey with one blue accent | theory, optimization, algorithms; black-and-white print |
| `friendly` | strong outlines, bright flat fills, large corners | agents, LLMs, systems, demos |

![The SWE-bench figure in the three presets: soft-pastel, textbook and friendly](skills/ml-paper-figure/assets/styles/preview.png)

To use your own colors, copy a file from [`assets/styles/`](skills/ml-paper-figure/assets/styles), change the values and give the
agent its path.

## Examples

Six well-known papers, so you can judge the figures against what you already know. Agents following this skill drew them from
the text of each paper, without opening the papers' own figures. Each was then compared with the source and shown to a
reader who had only the image and the caption, and corrected. They are new illustrations, not the authors' figures. Each folder
holds the blueprint, SVG, PDF, PNG and caption draft.

The figure shows what the method **does** to its input, so each paper gets a different kind of picture:

| Paper | What the figure unfolds | Style | Files |
|---|---|---|---|
| [MAE](https://arxiv.org/abs/2111.06377) (He et al., 2021), shown above | **Select**: which patches are dropped, what the encoder sees, where mask tokens come in | `soft-pastel` | [mae](examples/mae) |
| [LoRA](https://arxiv.org/abs/2106.09685) (Hu et al., 2021) | **Combine**: two thin matrices make a full-size update that is added to a frozen weight | `soft-pastel` | [lora](examples/lora) |
| [Latent Diffusion](https://arxiv.org/abs/2112.10752) (Rombach et al., 2022) | **Iterate**: a small latent is denoised over many steps, then decoded once | `soft-pastel` | [latent-diffusion](examples/latent-diffusion) |
| [SWE-bench](https://arxiv.org/abs/2310.06770) (Jimenez et al., 2024) | **One item**: a pull request becomes a task, and two patches are scored | `soft-pastel` | [swe-bench](examples/swe-bench) |
| [ReAct](https://arxiv.org/abs/2210.03629) (Yao et al., 2023) | **Iterate**: one question followed through thought, action and observation until the answer | `friendly` | [react](examples/react) |
| [SAM](https://arxiv.org/abs/2010.01412) (Foret et al., 2021) | **Move in space**: climb to the edge of a neighborhood, take the gradient there, step from the start | `textbook` | [sam](examples/sam) |

**LoRA.** The output of the merged weight in (b) is computed from the drawn cells and equals the output in (a).

![LoRA redrawn by the skill: a frozen weight plus the product of two thin trained matrices, merged into one weight for deployment](examples/lora/figure1.png)

**Latent Diffusion.** The states in (c) are mixed from one clean latent and one noise pattern.

![Latent Diffusion redrawn by the skill: train an autoencoder, train a UNet on noisy latents, then sample by removing predicted noise in latent space and decoding once](examples/latent-diffusion/figure1.png)

**SWE-bench.** A benchmark has no model architecture to draw, so the figure follows one item through building and scoring.

![SWE-bench redrawn by the skill: pull requests are filtered, one task instance is opened up, and two model patches are scored by its tests](examples/swe-bench/figure1.png)

**ReAct.** For these last two, the agent got only the paper and "Make Figure 1 for this paper". It proposed the style itself.

![ReAct redrawn by the skill in the friendly style: thoughts and actions alternate inside a frozen language model, and observations from the environment feed the next thought](examples/react/figure1.png)

**SAM** (Sharpness-Aware Minimization). Curves, contours and arrows are computed from two toy loss functions ([script](examples/sam/figure1_build.py)).

![SAM redrawn by the skill in the textbook style: the SAM loss is the worst loss nearby, and one update climbs, takes the gradient there and steps from the original weights](examples/sam/figure1.png)

**More:** [five made-up papers](examples/fictional) that were used to test the skill, each with its input text: mixture of experts,
retrieval, a benchmark, federated learning, and an uncertainty module with every critique round.

The six figures above were drawn without LaTeX installed, so labels are words and the captions map them to the papers' symbols. With
LaTeX, the skill typesets the symbols in the figure ([example](skills/ml-paper-figure/assets/example-figure1.png)).

## How it works

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/architecture-dark.png">
  <img alt="Architecture: the agent follows SKILL.md, uses svg_geom.py and render_svg.py, renders with local tools, and loops review images back" src="docs/architecture.png">
</picture>

1. **Plan.** Extract stages, modules, tensor shapes and flows, and settle the style. Write down the questions a reader should be able to
   answer from the figure (what goes in and out, what is new, what the new part does, and one question from the paper's
   own claim), and pick the one operation to unfold instead of naming it in a box. Fix the canvas (2 SVG units = 1 printed pt for the
   target venue) and every module's box before drawing.
2. **Draft.** Write one self-contained SVG from tested primitives: one arrow style per kind of flow, vector frozen/trainable
   badges, trapezoids, stacks and mini visualizations. `svg_geom.py` computes the exact paths. Math is written as
   LaTeX between `$…$` (`weights $w_{ij}$`) and typeset by LaTeX in the paper's math font and macros.
3. **Render & critique.** `render_svg.py` lints the geometry (overflowing text, arrows through boxes, floating
   arrowheads, near-misalignment, font size in printed pt, text contrast, arrow colors, math script sizes, arrows that are missing or reversed compared with the plan) and writes a debug overlay and a
   printed-size preview for the agent to inspect. At most three rounds.
   Then two independent readers check the content: a *source check* compares arrows, operators and symbols with the
   paper or code, and a *cold read* answers the planned questions from the printed-size image and the caption alone.
   They run as subagents, so they add time and tokens to each figure. Without subagents the agent does the source check
   itself and hands you the cold-read prompt.
4. **Export.** Vector PDF sized to the venue's printed width, high-res PNG, caption draft, and PDF checks (single page, no
   rasterization, Type 1/TrueType fonts only). Math keeps its real Type 1 fonts (e.g. CMMI6 with CMMI5 scripts).

## Layout

```
skills/ml-paper-figure/
├── SKILL.md                     # trigger + 4-phase protocol + quality bar
├── references/
│   ├── design-system.md         # venue sizes, spacing, palette roles, type tiers, metaphors, connectors, caption
│   ├── real-example.md          # one real data item through the figure: choosing, tagging, shortening
│   ├── revise.md                # changing a finished figure, co-author comments
│   ├── reader-check.md          # reader questions, cold read, source check
│   └── svg-primitives.md        # copy-paste <defs>, text and path formulas, ML shape templates
├── scripts/
│   ├── render_svg.py            # lint, render (PNG/PDF), review images, PDF checks
│   ├── tex_math.py              # $…$ math: paper preamble/macros, latex -> dvisvgm, pdflatex snippets for the PDF
│   ├── revise.py                # what changed in the source and in the drawing since the last version
│   ├── caption_check.py         # symbols and panels drawn in the figure but missing from the caption
│   ├── example_check.py         # drawn texts, ticks and bars that differ from the real example they come from
│   ├── blueprint_check.py       # arrows and modules planned in the blueprint but missing or reversed in the drawing
│   ├── style.py                 # style presets: list, show, restyle a finished figure
│   └── svg_geom.py              # exact coordinates for paths, shapes, grids, labels
└── assets/                      # primitives gallery, complete example figure, styles/ (one JSON file per preset)
examples/                        # six redrawn papers, plus fictional/: five made-up papers used as tests
docs/                            # diagram above (HTML source + PNGs)
```

## Requirements

- Python 3.8+ and one SVG renderer. The script auto-detects them in this order: Chromium via
  [Playwright](https://playwright.dev/python/) (recommended; needed for exact geometry lint), `rsvg-convert`, Inkscape,
  cairosvg, resvg (PNG only).
- For `$…$` math: a TeX distribution with `latex`, `pdflatex`, `dvisvgm` and `kpsewhich` (TeX Live, MiKTeX or
  TinyTeX; `dvisvgm` is a separate package in TinyTeX), and PyMuPDF (`pip install pymupdf`) to embed the real math
  fonts in the PDF. Without PyMuPDF the math in the PDF stays as glyph outlines; without TeX the lint reports the math
  as untypeset. Nothing is installed automatically.
- Optional: poppler-utils (PDF checks and Type 3 → outline conversion) and Pillow (PNG/PDF comparison).
- Node.js 22.20+ for `npx skills` only.

When a missing tool keeps a check from running, the result is `PARTIAL` with a list of the skipped checks, not `PASS`.

Everything runs locally; no cloud APIs.

## Standalone scripts

Run from the skill folder (`~/.claude/skills/ml-paper-figure` after install):

```bash
python3 scripts/render_svg.py fig.svg --target neurips            # review: PNG + debug + preview + lint report
python3 scripts/render_svg.py fig.svg --target cvpr --export      # final: vector PDF + high-res PNG + PDF checks
python3 scripts/render_svg.py fig.svg --target cvpr-col --paper ../paper/main.tex   # $…$ math in the paper's setup
python3 scripts/render_svg.py fig.svg --export --font-dir ~/fonts/ttf               # keep real fonts: TrueType copies of .otf fonts
python3 scripts/tex_math.py --paper ../paper/main.tex --show       # the math preamble and macros taken from the paper
python3 scripts/caption_check.py fig.svg fig.caption.tex            # symbols and panels the caption never mentions
python3 scripts/blueprint_check.py fig.svg fig.blueprint.md         # arrows and modules planned but not drawn, or reversed
python3 scripts/revise.py stale fig.svg                             # what changed in the paper since the figure was drawn
python3 scripts/revise.py diff fig.svg --expect gate                # after an edit: did anything else change? + before/after image
python3 scripts/style.py apply fig.svg --style textbook -o fig-textbook.svg         # the same figure in another style
python3 scripts/svg_geom.py elbow 382,140 412,100 --mode hvh --mid 390 --arrow --marker ah-proposed
```

`--target` accepts `neurips`, `iclr`, `icml`, `icml-col`, `cvpr`, `cvpr-col`, `eccv`, `acl`, `acl-col`, `aaai`,
`aaai-col`, or a length such as `5.5in`.

## Status

Run the regression tests with `python3 -m unittest discover -s tests` (the LaTeX ones are skipped without TeX).

Tested: the Chromium path (Node and Python Playwright) for exact lint, rendering, debug overlays and vector PDF;
approximate lint without a browser (`--no-browser`); Type 3 outlining with pdftocairo; `--font-dir` (TrueType fonts
replace CFF fonts of the same family); the `glyph-fallback`, `verbose-label` and `plain-component` lints; `$…$` math
with TinyTeX (latex, pdflatex, dvisvgm 3.6) and PyMuPDF; the three style presets (each rendered from the
primitives gallery, the template and one example, and `textbook` and `friendly` also used for a figure drawn from scratch); install and update with `npx skills`. Implemented but not yet
tested: the rsvg-convert, Inkscape, cairosvg and resvg backends, the PyMuPDF fallback that builds the SVG glyphs
without dvisvgm, and the PyMuPDF outliner used when pdftocairo is missing.

## License

[MIT](LICENSE) © 2026 Jihu Lee

<sub>Architecture diagram made with stack-diagram (source: <a href="docs/architecture.html">docs/architecture.html</a>).
Icons: devicon and Lucide.</sub>
