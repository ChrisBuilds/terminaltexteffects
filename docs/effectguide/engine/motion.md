# Motion

Before running the examples, [set up the project](../index.md#set-up-a-project) and save
[`concept_input.txt`](../index.md#shared-example-input).

Each character moves with its own [`Motion`](../../engine/motion/motion.md) object, `character.motion`. You give it
**paths**, each a list of **waypoints**, and activate one. Each tick samples a position
along the active path.

## A first path

```python
path = character.motion.new_path(speed=0.5)
path.new_waypoint(character.input_coord)
character.motion.activate_path(path)
```

- `new_path()` creates an empty [`Path`](../../engine/motion/path.md) owned by this character.
- `new_waypoint()` adds a [`Waypoint`](../../engine/motion/waypoint.md), a coordinate to travel to. A path can have
  several waypoints. They define the route in order, even if a tick skips over a waypoint.
- `activate_path()` starts the path **from wherever the character is now**. The engine adds a segment from the
  character's current position to the first waypoint, so a path doesn't need a starting waypoint.

To start somewhere other than the character's home, move it first with
`character.motion.set_coordinate(coord)`. The character's position is `character.motion.current_coord`.

Your iterator updates characters in `active_characters`. Make a character visible to draw it.
A simple path ends on its last movement tick. A hold, a loop, another path or a playing scene
can keep the character active.

## The Travel example

The Travel effect demonstrates these paths. It moves every character from the canvas's left edge to its home,
with options for speed, easing, and a curved path. Save it as `travel.py` in your community effects directory:

```python title="travel.py"
--8<-- "docs/effectguide/examples/travel/travel.py"
```

With the default options, every character moves at a constant speed, so characters that start farther from home
arrive later:

```bash
tte --input-file concept_input.txt travel
```

![Every row slides in from the left at a constant speed](../../img/effectguide/travel_linear_demo.webp)

## Speed and duration

Think of `speed` as a target distance per tick. On activation, TTE calculates
`max_steps = round(total_distance / speed)` for the **whole path**. A length of 20 at
speed 0.5 gives 40 movement ticks, about two-thirds of a second at 60 frames per second.

The terminal shows whole cells. Follow a straight path from column 1 to 5 with no easing.
Read each row from left to right, starting **before** the first tick.

| Speed | Movement steps | Columns, including the start |
| --- | --- | --- |
| 0.5 | 8 | 1 → 2 → 2 → 2 → 3 → 4 → 4 → 4 → 5 |
| 1 | 4 | 1 → 2 → 3 → 4 → 5 |
| 1.6 | 2 | 1 → 3 → 5 |
| 10 | 0 | 1 → 5 on the first tick |

Both duration and straight-line coordinates use Python's `round()`, which rounds ties to
the nearest even integer. At speed 0.5, positions 1.5, 2 and 2.5 all display in column 2.
At speed 1.6, `round(4 / 1.6)` gives two steps, so columns 2 and 4 never appear.
At speed 10 the step count rounds to zero. The first tick goes straight to the end.
See [segment callback timing](events.md#segment-callback-timing) for what happens to events.

Lengths are measured on screen, so one row counts as two columns (see
[Distances are measured on screen](canvas.md#distances-are-measured-on-screen)). Because the length includes the
segment from the character's starting position, characters with different distances to travel take different times
at the same speed. To make characters arrive together, give each a speed proportional to its distance.

## Easing

An easing function changes how progress along the path is spread over its duration. With `ease=None`, the default,
progress is linear before cell rounding. With an easing function, it can start slowly, finish slowly, or
overshoot and settle. The path's duration doesn't change.

```python
from terminaltexteffects import easing

path = character.motion.new_path(speed=0.5, ease=easing.out_expo)
```

=== "out_expo"

    ```bash
    tte --input-file concept_input.txt travel --ease out_expo
    ```

    ![Rows rush in and slow down sharply near home](../../img/effectguide/travel_out_expo_demo.webp)

=== "in_out_quart"

    ```bash
    tte --input-file concept_input.txt travel --ease in_out_quart
    ```

    ![Rows start slowly, speed up, and slow down again](../../img/effectguide/travel_in_out_quart_demo.webp)

=== "out_bounce"

    ```bash
    tte --input-file concept_input.txt travel --ease out_bounce
    ```

    ![Rows rebound on the approach side and settle at home](../../img/effectguide/travel_out_bounce_demo.webp)

The [`easing`](../../engine/utils/easing.md) module has `in_`, `out_`, and `in_out_` variants of the sine, quad,
cubic, quart, quint, expo, circ, back, elastic, and bounce curves, plus `linear`. `easing.make_easing(x1, y1, x2, y2)`
builds a custom cubic bezier curve, like CSS `cubic-bezier()`.

### Bounce or overshoot?

Compare the same trip from column 1 to 21 at speed 1. The dotted line marks the destination.
The plot connects the actual column sampled on each tick.

![Both paths finish at 21 on tick 20. The solid bounce curve retreats to 16 and the dashed back curve passes 21 to reach 23.](../../img/effectguide/bounce-back.svg)

- `out_bounce` rebounds on the approach side. Watch it move from 20 back to 16.
- `out_back` passes the target and returns. Leave room past column 21 to see the overshoot
  to column 23. Otherwise the character can briefly disappear beyond the canvas.

Easing applies once across the whole path. For a fresh easing curve at each waypoint,
give each leg its own path.

## Curves

Give a waypoint `bezier_control` to curve the segment that ends at it. One control point makes a quadratic curve;
a tuple of two makes a cubic curve. The character doesn't pass through the control point; the curve bends toward it.

```python
path.new_waypoint(character.input_coord, bezier_control=Coord(canvas.right, canvas.bottom))
```

With `--curve`, Travel starts every character in the bottom left corner and bends its path toward the bottom right
corner:

```bash
tte --input-file concept_input.txt travel --curve
```

![Characters sweep along the bottom and curve up into place](../../img/effectguide/travel_curve_demo.webp)

## More path options

`new_path()` takes these keyword arguments:

| Argument | Effect |
| --- | --- |
| `speed` | Target distance per tick. Must be greater than 0. |
| `ease` | Easing function for the whole path. |
| `layer` | Layer to put the character on when the path is activated. `None` leaves the layer unchanged. |
| `hold_time` | Number of ticks to stay at the last waypoint before the path completes. |
| `loop` | After reaching the last waypoint, travel back to the first and repeat forever. A path needs at least two waypoints to loop. |
| `path_id` | A name for the path, so you can find it with `motion.query_path(path_id)`. One is generated if you don't give one. |

A character has at most one active path. Activating another path replaces the current one, starting from wherever the
character is. `motion.deactivate_path()` stops the active path without completing it, and
`motion.movement_is_complete()` reports whether no path is active.

## Sequences of paths

Use separate paths when you need a guaranteed stop. `chain_paths()` registers a
`PATH_COMPLETE` action on each path to activate its successor. You still need to activate
the first path. Pass `loop=True` to connect the last path back to the first.

Try this in a copy of [Travel](#the-travel-example). Replace the entire `for character` loop
inside `TravelIterator.__init__` with the following loop, keeping its indentation inside
the method. This version uses fixed speeds and straight paths.

<!-- tte-example: travel-chain -->
```python
for character in self.terminal.get_characters():
    motion = character.motion
    row = character.input_coord.row
    motion.set_coordinate(Coord(1, row))
    first = motion.new_path(speed=1, hold_time=1)
    first.new_waypoint(Coord(3, row))
    second = motion.new_path(speed=1)
    second.new_waypoint(Coord(5, row))
    home = motion.new_path(speed=1)
    home.new_waypoint(character.input_coord)

    motion.chain_paths([first, second, home])
    motion.activate_path(first)
    self.terminal.set_character_visibility(character, is_visible=True)
    self.active_characters.add(character)
```

Save the edited version as `travel.py` in place of the original. Save a single `X` in
`trip.txt` in the project root, then run the command in a terminal at least five columns wide.

```sh
tte --input-file trip.txt --canvas-width 5 --frame-rate 2 travel
```

Look for two frames at column 3. The first path holds there for one extra tick before
`PATH_COMPLETE` activates the second. Each new path starts moving on the following tick.

```text
Frame    1  2  3  4  5  6  7  8  9
Column   2  3  3  4  5  4  3  2  1
Path     1  1  1  2  2  3  3  3  3
```

Restore the original `travel.py` before trying the other Travel examples.

## Where to go next

- [Tutorial step 3: Move](../tutorial/03-move.md) gives MySpray's characters paths from a canvas edge to their homes.
- [Canvas and coordinates](canvas.md) explains where coordinates come from.
