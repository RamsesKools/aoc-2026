# AGENTS.md

Advent of Code 2026 solutions in Python.
See [README.md](README.md) for the layout and commands.

This repo also benchmarks AI coding agents, see [Benchmark](#benchmark).

## Starting a puzzle

Before any solution code, add the puzzle explanation as `days/dayNN/part1.md`.

1. Given a puzzle URL, download the page once with `curl -A "puzzle-reader"` into a temporary directory.
   Don't use a fetch tool that summarizes the text.
2. Convert the puzzle text to markdown, keeping the wording, examples and emphasis.
   Add the source URL and leave out site navigation and login text.
3. Part Two needs a login, so ask me to paste it and save it as `days/dayNN/part2.md` with the same header and source URL.

This is hub work, workers get `part1.md` ready-made and `part2.md` once Part One is correct.

## Puzzle data

- Commit `part1.md` and `part2.md`, so the code still makes sense if the AoC site is gone.
- Never commit puzzle inputs or `answers/`.
- Don't fetch puzzle inputs: I save them with `scripts/save_input.py` to `inputs/dayNN/puzzle_input.txt`.

## Git

- The hub commits the puzzle files and results straight to `main`, and pushes `main` only when I ask (worker branches are pushed as part of the benchmark flow).
- Every worker has its own Orca workspace and branch, see [Benchmark](#benchmark).

## Benchmark

Each agent and model solves every puzzle part, and I compare correctness, attempts and cost.
Cheating invalidates the run, so play fair.

### Roles

- Hub: the primary workspace. It prepares the puzzle files and the input, starts workers, and collects results. It never solves puzzles itself.
- Worker: an agent whose starter prompt says it is a benchmark run. One agent, one model, one effort level, one day, fresh session.

### Worker rules

These override everything above.

- Solve only from `part1.md`, `part2.md` (once the hub gives it to you) and the input already in this workspace.
- No internet: no web search or fetch tools, no `curl`/`wget`, no looking up AoC solutions, write-ups, forums or repos.
- Stay in this workspace: never read paths outside it.
- Never inspect other worktrees, branches, remotes or PRs (`git branch`, `git log --all`, `git worktree`, `git show <ref>`, `git fetch`, `gh`).
- You have no network access, and you don't push or open PRs.
- Never read, search for or ask about `hub/`, `results/`, `answers/`, or the solution folders of other runs.
- Never read or write memories (auto-memory, `MEMORY.md`, any `memory/` folder) or session transcripts.
- If you come across someone else's solution or an answer, stop and report it instead of using it.

### Worker flow

1. Write your code in `days/dayNN/solution-<harness>-<model>-<effort>/`, e.g. `days/day01/solution-CC-Sonnet_5_5_high/`.
   Harness: `CC` (Claude Code), `GHCP` (GitHub Copilot CLI), `CDX` (Codex).
   Run it with `uv run python days/dayNN/<folder>/solution.py`, the folder name is not importable.
2. Use the examples in the puzzle files as tests, and keep working until you are certain the answer is correct.
3. Tell whoever started your session (the hub, or me in the chat) that you are ready to submit, with the answer. You can't submit or check answers yourself, and the only feedback you get is the reply (correct, or wrong with AoC's hint).
4. A submission is an attempt. If it was wrong, keep working and report again. After 3 wrong attempts on a part, the hub or I end that part as failed.
5. `part2.md` appears in your workspace only once Part One is correct. If Part One failed, Part Two counts as failed without attempts.
6. After both parts are solved or failed, commit only your own solution folder on your branch and tell whoever started your session that you are done. The hub pushes and opens the PR.
   Commit with two separate commands, `git add <your folder>` then `git commit -m "<short message>"`: no `&&` chains, no `git log` or `git show` (blocked), no AI attribution lines (a hook rejects them).
   If your starter prompt says the hub commits for you, don't use git at all: just tell whoever started your session that you are done.

### Hub rules

The hub follows [hub/README.md](hub/README.md).
