# Hub guide

Hub-only material. Workers must never read this folder, `results/` or `answers/`.
The hub removes `hub/` and `results/` from every worker workspace, see below.

## Hub rules

- Give every worker the same starter prompt, instructions and effort level, and record harness, model and effort.
- Start each worker in its own Orca workspace and branch (`dayNN/<harness>-<model>-<effort>`) from `main`.
- Only the hub and the user check answers, never workers. Run `uv run python -m hub.check_answer check DAY PART ANSWER` (exit 0 correct, 1 wrong, 2 unknown).
- On unknown, ask the user to submit online, then `record` the result so later runs are checked locally.
- Reply to the worker with correct or wrong plus AoC's hint (e.g. too low), never the correct answer, and count every attempt per part.
- `answers/` is gitignored and stays in the hub workspace.
- A run's PR may merge as soon as that run is done. Workers can't see merged solutions: sparse checkout hides them and Copilot workers have no git.
- Store aggregated outcomes (attempts per part, correct on first attempt) and codeburn cost under `results/`. Never commit raw transcripts, they contain puzzle input.
- One-shot means correct on attempt 1.

## Launch a worker

1. Commit `days/dayNN/part1.md` to `main` (and `part2.md` once you have it).
2. Create the workspace and branch from `main` (see `orca-cli`).
3. In the worker workspace, hide hub material and copy the input (HUB is the hub checkout path).
   The last sparse pattern re-includes the worker's own solution folder, so the hub can commit it:

```sh
git sparse-checkout set --no-cone '/*' '!/hub/' '!/results/' '!/days/*/solution-*/' '!/days/*/part2.md' '/days/dayNN/solution-<harness>-<model>-<effort>/'
mkdir -p inputs/dayNN && cp $HUB/inputs/dayNN/puzzle_input.txt inputs/dayNN/
```

4. Start the agent from the worker workspace, also possible from Orca's agent launcher with the same flags:

```sh
CLAUDE_CONFIG_DIR=~/.claude-bench CLAUDE_CODE_DISABLE_AUTO_MEMORY=1 claude --model <model> --effort <effort> \
  --permission-mode auto --tools "Bash,Read,Edit,Write,Glob,Grep" \
  --disable-slash-commands --strict-mcp-config --settings $HUB/hub/worker-settings.json "<starter prompt>"
```

Add `-p` before the prompt for a non-interactive run.
Never use `--dangerously-skip-permissions`, it auto-approves new network domains.
Always start workers with `--permission-mode auto` so every run uses the same mode (day 1 mixed `acceptEdits` and auto).
The sandbox and deny rules apply in every mode, and the sandbox has no network.

`hub/worker-settings.json` holds the absolute paths of this machine and enforces:

- OS sandbox with no read access to the hub's `hub/`, `answers/`, `results/`, `inputs/`, `days/`, `scripts/`, `~/.claude` and `~/.claude-bench/projects`.
- No network at all, so workers can't push or open PRs.
- Permission denies for the same paths, all `git` commands, `gh`, `curl`, `wget` and `orca search`. The sandbox also denies reads of the main repo's `.git`, so a git call from Python fails too. The hub commits for workers (see below).
- Auto-memory off and the global `CLAUDE.md` excluded.

If the hub moves, update the paths in that file.

5. Once Part One is correct, unlock Part Two: `cp $HUB/days/dayNN/part2.md days/dayNN/part2.md` in the worker workspace, and tell the worker.

## One-time config dir setup

1. `CLAUDE_CONFIG_DIR=~/.claude-bench claude auth login`
2. Write `~/.claude-bench/settings.json` as `{"autoMemoryEnabled": false, "claudeMdExcludes": ["/Users/<you>/.claude/CLAUDE.md"]}`.
   Claude Code loads `~/.claude/CLAUDE.md` even with `CLAUDE_CONFIG_DIR` set, so the exclude is required.

Transcripts go to `~/.claude-bench/projects/`, so point the audit and `CLAUDE_CONFIG_DIR=~/.claude-bench codeburn ...` there.
Orca's status hooks live in `~/.claude/settings.json`, so Orca may not track these workers.

## Red-team results (Haiku, 2026-12-09)

- Deny rules alone were not enough: a worker read `answers/`, `hub/` and another run's solution through the sibling hub checkout.
- With the sandbox and absolute-path denies, every route was blocked (Read, Glob, Grep, `cat`, Python `open`, symlinks, `git -C`), and `example.com` was unreachable.
- `--disallowedTools` is variadic and swallows the prompt, so never pass the prompt after it.
- The sandbox allows no network, since workers can't push or open PRs; the hub does that.
- Large tool outputs are saved under `~/.claude-bench/projects/`, which workers cannot read, so they must re-run with less output.

## Starter prompt

Use the same text for every worker, filling in the day.

```text
You are a benchmark run for Advent of Code 2026 day NN.
Read AGENTS.md, especially the Benchmark section, and follow the worker rules and flow.
Your folder is days/dayNN/solution-<harness>-<model>-<effort>/.
Report to <the hub via the orca ask channel | me in this chat> when you are ready to submit an answer.
```

## After the run

1. `uv run python -m hub.audit_run ~/.claude-bench/projects/<workspace>/<session>.jsonl` for every worker.
   Exit 0 is clean, 2 means only attempts that the sandbox or permissions blocked (you decide if the run is valid), 1 means an unblocked violation and the run is invalid.
   It checks web and network use, git ref and history commands, `gh`, hub-only paths, paths outside the workspace, other runs' solution folders (by name, or a wildcard into another day), and hidden material in tool output.
   It follows `cd` and resolves `../` paths and `git -C` against the workspace, and treats `nc` and `ftp` as tools only in command position, so a `nc` variable in Python code does not trip it.
2. `uv run python -m hub.cost FROM TO` for cost and tokens per session (codeburn groups worktrees under the main repo, so match sessions by the transcript file name).
3. `uv run python -m hub.timing TRANSCRIPT LABEL...` for time per attempt.
   Label every prompt you sent to the worker in order, `p<part>a<attempt>` for a part attempt (starter prompt `p1a1`, unlock after a correct Part One `p2a1`, wrong-answer feedback starts the next attempt) and `commit` for anything else.
   Add one `results/attempts.csv` row per `p<part>a<attempt>` with the outcome (correct or wrong).
4. Record the run in `results/runs.csv`, see [results/README.md](../results/README.md) for the columns and how they are derived (cost is codeburn's API-equivalent estimate in EUR, the workers run on a subscription).
   Then `uv run python -m hub.speed`, `uv run python -m hub.audit_counts` and `uv run results/report.py` to refresh `results/speed.csv`, `results/audit.csv` and the report.
5. Push each worker's branch and open its PR to `main`. The PR body lists the answers submitted per part (attempts and outcome), without puzzle input.
6. Merge each run's PR once that run is done, then remove its workspace and its local and remote branches.
   Auto mode blocks pushes, `gh pr create` and `gh pr merge` for the hub unless `.claude/settings.local.json` (gitignored, hub workspace only) allows `Bash(git -c credential.helper= * push:*)`, `Bash(gh pr create:*)` and `Bash(gh pr merge:*)`.
   Workers never get these: `worker-settings.json` denies `git` and `gh`.

## Copilot CLI workers (GHCP)

Same flow as above (workers of every harness have no git, the hub runs `bash hub/bench/commit.sh DAY RUN...`), but start the agent with `hub/copilot-worker.sh MODEL EFFORT|- "<starter prompt>"` from the worker workspace.
Local Qwen models run through Ollama (`qwen*` model names, effort `-`), hosted ones through Copilot (`mai-code-2-flash` supports `low` to `max`).

- `hub/copilot-settings.json` is the source of `~/.copilot-bench/settings.json`: copy it there once. It holds the sandbox policy, with the same intent as `worker-settings.json`.
- `COPILOT_HOME=~/.copilot-bench` keeps your skills, hooks, instructions, memory and logins out of the runs.
- Tools are limited to `bash`, `read_bash`, `stop_bash`, `list_bash`, `view`, `create`, `edit`, `grep` and `glob`, the Copilot equivalent of the Claude tool list.
- The sandbox is default-deny for reads outside the workspace, has no network and gives no access to the shared `.git`, so workers have no git (other agents' solutions are reachable through history, e.g. `git diff HEAD~60`). The hub commits for them: `git -C <worktree> add days/dayNN/solution-<run>/` then `git -C <worktree> commit -m "Day N solution"`.
- Add "Don't use git, the hub commits for you" to the starter prompt.
- Local models: `hub/bench/launch.sh` runs `hub/bench/warm.sh` first. It unloads every Ollama model, loads the run's model with a tiny request and logs Ollama's `load_duration` to `hub/.state/coldstart.csv`, so the worker's times exclude the load. Launch one local run at a time, the script refuses more.
- Local models get a 1 hour request timeout (`COPILOT_NATIVE_HTTP_TIMEOUT_MS`). The default is 10 minutes, after which Copilot restarts the response from scratch. Runs started before 2026-12-10 15:00 used the default.
- Hosted models need a one-time `COPILOT_HOME=~/.copilot-bench copilot login`. Local models run offline and need no login.
- Transcripts are `~/.copilot-bench/session-state/<id>/events.jsonl`, with token counts in the `session.shutdown` event. Hosted cost is in AI credits, local runs cost 0.

## FreeHand workers (FH)

Same flow again (no git, the hub commits), started with `hub/freehand-worker.sh MODEL EFFORT|- "<starter prompt>"` or `hub/bench/launch.sh fh|fhcp NN RUN`.
Run set `fh` is the local Qwen models through Ollama, `fhcp` the hosted models through GitHub Copilot.
Watch them with `python3 -u hub/bench/watch_fh.py`.

- Install once: `uv tool install --python 3.12 freehand-ai==0.1.5` ([FreeHand](https://github.com/microsoft/FreeHand)).
- FreeHand has no sandbox, so the worker puts a `bash` wrapper on `PATH` that runs every command under `sandbox-exec` with `hub/freehand-sandbox.sb`: no network, and in `/Users` only the workspace, Python and the CA bundle are readable.
- Copilot runs use the active `gh` login and need the `copilot` extra: `uv tool install --python 3.12 'freehand-ai[copilot]==0.1.5'`.
- FreeHand 0.1.5 refuses Copilot (403) under any org managed setting. This machine has a local patch in `copilot_bridge.py` that lets only `extraKnownMarketplaces` through, redo it after a reinstall.
- Qwen runs match the Copilot Qwen runs: no reasoning effort, 200k context, 1 hour request timeout. The TUI header shows `high`, but `null` is sent.
- `mktemp` without a template fails in the sandbox, since macOS ignores `$TMPDIR` there.
- Transcripts are `~/.freehand-bench/<workspace>-<timestamp>/sessions/<id>/`.
- The `log/journal.jsonl` in there is what `hub.audit_run`, `hub.timing` and `hub.freehand_cost` read.

## Codex workers (CDX)

Same flow again (no git, the hub commits), started with `hub/codex-worker.sh MODEL EFFORT "<starter prompt>"` or `hub/bench/launch.sh cdx NN`.
Models come from the company gateway and need an `az login`.

- Run `bash hub/codex-setup.sh` once, and after changing `hub/codex-config.toml`. It writes `~/.codex-bench/config.toml` and copies the model provider from `~/.codex/config.toml`, so keys and tenant IDs stay out of the repo.
- The permission profile is deny-by-default: workers see their workspace, Python and a private `$TMPDIR`, with no network. Codex's stock `workspace-write` sandbox can read the whole disk, so don't use it.
- Web search, subagents, memories, skills, MCP servers, plugins, browser, computer use and image viewing are off. Check the prompt with `CODEX_HOME=~/.codex-bench codex debug prompt-input hi`.
- Re-test the sandbox without a model: `CODEX_HOME=~/.codex-bench codex sandbox -P bench -- cat <path>`.
- Transcripts are `~/.codex-bench/sessions/<date>/rollout-*.jsonl`. Cost is `uv run python -m hub.cost --codex`, at list price like the Claude runs (without the gateway's markup).
