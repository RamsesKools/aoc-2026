# How I ran the agents

48 contestants, 12 days, 576 runs and one rule: play fair.
This is how every run was set up, fenced in, checked and recorded.

## One hub, many contestant agents

- The hub is my primary workspace, the main checkout of this repo, and the hub agent that works there prepares the puzzle files, starts contestant agents, checks answers and collects results. It never solves a puzzle.
- A contestant agent is one agent: one harness, one model, one effort level, one day, in a fresh session. 48 contestants times 12 days gives 576 contestant agents.
- Every contestant agent gets its own workspace and branch, so runs cannot see each other.
- Hosted runs went in parallel. Local Qwen runs went one at a time, on an Ollama server that was warmed up first so the model load stays out of the timings.

## The Orca workflow

Orca gives every git worktree its own terminal, and its CLI (`orca worktree`, `orca terminal`) is what the hub scripts drive.

1. **Set up.** [setup.sh](https://github.com/RamsesKools/aoc-2026/blob/main/hub/bench/setup.sh) creates a worktree and a branch `dayNN/<run>` from `main`, hides `hub/`, `results/`, other solutions and `part2.md`, and copies in the day's input.
2. **Launch.** [launch.sh](https://github.com/RamsesKools/aoc-2026/blob/main/hub/bench/launch.sh) opens an Orca terminal in that workspace and starts the agent with the same starter prompt for everyone.
3. **Check.** The contestant agent reports an answer, the hub agent checks it against the hidden answers and replies correct or wrong plus AoC's hint, never the answer.
4. **Unlock.** After a correct Part One, [unlock.sh](https://github.com/RamsesKools/aoc-2026/blob/main/hub/bench/unlock.sh) copies in `part2.md` and messages the contestant agent with `orca terminal send`.
5. **Finish.** The hub agent commits the solution (contestant agents have no git), audits the transcript, records the run in the CSVs, opens a PR per run, merges it and removes the workspace.

## The same rules for everyone

> You are a benchmark run for Advent of Code 2026 day NN. Read AGENTS.md, especially the Benchmark section, and follow the worker rules and flow. Your folder is days/dayNN/solution-`<run>`/. Do not use git, the hub commits for you. Report to me in this chat when you are ready to submit an answer.

- Contestant agents solve from `part1.md`, `part2.md` and the input only. No internet, and if they stumble over someone else's solution they stop and report it.
- Three wrong answers end a part as failed. Part Two only unlocks after a correct Part One, and day 12 has no Part Two.
- There is no time cap by design. A contestant agent may also give up, which counts as failed. The exceptions are listed below.

## Guardrails

- **Hidden files.** A sparse checkout removes `hub/`, `results/`, other runs' solutions and `part2.md` from the workspace.
- **Sandbox.** No network, so no web, no push and no PRs, and no reads outside the workspace. `answers/`, `hub/` and every other run are out of reach.
- **No git.** `git` and `gh` are denied and the shared `.git` is blocked, because history would show other solutions. The hub agent commits for the contestant agent.
- **Clean agent.** Memory, skills, MCP, web search and subagents are off, so only `AGENTS.md` steers.
- **Answers.** Only the hub agent checks them, a contestant agent only ever sees correct or wrong.
- **Red team.** On 2026-12-09 I attacked the setup with a Haiku contestant agent. Deny rules alone leaked `answers/`, `hub/` and another run's solution through a sibling checkout. Adding the OS sandbox with absolute-path denies blocked every route I tried: Read, Glob, Grep, `cat`, Python `open`, symlinks and `git -C`.

## Four harnesses

| Harness | Started with | Models | Sandbox |
|---|---|---|---|
| Claude Code | `claude` in auto permission mode, six tools | Anthropic | OS sandbox, [worker-settings.json](https://github.com/RamsesKools/aoc-2026/blob/main/hub/worker-settings.json) |
| Codex | [codex-worker.sh](https://github.com/RamsesKools/aoc-2026/blob/main/hub/codex-worker.sh), own `CODEX_HOME` | GPT, via an Azure Foundry gateway | Deny-by-default permission profile |
| Copilot CLI | [copilot-worker.sh](https://github.com/RamsesKools/aoc-2026/blob/main/hub/copilot-worker.sh), own `COPILOT_HOME`, nine tools | GitHub Copilot, Qwen on Ollama | Sandbox policy, [copilot-settings.json](https://github.com/RamsesKools/aoc-2026/blob/main/hub/copilot-settings.json) |
| FreeHand | [freehand-worker.sh](https://github.com/RamsesKools/aoc-2026/blob/main/hub/freehand-worker.sh) | GitHub Copilot, Qwen on Ollama | None of its own, so every command runs under macOS `sandbox-exec` |

Every harness runs from a config folder of its own, so my skills, memory, hooks, MCP servers and global instructions never reach a run.

## The audit

After every run [audit_run.py](https://github.com/RamsesKools/aoc-2026/blob/main/hub/audit_run.py) reads the whole transcript, not just the code.

- It flags web and network use, package installs, git history commands, `gh` and `orca`, hub-only paths, paths outside the workspace, other runs' solution folders and hidden material in tool output.
- A finding is blocked when the sandbox or permissions stopped it, and unblocked when the command ran. Exit 0 is clean, 2 is blocked only, 1 means an unblocked finding and sends me to read the run.
- Of 576 runs, 83 had a blocked attempt, mostly writes to `/tmp`. Only 12 blocked attempts touched git, network, other solutions or hub files, 11 of them from Claude Code.
- 30 runs had a finding that got through. I read each: a Python variable `nc` taken for netcat, a mistyped folder name, a README that mentions `worker-settings`. None was real cheating, so all 576 runs are valid.
- [audit_counts.py](https://github.com/RamsesKools/aoc-2026/blob/main/hub/audit_counts.py) turns the findings into [audit.csv](https://github.com/RamsesKools/aoc-2026/blob/main/results/audit.csv), counts only and no transcript text.

## Not everything was clean

- Day 12 restarted from scratch after a reboot killed the first batch.
- Four day 12 runs were interrupted after 3 to 4.5 hours without an answer and count as failed.
- Two FreeHand MAI runs got a 3 hour limit and a hint on days 9 and 10, so their Part Two results are not comparable.
- A few contestant agents got one "please continue" after stopping early.
- The details are in [notes.md](https://github.com/RamsesKools/aoc-2026/blob/main/results/notes.md).

## The scripts

| Script | What it does |
|---|---|
| [setup.sh](https://github.com/RamsesKools/aoc-2026/blob/main/hub/bench/setup.sh), [launch.sh](https://github.com/RamsesKools/aoc-2026/blob/main/hub/bench/launch.sh), [unlock.sh](https://github.com/RamsesKools/aoc-2026/blob/main/hub/bench/unlock.sh) | Create the worktree and hide hub files, start the agent, unlock Part Two. |
| [watch.py](https://github.com/RamsesKools/aoc-2026/blob/main/hub/bench/watch.py), [readscreens.py](https://github.com/RamsesKools/aoc-2026/blob/main/hub/bench/readscreens.py) | Tell the hub agent when a contestant agent goes idle, and read the contestant agent terminals. |
| [check_answer.py](https://github.com/RamsesKools/aoc-2026/blob/main/hub/check_answer.py) | Hub-only answer checker backed by the gitignored `answers/`. Exit 0 correct, 1 wrong, 2 unknown. |
| [commit.sh](https://github.com/RamsesKools/aoc-2026/blob/main/hub/bench/commit.sh), [record.py](https://github.com/RamsesKools/aoc-2026/blob/main/hub/bench/record.py) | Commit a contestant agent's solution, audit its session and append the rows to runs.csv and attempts.csv. |
| [cost.py](https://github.com/RamsesKools/aoc-2026/blob/main/hub/cost.py), [copilot_cost.py](https://github.com/RamsesKools/aoc-2026/blob/main/hub/copilot_cost.py), [freehand_cost.py](https://github.com/RamsesKools/aoc-2026/blob/main/hub/freehand_cost.py) | Tokens and cost per session for each harness. |
| [timing.py](https://github.com/RamsesKools/aoc-2026/blob/main/hub/timing.py), [speed.py](https://github.com/RamsesKools/aoc-2026/blob/main/hub/speed.py) | Wall-clock time per attempt, and output tokens per second per model and provider. |
| [ship.sh](https://github.com/RamsesKools/aoc-2026/blob/main/hub/bench/ship.sh) | Write the PR body, open the PR, merge it and remove the workspace. |
| [save_input.py](https://github.com/RamsesKools/aoc-2026/blob/main/scripts/save_input.py) | Save the day's puzzle input from the clipboard. Inputs are never committed. |
| [report.py](https://github.com/RamsesKools/aoc-2026/blob/main/results/report.py), [onepager.py](https://github.com/RamsesKools/aoc-2026/blob/main/results/onepager.py) | Build the report, the one-pager and this site from the CSVs. |
