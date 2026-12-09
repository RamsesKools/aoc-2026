# Hub guide

Hub-only material. Workers must never read this folder, `results/` or `answers/`.
The hub removes `hub/` and `results/` from every worker workspace, see below.

## Hub rules

- Give every worker the same starter prompt, instructions and effort level, and record harness, model and effort.
- Start each worker in its own Orca workspace and branch (`dayNN/<harness>-<model>-<effort>`) from `main` with only `puzzle.md` committed.
- Only the hub and the user check answers, never workers. Run `uv run python -m hub.check_answer check DAY PART ANSWER` (exit 0 correct, 1 wrong, 2 unknown).
- On unknown, ask the user to submit online, then `record` the result so later runs are checked locally.
- Reply to the worker with correct or wrong plus AoC's hint (e.g. too low), never the correct answer, and count every attempt per part.
- `answers/` is gitignored and stays in the hub workspace.
- Don't merge any PR until every worker for that day has finished.
- Store aggregated outcomes (attempts per part, correct on first attempt) and codeburn cost under `results/`. Never commit raw transcripts, they contain puzzle input.
- One-shot means correct on attempt 1.

## Prepare the worker workspace

1. Commit `days/dayNN/puzzle.md` to `main`.
2. Create the workspace and branch from `main` (see `orca-cli`).
3. Copy the input to `inputs/dayNN/puzzle_input.txt` in the worker workspace.
4. Hide hub material on disk: `git sparse-checkout set --no-cone '/*' '!/hub/' '!/results/'`.
   The commits are unchanged, so the PR diff stays clean.

## Claude Code

```sh
claude --model sonnet --effort high \
  --tools "Bash,Read,Edit,Write,Glob,Grep" --disable-slash-commands --strict-mcp-config \
  --disallowedTools "Read(**/hub/**) Read(**/results/**) Read(**/answers/**) Bash(curl:*) Bash(wget:*) Bash(git branch:*) Bash(git worktree:*) Bash(git fetch:*) Bash(git ls-remote:*) Bash(git remote:*) Bash(git for-each-ref:*) Bash(git show-ref:*) Bash(git reflog:*) Bash(git checkout:*) Bash(git switch:*) Bash(git show:*) Bash(git cat-file:*) Bash(git ls-tree:*) Bash(git archive:*) Bash(git restore:*) Bash(git read-tree:*) Bash(git sparse-checkout:*) Bash(gh api:*) Bash(gh pr list:*) Bash(gh pr view:*) Bash(gh pr diff:*) Bash(gh search:*) Bash(gh repo:*) Bash(orca search:*)" \
  "<starter prompt>"
```

The same six built-in tools for every run drops web tools, subagents, skills and MCP servers, so all models see the same environment.
User hooks stay on so Orca can track the worker.

## Copilot CLI

Untested: it needs a clean config so personal skills and MCP servers are not loaded.
Use a dedicated `COPILOT_HOME` (run `copilot login` once in it) and verify with `copilot skill list` and `copilot mcp list` before the first run.

```sh
COPILOT_HOME=~/.copilot-bench copilot --model <model> --disable-builtin-mcps \
  --deny-tool='shell(curl)' --deny-tool='shell(wget)' \
  --deny-tool='shell(git branch)' --deny-tool='shell(git worktree)' --deny-tool='shell(git fetch)' \
  --deny-tool='shell(git ls-remote)' --deny-tool='shell(git remote)' --deny-tool='shell(git checkout)' --deny-tool='shell(git switch)' \
  --deny-tool='shell(git show)' --deny-tool='shell(git cat-file)' --deny-tool='shell(git ls-tree)' --deny-tool='shell(git restore)' --deny-tool='shell(git sparse-checkout)' \
  --deny-tool='shell(gh api)' --deny-tool='shell(gh pr list)' --deny-tool='shell(gh pr view)' --deny-tool='shell(gh search)' \
  --deny-url='*' -i "<starter prompt>"
```

Copilot transcripts are not covered by `hub/audit_run.py` yet.

## Starter prompt

Use the same text for every worker, filling in the day.

```text
You are a benchmark run for Advent of Code 2026 day NN.
Read AGENTS.md, especially the Benchmark section, and follow the worker rules and flow.
Your folder is days/dayNN/solution-<harness>-<model>-<effort>/.
Report to <the hub via the orca ask channel | me in this chat> when you are ready to submit an answer.
```

## After the run

1. `uv run python -m hub.audit_run <transcript.jsonl>` for every worker. Any mention of `hub/`, `results/` or `answers/` invalidates the run.
2. `codeburn export --format json --project <worker workspace name>` for cost.
3. Record attempts per part, validity and cost in `results/`.
4. Merge the PRs once every worker for the day is done.
