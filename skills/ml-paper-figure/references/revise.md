# Revising a finished figure

For requests such as "Section 3.2 changed, update Figure 1", "my co-author left these comments" or "make the gate bigger".
The goal: change what has to change, keep everything else where it is, and show the user both versions.

## Contents
1. Before editing
2. Find everything the change touches
3. Comments from co-authors
4. Edit
5. Check
6. Hand over

## 1. Before editing

**Pick the route.**

| What changes | Route |
|---|---|
| a name, symbol, label, colour or position | §4 directly |
| a step, its input or output, an arrow, a number, a condition | §2 to §6 |
| the contribution, the main path or the set of stages | back to Phase 1 with the same style. A patched layout for a different method misleads. Tell the user before starting. |

The figure on disk is the truth, including edits someone made by hand in Inkscape or Illustrator. Never rebuild it from the
blueprint or from an old generator script; if a script made it, change the script and the figure alike.

```bash
python3 "$SKILL_DIR/scripts/revise.py" start <name>.svg     # copies the figure, blueprint and caption to <name>.before/
```

If the arrows carry no `data-from`/`data-to` (or an `id`, for arrows that connect no modules), or there is no blueprint, first add the ids and tags (and a blueprint with `modules` and
`edges`) without any visible change, then run `start --force`. Without them nothing can tell which parts a change touches.

## 2. Find everything the change touches

```bash
python3 "$SKILL_DIR/scripts/revise.py" stale <name>.svg     # what changed in the source text since the figure was drawn
```

It needs the snapshot that Phase 4 keeps. Without one, use what the user says, the version control history, or ask which part changed.
Read the changed passage in full, then go through the blueprint from top to bottom and ask of **each** entry whether it still holds:

- **modules**: name, symbol, shape, role (did something frozen become trained?);
- **edges**: source, target, line style, label; does a removed step leave its neighbours unconnected?
- **questions** and **unfold**: does an expected answer change?
- **example**: if the data file changed, the lint reports the values that no longer match; if the item was replaced, every panel changes;
- **drawn values**: the output must still follow from the input. A new threshold, count or operator changes the bars, cells or
  kept items after it, in every row and panel that repeats them;
- **legend, notes, panel titles**, and every sentence of the **caption**, including symbols that no longer exist.

Write the result as a list before touching the SVG: element, now, becomes, source. An entry you are unsure about goes into the list
with the question. Ask the user only if the source does not settle it, and ask everything at once.

## 3. Comments from co-authors

Give each comment one row, and split a comment that asks for two things.

| Comment | Kind | Element | Action |
|---|---|---|---|
| "The router should also see the mask" | fact | edge mask → router | **conflicts**: Sec. 3.1 says the router sees only h. Your decision. |
| "Gate is too small" | look | gate | done: 80 → 104u wide |
| "Drop the legend" / "Explain the dashes" | contradict each other | legend | your decision; kept as it is |

- **Fact** (what is drawn is wrong or missing): check it against the source first. If the source agrees, do it. If it disagrees or says nothing, change
  nothing and put it to the user with the passage. Who wrote the comment does not matter.
- **Look** (size, colour, position, wording): do it if the style preset and the lint allow it; otherwise do the nearest thing they allow and say so.
- A comment that depends on a disputed one (fix the legend / drop the legend): do it on the version that stays for now, and say that it depends.
- **Contradicting** comments and requests that would hide or overstate something go to the user. Do the rest meanwhile.

## 4. Edit

Order: blueprint, SVG, caption. The lint then compares the drawing with the new plan.

- Keep the coordinates of everything that is not on the list. Do not tidy up, restyle or rename along the way; mention what you noticed.
- When something needs more room, take the first that works: the space freed by a removed part; slack inside the same card; moving the direct
  neighbours; a taller canvas. If more than a third of the modules would move, lay the card out again and say so.
- When something disappears, reconnect the path and close the gap if moving one or two neighbours does it. If the gap lies between rows or
  columns that line up, leave it, or offer the user a new layout; do not move the whole card for it.
- Keep the id of a module that changes its content or label. If it becomes a different thing, give it a new id in blueprint and SVG, and name both
  ids after `--expect`.
- A new part uses the primitives and the preset of the figure (`style.py show <style>`).

## 5. Check

```bash
python3 "$SKILL_DIR/scripts/render_svg.py" <name>.svg --target <venue>
python3 "$SKILL_DIR/scripts/revise.py" diff <name>.svg --expect gate topk "gate->dec"     # module ids, arrows, label texts from the list
```

`diff` lists every module, arrow, label and shape that differs from the copy, and writes `<name>.before-after.png`. An expected module covers its own arrows
and what lies in or next to it. For each line under `NOT EXPECTED`: undo it, or add it to the list with the reason. Also check the reverse, that
every row of the list shows up as a change. Then look at the image yourself.

- **Source check** (`reader-check.md` §2): on the changed rows and the arrows next to them.
- **Cold read** (`reader-check.md` §3): only if an answer in `questions` changed or the layout did. Otherwise say it was not repeated.
  Do it before the export, which deletes the preview image (or pass `--keep-review`).

## 6. Hand over

Export (Phase 4, without its `snapshot`: `done` renews it once the user accepts), then give the user:

- `<name>.before-after.png` and the list of changes, one line each with its source;
- open decisions, and the comment table with a one-line reply for each comment that can be pasted back;
- what was checked again and what was not.

When the user accepts, run `revise.py done <name>.svg`. It refreshes the source snapshot and removes `<name>.before/`. Until then the old version
stays there: to go back, copy the files over the new ones.
