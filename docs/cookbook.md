# Library Cookbook

## Animated Prompts

Use `end_symbol=" "` to leave a space after the last frame so the user can type on the same
line. Call `input()` after the context manager restores the cursor. Both prompts shorten the
final color transition to keep the wait brief.

```python
from terminaltexteffects.effects import Beams, Slide


def animated_prompt(effect):
    effect.effect_config.final_gradient_frames = 1
    with effect.terminal_output(end_symbol=" ") as terminal:
        for frame in effect:
            terminal.print(frame)
    return input()


first = animated_prompt(Slide("Here's a sliding prompt:"))
second = animated_prompt(Beams("Here's one with beams:"))
```

### Output

![Animated prompts using the Slide and Beams effects](./img/lib_demos/animated_prompts_demo.gif)

## Take three frames

Suppose your application needs a few samples from a continuous animation. With development
TTE, `cycles = 0` keeps [ColorShift](effects/colorshift.md) running indefinitely. The caller
sets the limit here. It prints two frames, pauses between calls, then prints one more.

<!-- tte-example: bounded-colorshift -->
```python
from terminaltexteffects import Color
from terminaltexteffects.effects import ColorShift

effect = ColorShift("Hi\n12")
effect.effect_config.cycles = 0
effect.effect_config.no_travel = True
effect.effect_config.gradient_stops = (Color("ffcc66"), Color("44ddff"))
effect.effect_config.gradient_steps = 2
effect.effect_config.gradient_frames = 1
effect.terminal_config.ignore_terminal_dimensions = True
effect.terminal_config.frame_rate = 0

frames = iter(effect)
for number in range(1, 3):
    print(number, next(frames), sep="\n")

# The caller can do other work here.
print(3, next(frames), sep="\n")
```

![Three calls to next(frames) show Hi above 12 in gold, green and cyan. The caller pauses after frame 2 and resumes at frame 3.](img/lib_demos/three-frames.svg)

Watch the color of `Hi`. With `no_travel` on, both rows change color together. Each gradient
step lasts one frame. While the caller does other work, the iterator stays on frame 2.
The next request gives you cyan. Starting over with `iter(effect)` would give you gold again.

Python’s `print()` adds the frame numbers and writes each sample below the previous one.
The strings returned by `next(frames)` contain just the two styled rows separated by a newline.
For live playback, `terminal.print(frame)` inside `terminal_output()` moves the cursor so the
rows replace the previous frame.

To stop, simply stop requesting frames. Keep `frames` to resume later or discard it when
finished. Never call `list(effect)` on an infinite animation.

## More Examples

- [Effects are Iterable](./libguide.md#effects-are-iterable): send frames to your own TUI, GUI, or other output.
- [Collecting Frames](./libguide.md#collecting-frames): render a fixed-size animation without a live terminal.
- [Colors and Gradients](./engine/utils/gradient.md): build gradients and map them across a canvas.
- [Character Orders](./engine/terminal/terminal.md#character-orders): select characters in rows, rings, or spirals.
- [ParticlePool](./engine/particles.md): reuse helper characters for sparks, smoke, and other short-lived visuals.
