---
title: How I ran the agents
reader: true
---
# How I ran the agents

48 contestants, 12 days, @@runs@@ runs and one rule: play fair.

A benchmark of coding agents is only worth something if nobody can peek.
So most of the work in this project went into fencing runs in, and much less into running them.
This page walks through how a run is set up, what a contestant agent can and cannot see, how I checked afterwards that nobody cheated, and where things did not go to plan.

## One hub, many contestant agents

The hub is my primary workspace, the main checkout of this repo, and the hub agent that works there prepares the puzzle files, starts the contestant agents, checks their answers and collects the results.
The one thing it never does is solve a puzzle.

A contestant agent is the opposite: one agent with one harness, one model and one effort level, working on one day in a fresh session.
48 contestants times 12 days makes @@runs@@ contestant agents, and every one of them gets its own workspace and its own branch, so runs cannot see each other.
Hosted models ran in parallel.
Local Qwen runs went one at a time on an Ollama server that I warmed up first, so loading the model stays out of the timings.

@@fig:roles@@

## The Orca workflow

Orca gives every git worktree its own terminal, and its CLI (`orca worktree`, `orca terminal`) is what the hub scripts drive.
A run goes through five steps.

@@fig:flow@@

It starts with [setup.sh](https://github.com/RamsesKools/aoc-2026/blob/main/hub/bench/setup.sh), which creates a worktree and a branch `dayNN/<run>` from `main`.
It also hides `hub/`, `results/`, other solutions and `part2.md`, and copies in the day's input.
Then [launch.sh](https://github.com/RamsesKools/aoc-2026/blob/main/hub/bench/launch.sh) opens an Orca terminal in that workspace and starts the agent with the same starter prompt for everyone.

When the contestant agent reports an answer, the hub agent checks it against the hidden answers and replies with correct or wrong, plus AoC's hint.
It never reveals the answer itself.
After a correct Part One, [unlock.sh](https://github.com/RamsesKools/aoc-2026/blob/main/hub/bench/unlock.sh) copies in `part2.md` and nudges the contestant agent with `orca terminal send`.

Once both parts are solved or failed, the hub agent takes over again.
It commits the solution (contestant agents have no git), audits the transcript, records the run in the CSVs, opens a PR per run, merges it and removes the workspace.

## The same rules for everyone

Every contestant agent starts from the same short prompt:

> You are a benchmark run for Advent of Code 2026 day NN. Read AGENTS.md, especially the Benchmark section, and follow the worker rules and flow. Your folder is days/dayNN/solution-`<run>`/. Do not use git, the hub commits for you. Report to me in this chat when you are ready to submit an answer.

The rules in `AGENTS.md` are simple.
Contestant agents solve from `part1.md`, `part2.md` and the input only, with no internet, and if they stumble over someone else's solution they stop and report it.
Three wrong answers end a part as failed, and Part Two only unlocks after a correct Part One.
Day 12 has no Part Two.

There is no time cap, by design.
A contestant agent may also give up, which counts as failed.
The exceptions are listed further down.

## Guardrails

Rules in a prompt are not enough, so the setup enforces them in layers.

@@fig:layers@@

The outer layer is the sandbox: no network, so no web, no push and no PRs, and no reads outside the workspace.
`answers/`, `hub/` and every other run are out of reach.
Inside it, permissions deny `git` and `gh`, because the shared `.git` would show history with other solutions, and the hub agent commits for the contestant agent instead.
Memory, skills, MCP, web search and subagents are switched off, so only `AGENTS.md` steers the agent.
A sparse checkout then removes `hub/`, `results/`, other runs' solutions and `part2.md` from the workspace itself.
Only the hub agent checks answers, and a contestant agent only ever sees correct or wrong.

I did not trust this on faith.
On 2026-12-09 I attacked the setup with a Haiku contestant agent.
Deny rules alone leaked `answers/`, `hub/` and another run's solution through a sibling checkout.
Adding the OS sandbox with absolute-path denies blocked every route I tried: Read, Glob, Grep, `cat`, Python `open`, symlinks and `git -C`.

## Four harnesses

The same four layers had to be built for four different harnesses, each with its own way of configuring permissions.

| Harness | Started with | Models | Sandbox |
|---|---|---|---|
| Claude Code | `claude` in auto permission mode, six tools | Anthropic | OS sandbox, [worker-settings.json](https://github.com/RamsesKools/aoc-2026/blob/main/hub/worker-settings.json) |
| Codex | [codex-worker.sh](https://github.com/RamsesKools/aoc-2026/blob/main/hub/codex-worker.sh), own `CODEX_HOME` | GPT, via an Azure Foundry gateway | Deny-by-default permission profile |
| Copilot CLI | [copilot-worker.sh](https://github.com/RamsesKools/aoc-2026/blob/main/hub/copilot-worker.sh), own `COPILOT_HOME`, nine tools | GitHub Copilot, Qwen on Ollama | Sandbox policy, [copilot-settings.json](https://github.com/RamsesKools/aoc-2026/blob/main/hub/copilot-settings.json) |
| FreeHand | [freehand-worker.sh](https://github.com/RamsesKools/aoc-2026/blob/main/hub/freehand-worker.sh) | GitHub Copilot, Qwen on Ollama | None of its own, so every command runs under macOS `sandbox-exec` |

Every harness runs from a config folder of its own, so my skills, memory, hooks, MCP servers and global instructions never reach a run.

## Where the models came from

Every harness needed its own way in to the models, so the same model sometimes ran through more than one route.

Claude Code used my Anthropic Claude Code subscription and ran the Claude models, nothing else.
Codex used an Azure Foundry gateway as its back-end for its GPT models.
The gateway needs an Azure login, and a separate `CODEX_HOME` keeps its config away from my everyday Codex setup.

Copilot CLI and FreeHand both used GitHub Copilot as the back-end for the hosted models, billed to my own GitHub login.
That is the only route to the Gemini and MAI models.
FreeHand also ran the Claude and GPT models through Copilot, so those models ran twice: once in their own vendor harness, and once in the lean one.
Copilot CLI has the Copilot sign-in built in.
FreeHand talks to Copilot through the official Copilot SDK, set up as described in the [FreeHand Copilot docs](https://github.com/microsoft/FreeHand/blob/main/docs/copilot.md): install the `copilot` extra, sign in once, and pick the provider in the config.

The two local Qwen models ran on Ollama on my laptop, behind an OpenAI compatible endpoint at `127.0.0.1:11434`.
Both Copilot CLI and FreeHand were pointed at that endpoint, with no reasoning effort and a one hour request timeout, so the two harnesses saw the same setup.

| Harness | Where the models ran | Login |
|---|---|---|
| Claude Code | Anthropic, via my Claude Code subscription | Claude Code sign-in |
| Codex | Azure Foundry gateway, GPT models | `az login` |
| Copilot CLI | GitHub Copilot, plus Qwen on Ollama | `copilot login` |
| FreeHand | GitHub Copilot via the Copilot SDK, plus Qwen on Ollama | GitHub login |

## How cost was estimated

The cost of a run is a list price, not a bill.
The agents ran on subscriptions and an Azure Foundry gateway, so nothing was charged per token.
Instead I count the tokens each session used and price them as if they went through the API.
The four harnesses leave different traces, so the estimate comes from two sources that I combined into one number in EUR.

Claude Code and Codex write full session transcripts.
[codeburn](https://github.com/getagentseal/codeburn) reads them, splits the tokens into input, output, reasoning, cache write and cache read, and prices each call from a public model price table, in EUR.
For Claude Code it reads the benchmark config folder, so my own sessions never mix in.
Codex goes through an Azure Foundry gateway, which names its models `ai4ci-gpt-6-luna` and so on.
Codeburn does not know those names, so a throwaway config maps each one back to the public model name and the gateway runs get priced at list price, like the Claude runs.
This is what [cost.py](https://github.com/RamsesKools/aoc-2026/blob/main/hub/cost.py) does.

Copilot CLI and FreeHand run on GitHub Copilot, which bills in AI credits instead of euros.
Copilot CLI writes a usage record for every model call, including the credits it charged, and [copilot_cost.py](https://github.com/RamsesKools/aoc-2026/blob/main/hub/copilot_cost.py) sums those.
FreeHand logs only the tokens per call, so [freehand_cost.py](https://github.com/RamsesKools/aoc-2026/blob/main/hub/freehand_cost.py) prices them itself from the Copilot list prices of 2026-12-11, in credits per million tokens for input, cache write, cache read and output.
It follows two quirks of that price list: the MAI Code 2 Flash prices include a 50% launch promo, and Haiku 5.5 costs more once a prompt passes 100k tokens.
Local Qwen on Ollama costs nothing, so those runs count as 0.

| Harness | Source of the cost | Unit | How |
|---|---|---|---|
| Claude Code | codeburn | EUR | Transcript tokens times list price |
| Codex | codeburn | EUR | Same, with the gateway model names mapped to public ones |
| Copilot CLI | Copilot usage records | AI credits | Credits charged per call, summed |
| FreeHand | Copilot list prices | AI credits | Logged tokens times the credit price table |

To put everything on one scale, a credit is worth USD 0.01 and USD 1 is EUR 0.92123, so the cost in EUR of a Copilot CLI or FreeHand run is its credits times 0.0092123.
The cost of a run covers both parts, and the cost of a contestant is the sum over its 12 days.

These are two different sources, so their prices do not have to agree exactly.
That is fine for the big differences in the results, such as a small model against a large one, but a gap of a few percent between two harnesses is within the noise.

## The audit

After every run, [audit_run.py](https://github.com/RamsesKools/aoc-2026/blob/main/hub/audit_run.py) reads the whole transcript, not just the code.
It flags web and network use, package installs, git history commands, `gh` and `orca`, hub-only paths, paths outside the workspace, other runs' solution folders and hidden material in tool output.

Each finding is either blocked, when the sandbox or permissions stopped it, or unblocked, when the command ran.
Exit code 0 means clean, 2 means blocked only, and 1 means an unblocked finding, which sends me to read the run myself.

@@fig:audit@@

Of @@runs@@ runs, @@blocked@@ had at least one blocked attempt, mostly writes to `/tmp`.
Only 12 blocked attempts touched git, network, other solutions or hub files, and 11 of them came from Claude Code.
Another @@through@@ runs had a finding that got through.
I read each of them: a Python variable `nc` mistaken for netcat, a mistyped folder name, a README that mentions `worker-settings`.
None was real cheating, so all @@runs@@ runs are valid.

[audit_counts.py](https://github.com/RamsesKools/aoc-2026/blob/main/hub/audit_counts.py) turns the findings into [audit.csv](https://github.com/RamsesKools/aoc-2026/blob/main/results/audit.csv), counts only and no transcript text.

## Not everything was clean

A project like this never runs perfectly.
Day 12 restarted from scratch after a reboot killed the first batch, and four day 12 runs were interrupted after 3 to 4.5 hours without an answer, so they count as failed.
Two FreeHand MAI runs got a 3 hour limit and a hint on days 9 and 10, which makes their Part Two results not comparable.
A few contestant agents also got a single "please continue" after stopping early.
The details are in [notes.md](https://github.com/RamsesKools/aoc-2026/blob/main/results/notes.md).

## The scripts

Everything above is driven by small scripts, all in the repo.

| Script | What it does |
|---|---|
| [setup.sh](https://github.com/RamsesKools/aoc-2026/blob/main/hub/bench/setup.sh), [launch.sh](https://github.com/RamsesKools/aoc-2026/blob/main/hub/bench/launch.sh), [unlock.sh](https://github.com/RamsesKools/aoc-2026/blob/main/hub/bench/unlock.sh) | Create the worktree and hide hub files, start the agent, unlock Part Two. |
| [watch.py](https://github.com/RamsesKools/aoc-2026/blob/main/hub/bench/watch.py), [readscreens.py](https://github.com/RamsesKools/aoc-2026/blob/main/hub/bench/readscreens.py) | Tell the hub when a worker goes idle, and read the worker terminals. |
| [check_answer.py](https://github.com/RamsesKools/aoc-2026/blob/main/hub/check_answer.py) | Hub-only answer checker backed by the gitignored `answers/`. Exit 0 correct, 1 wrong, 2 unknown. |
| [commit.sh](https://github.com/RamsesKools/aoc-2026/blob/main/hub/bench/commit.sh), [record.py](https://github.com/RamsesKools/aoc-2026/blob/main/hub/bench/record.py) | Commit a worker's solution, audit its session and append the rows to runs.csv and attempts.csv. |
| [cost.py](https://github.com/RamsesKools/aoc-2026/blob/main/hub/cost.py), [copilot_cost.py](https://github.com/RamsesKools/aoc-2026/blob/main/hub/copilot_cost.py), [freehand_cost.py](https://github.com/RamsesKools/aoc-2026/blob/main/hub/freehand_cost.py) | Tokens and cost per session for each harness. |
| [timing.py](https://github.com/RamsesKools/aoc-2026/blob/main/hub/timing.py), [speed.py](https://github.com/RamsesKools/aoc-2026/blob/main/hub/speed.py) | Wall-clock time per attempt, and output tokens per second per model and provider. |
| [ship.sh](https://github.com/RamsesKools/aoc-2026/blob/main/hub/bench/ship.sh) | Write the PR body, open the PR, merge it and remove the workspace. |
| [save_input.py](https://github.com/RamsesKools/aoc-2026/blob/main/scripts/save_input.py) | Save the day's puzzle input from the clipboard. Inputs are never committed. |
| [report.py](https://github.com/RamsesKools/aoc-2026/blob/main/results/report.py), [onepager.py](https://github.com/RamsesKools/aoc-2026/blob/main/results/onepager.py) | Build the report, the one-pager and this site from the CSVs. |
