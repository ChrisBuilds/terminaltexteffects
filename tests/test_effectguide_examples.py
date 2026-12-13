"""Run every Effect Guide example effect so the guide's code can't drift from the engine API."""

from __future__ import annotations

import os
import re
import shutil
import subprocess
import sys
from pathlib import Path

import pytest

from tools import render_demos

PROJECT_ROOT = Path(__file__).resolve().parents[1]
EXAMPLES = PROJECT_ROOT / "docs" / "effectguide" / "examples"
ANSI_ESCAPE = re.compile(r"\x1b(\[[0-?]*[ -/]*[@-~]|[78])")
EXAMPLE_DIRS = sorted(
    path
    for path in EXAMPLES.iterdir()
    if path.is_dir() and any("def get_effect_resources" in module.read_text() for module in path.glob("*.py"))
)


def test_every_example_has_a_guide_demo() -> None:
    """Each example directory is rendered by `render_demos.py --guide`, so its visual can be regenerated."""
    demo_dirs = {demo.effects_dir for demo in render_demos.GUIDE_DEMOS.values()}
    assert set(EXAMPLE_DIRS) <= demo_dirs


@pytest.mark.parametrize("name", list(render_demos.GUIDE_DEMOS))
def test_guide_demo_runs(name: str, tmp_path: Path) -> None:
    """Each guide demo plays to completion on its documented input and leaves that input on screen."""
    demo = render_demos.GUIDE_DEMOS[name]
    env = {
        key: value
        for key, value in os.environ.items()
        if key not in {"PYTHONPATH", "PYTHONHOME", "TTE_DEV_EFFECTS_DIR"}
    }
    env |= {"XDG_CONFIG_HOME": str(tmp_path), "PYTHONUTF8": "1"}
    if demo.effects_dir is not None:
        # Use community discovery, which rejects module names that shadow installed modules.
        effects = tmp_path / "terminaltexteffects" / "effects"
        effects.mkdir(parents=True)
        for module in demo.effects_dir.glob("*.py"):
            shutil.copy(module, effects)
    result = subprocess.run(  # noqa: S603 - Runs this checkout's CLI with fixed arguments.
        [
            sys.executable,
            "-m",
            "terminaltexteffects",
            "--input-file",
            str(demo.input_file),
            "--frame-rate",
            "0",
            *demo.tte_args,
            demo.effect,
            *demo.effect_args,
        ],
        cwd=tmp_path,
        env=env,
        capture_output=True,
        text=True,
        encoding="utf-8",
        timeout=60,
        check=False,
    )
    assert result.returncode == 0, result.stderr
    final_text = ANSI_ESCAPE.sub("", result.stdout)
    for line in ANSI_ESCAPE.sub("", demo.input_file.read_text(encoding="utf-8")).splitlines():
        assert line in final_text


def test_color_input_matches_documented_script(tmp_path: Path) -> None:
    """The colored input file is what the script shown in the Color chapter writes."""
    subprocess.run(  # noqa: S603 - Runs the documented script with a fixed path.
        [sys.executable, str(EXAMPLES / "color_input.py")],
        cwd=tmp_path,
        check=True,
        timeout=60,
    )
    assert (tmp_path / "color_input.txt").read_text() == (EXAMPLES / "color_input.txt").read_text()


def test_documented_myspray_tests_pass(tmp_path: Path) -> None:
    """The tests in tutorial step 7 pass when run as the page says, with the effect's directory on the path."""
    shutil.copy(EXAMPLES / "myspray_tests" / "test_myspray.py", tmp_path)
    effects = Path("config/terminaltexteffects/effects")
    (tmp_path / effects).mkdir(parents=True)
    shutil.copy(EXAMPLES / "myspray_step7" / "myspray.py", tmp_path / effects)
    env = {
        key: value
        for key, value in os.environ.items()
        if key not in {"PYTHONPATH", "PYTHONHOME", "TTE_DEV_EFFECTS_DIR"}
    }
    result = subprocess.run(
        [sys.executable, "-m", "pytest", "-o", "pythonpath=config/terminaltexteffects/effects", "test_myspray.py"],
        cwd=tmp_path,
        env=env,
        capture_output=True,
        text=True,
        encoding="utf-8",
        timeout=120,
        check=False,
    )
    assert result.returncode == 0, result.stdout + result.stderr
    assert "17 passed" in result.stdout


def test_guide_pages_show_rendered_guide_demos() -> None:
    """Every guide demo appears in the docs and every referenced guide demo has been rendered."""
    pages = (PROJECT_ROOT / "docs").rglob("*.md")
    shown = {name for page in pages for name in re.findall(r"img/effectguide/(\w+)_demo\.webp", page.read_text())}
    assert shown == set(render_demos.GUIDE_DEMOS)
    for name in shown:
        assert (PROJECT_ROOT / "docs" / "img" / "effectguide" / f"{name}_demo.webp").is_file()


@pytest.mark.skipif(sys.version_info < (3, 13), reason="argparse wraps usage lines differently before 3.13")
@pytest.mark.parametrize("help_file", sorted(EXAMPLES.glob("*/help.txt")), ids=lambda path: path.parent.name)
def test_documented_help_matches(help_file: Path, tmp_path: Path) -> None:
    """Help text shown in the guide is what `tte <effect> -h` prints for that example."""
    env = {key: value for key, value in os.environ.items() if key not in {"PYTHONPATH", "PYTHONHOME"}}
    env |= {"TTE_DEV_EFFECTS_DIR": str(help_file.parent), "XDG_CONFIG_HOME": str(tmp_path), "COLUMNS": "100"}
    module = next(help_file.parent.glob("*.py"))
    command = module.stem
    result = subprocess.run(  # noqa: S603 - Runs this checkout's CLI with fixed arguments.
        [sys.executable, "-m", "terminaltexteffects", command, "-h"],
        cwd=tmp_path,
        env=env,
        capture_output=True,
        text=True,
        encoding="utf-8",
        timeout=60,
        check=False,
    )
    assert result.returncode == 0, result.stderr
    assert result.stdout == help_file.read_text(encoding="utf-8")
