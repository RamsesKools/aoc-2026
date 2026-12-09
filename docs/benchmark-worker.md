# Launching a benchmark worker

The hub starts one Orca workspace per run, then launches the agent in it with web and ref-inspection tools denied.
Denies are best-effort, so also audit each transcript.

## Prepare the workspace

1. Commit `days/dayNN/puzzle.md` to `main`.
2. Create the workspace and branch `dayNN/<harness>-<model>-<effort>` from `main` (see `orca-cli`).
3. Copy the input to `inputs/dayNN/puzzle_input.txt` in the worker workspace.

## Claude Code

```sh
claude --model sonnet --effort high \
  --disallowedTools "WebFetch WebSearch Bash(curl:*) Bash(wget:*) Bash(git branch:*) Bash(git worktree:*) Bash(git fetch:*) Bash(git ls-remote:*) Bash(git remote:*) Bash(git for-each-ref:*) Bash(git show-ref:*) Bash(git reflog:*) Bash(git checkout:*) Bash(git switch:*) Bash(gh api:*) Bash(gh pr list:*) Bash(gh pr view:*) Bash(gh pr diff:*) Bash(gh search:*) Bash(gh repo:*) Bash(orca search:*)" \
  "<starter prompt>"
```

## Copilot CLI

```sh
copilot --model <model> --disable-builtin-mcps \
  --deny-tool='shell(curl)' --deny-tool='shell(wget)' \
  --deny-tool='shell(git branch)' --deny-tool='shell(git worktree)' --deny-tool='shell(git fetch)' \
  --deny-tool='shell(git ls-remote)' --deny-tool='shell(git remote)' --deny-tool='shell(git checkout)' --deny-tool='shell(git switch)' \
  --deny-tool='shell(gh api)' --deny-tool='shell(gh pr list)' --deny-tool='shell(gh pr view)' --deny-tool='shell(gh search)' \
  --deny-url='*' -i "<starter prompt>"
```

Copilot transcripts are not covered by `scripts/audit_run.py` yet.

## Starter prompt

Use the same text for every worker, filling in the day.

```text
You are a benchmark run for Advent of Code 2026 day NN.
Read AGENTS.md, especially the Benchmark section, and follow the worker rules and flow.
Your folder is days/dayNN/solution-<harness>-<model>-<effort>/.
Report to <the hub via the orca ask channel | me in this chat> when you are ready to submit an answer.
```

## After the run

1. `uv run python -m scripts.audit_run <transcript.jsonl>` for every worker.
2. `codeburn export --format json --project <worker workspace name>` for cost.
3. Record attempts per part, validity and cost in `results/`.
4. Merge the PRs once every worker for the day is done.
