# Step 1: Scaffold

In this tutorial you rebuild the built-in [Spray](../../effects/spray.md) effect, one feature per step. Spray releases
characters a few at a time from one point on the canvas and sends each one to its place in the text, fading it into
a color gradient as it travels. Here is a preview of the built-in Spray effect.

![The built-in Spray effect on the tutorial input](../../img/effectguide/spray_goal_demo.webp)

By the last step, your own effect will produce this animation.

Your copy is called **MySpray** and runs as `tte myspray`. TTE rejects two effects with the same command name, so it
can't be called `spray`.

In this step you write the smallest effect that runs: it shows the input text for one frame and stops.

**Engine chapters used:** [Architecture](../engine/architecture.md), [Frame loop](../engine/frame-loop.md).

## Create the input file

[Set up the project](../index.md#set-up-a-project) first. Save these three lines as `tutorial_input.txt`
in the project root. You will reuse them throughout the tutorial.

```text title="tutorial_input.txt"
--8<-- "docs/effectguide/examples/tutorial_input.txt"
```

Run the built-in effect to check your setup. You should see letters fly into place.

```sh
python -m terminaltexteffects --input-file tutorial_input.txt spray
```

## Create the module

Save the listing as `config/terminaltexteffects/effects/myspray.py`. Watch for the visibility call in
`__init__`. It makes every letter visible before the first frame, so this version shows the text all at once.

```python title="myspray.py" hl_lines="40-41"
--8<-- "docs/effectguide/examples/myspray_step1/myspray.py"
```

## What each part does

### `get_effect_resources()`

TTE calls this function when it loads your module. It returns three things: the command name, the effect class, and
the configuration class. The command name must match `parser_spec.name` in the configuration.

### `MySprayConfig`

The configuration is a dataclass that subclasses `BaseConfig`. It has no options yet, only `parser_spec`, which
describes the `myspray` subcommand: its one-line `help` in `tte -h`, and the `description` and `epilog` shown by
`tte myspray -h`. You add options in Step 6.

### `MySprayIterator`

The iterator does the work. Its `__init__` runs once, before the first frame:

- `super().__init__(effect)` copies the configuration and builds `self.terminal`, which holds one character for
  each symbol of the input except spaces.
- The loop makes every character visible. Characters start hidden, so without this the frame would be blank.

`__next__` returns `self.frame`, the rendered canvas, the first time it is called, then raises `StopIteration` to end
the effect. It never calls `self.update()`, because no character has anything to animate yet. The
characters stay inactive, but the terminal draws every visible character whether or not it is active, so the
text still appears. See [Active and visible are separate](../engine/frame-loop.md#active-and-visible-are-separate).

### `MySpray`

The effect class is the public face of your effect. Its two properties tell `BaseEffect` which configuration and
iterator classes to use. You rarely add anything else to it.

## Run it

From the directory that holds `tutorial_input.txt`, run:

```bash
tte --input-file tutorial_input.txt myspray
```

The text appears at once, with no animation, and the command exits:

![MySpray after step 1: the text appears in one frame](../../img/effectguide/myspray_step1_demo.webp)

Check discovery from the project root in either shell. Look for `myspray` in the first command's output
and the effect's own help in the second.

```sh
python -m terminaltexteffects -h
python -m terminaltexteffects myspray -h
```

The second command prints:

```text
--8<-- "docs/effectguide/examples/myspray_step1/help.txt"
```

If `tte myspray` reports an invalid choice, TTE didn't load your module. Check that the file is directly inside the
effects directory and that `get_effect_resources()` is spelled correctly.

**Try it.** Change `is_visible=True` to `is_visible=False`. Predict what you will see, then rerun the effect. The frame is blank even though
the characters exist. Restore the original value before continuing.

## Next step

Step 2 holds the characters back and releases a few each frame, so the text builds up over time.
