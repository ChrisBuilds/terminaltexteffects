# Step 4: Layer

When two letters share a cell, the terminal can show only one. In this step you'll use two path
events to control which letter appears as characters fly across the text.

**Engine chapters used:** [Characters](../engine/characters.md#visibility-activity-and-layers),
[Events](../engine/events.md).

## Predict the overlap

In frame 18 of the Step 3 demo, a moving `e` (ID 119) crosses a settled `n`
(ID 125) in column 43 of the bottom row. Which letter wins if both are on layer 0? What if you
raise only the moving letter?

The same five cells are shown twice below. The center column is the collision. Dots mark empty cells.
The moving letter is traveling left toward column 37.

```text
Column                     41  42  43  44  45
                                    ↓
Step 3   both on layer 0    ·   ·   n   ·   ·

Step 4   moving, layer 1    ·   ·   e   ·   ·
         settled, layer 0   ·   ·   n   ·   ·
         visible result     ·   ·   e   ·   ·
```

On the same layer the higher ID wins, so you see `n` in Step 3. In Step 4 layer 1 wins, so you see
`e`. Once it passes, the `n` is visible again. The close-up uses the tutorial text and seed 1,
as in the two demos. Look for the two `SET_LAYER` actions in the listing.

## Update the module

Replace `myspray.py` with this version:

```python title="myspray.py" hl_lines="11 65-76"
--8<-- "docs/effectguide/examples/myspray_step4/myspray.py"
```

## What changed

`build()` registers two events on each character's path, between creating the path and activating it:

- `PATH_ACTIVATED` with `SET_LAYER` and target `1`: when the path starts, the character moves to layer 1.
- `PATH_COMPLETE` with `SET_LAYER` and target `0`: when the character reaches home, it returns to layer 0.

Characters on a higher layer are drawn on top, so a flying character on layer 1 always shows in front of the settled
characters on layer 0.

The order matters. `PATH_ACTIVATED` fires the moment `activate_path()` is called, here during `build()`, long before
the character is released. Registering the event after `activate_path()` would miss it, and the character would stay
on layer 0. Because the layer is set during `build()`, every queued character is already on layer 1 when it is released.

`Path` also has a `layer` argument that does the same as the first event. MySpray uses events to match the built-in
Spray effect, and because the second event, lowering the layer on landing, has no shortcut.

## Run it

```bash
tte --seed 1 --input-file tutorial_input.txt myspray
```

The animation looks like step 3, except that flying characters now always pass in front of characters that have
already landed:

![MySpray after step 4: flying characters pass in front of landed ones](../../img/effectguide/myspray_step4_demo.webp)

**Try it.** Run `tte --seed 1 --frame-rate 5 --input-file tutorial_input.txt myspray`.
Change only the `PATH_ACTIVATED` target from `1` to `0` and run it again with the same seed.
The moving letter now disappears behind the settled one. Restore the target to `1`.

## Next step

Step 5 colors the characters: each one fades from a random color into its place in a gradient across the text.
