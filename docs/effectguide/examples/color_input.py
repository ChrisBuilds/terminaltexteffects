"""Create the colored text for Paint and MySpray."""

from pathlib import Path

line = "\033[38;2;255;80;80mTerminal\033[38;2;80;220;80mText\033[38;2;80;140;255mEffects\033[0m TerminalTextEffects\n"
Path("color_input.txt").write_bytes((line * 8).encode("ascii"))
