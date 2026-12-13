# Application Guide

When used as a system application, TerminalTextEffects produces animations on text passed to standard input or
through the `-i` argument. Pipes and redirection both pass data through standard input.

## Invocation Examples

=== "Piping"

    ```bash title="Piping directory listing output through TTE"
    ls -latr | tte slide
    ```

=== "Redirection"

    ```bash title="Redirecting a file through TTE"
    tte slide < your_file
    ```

=== "File Input"

    ```bash title="Passing a file argument to TTE"
    tte -i path/to/file slide
    ```

With the [interactive interface](tui.md) installed on development `main`, run `tte` without an effect
in a terminal to edit and preview text. On the published 0.15.0 release, name an effect or use `--random-effect`.

## Command Syntax

TTE has global terminal options as well as effect-specific options. Global options go before the effect name, and
effect options go after it:

```bash title="TTE usage syntax"
tte [global_options] <effect_name> [effect_options]
```

Use `-h` in place of the global options or the effect options to show the global or effect help, respectively.

### Which side do the rows enter from?

Try [Slide](effects/slide.md) with two rows. In a POSIX shell, `printf` turns each `\n` into a line break.

```bash
printf 'Row 1 - TOP LINE\nRow 2 - BASELINE\n' | tte slide
```

Now add just `--merge`. Watch where the first row appears.

```bash
printf 'Row 1 - TOP LINE\nRow 2 - BASELINE\n' | tte slide --merge
```

| Default | With `--merge` |
| --- | --- |
| ![Both rows enter from the left](img/effectguide/slide_rows_demo.webp){ width="296" } | ![The top row enters from the right and the bottom row from the left](img/effectguide/slide_merge_demo.webp){ width="296" } |
| Both rows move right → | Top row moves left ←, bottom row moves right → |

With `--grouping column`, columns normally enter from the top. Adding `--merge` makes the first column
enter from the bottom, the next from the top, and so on. Slide ignores `--reverse-direction` when merging.

### Change the speed

Keep the alternating rows and raise `--movement-speed` from its default of `0.8` to `2`. The letters
reach their positions sooner.

```bash
printf 'Row 1 - TOP LINE\nRow 2 - BASELINE\n' | tte slide --merge --movement-speed 2
```

For a directory listing, use the global option `--wrap-text` before `slide` to wrap long lines.
Tabs expand to four spaces by default. Here `--tab-width 2` changes that to two.

```bash
ls -l | tte --wrap-text --tab-width 2 slide --merge
```

## Shell Completion

!!! info "New in 0.16.0"

    PowerShell 7+ completion is available on development `main`. The published 0.15.0 package provides Bash and Zsh
    completion, generated at run time, which also includes custom effects.

Completion is available for Bash, Zsh, and PowerShell 7+. Run `tte --print-completion` to print copy-and-paste setup
commands, or use the commands directly:

```bash title="Enable Bash completion in this session"
eval "$(tte --print-completion bash)"
```

```bash title="Enable Zsh completion in this session"
eval "$(tte --print-completion zsh)"
```

```powershell title="Enable PowerShell 7 completion in this session"
tte --print-completion powershell | Out-String | Invoke-Expression
```

The script registers both `tte` and `terminaltexteffects`. It completes built-in effect names, global and
effect-specific options, allowed values such as gradient directions, grouping modes, and easing functions, and
input-file paths. Completion reads literal arguments; it does not evaluate variables or subexpressions to infer
context. The scripts are bundled with TTE, so no Python process runs on each Tab press. As a result, they cover
built-in effects only, not custom effects or development effects.

To enable completion for future shells, add the relevant command to your `~/.bashrc` or `~/.zshrc`. For PowerShell
7+, add the activation command to your `$PROFILE` file, creating its parent directory and the file if needed, then
restart PowerShell. Setup is opt-in; TTE never edits profiles automatically. To disable completion, remove that
profile line and restart the shell.

On Windows, Windows Terminal handles rendering and may host PowerShell, Command Prompt, or WSL shells. Choose
PowerShell 7 for the PowerShell script; Windows PowerShell 5.1 is not supported. Bash and Zsh sessions use their
respective scripts.

## Random and Repeated Playback

TTE can randomly select an effect with `--random-effect`/`-R`. Use `--seed` to make that selection repeatable, or
limit the pool with `--include-effects` and `--exclude-effects`:

```bash title="Random effect selection"
ls | tte --random-effect --seed 123 --include-effects beams decrypt rain
```

!!! info "New in 0.16.0"

    `--repeat`, `--hold`, and `--alt-screen` are available on development `main` and are not in the published 0.15.0
    package.

Use `--repeat COUNT` to play effects in cycles against the same input. The default is one playback;
`--repeat 3` plays three times, and `--repeat 0` keeps replaying until you press Ctrl+C.
Each playback starts a fresh effect iterator, without storing frames. With `--random-effect`, a new
effect is selected from the available pool for each playback, respecting `--include-effects` and
`--exclude-effects`; the same effect may be selected consecutively. `--seed` makes the selection
sequence repeatable. Randomly selected effects use their default configuration. Empty input remains
a no-op, and an effect that produces no frames stops rather than spinning indefinitely.

```bash title="Repeat an animation"
printf 'Hello!' | tte --repeat 3 wipe
```

```bash title="Continuous animation until Ctrl+C"
tte -i banner.txt --repeat 0 beams
```

Use `--hold SECONDS` (0 to 86400) to keep the final frame of each playback on screen before the next playback
starts or `tte` exits, including after a single or final playback. No hold follows a playback that produced no
frames.

Use `--alt-screen` to run in the terminal's alternate screen, like full-screen programs such as `less`.
The original screen and scrollback are restored when output ends, including after an error or Ctrl+C. The
final frame is not left in the terminal afterward, so combine it with `--hold` to keep the finished frame
visible first. These options suit continuous displays:

```bash title="Full-screen rotating effects with a pause on each result"
tte -i banner.txt --repeat 0 --random-effect --hold 5 --alt-screen
```

## Recording and Playback

!!! info "New in 0.16.0"

    Recording and playback are available on development `main` and are not in the published 0.15.0 package.

Use `--export FILE` to save an effect's frames in a `.tterec` file. Use `--play` to display those frames
without running the effect again. This saves CPU when you want to show the same animation repeatedly.

!!! warning "Record a finite effect"

    Export needs a last frame. An [infinitely looping effect](libguide.md#infinitely-looping-effects)
    such as `colorshift --cycles 0` keeps writing temporary data and can fill your disk. Even
    `--repeat 1` waits for that first run to finish. Press Ctrl+C to cancel an accidental export.

### Record once and play continuously

In a POSIX shell, record three color cycles. Choose a new filename if you want to keep an existing recording.

```bash
printf 'Hello!\n' | tte --export hello.tterec colorshift --cycles 3
```

When the summary appears, the file is ready. Play it until you press Ctrl+C.

```bash
tte --play hello.tterec --repeat 0
```

```text
Record   [cycle 1 → cycle 2 → cycle 3 → final gradient] → save file
Replay   [whole file] → [whole file] → [whole file] → … until Ctrl+C

With an infinite source
Record    cycle 1 → cycle 2 → cycle 3 → …                no last frame
```

ColorShift's `--cycles` controls the animation **inside** the file. Playback's `--repeat` starts the
**whole file** again, including the final gradient. Replaying it leaves the file size unchanged.

### Recording

Export renders as fast as possible without showing the animation. It prints a summary to standard error
when it finishes. An interrupted or failed recording leaves no partial file. TTE replaces an existing
file at the destination only when recording completes.

| Option | During export | During playback |
| --- | --- | --- |
| `--repeat` | A positive count records that many runs in one file. TTE rejects `0`. | Repeat the file or directory. Use `0` to loop until Ctrl+C. |
| `--frame-rate` | Set the target playback rate. TTE rejects `0`. | Override the saved rate. Use `0` to play as fast as possible. |
| `--hold` | Rejected | Pause on the last frame of each recording. |
| `--alt-screen` | Rejected | Restore the original screen when playback ends. |

You can combine `--random-effect` with a positive `--repeat` count to record a sequence of effects.
With the same input, settings and TTE version, `--seed` lets you repeat random choices when recording.
Playback reads the saved frames, so you don't need the seed to see the same animation again.

#### How timing works

Live effects measure elapsed time. If the terminal can't keep up, a timed phase such as Matrix's
`--rain-time` can show fewer frames than the recording. A seed can't control how fast the terminal draws.

During export, TTE advances a simulated clock by one frame interval per frame. At 30 FPS, 30 frames
advance that clock by one second, however long they take to render. Playing at the saved rate preserves
the intended timing. Overriding playback to 15 FPS makes those same 30 frames last two seconds.

#### Canvas and colors

A recording stores only the canvas. Canvas size, text anchoring, and color options such as `--xterm-colors`
and `--no-color` are fixed when recording. Set `--canvas-width` and `--canvas-height` explicitly, or use `0`
to match the terminal at recording time, so the recording does not depend on the input size.

### GIF and WebP

When `FILE` ends in `.gif` or `.webp`, `--export` renders the effect the same way and converts it to an
animation of the canvas instead of writing a recording. Any other extension writes a `.tterec` recording.

```bash title="Record an effect as an animated WebP"
printf 'Hello!\n' | tte --frame-rate 30 --export hello.webp wipe
```

| Extension | What you get |
| --- | --- |
| `.gif` | An animation of the canvas, with the last frame held for two seconds, at up to 50 frames per second. Colors are reduced to one palette of 255. |
| `.webp` | The same animation as a lossless animated WebP, keeping every color and frame. |

Both formats use [Pillow](https://python-pillow.org). Follow the
[development installation instructions](installation.md#installing-development-main) with Python 3.11 or later
and the `export`, `tui` or `all` extra. Installing Pillow alone cannot add `--export` to the 0.15.0 CLI.

No other programs are needed. Text is drawn in DejaVu Sans Mono, Menlo, Consolas, or Liberation Mono,
whichever is installed first, and symbols that font lacks come from another installed font that has them.
Symbols no installed font has are listed after the export.

A missing Pillow is reported before anything renders. `--frame-rate` becomes the animation's frame rate, and
`--repeat` and `--random-effect` add their playbacks to the same animation. On a terminal, a frame count
updates in place while frames render, then a line names the frames being drawn. When standard error is
redirected, only whole lines are written. An interrupted or failed conversion leaves no partial file. The
[TUI](tui.md#export) exports the same formats.

### Playback

`--play PATH` takes a recording file or a directory. For a directory, every top-level `.tterec` file plays
in filename order; other files and subdirectories are ignored. No effect name or input is needed, and
standard input is not read. The [recording table](#recording) compares export and playback options.

- `--hold SECONDS` pauses for 0 to 86400 seconds, including before the final exit. Empty recordings have no hold.
- `--shuffle` plays a directory in random order, reshuffled each repeat; `--seed` makes the order repeatable.
- `--alt-screen` plays in the terminal's alternate screen and restores the original screen and scrollback when
  playback ends, as it does for live effects.
- `--anchor-canvas` positions the recording in the terminal. Recordings of different sizes in one directory
  share a canvas sized to the largest, each anchored within it.
- `--reuse-canvas`, `--no-eol`, and `--no-restore-cursor` work as they do for live effects.

```bash title="Background display from a directory of recordings"
tte --play ~/recordings --repeat 0 --shuffle --hold 5 --alt-screen
```

Options fixed when a recording is made cannot be used with `--play`, and are rejected with an error naming
them: `--canvas-width`, `--canvas-height`, `--anchor-text`, `--xterm-colors`, `--no-color`,
`--terminal-background-color`, `--existing-color-handling`, `--tab-width`, `--wrap-text`, and
`--ignore-terminal-dimensions`. The effect-selection filters `--include-effects` and `--exclude-effects` are
rejected too. An effect name, `--random-effect`, and `--input-file` cannot be combined with `--play`. To
change any of these, record again.

Playback exits with an error if the terminal is smaller than the recorded canvas. Text attributes are reset when
playback ends.

??? note "Recording validation"

    Recordings are treated as untrusted input. Every recording is fully validated before anything is shown, and any
    invalid recording is an error. Playback writes only text and color (SGR) sequences, and rejects any recording
    that contains other control or escape sequences, has rows that do not exactly fill the recorded canvas width, or
    is corrupt, truncated, or oversized.

    A recording that changes on disk after validation stops playback with an error. Recordings larger than 256 MiB
    are not held in memory; on later passes each of their frames is checked again as it plays. A replacement with
    another valid recording with the same canvas size, frame rate, and TTE version therefore plays without an
    error, and one that is corrupt near its end can show earlier frames before playback stops. Playback ends early
    when a pass contains no frames.

## Animating Fetch Output

Animate fetch output on shell launch using screenfetch:

```bash title="Shell Fetch"
screenfetch -N | tte slide --merge
```

![Screenfetch output animated with the Slide effect](./img/application_demos/fetch_example.gif)

!!! note

    TTE is not a full terminal emulator, but it does parse common fetch-style input. Supported input includes
    SGR foreground/background colors, common cursor movement CSI sequences, carriage returns, and selected DEC
    private mode toggles for cursor visibility and line wrapping. Unsupported control sequences still fail fast with
    an error so they do not leak into the rendered animation.

## Community Effects

A community effect is a Python file supplied by another author. TTE 0.15.0 and later can
load it from your configuration directory alongside the built-in effects.

### Installing a Community Effect

!!! warning "Review the code before you copy it"

    Download the file **outside** the effects directory. Read the source and check its
    dependencies. Only install code you trust to run with your account’s permissions.

    During [discovery](effectguide/engine/loading.md#when-python-runs), TTE imports Python
    files to find effect commands. Python runs top-level statements in the file right away.
    For example, a `print()` outside any function can run even for `tte -h` or a built-in effect.
    An [open interactive interface](tui.md#developing-effects)
    can import a new or edited file as soon as it detects the change, before you select it.

Check the author's supported TTE version, license and installation notes. Install any required
packages in the same Python environment as TTE. Close any open TTE interface before copying files.

TTE looks in `$XDG_CONFIG_HOME/terminaltexteffects/effects` or, with the variable unset,
`~/.config/terminaltexteffects/effects`. Use an absolute `XDG_CONFIG_HOME` or unset it before
following these macOS and Linux commands. Replace `path/to/community_effect.py` with the
reviewed file's path. Check that its name is free in the destination directory.

```bash title="Install a community effect module"
effects_dir="${XDG_CONFIG_HOME:-$HOME/.config}/terminaltexteffects/effects"
mkdir -p "$effects_dir"
cp -i path/to/community_effect.py "$effects_dir/"
```

The file must define `get_effect_resources()` to register a command. Replace `community-effect`
below with the command name supplied by the author. It can differ from the file name.

```bash title="Inspect and run a community effect"
tte community-effect -h
printf 'Hello!\n' | tte community-effect
```

### Loading Behavior

On development `main`, if a community module fails to import or register, the CLI prints a
warning naming the file, skips it and continues. A warning cannot undo code that already ran.
TTE also skips names that conflict with installed modules, such as `random.py`. See
[community module names](effectguide/engine/loading.md#community-effects) for details.

In **0.15.0**, a failed import or registration can prevent even `tte -h` from starting.
A file can also replace an installed module of the same name during that run.

### Remove an effect or recover startup

1. Close the interactive interface. Find the `.py` file named in the warning or traceback.
   You can do this in a file manager even when TTE cannot start.
2. Move the file out of the effects directory or change its extension from `.py` to
   `.py.disabled`. This keeps a copy that TTE will skip.
3. Run `tte -h` again. The removed command should be gone. If another file fails, check
   the new error for its name.

For example, to disable the file installed above on macOS or Linux, substitute its actual file name.

```bash title="Disable a community effect without deleting it"
effects_dir="${XDG_CONFIG_HOME:-$HOME/.config}/terminaltexteffects/effects"
mv -i "$effects_dir/community_effect.py" "$effects_dir/community_effect.py.disabled"
tte -h
```

!!! note "If you cannot find the file"

    Development `main` uses `~/.config` when `XDG_CONFIG_HOME` is empty or relative.
    Version 0.15.0 uses the value as written. From the directory where startup failed,
    look under `terminaltexteffects/effects` for an empty value or under
    `<relative-path>/terminaltexteffects/effects` for a relative one.

### Sharing Effects

Browse or share projects in the [TTE Effect Show and Tell discussion category](https://github.com/ChrisBuilds/terminaltexteffects/discussions/categories/tte-effect-show-and-tell).
Include a short demo, a source repository or public Gist, supported TTE version, installation and run
steps, license, and maintenance status. A listing is a community sharing post; it does not mean the
effect is bundled with TTE or endorsed by its maintainers.

### Developing Effects

For prototypes in a repository checkout, set `TTE_DEV_EFFECTS_DIR` to a directory of effect modules. These modules
use the same `get_effect_resources()` interface. This setting is development-only: it is not available in the
released 0.15.0 CLI, must be set explicitly, and does not affect bundled shell completion. Contributors can use
`python -m tools.dev <effect>` from a checkout to load its `dev_effects/` directory.

## Reproducible Example

Run this command in Bash (including Git Bash) or a compatible POSIX shell. It pipes literal
input into Wipe, fixes the canvas, and disables colors and playback delay. Global options
precede the effect name; effect options follow it. The animation ends with `Hi`.

<!-- tte-example: cli-wipe -->
```bash
printf 'Hi' | tte --seed 16 --frame-rate 0 --no-color \
  --canvas-width 2 --canvas-height 1 --ignore-terminal-dimensions \
  wipe --final-gradient-stops ffffff --final-gradient-steps 1 --final-gradient-frames 1
```

With `--frame-rate 0`, the animation plays as fast as possible. For normal playback, choose a nonzero frame rate or
omit `--frame-rate`.
