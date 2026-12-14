# Advent of Code 2026

I didn't solve these puzzles, a whole bunch of AI agents did!
This repo is my benchmark of coding harnesses, LLMs and effort levels on [Advent of Code 2026](https://adventofcode.com/2026), with solutions in Python.

## The goal

Give every contestant the same puzzles under the same rules, and compare:

- Correctness: is the answer right, and on which attempt (3 max per part)?
- Cost: tokens, plus money or AI credits.
- Time: wall clock per attempt.

## The contestants

| Harness | Code | Models |
| --- | --- | --- |
| Claude Code | `CC` | Claude Haiku, Sonnet, Opus |
| Codex | `CDX` | GPT Luna, Terra, Sol |
| GitHub Copilot CLI | `GHCP` | Gemini, MAI Code, local Qwen (Ollama) |
| [FreeHand](https://github.com/microsoft/FreeHand) | `FH` | Claude, GPT, Gemini, MAI Code, local Qwen (Ollama) |

One run is one harness, model and effort level on one day, in a fresh session.

## How it works

I use [Orca](https://github.com/stablyai/orca) to run agents side by side, split into two roles:

- The **hub** is an AI agent in the main checkout that runs the show, but never solves a puzzle.
- A **worker** is a contestant, alone in its own git worktree and branch.

### What the hub does

1. Saves the puzzle text as `days/dayNN/part1.md` (I save my puzzle input myself).
2. Creates a worktree per run, hides everything a worker shouldn't see, and copies in the input.
3. Starts each worker with the same [starter prompt](hub/README.md#starter-prompt).
4. Checks submitted answers and replies only "correct" or "wrong" (plus AoC's hint). If it doesn't know the answer yet, I submit it on the AoC site.
5. Unlocks Part Two once Part One is correct.
6. Audits the transcript for cheating, and records attempts, time and cost in [results/](results/README.md).
7. Commits the worker's code, opens a PR, merges it and cleans up.

The full playbook is in the [hub guide](hub/README.md), and the worker rules are in [AGENTS.md](AGENTS.md#benchmark).

## No cheating, no baggage

A benchmark is only fair if a worker can't peek at answers, and doesn't bring along my personal setup (global instructions, skills, memories, MCP servers).

Every worker gets:

- A sparse checkout without `hub/`, `results/`, other runs' solutions, or `part2.md` (until unlocked).
- A sandbox without network access, so no googling the solution.
- No git, because other solutions are hiding in the history.
- A separate harness home directory, away from my daily config.

Each harness needs its own tricks:

| Harness | Clean setup | Sandbox |
| --- | --- | --- |
| `CC` | `~/.claude-bench` config dir, global `CLAUDE.md` excluded, no memory, skills or MCP, only file and shell tools | [Claude Code sandbox and deny rules](hub/worker-settings.json) |
| `CDX` | `~/.codex-bench` home, no web search, memory, skills, MCP, plugins or subagents | [Deny-by-default permission profile](hub/codex-config.toml) |
| `GHCP` | `~/.copilot-bench` home, no memory or built-in MCPs, only file and shell tools | [Copilot sandbox policy](hub/copilot-settings.json) |
| `FH` | Fresh home for every run | FreeHand has none, so every shell command is wrapped in [macOS `sandbox-exec`](hub/freehand-sandbox.sb) |

Trust, but verify: [`hub/audit_run.py`](hub/audit_run.py) scans every transcript afterwards, and a run with an unblocked violation is invalid.
I [red-teamed the setup](hub/README.md#red-team-results-haiku-2026-12-09) first, and some workers still [tried to peek](results/notes.md#peeking-at-earlier-solutions).

## Results

Twelve days, 48 contestants and 576 runs, see [REPORT.md](results/REPORT.md) for the rest.

- 550 of the 576 runs (95%) got every part right on the first try.
- Cheapest: GPT Luna 6 low via FreeHand, EUR 0.06 over all 12 days.
- Fastest: Haiku 5.5 via Anthropic, 221 tokens/s.
- Day 12 has only Part One, so it counts once in the totals.

![Cost, FreeHand vs vendor harness](results/charts/cost.svg)

![Days with a failure or a retry](results/charts/misses.svg)

- [REPORT.md](results/REPORT.md): charts on tokens, cost, effort, failures, harnesses and speed, with takeaways. Hover and filters are in [report.html](results/report.html).
- [runs.csv](results/runs.csv): one row per run, with correctness, tokens and cost.
- [attempts.csv](results/attempts.csv): one row per submitted answer, with timing.
- [audit.csv](results/audit.csv): audit finding counts per run.
- [notes.md](results/notes.md): the stories behind the numbers, like a local model grinding for 7 hours on one puzzle.

## What's where

| Path | Contents |
| --- | --- |
| `days/dayNN/part1.md`, `part2.md` | Puzzle text |
| `days/dayNN/solution-<harness>-<model>-<effort>/` | One run's code, as the worker wrote it |
| `hub/` | Hub guide, worker launchers, sandbox configs, audit and cost scripts |
| `results/` | Benchmark outcomes |
| `scripts/` | Helper to save puzzle input |
| `inputs/`, `answers/` | Gitignored, so not in this repo |

## Running a solution

Copy your puzzle input and save it to `inputs/day01/puzzle_input.txt` (macOS only):

```sh
uv run python -m scripts.save_input 1
```

Then pick a contestant and run it:

```sh
uv run python days/day01/solution-CC-Sonnet_5_5_high/solution.py
```

The sandbox configs and hub scripts have paths from my machine hardcoded, so adjust those if you want to run the benchmark yourself.
