# Effect Guide

This guide teaches you to write your own TerminalTextEffects (TTE) effects. It explains how the engine works,
then walks you through building a complete effect and sharing it with other TTE users.

!!! note "TTE version"

    This guide follows development `main` toward 0.16.0. Engine APIs can change between releases; check the
    [changelog](../changelog.md) for breaking changes before updating an effect to a newer TTE.

## Who this guide is for

You know Python and want to make an effect: a new way for text to arrive on, move around, or leave the terminal.
You don't need to know anything about TTE's internals. Maintainers adding built-in effects follow the same guide, and
then the [promotion checklist](https://github.com/ChrisBuilds/terminaltexteffects/blob/main/dev_effects/README.md#promotion-checklist).

## How the guide is organized

``` mermaid
flowchart LR
    start[Start here] --> engine[The Engine]
    start --> writing[Writing Effects]
    writing -- each step links --> engine
    engine --> reference[API Reference]
    writing --> reference
```

- **The Engine** explains each part of TTE: what it does, how it is designed, and what it can't do. Read it in order
  or come back to a chapter when you need it.
- **Writing Effects** is hands-on. Its tutorial rebuilds the built-in [Spray](../effects/spray.md) effect from an
  empty file, one step per page, and each step links the engine chapter it relies on.
- The **Reference** section, generated from the source, lists every class and function. This guide links to it
  instead of repeating signatures.

The guide only uses public APIs: names exported by the `terminaltexteffects` package and the public modules under
`terminaltexteffects.engine` and `terminaltexteffects.utils`. Anything whose name starts with an underscore is
internal and can change without notice.

## Set up a project

Use a fresh terminal in an empty directory with Python 3.9.2 or later. Keep this directory open for the
guide. The commands below install development TTE and pytest together, even if you already use pipx for
the published CLI. The published 0.15.0 release lacks some APIs used here.

### Create the environment

=== "POSIX shell"

    ```sh
    python3 -m venv .venv
    . .venv/bin/activate
    export XDG_CONFIG_HOME="$PWD/config"
    mkdir -p "$XDG_CONFIG_HOME/terminaltexteffects/effects"
    ```

=== "PowerShell on Windows"

    ```powershell
    py -m venv .venv
    .\.venv\Scripts\Activate.ps1
    $env:XDG_CONFIG_HOME = Join-Path $PWD 'config'
    New-Item -ItemType Directory -Force config\terminaltexteffects\effects
    ```

In either shell, install the packages and check that both commands run.

```sh
python -m pip install 'https://github.com/ChrisBuilds/terminaltexteffects/archive/refs/heads/main.zip' pytest
python -m terminaltexteffects -h
python -m pytest --version
```

Look for `--export` in the help to confirm you have the development CLI. Throughout the guide, `tte` is
short for `python -m terminaltexteffects` in this environment. If you reopen the terminal, return to the
project directory, activate the environment and set `XDG_CONFIG_HOME` again.

### Where files go

```text
your project/
├── .venv/
├── config/terminaltexteffects/effects/
│   ├── myspray.py            tutorial, one version at a time
│   └── travel.py             optional engine example
├── tutorial_input.txt        Step 1
├── concept_input.txt         engine and pattern examples
├── color_input.txt           Color and Step 7
└── test_myspray.py           Step 7
```

You'll add these files as you go. The **community effects directory** in this guide is
`config/terminaltexteffects/effects`. TTE imports Python files there at startup, so put only trusted effect
modules there. Keep tests and input files in the project root and run commands from there.

Setting `XDG_CONFIG_HOME` redirects configuration for other programs in this shell too. Close the shell
when finished to go back to your usual settings. See [community effects](../appguide.md#community-effects)
to install an effect outside this project.

## Shared example input

For the engine and pattern examples, save these lines as `concept_input.txt` in the project root.
If you're going straight to MySpray, skip this file and use the shorter input in Step 1.

```text title="concept_input.txt"
--8<-- "docs/effectguide/examples/concept_input.txt"
```

## Where to start

New to TTE effects? Start with [Architecture](engine/architecture.md), then follow the tutorial from
[Step 1: Scaffold](tutorial/01-scaffold.md). The tutorial and engine chapters are written to be read side by side.
