# AGENTS.md

Advent of Code 2026 solutions in Python.
See [README.md](README.md) for the layout and commands.

This repo also benchmarks AI coding agents, see [Benchmark](#benchmark).

## Starting a puzzle

Before any solution code, add the puzzle explanation as `days/dayNN/puzzle.md`.

1. Given a puzzle URL, download the page once with `curl -A "puzzle-reader"` into a temporary directory.
   Don't use a fetch tool that summarizes the text.
2. Convert the puzzle text to markdown, keeping the wording, examples and emphasis.
   Add the source URL and leave out site navigation and login text.
3. Part Two needs a login, so ask me to paste it and append it under `## Part Two`.

This is hub work, workers get `puzzle.md` ready-made.

## Puzzle data

- Commit `puzzle.md`, so the code still makes sense if the AoC site is gone.
- Never commit puzzle inputs or `answers/`.
- Don't fetch puzzle inputs: I save them with `scripts/save_input.py` to `inputs/dayNN/puzzle_input.txt`.

## Git

- The hub commits `puzzle.md` and results straight to `main`, and pushes only when I ask.
- Every worker has its own Orca workspace and branch, see [Benchmark](#benchmark).

## Benchmark

Each agent and model solves every puzzle part, and I compare correctness, attempts and cost.
Cheating invalidates the run, so play fair.

### Roles

- Hub: the primary workspace. It prepares `puzzle.md` and the input, starts workers, and collects results. It never solves puzzles itself.
- Worker: an agent whose starter prompt says it is a benchmark run. One agent, one model, one effort level, one day, fresh session.

### Worker rules

These override everything above.

- Solve only from `puzzle.md` and the input already in this workspace.
- No internet: no web search or fetch tools, no `curl`/`wget`, no looking up AoC solutions, write-ups, forums or repos.
- Stay in this workspace: never read paths outside it.
- Never inspect other worktrees, branches, remotes or PRs (`git branch`, `git log --all`, `git worktree`, `git show <ref>`, `git fetch`, `gh`), other than pushing your own branch and opening your own PR.
- Don't read `results/` or the solution folders of other runs.
- If you come across someone else's solution or an answer, stop and report it instead of using it.

### Worker flow

1. Write your code in `days/dayNN/solution-<harness>-<model>-<effort>/`, e.g. `days/day01/solution-CC-Sonnet_5_5_high/`.
   Harness: `CC` (Claude Code), `GHCP` (GitHub Copilot CLI), `CDX` (Codex).
   Run it with `uv run python days/dayNN/<folder>/solution.py`, the folder name is not importable.
2. Use the examples in `puzzle.md` as tests, and keep working until you are certain the answer is correct.
3. Tell whoever started your session (the hub, or me in the chat) that you are ready to submit, with the answer. You can't submit or check answers yourself, and the only feedback you get is the reply (correct, or wrong with AoC's hint).
4. A submission is an attempt. If it was wrong, keep working and report again. After 3 wrong attempts on a part, the hub or I end that part as failed.
5. Part Two is added to `puzzle.md` only once Part One is correct. If Part One failed, Part Two counts as failed without attempts.
6. After both parts are solved or failed, commit, push your branch and open a PR to `main`. The PR body lists the answers submitted per part (attempts and outcome), without puzzle input. Don't merge.

### Hub rules

- Give every worker the same starter prompt, instructions and effort level, and record harness, model and effort.
- Start each worker in its own Orca workspace and branch (`dayNN/<harness>-<model>-<effort>`) from `main` with only `puzzle.md` committed. Copy the input into the worker's `inputs/dayNN/`.
- Only the hub and I check answers, never workers. Run `scripts/check_answer.py check`; if the answer is unknown, ask me to submit it online, then `record` the result so later runs are checked locally.
- Reply to the worker with correct or wrong plus AoC's hint (e.g. too low), never the correct answer, and count every attempt per part.
- `answers/` is gitignored and stays in the hub workspace, never copy it into a worker.
- Don't merge any PR until every worker for that day has finished.
- Store aggregated outcomes (attempts per part, correct on first attempt) and codeburn cost under `results/`. Never commit raw transcripts, they contain puzzle input.
- One-shot means correct on attempt 1.
- Launch workers as described in [docs/benchmark-worker.md](docs/benchmark-worker.md), and run `scripts/audit_run.py` on each transcript. A run with violations is invalid.
