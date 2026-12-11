# Results report

Built from [runs.csv](runs.csv) and [speed.csv](speed.csv) by [report.py](report.py). Hover and filters are in [report.html](report.html).

## Tokens burned

![Tokens burned per contestant](charts/tokens.svg)

- Hosted contestants burned 89.5M tokens, 80% of them cache reads.
- Toggle token types and the family in report.html.

## Cost: FreeHand vs vendor harness

![Cost, FreeHand vs vendor harness](charts/cost.svg)

- FreeHand is cheaper in 20 of 22 matchups, median -39%.
- Copilot CLI and FreeHand report AI credits (USD 0.01 each, USD 1 = EUR 0.92123). Claude Code and Codex report codeburn list price estimates in EUR. These are two different sources.

## Where it went wrong

![Days with a failure or a retry](charts/misses.svg)

- 37 of 46 complete contestants got every part right on the first try. The others are in the chart.
- Retry: a part needed a second or third attempt. Not run: the contestant has fewer than 11 days.

## Generation speed

Output tokens per second, over responses with 500+ output tokens, pooled across effort levels and days.

| Model | Provider | Responses | Tokens/s |
| --- | --- | ---: | ---: |
| Haiku 5.5 | Anthropic | 126 | 227 |
| Sonnet 5.5 | Anthropic | 55 | 155 |
| Opus 5.5 | Anthropic | 76 | 119 |
| Luna 6 | Foundry gateway | 88 | 69 |
| Terra 6.1 | Foundry gateway | 61 | 121 |
| Sol 6.2 | Foundry gateway | 62 | 104 |
| Haiku 5.5 | GitHub Copilot | 105 | 183 |
| Sonnet 5.5 | GitHub Copilot | 46 | 117 |
| Opus 5.5 | GitHub Copilot | 64 | 98 |
| Luna 6 | GitHub Copilot | 93 | 73 |
| Terra 6.1 | GitHub Copilot | 50 | 55 |
| Sol 6.2 | GitHub Copilot | 50 | 50 |
| Hydrogen 4 | GitHub Copilot | 218 | 132 |
| Neon 4 | GitHub Copilot | 207 | 97 |
| Argon 4 | GitHub Copilot | 183 | 61 |
| Carbon 4 | GitHub Copilot | 312 | 58 |
| MAI Code 2 | GitHub Copilot | 277 | 77 |
| Qwen 3.8 | Ollama (local) | 307 | 22 |
| Qwen 4 | Ollama (local) | 226 | 55 |

- Fastest: Haiku 5.5 via Anthropic at 227 tokens/s. Slowest: Qwen 3.8 via Ollama (local) at 22 tokens/s.
- Claude Code and Codex derive call time from timestamps, so Claude Code may come out up to 15% too fast.
- FreeHand and Copilot CLI log the duration of each call.

## Data notes

- Runs with `valid` set to `no` are left out.
- Input, cache write and cache read don't overlap. Output includes reasoning, which FreeHand doesn't record.
- Gemini, MAI and local models report no cache writes.
- Local Qwen is free, so it stays out of the cost chart and the "All hosted" view.
