# Results report

Built from [runs.csv](runs.csv), [speed.csv](speed.csv) and [audit.csv](audit.csv) by [report.py](report.py). Hover and filters are in [report.html](report.html).

## Tokens burned

![Tokens burned per contestant](charts/tokens.svg)

- Hosted contestants burned 121.3M tokens, 82% of them cache reads.
- Toggle token types and the family in report.html.

## Cost: FreeHand vs vendor harness

![Cost, FreeHand vs vendor harness](charts/cost.svg)

- FreeHand is cheaper in 20 of 22 matchups, median -35%.
- Copilot CLI and FreeHand report AI credits (USD 0.01 each, USD 1 = EUR 0.92123). Claude Code and Codex report codeburn list price estimates in EUR. These are two different sources.

## Where it went wrong

![Days with a failure or a retry](charts/misses.svg)

- 36 of 48 complete contestants got every part right on the first try. The others are in the chart.
- Retry: a part needed a second or third attempt. Not run: the contestant has fewer than 12 days.

## Effort

![Cost of raising the effort](charts/effort.svg)

- Over 11 models, going from low to high (xhigh for Opus 5.5 and Sol 6.2) costs a median 2.0x per run, writes 2.5x the output tokens and processes 1.8x the total tokens.
- Higher effort was needed for 7 parts that low never got right and high got first try. 2 more needed a retry at low only. The reverse happened 0 times.
- Each model pools all its harnesses and days, since effort is not tied to a harness.

## Difficulty by day

![Which days hurt](charts/difficulty.svg)

- Days 7, 9, 10, 12 are where runs retry or fail.
- On those days the median hosted run writes 10k to 13k output tokens, on the other days 2k to 7k.

## How failures ended

![How failed parts ended](charts/failures.svg)

- 23 parts failed: 20 never submitted an answer (gave up or hit the cap, runs.csv does not separate them), 2 stopped after 1 or 2 wrong answers, 1 used all 3 attempts.

## Tokens to finish a day

![Total tokens per day](charts/tokens-per-day.svg)

- Total tokens are input, output, cache write and cache read. Wall time is left out because generation speed differs per provider.
- The median day takes 96k tokens for Sol 6.2 up to 489k for Qwen 4.
- One dot per run, so days that were not fully solved are included. Tokens are only logged per run, not per part.

## FreeHand against other harnesses

![FreeHand against each other harness](charts/harness.svg)

- For the same model and effort, FreeHand makes a median 0.68x of Claude Code, 0.68x of Codex, 0.78x of Copilot CLI in model calls, and 0.86x of Claude Code, 0.80x of Codex, 0.91x of Copilot CLI in output tokens.
- Total tokens are 0.26x of Claude Code, 0.37x of Codex, 0.36x of Copilot CLI, but each harness reports caching differently, so read that with care.
- FreeHand was worse on correctness: it failed 7 parts the other harness solved (Haiku 5.5 x2, Luna 6 x1, MAI Code 2 x1, Qwen 3.8 x1, Qwen 4 x2) and needed a retry on 1 more. It was better on 4 parts the other harness failed (Haiku 5.5 x1, MAI Code 2 x3). It used more than 1.3x the other harness for: Luna 6 high (output 2.4x, total 1.6x); MAI Code 2 low (output 1.8x); MAI Code 2 high (output 1.5x); Qwen 4 (calls 1.7x, total 1.7x).

## Cost and tokens per correct part

![Cost per correct part](charts/cost-per-part.svg)

![Tokens per correct part](charts/tokens-per-part.svg)

- Pooled over harnesses, cost per correct part runs from EUR 0.0035 (Luna 6 low) to 0.3221 (Carbon 4 high), 91x.
- Tokens per correct part run from 43k (Sol 6.2 low) to 1.3M (Qwen 3.8), 30x.
- Local Qwen is inflated by long runs: days 7, 9, 10, 12 hold 89% of its tokens (hosted 65%), and the 9 runs that left a part unsolved used 47% of all Qwen tokens (hosted 12%). Even on the other days its median run writes 3.5x the output tokens and makes 1.8x the calls of a hosted run. Each call re-sends the context (51k tokens on average vs 18k hosted), so long runs snowball.

## Generation speed

Output tokens per second, over responses with 500+ output tokens, pooled across effort levels and days.

| Model | Provider | Responses | Tokens/s |
| --- | --- | ---: | ---: |
| Haiku 5.5 | Anthropic | 161 | 221 |
| Sonnet 5.5 | Anthropic | 65 | 148 |
| Opus 5.5 | Anthropic | 86 | 117 |
| Luna 6 | Foundry gateway | 99 | 72 |
| Terra 6.1 | Foundry gateway | 73 | 118 |
| Sol 6.2 | Foundry gateway | 68 | 107 |
| Haiku 5.5 | GitHub Copilot | 122 | 193 |
| Sonnet 5.5 | GitHub Copilot | 56 | 117 |
| Opus 5.5 | GitHub Copilot | 72 | 98 |
| Luna 6 | GitHub Copilot | 149 | 107 |
| Terra 6.1 | GitHub Copilot | 59 | 56 |
| Sol 6.2 | GitHub Copilot | 56 | 52 |
| Hydrogen 4 | GitHub Copilot | 257 | 132 |
| Neon 4 | GitHub Copilot | 234 | 97 |
| Argon 4 | GitHub Copilot | 215 | 62 |
| Carbon 4 | GitHub Copilot | 354 | 59 |
| MAI Code 2 | GitHub Copilot | 396 | 82 |
| Qwen 3.8 | Ollama (local) | 551 | 21 |
| Qwen 4 | Ollama (local) | 545 | 55 |

- Fastest: Haiku 5.5 via Anthropic at 221 tokens/s. Slowest: Qwen 3.8 via Ollama (local) at 21 tokens/s.
- Claude Code and Codex derive call time from timestamps, so Claude Code may come out up to 15% too fast.
- FreeHand and Copilot CLI log the duration of each call.

## Data notes

- Runs with `valid` set to `no` are left out.
- Input, cache write and cache read don't overlap. Output includes reasoning, which FreeHand doesn't record.
- Gemini, MAI and local models report no cache writes.
- Local Qwen is free, so it stays out of the cost chart and the "All hosted" view.
- Day 12 has only Part One, so it counts as one part in the totals and percentages.
- Total tokens are input, output, cache write and cache read added up.

## Appendix

### Cost and tokens per correct part, per contestant

![Cost per correct part, per contestant](charts/cost-per-part-contestant.svg)

![Tokens per correct part, per contestant](charts/tokens-per-part-contestant.svg)

- Cost per correct part runs from EUR 0.0027 (Luna 6 low, FreeHand) to 0.3459 (Carbon 4 high, Copilot CLI), 128x.
- Tokens per correct part run from 21k (Sol 6.2 low, FreeHand) to 2.1M (Qwen 3.8, Copilot CLI), 97x.

### Audit findings

![Audit findings per contestant](charts/audit.svg)

- 12 findings were sandbox-blocked attempts at git, network, other solutions or hub files, 11 of them from Claude Code. Counts come from [audit.csv](audit.csv), see `hub.audit_counts`.
- Gray "outside paths" findings are mostly blocked writes to /tmp. Tool output that merely mentioned a hub file name is left out.
