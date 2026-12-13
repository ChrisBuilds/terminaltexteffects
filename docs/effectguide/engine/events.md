# Events

Before running the examples, [set up the project](../index.md#set-up-a-project) and save
[`concept_input.txt`](../index.md#shared-example-input).

Paths and scenes run on their own once activated, but effects often need something to happen at a particular moment:
when a character lands, start a scene; when a scene ends, start the next path. Each character's
[`EventHandler`](../../engine/eventhandler.md), `character.event_handler`, runs **actions** when **events** happen to
that character's paths, waypoints, and scenes.

## Registering an event

```python
from terminaltexteffects import EventHandler

character.event_handler.register_event(
    EventHandler.Event.PATH_COMPLETE,  # when this happens...
    fall,                              # ...to this path, waypoint, or scene...
    EventHandler.Action.SET_LAYER,     # ...do this...
    0,                                 # ...with this target.
)
```

`terminaltexteffects` also exports the enums as `Event` and `Action`, so you can write `Event.PATH_COMPLETE`.

You register events once, during setup. They then fire every time their event happens, for the rest of the effect.
Several actions can be registered for the same event; they run in the order you registered them.

## Events

| Event | Fires when | Caller |
| --- | --- | --- |
| `PATH_ACTIVATED` | A path is activated. | `Path` |
| `SEGMENT_ENTERED` | A step first selects or crosses this segment. | `Waypoint` |
| `SEGMENT_EXITED` | Progress passes the segment end, or the final step closes an entered final segment. | `Waypoint` |
| `PATH_HOLDING` | The character reaches the end of a path with `hold_time`, before holding. | `Path` |
| `PATH_COMPLETE` | A path finishes, after any hold. | `Path` |
| `SCENE_ACTIVATED` | A scene is activated. | `Scene` |
| `SCENE_COMPLETE` | A scene finishes. | `Scene` |

The caller is the object the event is about. For path and scene activation and completion, you can pass the path or
scene's ID string instead of the object.

Activation events fire **immediately** when the path or scene is activated, even during setup and even if the
character isn't active yet. Register events for a path or scene before you activate it, or the activation event is
already over.

## Segment callback timing

Consider a linear path from column 1 through 3 to 5. Each segment is named here by the
column of its **ending waypoint**. When the character lands on 3, has the first exit
callback already run?

![Columns 1 to 5 at two speeds. The character reaches 3 on tick 2, exits the first segment on tick 3 and finishes at 5. Speed 10 has no segment callbacks.](../../img/effectguide/segment-ticks.svg)

The dot shows the column **after** the tick. The ring marks `motion.current_coord.column`
**during** a segment callback. Follow the rings at speed 1.

1. Tick 1 enters the segment ending at 3. The callback sees 1, then the character moves to 2.
2. Tick 2 lands exactly on 3. Equality still belongs to the first segment.
3. Tick 3 passes that boundary. Exit 3 and enter 5 both see 3 before the move to 4.
4. Tick 4 moves to 5. The final exit sees 5, followed by `PATH_COMPLETE` at 5.

At speed 10, [duration rounding](motion.md#speed-and-duration) gives zero steps. Tick 1
sets the final coordinate and fires `PATH_COMPLETE` at 5. Neither segment was entered,
so neither fires an exit.

Each segment can fire each event **at most once** per path activation. A single step can
cross a whole segment, firing both callbacks before the coordinate changes. An overshoot
can even trigger the final exit early. The last tick only supplies a missing final exit if
that segment was entered. Reactivating a path resets these flags.

For a reliable arrival action, [chain separate paths](motion.md#sequences-of-paths)
and listen for `PATH_COMPLETE` on the desired leg. Completion follows any hold.

### Trace both speeds

Run this Python example to compare the callbacks with the end of each tick. It advances one
character directly, so it needs no display loop. In `SEGMENT_EXITED 3 at 3`, the first
number names the waypoint and the second is the column seen by the callback.

<!-- tte-example: segment-trace -->
```python
from terminaltexteffects import Action, Coord, Event, EventHandler, Terminal


def log(character, label):
    print(label, character.motion.current_coord.column)


for speed in (1, 10):
    character = Terminal("X").get_characters()[0]
    path = character.motion.new_path(speed=speed)
    for column in (3, 5):
        waypoint = path.new_waypoint(Coord(column, 1))
        for event in (Event.SEGMENT_ENTERED, Event.SEGMENT_EXITED):
            character.event_handler.register_event(
                event, waypoint, Action.CALLBACK,
                EventHandler.Callback(log, f"{event.name} {column} at"),
            )
    character.event_handler.register_event(
        Event.PATH_COMPLETE, path, Action.CALLBACK,
        EventHandler.Callback(log, "PATH_COMPLETE at"),
    )
    character.motion.activate_path(path)
    print("speed", speed, "steps", path.max_steps)
    for tick in range(1, max(1, path.max_steps) + 1):
        character.tick()
        print("end tick", tick, "at", character.motion.current_coord.column)
```

## Actions

| Action | Target | Does |
| --- | --- | --- |
| `ACTIVATE_PATH` | `Path` or path ID | Starts that path from the character's current position. |
| `DEACTIVATE_PATH` | `Path`, path ID, or `None` | Stops that path, or whichever path is active. |
| `ACTIVATE_SCENE` | `Scene` or scene ID | Starts that scene. |
| `DEACTIVATE_SCENE` | `Scene`, scene ID, or `None` | Stops that scene, or whichever scene is active. |
| `SET_LAYER` | `int` | Moves the character to that layer. |
| `SET_COORDINATE` | `Coord` | Moves the character to that position instantly. |
| `RESET_APPEARANCE` | none | Restores the input symbol and its input colors. |
| `CALLBACK` | `EventHandler.Callback` | Calls your function. |

### Callbacks

When no built-in action fits, use a callback. `EventHandler.Callback(function, *args)` calls
`function(character, *args)` when the event fires:

```python
def hide(character, terminal):
    terminal.set_character_visibility(character, is_visible=False)

character.event_handler.register_event(
    Event.PATH_COMPLETE, fall, Action.CALLBACK, EventHandler.Callback(hide, self.terminal)
)
```

Callbacks can do anything, including activating other paths. Keep them short: they run inside the character's tick.

## The Hop example

Hop makes each column of text hop to the top of the canvas and fall back, one column after another. Events do all the
sequencing:

- `PATH_ACTIVATED` on the rise sets layer 1, so rising characters pass in front.
- `PATH_HOLDING` on the rise calls a callback that changes the symbol to `*` while the character waits at the top.
- `PATH_COMPLETE` on the rise activates the fall path.
- `PATH_COMPLETE` on the fall restores the input symbol and sets layer 0.

The iterator only activates each column's rise. Save it as `hop.py` in your community effects directory:

```python title="hop.py"
--8<-- "docs/effectguide/examples/hop/hop.py"
```

```bash
tte --input-file concept_input.txt hop
```

![Columns hop to the top, turn into stars, and bounce back into place](../../img/effectguide/hop_demo.webp)

## When events fire in a tick

During a character's tick, motion moves first and animation steps second (see
[Ticking a character](frame-loop.md#ticking-a-character)), and each fires its own events as it goes, so path events
for a tick run before scene events for that tick.

An action that activates a path or scene changes what the character is doing straight away. The engine stops
processing the old path for the rest of that tick, so the new path starts moving on the next tick.

## Where to go next

- [Tutorial step 4: Layer](../tutorial/04-layer.md) uses `PATH_ACTIVATED` and `PATH_COMPLETE` to change layers.
- [Motion](motion.md#sequences-of-paths) shows `chain_paths()`, a shortcut for `PATH_COMPLETE` and `ACTIVATE_PATH`.
