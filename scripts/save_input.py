"""Save the clipboard as a day's puzzle input (macOS only)."""

import argparse
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("day", type=int, choices=range(1, 13), metavar="day")
    parser.add_argument("-f", "--force", action="store_true", help="overwrite existing input")
    args = parser.parse_args()

    text = subprocess.run(["pbpaste"], capture_output=True, text=True, check=True).stdout
    if not text.strip():
        raise SystemExit("Clipboard has no text.")

    path = ROOT / "inputs" / f"day{args.day:02}" / "puzzle_input.txt"
    if path.exists() and not args.force:
        raise SystemExit(f"{path.relative_to(ROOT)} already exists, use --force to overwrite.")

    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text.rstrip("\n") + "\n")

    lines = text.rstrip("\n").splitlines()
    print(f"Saved {len(lines)} lines to {path.relative_to(ROOT)}, first line: {lines[0][:60]!r}")


if __name__ == "__main__":
    main()
