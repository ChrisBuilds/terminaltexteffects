# Intro to TTE

TerminalTextEffects (TTE) animates text in your terminal. Try an effect from the command line, use it in a
Python program, or build your own.

## Your first animation

[Install TTE](installation.md) and run this command in a terminal. It works with both the published release
and development `main`.

```sh
echo "Hello, terminal!" | tte wipe
```

![Wipe reveals Hello, terminal! from left to right](img/effectguide/first_wipe_demo.webp){ width="296" }

Watch the letters appear from left to right. The complete greeting stays on screen when the command exits.
The preview loops so you can see the reveal again. Replace the greeting with your own text to try it.

- [Run effects from the shell](appguide.md) and explore the [Effects Showroom](showroom.md).
- [Play an effect in Python](libguide.md) or use the frames in your application.
- [Write your own effect](effectguide/index.md) by building Spray one step at a time.

## What can the engine do?

![Blackhole draws the title into a vortex](./img/application_demos/shadow_title_blackhole.gif)

* XTerm 256 and RGB hex color support, including colors parsed from the input text.
* Complex character movement via Paths, Waypoints, and motion easing, with support for quadratic/cubic Bezier curves.
* Complex animations via Scenes with symbol/color changes, layers, easing, and Path-synced progression.
* Variable stop/step color gradient generation.
* Event handling for Path/Scene state changes with custom callback support and many predefined actions.
* Effect customization exposed through a typed effect configuration dataclass that is automatically handled as CLI
  arguments.
* Flexible character ordering by rows, columns, diagonals, rings, and spirals.
* Inline output that preserves terminal state and workflow, with an optional alternate-screen mode.
* Random and repeated playback, plus recording effects to files for low-CPU replay.
* Community effects loaded from your configuration directory.

Character ordering, alternate-screen output, repeated playback, and recording are new in 0.16.0 and are not in the
published 0.15.0 package.

## Library Cookbook

Check out the cookbook to see interesting examples using the TTE library.

[Library Cookbook](./cookbook.md){ .md-button }

## Release Write-Ups

Friendly release write-ups can be found in the [ChangeBlog](./changeblog/changeblog.md).

[ChangeBlog](./changeblog/changeblog.md){ .md-button }
