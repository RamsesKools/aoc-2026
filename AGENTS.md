# AGENTS.md

Advent of Code 2026 solutions in Python.
See [README.md](README.md) for the layout and commands.

## Starting a puzzle

Before any solution code, add the puzzle explanation as `days/dayNN/puzzle.md`.

1. Given a puzzle URL, download the page once with `curl -A "puzzle-reader"` into a temporary directory.
   Don't use a fetch tool that summarizes the text.
2. Convert the puzzle text to markdown, keeping the wording, examples and emphasis.
   Add the source URL and leave out site navigation and login text.
3. Part Two needs a login, so ask me to paste it and append it under `## Part Two`.

## Puzzle data

- Commit `puzzle.md`, so the code still makes sense if the AoC site is gone.
- Never commit puzzle inputs.
- Don't fetch puzzle inputs: I save them with `scripts/save_input.py` to `inputs/dayNN/puzzle_input.txt`.

## Git

This is a solo project, so work straight on `main` without branches or pull requests.
You can commit to `main` after each milestone without asking.
Push only when I ask.
