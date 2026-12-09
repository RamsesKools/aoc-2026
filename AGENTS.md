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
Workers (see below) are the exception and never commit.

## Benchmark

This repo benchmarks AI coding agents: each model tries to one-shot each puzzle part, and I compare correctness against cost.
Cheating invalidates the run, so play fair.

### Roles

- Hub: the primary workspace. It prepares `puzzle.md` and the input, starts workers, and collects results. It never solves puzzles itself.
- Worker: an agent whose starter prompt says it is a benchmark run. One agent, one model, one puzzle part, one fresh session.

### Worker rules

These override the Git and Starting a puzzle sections above.

- Solve only from `puzzle.md` and the input already in this workspace.
- No internet: no web search or fetch tools, no `curl`/`wget`, no looking up AoC solutions, write-ups, forums or repos.
- Stay in this workspace: never read paths outside it, and never inspect other worktrees, branches or refs (`git branch`, `git log --all`, `git worktree`, `git show <ref>`, `git fetch`, `gh`).
- Don't read `results/` or any `runs/` folder.
- Iterate on your own, using the examples in `puzzle.md` as tests. You can't submit answers, so don't ask me for hints or confirmation.
- Don't commit, push, or open PRs. Leave the solution as uncommitted files in `days/dayNN/`; the hub collects them.
- If you come across someone else's solution or an answer, stop and report it instead of using it.

### Hub rules

- Give every worker the same starter prompt, instructions and effort level, and record the model and effort.
- Start workers from `main` with only `puzzle.md` committed, and copy the input into the worker's `inputs/dayNN/`.
- Don't pull any results into `main` until every worker for that day has finished.
- Store aggregated outcomes and codeburn cost under `results/`. Never commit raw transcripts, they contain puzzle input.
