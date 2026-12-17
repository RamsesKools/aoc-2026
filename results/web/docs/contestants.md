---
title: Contestants
contestants: true
---
# Contestants

All 48 contestants, a contestant being one harness, model and effort level over all 12 days.

The ranking works in two steps.
First, contestants are ranked on how well they solved everything: the more puzzle parts solved, the higher the place.
Then ties are settled on the total cost of all 12 days, cheapest first.
So the winner is the most efficient harness, model and effort level that solved everything.

Places 1 to 3 make the podium.
The blocks show the 12 days, green when both parts were solved and red when a part failed.
Flawless means no wrong answer on any part.
Click a header to sort, type in the box to filter.

## Honorable mentions

These solved everything with the fewest tokens, all on FreeHand at low effort:

1. Sol 6.2, 0.49M tokens
2. Terra 6.1, 0.55M tokens
3. Neon 4, 0.59M tokens

<!-- table -->

## About the cost

The cost column is the list price of everything a contestant used over all 12 days, both parts included.
It is what the tokens would have cost through the API, not what I paid, because the agents ran on subscriptions.

For Claude Code and Codex I let [codeburn](https://github.com/getagentseal/codeburn) price the session transcripts, in EUR.
Copilot CLI and FreeHand report AI credits instead, which I converted at USD 0.01 per credit and USD 1 = EUR 0.92123.
That makes two different sources, so small gaps between harnesses are not worth reading too much into.
The details are in [how cost was estimated](method.md#how-cost-was-estimated).
Local Qwen costs nothing to run, so it shows 0.00, but it still ranks low because it solved fewer parts.
