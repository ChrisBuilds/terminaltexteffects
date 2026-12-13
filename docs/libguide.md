# Library Guide

## Playing Effect Animations

A `for` loop over an effect gives you one frame at a time. To play [Slide](./effects/slide.md) in
a terminal, open [`effect.terminal_output()`](./engine/baseeffect.md#terminaltexteffects.engine.base_effect.BaseEffect.terminal_output)
before the loop. It prepares the canvas and restores the terminal when you leave the block.
On each pass, `terminal.print(frame)` moves the cursor back to the top of the canvas and writes
the new frame over the previous one.

=== "Syntax"

    ```python
    from terminaltexteffects.effects.effect_slide import Slide

    text = ("EXAMPLE" * 10 + "\n") * 10

    effect = Slide(text)
    effect.effect_config.merge = True # (1)
    with effect.terminal_output() as terminal:
        for frame in effect:
            terminal.print(frame)
    ```

    1. Use the `effect_config` attribute to modify the effect configuration. Setting `merge` to `True` on the Slide effect causes the text to slide
    in from alternating sides of the terminal.

=== "Output"
    ![Slide effect animation with merged groups](./img/lib_demos/libguide_onlyslide_output.gif)

## Effects are Iterable

An effect is **iterable**. Each `iter(effect)` creates a fresh **iterator** with its own animation
state. A `for frame in effect` loop does this for you. To pause between frames, keep the iterator
and ask it for the next frame when your application is ready.

```python
from terminaltexteffects.effects import Slide

effect = Slide("Hello")
effect.terminal_config.frame_rate = 0
frames = iter(effect)
first = next(frames)
second = next(frames)
restart = iter(effect)
another_first = next(restart)
```

The next call to `next(frames)` still gives you frame 3. A new run can look different if the
effect uses randomness. When a finite effect finishes, `next(frames)` raises `StopIteration`.
Use `next(frames, None)` to get `None` instead, or let a `for` loop handle the end.

Each frame is a string of rows joined by `\n`, from top to bottom. Spaces preserve the layout.
The string can contain ANSI styling such as foreground colors. TTE adds cursor movement when
`terminal.print(frame)` writes to the terminal. If you supply your own display, split the frame
into rows with `frame.split("\n")` and decide how to handle styling and redraw the rows.

See [three calls to the same iterator](cookbook.md#take-three-frames) for a working example.

## Configuring Effects

All effect configuration options are available within each effect via the `effect.effect_config` and `effect.terminal_config` attributes.

=== "Syntax"

    ```python
    from terminaltexteffects.effects.effect_slide import Slide
    from terminaltexteffects.utils.graphics import Color

    text = ("EXAMPLE" * 10 + "\n") * 10

    effect = Slide(text)
    effect.effect_config.merge = True  # (1)
    effect.effect_config.grouping = "column"  # (2)
    effect.effect_config.final_gradient_stops = (Color("#0ff000"), Color("#000ff0"), Color("#0f00f0"))  # (3)
    effect.terminal_config.canvas_width = 30  # (4)
    with effect.terminal_output() as terminal:
        for frame in effect:
            terminal.print(frame)
    ```

    1. Use the `effect_config` attribute to modify the effect configuration. Setting `merge` to `True` on the Slide effect causes the text to slide
    in from alternating sides of the terminal.
    2. Columns will slide in, rather than rows.
    3. Change the gradient colors from the defaults.
    4. Each line has 70 letters. The 30-column canvas clips it after four copies of `EXAMPLE`
       and the first two letters of the fifth. Look for `EX` at the right edge. Set
       `canvas_width = 70` to keep the full line in a terminal at least 70 columns wide.

=== "Output"
    ![Slide effect animation with column grouping and custom gradient](./img/lib_demos/libguide_configuration_output.gif)

## Configuring the Terminal/Canvas

### Terminal/Canvas Dimensions

Set `effect.terminal_config.canvas_width` and `canvas_height` before iteration. Each defaults
to `-1`, which fits the input up to the terminal limit. Use `0` for the terminal dimension or a
positive integer for a fixed size. To wrap long lines, set `wrap_text = True` and leave enough
height for the extra rows.

For custom output, `effect.terminal_config.ignore_terminal_dimensions = True` lets you render
a full canvas even in a smaller window. Printing an oversized frame directly to a terminal
can cause unwanted wrapping. See [six letters in four columns](effectguide/engine/canvas.md#six-letters-in-four-columns)
for a headless example and a comparison of wrapping and clipping.

### Frame Rate

The iterator limits playback to a target of 60 frames per second by default. Even without a
terminal output context, requesting a frame can make your application wait. If a GUI timer or
another scheduler sets the pace, set `effect.terminal_config.frame_rate = 0` **before**
`iter(effect)`. Request one frame per timer tick.

For more information on terminal configuration options, check out the [TerminalConfig](./engine/terminal/terminalconfig.md) reference.

## Infinitely Looping Effects

Some effects support infinite looping. For example, setting
[ColorShiftConfig.cycles](./effects/colorshift.md#terminaltexteffects.effects.effect_colorshift.ColorShiftConfig) to
`0` makes [ColorShift](./effects/colorshift.md) cycle indefinitely. Explore the configuration options for a given
effect to see if it supports infinite looping. An infinitely looping effect never finishes, so stop iterating when
your application no longer needs frames.

!!! note

    From the command line, `tte colorshift --cycles 0` loops indefinitely, and `--repeat 0` replays any effect until
    Ctrl+C. To [save a looping display](appguide.md#record-once-and-play-continuously), export a finite
    number of cycles and loop the saved file during playback.

    In the published 0.15.0 package, `--cycles` requires a positive value and `--repeat` is not available.

## Collecting Frames

This example collects a short [Wipe](./effects/wipe.md) animation and prints its last frame.
A fixed canvas and no frame-rate delay let it run without a live terminal, for example in a
test. For normal animations, print each frame with the context manager shown above.

<!-- tte-example: library-wipe -->
```python
from terminaltexteffects.effects.effect_wipe import Wipe

effect = Wipe("Hi")
effect.terminal_config.canvas_width = 2
effect.terminal_config.canvas_height = 1
effect.terminal_config.ignore_terminal_dimensions = True
effect.terminal_config.frame_rate = 0
effect.terminal_config.no_color = True
frames = list(effect)
print(frames[-1])
```

The last frame is exactly `"Hi"`. The newline after it comes from Python’s `print()`.
Collecting frames keeps every string in memory. For long or infinite effects,
[request frames as needed](cookbook.md#take-three-frames).
