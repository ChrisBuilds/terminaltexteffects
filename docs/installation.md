# Installation

## Choose a version

- **Published release (0.15.0)** requires Python 3.8 or later. Choose this for built-in effects in the
  shell or a Python application. The core package has no third-party dependencies.
- **[Development `main`](#installing-development-main)** requires Python 3.9.2 or later. Choose this for the
  interactive interface, recording, playback and image export. Use Python 3.11 or later for GIF and WebP.

These guides follow development `main`, which can change between releases. Use a terminal with ANSI support.
See [Support and Compatibility](support.md) for platform details.

## System Application

Choose one method. pipx and uv keep the application in its own Python environment.

=== "pipx"

    ```bash
    pipx install terminaltexteffects
    ```

=== "uv"

    ```bash title="Install"
    uv tool install terminaltexteffects
    ```

    ```bash title="Run without installing"
    uv tool run terminaltexteffects -h
    ```

=== "Nix (flakes)"

    ```bash title="Create a shell with TTE"
    nix shell github:ChrisBuilds/terminaltexteffects
    ```

    ```bash title="Run directly"
    echo 'terminaltexteffects is awesome' | nix run github:ChrisBuilds/terminaltexteffects -- beams
    ```

    These commands use development `main` and require the `nix-command` and `flakes` features. See the
    [README](https://github.com/ChrisBuilds/terminaltexteffects#installation) for pinning a release, flake inputs,
    and classic Nix.

=== "pip"

    ```bash
    python3 -m pip install terminaltexteffects
    ```

    Use a virtual environment. If your shell cannot find `tte`, run the module with the same Python interpreter:

    ```sh
    printf 'Hello, terminal!\n' | python3 -m terminaltexteffects wipe
    ```

Try [your first animation](index.md#your-first-animation) to check the installation.

Optionally, enable [shell completion](./appguide.md#shell-completion) for effect names and options.

[Application Usage](./appguide.md){ .md-button }

## Library

When installed as a library, TerminalTextEffects can be imported to produce animations in your Python applications.

=== "pip"

    ```bash
    pip install terminaltexteffects
    ```

=== "uv"

    ```bash
    uv add terminaltexteffects
    ```

[Library Usage](./libguide.md){ .md-button }

## Installing Development `main`

The published 0.15.0 package has no `tui`, `export` or `all` extra. To try these features, install Git and
use one of the commands below with Python 3.11 or later. If you already have the stable app, use the fresh
virtual environment option to keep both installations separate.

=== "pipx"

    ```sh
    pipx install 'terminaltexteffects[all] @ git+https://github.com/ChrisBuilds/terminaltexteffects.git@main'
    ```

=== "uv"

    ```sh
    uv tool install 'terminaltexteffects[all] @ git+https://github.com/ChrisBuilds/terminaltexteffects.git@main'
    ```

=== "pip in a virtual environment"

    Create and activate a new environment in your project directory.

    ```sh title="macOS or Linux"
    python3 -m venv .venv
    source .venv/bin/activate
    ```

    ```powershell title="Windows PowerShell"
    py -m venv .venv
    .\.venv\Scripts\Activate.ps1
    ```

    ```sh
    python -m pip install 'terminaltexteffects[all] @ git+https://github.com/ChrisBuilds/terminaltexteffects.git@main'
    ```

The `all` extra includes the [interactive interface](tui.md) and [GIF and WebP export](appguide.md#gif-and-webp).
For image export alone, replace `[all]` with `[export]`. The `[tui]` extra also installs Pillow on Python 3.11
and later. For just the core development package, including recording and playback, omit `[all]`.

Run `tte -h` and look for `--tui` and `--export`. Both builds can report 0.15.0, so the version alone cannot
distinguish them. With the extras installed, run `tte` in a terminal to open the editor or try an image export:

```sh
echo "Hello, terminal!" | tte --export hello.webp wipe
```

This saves the animation as `hello.webp` in the current directory. Choose a new filename to keep an existing file.
