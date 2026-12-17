# Results

Hub-only. Aggregated benchmark outcomes, no transcripts and no puzzle input.
Written by the hub agent after a day's runs (the user does not do this), following [After the run](../hub/README.md#after-the-run).

## Identifying a run

One run is one worker: harness, model, effort, day.
Its workspace is `day<NN>-<harness>-<model>-<effort>` and its transcript is `~/.claude-bench/projects/<encoded workspace path>/<session id>.jsonl`.
The session id in the file name is the key that links a run to its codeburn cost.

## runs.csv

One row per run.

- `day`, `harness` (CC, GHCP, CDX, FH), `model` (e.g. `Opus_5_5`), `effort`: from the workspace name.
- `part1_attempts`, `part2_attempts`: the number of answers the worker submitted for that part, counted from the hub's replies. 0 for Part Two means Part One failed, or the worker gave up on Part Two without submitting (then `part2_correct` is `no` and attempts.csv has no Part Two row).
- `part1_correct`, `part2_correct`: `yes` or `no`. One-shot means correct with 1 attempt.
- `valid`: `yes` unless `hub.audit_run` exits 1. Exit 2 (blocked attempts only) is the hub's call.
- `calls`, `input`, `output`, `reasoning`, `cache_write`, `cache_read`, `cost_eur`: the `hub.cost` row whose `session` equals the transcript's session id.
  The cost is codeburn's API-equivalent estimate in EUR, and covers both parts.
  CDX runs use `hub.cost --codex` and the transcript is `~/.codex-bench/sessions/<date>/rollout-*-<session id>.jsonl`.
- `cost_aic`: GHCP runs only, Copilot AI credits from `hub.copilot_cost` (the `cost_eur` cell is then empty). Local models cost 0.
  For GHCP, `calls`..`cache_read` come from `hub.copilot_cost` and the transcript is `~/.copilot-bench/session-state/<session id>/events.jsonl`.
- FH runs: `calls`..`cache_read` and `cost_aic` (Copilot list price, 0 for local models) come from `hub.freehand_cost`, and the transcript is `~/.freehand-bench/<workspace>-<timestamp>/sessions/<id>/log/journal.jsonl`.

## attempts.csv

One row per submitted answer: `day`, `harness`, `model`, `effort`, `part`, `attempt`, `outcome` (`correct` or `wrong`), `seconds`.

- `seconds` comes from `hub.timing`, using the label `p<part>a<attempt>` for the prompt that started that attempt.
- A part has at most 3 rows. A failed part ends with 3 `wrong` rows.
- Prompts that are not part attempts (commit instructions) get the label `commit` and no row.
- The attempt counts in `runs.csv` must equal the rows here.

## speed.csv

One row per model and provider, from `uv run python -m hub.speed` (reads the transcripts, writes aggregates only).

- Only responses with 500+ output tokens count, pooled over effort levels and days.
- `provider` is Anthropic (Claude Code), Azure Foundry gateway (Codex), GitHub Copilot (Copilot CLI and FreeHand), or Ollama (local Qwen).
- A transcript whose call count doesn't match `runs.csv` is skipped, so a rerun that isn't recorded yet doesn't count.

## audit.csv

One row per run, from `uv run python -m hub.audit_counts` (re-audits every transcript, writes counts only).

- `<category>_blocked` and `<category>_unblocked` count `hub.audit_run` findings per category: git, network, other solutions, hub files, outside paths, gh or orca, other.
- `output_noise` counts findings from tool output that merely mentioned a hub file name, or the public README linking `worker-settings`. The report ignores them.

## Report

`uv run results/report.py` builds `charts/*.svg`, [REPORT.md](REPORT.md) and [report.html](report.html) from `runs.csv`, `speed.csv` and `audit.csv`.

## Adding a day

1. Audit: `uv run python -m hub.audit_run <transcript>`.
2. Cost: `uv run python -m hub.cost FROM TO`, then match each run's session id.
3. Timing: `uv run python -m hub.timing <transcript> <labels>`, labels in the order of the hub's prompts.
4. The hub agent appends the rows to both CSVs.
   Keep track of every worker submission and reply while the runs go, the outcomes and attempt counts are not logged anywhere else.

## Website

The one-pager and the three CSVs as tables are published with MkDocs at https://aoc-2026-agent-benchmark.ramseskools.nl/ by [pages.yml](../.github/workflows/pages.yml) on every push to `main`.
[method.md](method.md) is the "How I ran the agents" page, and also page 2 of the one-pager PDF.
Nothing generated is committed: `results/web/hooks.py` builds the home page from `onepager.py` and the table pages from the CSVs.

- Home page stats (PRs merged, commits, lines of code): `uv run results/repo_stats.py` rewrites [repostats.json](repostats.json), run it after merging.
- Build: `uv run --group site mkdocs build --strict`
- Preview: `uv run --group site mkdocs serve`
