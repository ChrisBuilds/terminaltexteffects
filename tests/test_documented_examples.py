"""Execute a small set of actual documented examples; do not copy their code into tests."""

from __future__ import annotations

import inspect
import os
import re
import shutil
import subprocess
import sys
from dataclasses import fields
from pathlib import Path
from textwrap import indent

import pytest

from terminaltexteffects.__main__ import build_parser

PROJECT_ROOT = Path(__file__).resolve().parents[1]


def example(source: str, identifier: str, language: str) -> str:
    """Select one explicit marker followed immediately by a standalone fenced code block."""
    marker = f"<!-- tte-example: {identifier} -->"
    if source.count(marker) != 1:
        message = f"Expected exactly one documentation marker {marker}"
        raise ValueError(message)
    selected = source.split(marker, 1)[1].lstrip("\n")
    match = re.match(rf"```{re.escape(language)}\n(.*?)\n```(?:\n|$)", selected, re.DOTALL)
    if match is None:
        message = f"Expected a complete {language} fence immediately after {marker}"
        raise ValueError(message)
    return match.group(1) + "\n"


def environment(outside: Path) -> dict[str, str]:
    """Use this installation and an empty config directory instead of personal prototypes/profiles."""
    env = {
        key: value
        for key, value in os.environ.items()
        if key not in {"PYTHONPATH", "PYTHONHOME", "TTE_DEV_EFFECTS_DIR", "BASH_ENV", "ENV"}
    }
    env["XDG_CONFIG_HOME"] = str(outside / "empty-config")
    env["PYTHONUTF8"] = "1"
    env["PATH"] = str(Path(sys.executable).parent) + os.pathsep + env.get("PATH", "")
    return env


def rendered_text(output: str) -> str:
    """Remove CSI formatting/cursor sequences for semantic text assertions."""
    return re.sub(r"\x1b\[[0-?]*[ -/]*[@-~]", "", output).strip()


def test_documented_config_attributes() -> None:
    """Check the built-in effect config summaries that supply the reference attribute tables."""
    _, effects = build_parser(include_user_effects=False)
    for name, (_, config) in effects.items():
        _, heading, summary = (inspect.getdoc(config) or "").partition("Attributes:")
        if heading:
            documented = set(re.findall(r"^    `?(\w+)`? \(", summary, re.MULTILINE))
            options = {field.name for field in fields(config)} - {"parser_spec"}
            assert documented == options, name


def run_python_example(script: str, tmp_path: Path) -> str:
    """Run the exact documented library example outside the checkout with a bounded timeout."""
    result = subprocess.run(  # noqa: S603 - Run the explicitly selected repository example, no shell.
        [sys.executable, "-I", "-c", script],
        cwd=tmp_path,
        env=environment(tmp_path),
        capture_output=True,
        text=True,
        encoding="utf-8",
        timeout=10,
        check=False,
    )
    assert result.returncode == 0, result.stderr
    return result.stdout


@pytest.mark.parametrize(("columns", "lines"), [(2, 1), (120, 40)])
def test_canvas_wrap_example(tmp_path: Path, columns: int, lines: int) -> None:
    """The fixed headless canvas gives the pictured rows in small and large terminals."""
    source = (PROJECT_ROOT / "docs/effectguide/engine/canvas.md").read_text(encoding="utf-8")
    script = f'import os\nos.environ.update(COLUMNS="{columns}", LINES="{lines}")\n'
    script += example(source, "canvas-wrap", "python")
    assert run_python_example(script, tmp_path).splitlines() == [
        "['ABCD', '    ', '    ']",
        "['ABCD', 'EF  ', '    ']",
    ]


def test_canvas_order_example(tmp_path: Path) -> None:
    """Check off-canvas selection without depending on a particular shuffle."""
    source = (PROJECT_ROOT / "docs/effectguide/engine/characters.md").read_text(encoding="utf-8")
    script = example(source, "canvas-order", "python")
    script += """
assert sample == [group[0] for group in groups]
outside = terminal.get_characters(added_chars=True, order="row_top_to_bottom", canvas_only=False)
assert "".join(character.input_symbol for character in outside) == "ABX"
assert outside == terminal.get_characters(added_chars=True)
inside = terminal.get_characters_grouped(added_chars=True, order="random", canvas_only=True)
assert sorted(group[0].input_symbol for group in inside) == ["A", "B"]
"""
    row, sample = run_python_example(script, tmp_path).splitlines()
    assert row == "AB"
    assert sorted(sample) == ["A", "B", "X"]


def test_segment_trace(tmp_path: Path) -> None:
    """Compare the callback columns and tick positions with the two plotted traversals."""
    source = (PROJECT_ROOT / "docs/effectguide/engine/events.md").read_text(encoding="utf-8")
    script = example(source, "segment-trace", "python")
    assert run_python_example(script, tmp_path).splitlines() == [
        "speed 1 steps 4",
        "SEGMENT_ENTERED 3 at 1",
        "end tick 1 at 2",
        "end tick 2 at 3",
        "SEGMENT_EXITED 3 at 3",
        "SEGMENT_ENTERED 5 at 3",
        "end tick 3 at 4",
        "SEGMENT_EXITED 5 at 5",
        "PATH_COMPLETE at 5",
        "end tick 4 at 5",
        "speed 10 steps 0",
        "PATH_COMPLETE at 5",
        "end tick 1 at 5",
    ]


def test_chained_travel(tmp_path: Path) -> None:
    """Replace Travel's setup loop as instructed and check the pause and return trip."""
    guide = PROJECT_ROOT / "docs/effectguide"
    source = (guide / "engine/motion.md").read_text(encoding="utf-8")
    loop = example(source, "travel-chain", "python")
    travel = (guide / "examples/travel/travel.py").read_text(encoding="utf-8")
    start = travel.index("        for character in self.terminal.get_characters():")
    end = travel.index("    def __next__", start)
    script = travel[:start] + indent(loop, "        ") + travel[end:]
    script += """
effect = Travel("X")
effect.terminal_config.canvas_width = 5
effect.terminal_config.ignore_terminal_dimensions = True
effect.terminal_config.no_color = True
effect.terminal_config.frame_rate = 0
for frame in effect:
    print(frame.index("X") + 1)
"""
    assert run_python_example(script, tmp_path).splitlines() == list("233454321")


def test_library_example(tmp_path: Path) -> None:
    """The Wipe example ends with the full input."""
    script = example((PROJECT_ROOT / "docs/libguide.md").read_text(encoding="utf-8"), "library-wipe", "python")
    script += """
assert all(len(frame) == 2 and "\\x1b" not in frame for frame in frames)
assert frames[-1] == "Hi"
"""
    assert run_python_example(script, tmp_path) == "Hi\n"


def test_bounded_colorshift_example(tmp_path: Path) -> None:
    """Check the numbered snapshots and resume the same iterator after the recipe stops."""
    source = (PROJECT_ROOT / "docs/cookbook.md").read_text(encoding="utf-8")
    script = example(source, "bounded-colorshift", "python")
    script += """
reference = iter(effect)
for _ in range(3):
    next(reference)
assert next(frames) == next(reference)
"""
    output = run_python_example(script, tmp_path)
    assert rendered_text(output) == "1\nHi\n12\n2\nHi\n12\n3\nHi\n12"
    rows = output.splitlines()
    for index, rgb in enumerate(("255;204;102", "162;212;178", "68;221;255")):
        for row in rows[index * 3 + 1 : index * 3 + 3]:
            assert f"\x1b[38;2;{rgb}m" in row


def test_spray_speed_example(tmp_path: Path) -> None:
    """The two documented speed ranges produce the pictured frames."""
    source = (PROJECT_ROOT / "docs/effects/spray.md").read_text(encoding="utf-8")
    script = example(source, "spray-speed", "python")
    assert run_python_example(script, tmp_path) == example(source, "spray-frames", "text")


def test_cli_example(tmp_path: Path) -> None:
    """Exercise documented piping, global/effect arguments, output, and terminal restoration."""
    bash = shutil.which("bash")
    if bash is None:
        if os.environ.get("TTE_REQUIRE_DOC_EXAMPLES") == "1":
            pytest.fail("Code quality requires Bash for the documented CLI example")
        pytest.skip("Documented POSIX CLI example requires Bash")
    script = example((PROJECT_ROOT / "docs/appguide.md").read_text(encoding="utf-8"), "cli-wipe", "bash")
    env = environment(tmp_path)
    entry = shutil.which("tte", path=env["PATH"])
    assert entry is not None
    assert Path(entry).parent.resolve() == Path(sys.executable).parent.resolve()
    result = subprocess.run(  # noqa: S603 - Intentional execution of the explicit Bash documentation example.
        [bash, "--noprofile", "--norc", "-o", "pipefail", "-c", script],
        cwd=tmp_path,
        env=env,
        capture_output=True,
        text=True,
        encoding="utf-8",
        timeout=10,
        check=False,
    )
    assert result.returncode == 0, result.stderr
    assert rendered_text(result.stdout).endswith("Hi"), result.stdout
    assert "\x1b[?25l" in result.stdout
    assert "\x1b[?25h" in result.stdout


@pytest.mark.parametrize(
    "source",
    [
        "```python\nprint('unmarked')\n```\n",
        "<!-- tte-example: demo -->\n<!-- tte-example: demo -->\n",
        "<!-- tte-example: demo -->\n```bash\necho wrong-language\n```\n",
        "<!-- tte-example: demo -->\n```python\nprint('unterminated')\n",
    ],
)
def test_invalid_example_selection_fails(source: str) -> None:
    """Missing/duplicate markers and bad fences fail rather than execute unrelated prose."""
    with pytest.raises(ValueError, match="Expected"):
        example(source, "demo", "python")


def test_selection_does_not_include_adjacent_blocks() -> None:
    """Unselected examples and explanatory text must not be executed."""
    source = "```python\nfirst()\n```\n<!-- tte-example: demo -->\n```python\nselected()\n```\n```python\nlast()\n```\n"
    assert example(source, "demo", "python") == "selected()\n"
