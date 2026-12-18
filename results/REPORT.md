# Things I learned from letting AI coding agents solve Advent of Code 2026

Built from [runs.csv](runs.csv), [attempts.csv](attempts.csv), [speed.csv](speed.csv) and [audit.csv](audit.csv) by [report.py](report.py). Hover and filters are in [report.html](report.html).

12 days, 576 runs, 3 attempts per part.

4 harnesses x 13 models x 2 effort levels (low, high) = 48 agent contestants*

\* Not every combination ran: a selection was made by compatibility and availability.

## At a glance

- Winner: the cheapest contestant to solve all 12 days is Luna 6 low on Codex, for EUR 0.10, see the [full ranking](https://aoc-2026-agent-benchmark.ramseskools.nl/contestants/).
- 97.6% of all 1,104 parts were right on the first try, and 36 of 48 contestants never missed one.
- High effort costs +99% per run and +152% output tokens against low, yet it changed the outcome in only 7 of 506 cases (a case is one puzzle part for one harness and model pair).
- Up to 16x more expensive for bigger models: the largest model costs 16x (Claude) and 8x (GPT) the smallest at low effort, while the smallest solved 97% of parts against 100%.
- Total tokens the vendor harnesses need on top of FreeHand, same model and effort: +281% on Claude Code, +173% on Codex, +178% on Copilot CLI.
- Wall time of Copilot CLI against FreeHand, same model, effort and provider: +7% on average, -2% median.
- A hosted run takes a median 49 s on Claude Code, 59 s on Codex and 1.9 min on Copilot CLI.
- Local Qwen 4 writes 55 tokens/s against 21 for Qwen 3.8, and a median solved day takes 5.1 min against 76 s hosted.

## 1. Cleanly scoped puzzles are easy for these agents

![Days with a failure or a retry](charts/misses.svg)

- 1,078 of 1,104 parts (97.6%) were right on the first try, 1,081 (97.9%) were solved in the end, and 36 of 48 contestants never missed a part.
- Spotless, on every harness and effort: mid tier and up models from Anthropic, OpenAI and Gemini all aced it (Anthropic: Sonnet 5.5, Opus 5.5; OpenAI: Terra 6.1, Sol 6.2; Gemini: Hydrogen 4, Neon 4, Argon 4, Carbon 4).
- Some models struggled, 12 contestants had a retry or a failed part:
  - Low effort, 5 contestants: Haiku 5.5 on Claude Code (day 7, 12) and FreeHand (day 7, 10); Luna 6 on FreeHand (day 10, 12); MAI Code 2 Flash on Copilot CLI (day 7, 9, 10, 12) and FreeHand (day 7, 9, 12).
  - Higher effort, still missed, 3 contestants: Haiku 5.5 on FreeHand (day 7); MAI Code 2 Flash on Copilot CLI (day 12) and FreeHand (day 9, 12).
  - Local Qwen, which has no effort setting, 4 contestants: Qwen 3.8 on Copilot CLI (day 12) and FreeHand (day 9, 12); Qwen 4 on Copilot CLI (day 9, 12) and FreeHand (day 7, 9, 10, 12).
  - FreeHand is on 7 of the 12, and runs 24 of the 48 contestants, so the harness is not the main cause. The models are.
- The chart lists only the contestants with a miss. Retry: a part needed a second or third attempt. Not run: the contestant has fewer than 12 days.

## 2. Effort costs extra, but was rarely needed here

![Cost of raising the effort](charts/effort.svg)

- Going from low to high (xhigh for Opus 5.5 and Sol 6.2) costs a median +99% per run over 11 models, writes +152% output tokens and processes +83% total tokens.
- The extra tokens are paid whether or not they were needed. A case is one puzzle part for one harness and model pair, so day 10 Part Two on Copilot CLI with MAI Code 2 Flash is one case. Of 506 cases, low effort failed 7 that high solved first try, and 2 more needed a retry at low only. The reverse happened 0 times.
- The 7 cases: Haiku 5.5 on Claude Code: day 7 Part Two, day 12 Part One; Haiku 5.5 on FreeHand: day 10 Part Two; Luna 6 on FreeHand: day 10 Part Two; MAI Code 2 Flash on Copilot CLI: day 7 Part Two, day 9 Part Two, day 10 Part Two.
- Each model pools all its harnesses and days, since effort is not tied to a harness.

## 3. Bigger models cost far more

![Cost of solving all 12 days, one bar per hosted model](charts/cost-model.svg)

![Cost of solving all 12 days per model](charts/cost-tier.svg)

- Averaged over low and high effort, the cost of all 12 days per model runs, in EUR: Gemini 1.53 to 5.79, Anthropic 0.19 to 3.00, OpenAI 0.13 to 0.94, MAI 0.13. Gemini is the most expensive, then Anthropic, then OpenAI, with MAI the cheapest.
- Each model in the chart is an aggregate of several contestants, over multiple harnesses and effort levels. The red labels mark models where contestants failed at least one part (MAI Code 2 Flash 4 / 4, Haiku 5.5 3 / 4, Luna 6 1 / 4), so it is important to choose the right model for the job to get a correct outcome.
- At low effort, solving all 12 days costs EUR 0.12 on Haiku 5.5, 0.94 on Sonnet 5.5, 1.98 on Opus 5.5 (16x from smallest to largest). For GPT it is EUR 0.08 on Luna 6, 0.39 on Terra 6.1, 0.64 on Sol 6.2 (8x).
- Gemini 4 spans 4x from Hydrogen to Carbon at low effort.
- Raising the effort costs a median +97% per model, so the model tier moves the bill far more than the effort. The largest model at high effort costs 33x the smallest at low effort for Claude, 16x for GPT.
- The smallest models (Haiku 5.5, Luna 6) solved 96.7% of their parts, the largest (Opus 5.5, Sol 6.2) 100.0%.
- Costs are list prices, see the data notes.

## 4. Four days were significantly harder: 7, 9, 10 and 12

![Which days hurt](charts/difficulty.svg)

- Days 7, 9, 10, 12 are where runs retry or fail. They account for all 26 retries and failures, day 12 for the most (10 of 48 runs). The other 8 days were solved first try by every run.
- On those days the median hosted run writes 10k to 13k output tokens, on the other days 2k to 7k. Day 12 takes the most.
- 23 parts failed in the end, see the appendix for how.

## 5. Harnesses increase token usage

![What the vendor harness needs on top of FreeHand](charts/bloat.svg)

![Wall time, Copilot CLI against FreeHand](charts/time.svg)

- For the same model and effort, the vendor harnesses need more than FreeHand. Total tokens: +281% on Claude Code, +173% on Codex, +178% on Copilot CLI. Model calls: +47% on Claude Code, +46% on Codex, +28% on Copilot CLI. Output tokens: +16% on Claude Code, +25% on Codex, +9% on Copilot CLI.
- Every call re-sends the context: 28k tokens per call on Claude Code, 23k on Copilot CLI, 16k on Codex, 12k on FreeHand.
- That is after I stripped the vendor harnesses: own config home, no global instructions, memory, skills or MCP servers, only file and shell tools (see the README). FreeHand is the minimal harness in this comparison.
- Cost follows: FreeHand is cheaper in 20 of 22 matchups, median -35%, see the appendix. Cached tokens are cheap, so the token gap is bigger than the cost gap.
- Wall time is a different story: Copilot CLI and FreeHand both call GitHub Copilot, and Copilot CLI is +7% in wall time on average (-2% median over 10 model and effort pairs) despite +178% total tokens. The extra tokens are mostly re-sent context, so they add little time.
- Not free: FreeHand failed 7 parts the other harness solved (Haiku 5.5 x2, Luna 6 x1, MAI Code 2 Flash x1, Qwen 3.8 x1, Qwen 4 x2) and won 4 (Haiku 5.5 x1, MAI Code 2 Flash x3).

## 6. Most contestants solved every puzzle

![More expensive runs were mostly not needed](charts/saturation.svg)

- 36 of 44 hosted contestants never missed a part. The cheapest ran all 12 days for EUR 0.10 (Luna 6 low, Codex), the dearest for EUR 7.96 (Carbon 4 high, Copilot CLI), 80x apart with the same score.
- Only 4 of 12 days ever resisted any run, and every model family got through the rest.
- One run per contestant on 12 puzzles is too few to rank models by correctness, so cost and time are what is left to compare.

## 7. Provider inference speed determines the pace

![Generation speed per model and provider](charts/speed.svg)

The one-pager shows a small snippet of these provider speeds, this chart has the full result.

- The same model is faster at the model maker: Claude via Anthropic against GitHub Copilot, in tokens/s: Haiku 5.5 221 vs 193, Sonnet 5.5 148 vs 117, Opus 5.5 117 vs 98.
- Terra 6.1 and Sol 6.2 are about twice as fast via an Azure Foundry gateway as via GitHub Copilot (Terra 6.1 118 vs 56, Sol 6.2 107 vs 52). Luna 6 is the exception (Luna 6 72 vs 107).
- Writing the output at these speeds is 76% of the wall time on Codex, 57% on Claude Code and 60% on Copilot CLI. The rest is request latency and tool runs, 1.5 s per call on Codex, 3.4 s on Claude Code and 6.9 s on Copilot CLI.
- Median time to finish a solved day, hosted models: 49 s on Claude Code (Anthropic), 59 s on Codex (Azure Foundry gateway), 1.9 min on Copilot CLI (GitHub Copilot).
- Claude Code and Codex derive call time from timestamps, so Claude Code may come out up to 15% too fast. Copilot CLI logs the duration of each call.

## 8. Local models get there, slowly

![Time to finish a day, local Qwen against hosted](charts/local.svg)

| | Qwen 3.8 | Qwen 4 |
| --- | ---: | ---: |
| Generation speed | 21 tokens/s | 55 tokens/s |
| Parts solved | 43 of 46 | 40 of 46 |
| Median time of a solved day | 11.3 min | 5.1 min |
| Output tokens, all runs | 1.51M | 1.53M |
| Model calls | 1027 | 925 |
| Total tokens | 56M | 47M |

- Both ran directly with the ollama serve CLI on a MacBook M5 Pro with 64 GB (`qwen4:35b-a3b-nvfp4` and `qwen3.8:27b`), each through Copilot CLI and FreeHand. Together they solved 90% of their parts, hosted models 98%.
- A median solved day takes 5.1 min on Qwen 4 and 11.3 min on Qwen 3.8, against 76 s on hosted models.
- Qwen 4 is 2.6x faster at generating, and the two wrote about the same output tokens (1.51M and 1.53M). The speed explains the win, not better answers: Qwen 4 solved 40 parts, Qwen 3.8 43.
- The tag `35b-a3b` reads as a 35B mixture-of-experts model with 3B active parameters, which would explain the speed against the dense 27B. That is my reading of the name, not something I measured.
- Qwen 4 is not trouble free: Ollama's MLX runner crashed during long generations, see [notes.md](notes.md#qwen-reruns-2026-12-11).
- Local Qwen is inflated by long runs: days 7, 9, 10, 12 hold 89% of its tokens (hosted 65%), and the 9 runs that left a part unsolved used 47% of all Qwen tokens (hosted 12%). Even on the other days its median run writes 3.5x the output tokens and makes 1.8x the calls of a hosted run. Each call re-sends the context (51k tokens on average vs 18k hosted), so long runs snowball.

## Lessons learned

I didn't get to experience the fun of solving these puzzles myself.

**I'm impressed with how capable these agents were at solving these relatively hard puzzles.**

- While I think it is fun letting agents work for me, it is not as much fun as solving the puzzles yourself.
- In this case the provider harnesses were not needed, but did consume a lot more tokens, so it is interesting to try out a more 'lean' harness such as [FreeHand](https://github.com/microsoft/FreeHand).
- Bigger, more intelligent models are often not needed, and only more expensive.
- More effort is often not needed, and only more expensive.

## Data notes

- Runs with `valid` set to `no` are left out.
- Input, cache write and cache read don't overlap. Output includes reasoning, which FreeHand doesn't record.
- Gemini, MAI and local models report no cache writes.
- Local Qwen is free, so it stays out of the cost charts and the "All hosted" view.
- Day 12 has only Part One, so it counts as one part in the totals and percentages.
- Total tokens are input, output, cache write and cache read added up.
- Cost is a list price: Claude Code and Codex from codeburn in EUR, Copilot CLI and FreeHand from AI credits.
- Wall time is the sum of the attempt times in attempts.csv. A part that was never answered has no time, so those runs are left out of the time medians.
- Model families are compared on their own price ladder (Haiku, Sonnet, Opus; Luna, Terra, Sol; Hydrogen, Neon, Argon, Carbon), not across families.

## Appendix

### Tokens burned

![Tokens burned per contestant](charts/tokens.svg)

- Hosted contestants burned 121.3M tokens, 82% of them cache reads.
- Toggle token types and the family in report.html.

### Total tokens per day

![Total tokens per day](charts/tokens-per-day.svg)

- Total tokens are input, output, cache write and cache read. Wall time is left out because generation speed differs per provider.
- The median day takes 96k tokens for Sol 6.2 up to 489k for Qwen 4.
- One dot per run, so days that were not fully solved are included. Tokens are only logged per run, not per part.

### Cost: FreeHand vs vendor harness

![Cost, FreeHand vs vendor harness](charts/cost.svg)

- FreeHand is cheaper in 20 of 22 matchups, median -35%.
- Copilot CLI and FreeHand report AI credits (USD 0.01 each, USD 1 = EUR 0.92123). Claude Code and Codex report codeburn list price estimates in EUR. These are two different sources.

### FreeHand against other harnesses, per pair

![FreeHand against each other harness](charts/harness.svg)

- For the same model and effort, FreeHand makes a median 0.68x of Claude Code, 0.68x of Codex, 0.78x of Copilot CLI in model calls, and 0.86x of Claude Code, 0.80x of Codex, 0.91x of Copilot CLI in output tokens.
- Total tokens are 0.26x of Claude Code, 0.37x of Codex, 0.36x of Copilot CLI, but each harness reports caching differently, so read that with care.
- FreeHand was worse on correctness: it failed 7 parts the other harness solved (Haiku 5.5 x2, Luna 6 x1, MAI Code 2 Flash x1, Qwen 3.8 x1, Qwen 4 x2) and needed a retry on 1 more. It was better on 4 parts the other harness failed (Haiku 5.5 x1, MAI Code 2 Flash x3). It used more than 1.3x the other harness for: Luna 6 high (output 2.4x, total 1.6x); MAI Code 2 Flash low (output 1.8x); MAI Code 2 Flash high (output 1.5x); Qwen 4 (calls 1.7x, total 1.7x).

### How failures ended

![How failed parts ended](charts/failures.svg)

- 23 parts failed: 20 never submitted an answer (gave up or hit the cap, runs.csv does not separate them), 2 stopped after 1 or 2 wrong answers, 1 used all 3 attempts.
- How each run failed, and why, is on [Why runs failed](failures.md).

### Cost and tokens per correct part

![Cost per correct part](charts/cost-per-part.svg)

![Tokens per correct part](charts/tokens-per-part.svg)

- Pooled over harnesses, cost per correct part runs from EUR 0.0035 (Luna 6 low) to 0.3221 (Carbon 4 high), 91x.
- Tokens per correct part run from 43k (Sol 6.2 low) to 1.3M (Qwen 3.8), 30x.

![Cost per correct part, per contestant](charts/cost-per-part-contestant.svg)

![Tokens per correct part, per contestant](charts/tokens-per-part-contestant.svg)

- Per contestant, cost per correct part runs from EUR 0.0027 (Luna 6 low, FreeHand) to 0.3459 (Carbon 4 high, Copilot CLI), 128x.
- Per contestant, tokens per correct part run from 21k (Sol 6.2 low, FreeHand) to 2.1M (Qwen 3.8, Copilot CLI), 97x.

### Generation speed

Output tokens per second, over responses with 500+ output tokens, pooled across effort levels and days.

| Model | Provider | Responses | Tokens/s |
| --- | --- | ---: | ---: |
| Haiku 5.5 | Anthropic | 161 | 221 |
| Sonnet 5.5 | Anthropic | 65 | 148 |
| Opus 5.5 | Anthropic | 86 | 117 |
| Luna 6 | Azure Foundry gateway | 99 | 72 |
| Terra 6.1 | Azure Foundry gateway | 73 | 118 |
| Sol 6.2 | Azure Foundry gateway | 68 | 107 |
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
| MAI Code 2 Flash | GitHub Copilot | 396 | 82 |
| Qwen 3.8 | Ollama (local) | 551 | 21 |
| Qwen 4 | Ollama (local) | 545 | 55 |

### Audit findings

![Audit findings per contestant](charts/audit.svg)

- 12 findings were sandbox-blocked attempts at git, network, other solutions or hub files, 11 of them from Claude Code. Counts come from [audit.csv](audit.csv), see `hub.audit_counts`.
- Gray "outside paths" findings are mostly blocked writes to /tmp. Tool output that merely mentioned a hub file name is left out.
