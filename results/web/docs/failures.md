---
title: Why runs failed
reader: true
---
# Why runs failed

23 parts failed, all on days 7, 9, 10 and 12.
For each failure I read the transcript and compared the code with a passing solution (Opus 5.5 xhigh on Claude Code), to find out how the run failed, and why.
The working notes, with timestamps and file:line references, are in [failure-notes.md](https://github.com/RamsesKools/aoc-2026/blob/main/results/failure-notes.md).

@@fig:days@@

## The short version

- Who failed: only MAI Code 2 Flash (8), the local Qwen models (9), Haiku 5.5 (5) and GPT 6 Luna low (1).
  - Opus, Sonnet, Gemini, Terra and Sol never failed a part.
- How they failed, per day:
  - Day 7, giving up: 5 runs quit within 21 minutes and blamed the input, instead of running the relations backwards.
  - Day 9, slow code: the runs understood the puzzle and passed the examples, then waited hours on a search that was too slow for the real input.
  - Day 10, small bugs or brute force: two runs quit within 2 minutes over a bug they never found, and two ran plain [BFS](https://en.wikipedia.org/wiki/Breadth-first_search) that couldn't scale.
  - Day 12, never ran the example: the runs that skipped the big example never found out their method was wrong.
    It's the only day with real wrong answers, and they were guesses rather than near misses.
- Where the time went:
  - Waiting on slow code: 3 runs sat for 2.5 to 4.5 hours on a single process that would never finish.
  - Waiting on slow inference: the local Qwen runs had thinking turns of up to an hour, and on day 9 two Ollama crashes.
- Time limits:
  - At first runs had no time limit, and the early Copilot Qwen runs went on for 6 hours or more.
  - From 2026-12-11 on I stopped stuck runs after 3 to 4.5 hours, and the FreeHand Qwen runs had a fixed 3 hour cap.
  - Only one run solved a part after more than 3 hours: Copilot Qwen 3.8 on day 9 Part 2, after 7.3 hours.
- Nobody got closer over several attempts.
  - Runs that retried were rerunning the same design with small tweaks, or refitting a guess.
  - Lesson learned: with these smaller models it's better to steer them early, instead of letting them continue endlessly.

## Day 7 Part 2: blamed the input

The answer is a location `X` that the input never defines.
It only appears as an endpoint of other relations, so you run those backwards, or solve all lines as one linear system.
Some names are defined twice, which looks like noise but is needed to pin `X` down.

| Run | How it ended | What went wrong |
|---|---|---|
| CC Haiku low | Gave up after 34s | Reran the Part 1 solver with target `X`, then said resolving `X` is impossible and asked to re-check the input. |
| FH Haiku high | Gave up after 37s | Same, "the input looks incomplete or wrong", high effort made no difference. |
| FH Haiku low | Gave up after 24s | One `KeyError: 'X'`, then asked whether to re-save the input. |
| FH Qwen 4 | Gave up after 21 min | About 20 probe scripts asking whether `X` is defined. It said "maybe ... a whole system of linear equations", then talked itself out of it. |
| GHCP MAI low | Gave up after 2 min | The only one with the right idea: a linear solver. But it stored rules in a dict by name, so a duplicate line overwrote the equation with `X`, and it read the result as "underdetermined". |

- All 5 stopped on their own with 0 attempts, no loops, no slow code.
- 4 of 5 never thought of inverting the relations, and treated the duplicates as a corrupt input.

## Day 9 Part 2: right idea, too slow

Part 1 is constraint propagation on a pipe grid.
Part 2 adds that every trace forms one closed loop, which leaves about 10% of the tiles undecided, in 214 small pockets.
You need a search with a loop check, and it has to be efficient: Opus uses an undo trail and branches on the most constrained edge.
MAI high on Copilot passed in 12 minutes with a plain version.

| Run | How it ended | What went wrong |
|---|---|---|
| GHCP MAI low | Gave up after 34 min | The plain approach, but each branch copied the whole 19k-tile board. 6 runs of 1 to 9 minutes, all killed. |
| FH MAI low | Stopped mid-work after 37 min | 7 runs of the same slow search took 31 minutes. It spotted the 214 pockets only in its last minute. |
| FH MAI high | 3h cap | One run blocked for 2h29m. After the hub's hint it rewrote the solver about 8 times in 25 minutes, and the final one crashes. |
| GHCP Qwen 4 | 3h cap | Understood it in 16 minutes, then a 16 minute think-only call and two Ollama crashes that cost about 108 minutes. Never wrote Part 2 code. |
| FH Qwen 3.8 | 3h cap | 2 hours on its own modelling bugs. Its first working search came at 2h, and the only real run was killed after 10 minutes. |
| FH Qwen 4 | 3h cap | Treated it as one path through all 19k tiles, and relaunched that search about 8 times with `sleep` polls. |

- Every run understood the puzzle and every run with code passed the examples; the real 140x140 input is where they died.
- 5 of 6 spent most of their time waiting on their own slow search, rerunning it with tweaks instead of changing the design.
- Common flaws: copying the whole board per branch, no undo trail, checking the loop only on full boards.

## Day 10 Part 2: small bugs and brute force

In broadcast mode every instruction moves all robots in a region at once, so it's a shortest path over the joint state of all robots.
Plain [BFS](https://en.wikipedia.org/wiki/Breadth-first_search) blows up on big regions, so Opus uses [A*](https://en.wikipedia.org/wiki/A*_search_algorithm) with a [heuristic](https://en.wikipedia.org/wiki/Admissible_heuristic) from small robot groups.

| Run | How it ended | What went wrong |
|---|---|---|
| GHCP MAI low | Stopped after 62s | Its new search was correct, but leftover Part 1 code still summed separate searches per area, so the example came out wrong. |
| FH Luna low | Gave up after 1.5 min | A typo made up and down moves do nothing. Its own trace showed it, but it blamed the collision rule. |
| FH Haiku low | Stopped after 17.5 min | One plain BFS ran 15 minutes until a timeout, then it asked the user whether to try A* or a longer run. |
| FH Qwen 4 | 3h cap | 4 of 5 regions solved in 40 minutes. The last one has 12 robots, and its BFS never finished. One command hung for a full hour. |

- Two quick stops over a bug the run never found, and two brute-force runs that named A* but never built it.
- Every failure was a low effort or local model, and every high effort run solved it.

## Day 12 Part 1: never ran the example

The final map is astronomically large, so you can't build it.
Each room collapses to a 4x4 table of distances between its 4 doors, and each level up is built from the tables below with [Dijkstra](https://en.wikipedia.org/wiki/Dijkstra%27s_algorithm), 9 levels in total.

| Run | How it ended | What went wrong |
|---|---|---|
| CC Haiku low | Interrupted at 4h37m | Right method and both examples passed in 5 minutes. But it tracked every opening instead of only the middle door, so the last levels ran for hours, and it only waited. |
| GHCP MAI low | Interrupted at 4h37m | One brute-force search over the full map, started at minute 2. Then it said "still running" and waited 4.5 hours. |
| FH MAI low | 2 wrong, gave up after 21 min | One level short. It never ran the examples, which would have caught it at once. The second answer was the first plus 1. |
| GHCP MAI high | 3 wrong in 2h | Brute-forced the shallow levels and fitted a formula to them. The final `solution.py` doesn't read the input, it just prints the formula. |
| FH Qwen 3.8 | 1 wrong, then the 3h cap | Right method, both examples passed, but it used `10**9` as "no path" and added it as a real distance. Real distances go past 1e9, so it found a fake shortcut. |
| GHCP Qwen 3.8 | Interrupted at 4h35m | Reached the right method and matched the examples, then got its own `10**9` placeholder back on the real input, and decided the method was wrong. |
| GHCP Qwen 4 | Interrupted at 3h | Brute force, plus one think-only call of about an hour. |
| FH Qwen 4 | 3h cap | Built the door tables, but searched the fully expanded map with them. |

- The runs that never checked the 19472200 example (both MAI, both Qwen 4) never knew their method was wrong.
- The example has no unreachable doors and small distances, so it couldn't catch the fake infinity.
- 6 wrong answers between them, all too low, and none of them close.
- See also [the day 12 notes](https://github.com/RamsesKools/aoc-2026/blob/main/results/notes.md#day-12-interrupted-after-about-45-hours) on the interruptions.
