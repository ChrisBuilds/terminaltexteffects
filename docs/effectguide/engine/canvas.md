# Canvas and coordinates

A **canvas** is a grid of cells where characters move. Its size determines how much input
fits. The terminal window determines how much of that canvas you can see.

## Coordinates

A position is a [`Coord`](../../engine/utils/geometry.md) with a `column` and a `row`:

```python
from terminaltexteffects import Coord

home = Coord(column=10, row=3)
column, row = home  # A Coord unpacks to (column, row).
```

Coordinates start at 1, and the origin is the **bottom left** cell:

- `column` increases to the right.
- `row` increases **upward**. Row 1 is the bottom of the canvas. It can be empty when text sits higher up.

Upward rows are the opposite of how a terminal numbers lines, so check this first when characters end up upside
down. `Coord` is immutable and hashable, so you can use it as a dictionary key.

## Canvas and text bounds

The [`Canvas`](../../engine/terminal/canvas.md), available as `self.terminal.canvas`, has two sets of bounds:

| | Canvas | Text |
| --- | --- | --- |
| Edges | `left`, `right`, `bottom`, `top` | `text_left`, `text_right`, `text_bottom`, `text_top` |
| Size | `width`, `height` | `text_width`, `text_height` |
| Center | `center`, `center_column`, `center_row` | `text_center`, `text_center_column`, `text_center_row` |

All edges are inclusive. `left` and `bottom` are always 1. When a dimension is even, the center is the lower of the two
middle cells.

Use canvas bounds for a launch point such as the left edge. Use text bounds for a gradient
across the letters. These bounds enclose the input characters that fit after placement, including
any gaps between them.

## Choose a canvas size

Set `--canvas-width` and `--canvas-height` independently. In Python, use `canvas_width` and
`canvas_height` on `effect.terminal_config` before iteration.

| Value | How TTE chooses that dimension |
| --- | --- |
| `-1` (default) | Fit the input up to the terminal limit. With wrapping on, height counts the resulting lines. |
| `0` | Use the detected terminal dimension, even for short input. |
| Positive integer | Use that many cells. The terminal can still hide part of a large canvas. |

For example, a 20-column line in a 10-column terminal gets a 10-column canvas by default.
With `--wrap-text`, the second half moves to another row. Without it, the line stays on one
row and only the part that fits survives. Wrapping can still lose lines if the height is too small.

Two anchors control placement. Both default to `sw` (bottom left).

- `--anchor-text` places the input **inside the canvas**. Use `nw` to keep the top left when
  clipping. A character must fit completely, including both cells of a wide symbol.
- `--anchor-canvas` places the canvas **inside the terminal**. Use `c` to center it. This
  changes where the canvas appears on screen while its own origin stays at (1, 1).

## Six letters in four columns

Here the terminal is 8 × 5 and the centered canvas is 4 × 3. With wrapping on and the text
anchored at the top left, `A` lands at (1, 3) and `E` at (1, 2). The dashed box spans the
text bounds, including two empty cells after `F`.

![Centered canvas with ABCD on row 3, EF on row 2 and the origin in the blank bottom row.](../../img/effectguide/canvas-bounds.svg)

### Render just the canvas

[Set up the project](../index.md#set-up-a-project) and run this Python example. It prints the
rows from top to bottom so you can count spaces even without a live terminal. Predict what
happens to `E` and `F` when wrapping is off.

<!-- tte-example: canvas-wrap -->
```python
from terminaltexteffects import Terminal
from terminaltexteffects.engine.terminal import TerminalConfig

for wrap in (False, True):
    config = TerminalConfig(
        canvas_width=4,
        canvas_height=3,
        anchor_text="nw",
        wrap_text=wrap,
        ignore_terminal_dimensions=True,
        no_color=True,
    )
    terminal = Terminal("ABCDEF", config)
    for character in terminal.get_characters():
        terminal.set_character_visibility(character, True)
    print(terminal.get_formatted_output_string().split("\n"))
```

```text
['ABCD', '    ', '    ']
['ABCD', 'EF  ', '    ']
```

The first run clips `EF` at the right edge. The second wraps them onto the next row, as in
the diagram. In both runs, `ignore_terminal_dimensions=True` removes the outer terminal limit
and canvas offset. It also lets `-1` grow to the full input size. A dimension of `0` still
uses the detected terminal size. An explicit four-column canvas still clips unwrapped input.

### Seeing the canvas

Save [`concept_input.txt`](../index.md#shared-example-input) in the project root and
[travel.py from Motion](motion.md#the-travel-example) in your community effects directory.

```bash
tte --input-file concept_input.txt --canvas-width 60 --canvas-height 14 --anchor-text c travel
```

![Characters cross the empty canvas from its left edge to the centered text](../../img/effectguide/travel_canvas_demo.webp)

The characters start at column 1, the canvas's left edge, and cross the empty part of the canvas to reach the text.

## Picking positions

| Method | Returns |
| --- | --- |
| `canvas.random_coord()` | A random cell on the canvas. |
| `canvas.random_coord(within_text_boundary=True)` | A random cell inside the text bounds. |
| `canvas.random_coord(outside_scope=True)` | A random cell one step outside one of the four canvas edges. |
| `canvas.random_column()`, `canvas.random_row()` | A random column or row, with the same `within_text_boundary` option. |
| `canvas.coord_is_in_canvas(coord)` | Whether `coord` is on the canvas. |
| `canvas.coord_is_in_text(coord)` | Whether `coord` is inside the text bounds. |

Characters can move outside the canvas. They aren't drawn while they are outside it, which lets an effect bring
characters in from beyond the edge. `outside_scope=True` is a convenient starting point for that.

The [geometry utilities](../../engine/utils/geometry.md) find coordinates on circles, rectangles, lines, and bezier
curves, for effects that arrange characters in shapes.

## Distances are measured on screen

A terminal cell is about twice as tall as it is wide. TTE accounts for this when it measures how far apart two
coordinates are: one row counts as two columns. A character moving one row up travels as far, on screen, as one moving
two columns sideways. Speeds and the circular character orders use this screen distance, so motion looks even in
every direction.

## Where to go next

- [Motion](motion.md) moves characters between coordinates.
- [Tutorial step 3: Move](../tutorial/03-move.md) starts each character at a canvas edge.
