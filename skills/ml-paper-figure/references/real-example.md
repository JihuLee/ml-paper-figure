# One real example through the figure

A real item ("this question, this draft, this answer") explains a dataset, benchmark, agent or language-model method faster than
placeholder shapes, and reviewers can look it up. Use it when the unfolded operation (design-system.md §6.1) works on something a
reader can recognise. Skip it for methods whose data means nothing by itself (weights, gradients, embeddings) and for theory: made-up values are fine there.

## 1. Get the item

- The user names one ("use `sample_017.json`"), or the paper has a worked example (a table, an appendix case, a repository sample).
  Look there and offer what you find in the one question round of Phase 1. No item: draw invented content and say "illustrative" in the caption, as before.
- **Never complete a record from your own knowledge**, and never write a model output that no file contains. A missing part is asked for, left out, or marked `illustrative`.
- **Permission.** The figure is published. Before drawing an item that is not already public (user data, internal logs, unreleased or held-out test items, anything
  with names, addresses or keys), ask. A user who names the record has allowed its use, but not the personal details in it (names, contact data, order numbers):
  cut those with `…`, say so in the caption, and ask the user to confirm what remains. If nobody chose the item and nobody can answer, use invented content and say so.
  The lint finds e-mail addresses, keys and home folders, not names, so read the record yourself.
- **Choice.** Prefer an item that is short, needs no domain knowledge, and shows the contribution doing its work. If the paper has both, show one case that passes and
  one that fails. Tell the user when the item was picked because it works well, and do not present it as typical.

```bash
python3 "$SKILL_DIR/scripts/example_check.py" show data/tasks.jsonl --record id=sample_017     # fields, paths, lengths
```

## 2. Plan it

```yaml
example:                      # paths are relative to the blueprint
  - {id: task, file: ../data/tasks.jsonl, record: "id=sample_017", name: "sample_017"}   # name = what the caption calls it
  - {id: out, file: ../runs/ours.jsonl, record: "id=sample_017"}
```

A small table is one entry with `record: all`; its cells are `data-src="table:[0].city"`.
Choose the 3–6 fields that the reader questions need. The same item appears in every panel: input, what the new part does to it, result.
If the input, the intermediate state and the output come from different runs, that is not one example; find a run that has all of them.
Work the item through by hand once: if the recorded answer does not follow from the input, tell the user and pick another item.

## 3. Draw it

Say on each element where its content comes from:

| Drawn | Attributes |
|---|---|
| text from a field | `data-src="task:question"` on the `<text>`, or on a `<tspan>` when only a part is data, also for a number or word added in front (`score <tspan data-src="out:score">0.73</tspan>`) |
| a text over several lines | the same `data-src` on every line |
| a tick, cross, colour or reworded value | `data-src="out:tests[2].passed" data-value="true"` |
| bars | `data-src="out:probs[0]" data-length="height"` on each `<rect>`; all bars of a series share one scale. A bar alone: add `data-unit="270"`, its length for the value 1 |
| an index counted from 1 | `data-src="out:groups[0][1]" data-base="1"` when the file counts from 0 |
| something that follows from the values | `data-src="computed: tokens of out:draft with out:probs below 0.5"` |
| invented | `data-src="illustrative"` |
| code, logs, the paper's text | `data-src="task:text"` (the file is searched as a whole) |

Put the drawn item, not the whole card, in `<g data-example="task">`; then the lint also reports texts there that have no source. A heading inside it gets `data-src="label"`.

- **Shorten visibly.** Cut at a word and write `…`. Never drop a "not", a condition or a unit, and never reword inside quotation marks.
- 2–4 short lines per text. A text at the smallest size is still ≥ 6pt in print; if the item does not fit, pick a shorter item before you shrink it.
- Round numbers as the paper does. Lay out from the data: compute bar lengths and which candidates are chosen.
- The item supports the mechanism. Accent only what the contribution changes in it.

## 4. Check it

`render_svg.py` compares every `data-src` with the files:

| Code | Meaning |
|---|---|
| `example-mismatch` | the drawn text or value is not what the file says |
| `example-source` | wrong entry, path or attribute |
| `example-scale` | a bar is not proportional to its value |
| `example-unused` | an example is planned and not drawn |
| `example-cut` | words are left out without `…` |
| `example-untraced` | a text in the example has no source |
| `example-private` | looks like an address, key or home folder |
| `example-caption` | the caption does not name the item, or does not say that some of it is illustrative |

Fix the drawing, not the attribute. The lint cannot judge `computed:` entries: it prints them, and the source check (`reader-check.md` §2) goes through them with the
files at hand. Nor can it see whether a cut changed the meaning, so read each `…` against the full text.

**Caption**: name the item and its origin ("The example is `sample_017` of our test set"), say what is shortened or illustrative, and how it was chosen if that matters.
