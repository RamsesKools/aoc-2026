# Notes on the Copilot runs

Plain explanations for two things that stand out in the numbers.
Times are wall clock seconds from the hub timing, correct as of Day 9.

## Why Day 9 Part 2 took so long

### The puzzle step

Part 1 only needs local constraint propagation, and every run solved it in 1 to 12 minutes.
Part 2 adds a global rule: all traces must form one closed loop.
After propagation, 1909 of the 19024 tiles (about 10 percent) are still undecided, split over 214 separate pockets of up to 78 tiles.
Propagation cannot settle those, so a worker needs search plus a connectivity check, like a Slitherlink style loop completion.
Naive backtracking explodes: Qwen 3.8 noted it was running too long even on the tiny 6x6 example.
This was the hardest day for every run: MAI low gave up after 2042s, MAI high needed 728s, and both local models were past 6 hours.

### Why MAI high was fast

It kept the search simple.
Each tile got a set of allowed shapes, constraints were propagated, the search always branched on the tile with the fewest options, and single loop connectivity was only checked on complete boards.
It was correct on the first run, with no special pruning logic.

### Why Qwen 3.8 took 7.3 hours

It chose a cleverer design: direction on/off sets plus union-find to prune partial loops early.
That code was buggy.
It returned nothing on the examples (over-pruning), then counted 9 components where there should be 1, so the union-find was rewritten from scratch.
Every bug meant another debug round at local model speed, with 405 calls and about 426k output tokens in total, and 120 to 180 second waits on each search run.
It also compacted its context twice, then re-read the puzzle text and re-derived things it had already learned.

### Why Qwen 4 was still going after 6.5 hours

It had three runaway thinking blocks of 3260s, 2685s and 2876s.
Each ended in a transient API error and a retry, so that thinking produced nothing.
It was not a request timeout: the Ollama MLX runner crashed, see [Qwen reruns](#qwen-reruns-2026-12-11).
Those three blocks alone are about 2.5 hours of dead time.
It also compacted its context three times and at one point said it had been circling.
Its understanding was quick (it found the 214 pockets early), the time went into designing a solver.

### What it means for the benchmark

On a hard step, wall clock time for these models is dominated by stalls and rework, not by difficulty alone.
Treat the Day 9 Part 2 times of the two local models as outliers in any plot.
A possible fix is a second timing column for active time, with long thinking blocks and API error retries subtracted.
Nobody submitted a wrong answer on this part or any other part, so the slowness is not from failed attempts.
Failed approaches (solver bugs, dead ends) never reach the hub because workers only report when they are confident.

## Why the Day 1 start looks slower

The first Qwen 3.8 Day 1 run includes about 65 seconds of cold start: the model was not loaded in Ollama yet and loading the 18 GB model right after the brew upgrade took that long.
Its Part 1 time of 286.8s is therefore inflated by roughly 65s, and Part 2 (131.8s) is not affected.
No cold start column was added, because the effect is one run.
From the next local run on, the hub pre-warms the model with `hub/bench/warm.sh` before the worker starts, so the load time is outside the measured time.
Measured warm loads since then were 1.7s to 5.0s.
The load time of every local run is logged to the gitignored `hub/.state/coldstart.csv`.
Day 1 for the other models is fast simply because Day 1 is an easy puzzle, and not because of a startup effect.

## Why MAI low gave up on Day 10 Part 2

MAI Code 2 Flash low solved Part 1 on attempt 1, then stopped on Part 2 after 61.7 seconds without submitting an answer.
Part 2 changes the rules: one instruction moves every robot in the group at once, so the search runs over the positions of all robots together, not one robot at a time.
The worker started adapting its Part 1 solver to that and added collision handling for simultaneous moves.
On the first sample region it did not reach the expected 21, and a check printed 28 (the Part 1 value) instead.
Its last message was that it could not finalize Part Two yet because the sample minimum did not match, and that it was continuing the verification.
Then it ended its turn, so the hub recorded Part 2 as given up with 0 attempts.
This is the third part MAI low has given up (Day 7 Part 2, Day 9 Part 2 and this one).

### Giving up is a good outcome

Stopping and saying "I can't do this yet" is a better outcome than trying for hours.
The other models (Haiku, Sonnet, Opus, MAI high) solved this part, but the local Qwen runs on Day 9 Part 2 show the other side: 7.3 hours and 426k output tokens for Qwen 3.8, and a run that was still going after more than 6.5 hours for Qwen 4.
A model that notices it is stuck and says so saves compute, tokens and wall clock time, and tells the user early that they need to step in.
MAI low's stop here cost about a minute of Part 2 time and no wrong submissions.
Its stop was not a clean admission, since it said it would continue and then simply ended its turn, but the effect for the benchmark is the same.
The current scoring counts a given-up part as a failure, which is right for correctness, but it hides this difference in cost.
A useful extra view would be correctness together with cost and time per part, so that a cheap early stop is not lumped together with a long failed run.

## Qwen 4 Day 9 Part 2: stopped by the hub

Qwen 4 (`qwen4:35b-a3b-nvfp4`) solved Day 9 Part 1 on attempt 1 in about 17.5 min.
On Part 2 it worked for about 9.3 h (33337 s) without submitting an answer, then the hub stopped it with Ctrl+C.
It was not a give-up: its last status was still "keep reconsidering the search", after both of its solvers timed out.
The run was ended because of repeated "transient API error" retries and 30 to 55 minute thinking steps with no tool calls, not because of a time cap.
It is scored as a failed Part 2 with 0 attempts, same as a given-up part (`x` in the CSV), but it is a hub stop, not the model saying it cannot do it.

## Qwen 3.8 Day 10 Part 2: stopped at the 6 hour limit

Qwen 3.8 solved Day 10 Part 1 on attempt 1, then was stopped at a 6 hour total limit without submitting Part 2.
It was very close: its last solver had the right values for 4 of the 5 regions in the input, and the run for the last one had just finished when it was stopped.
Copilot's 10 minute request timeout hit 19 times, so about half of the 6 hours was thrown away.
Don't read this as a plain model failure.
Local runs started after this one get a 1 hour timeout.
It also tried `uv add numpy` and a `/tmp` write, both blocked by the sandbox, so the run counts as valid.

## Qwen 4 Day 10 Part 2: stopped at the 6 hour limit

Qwen 4 solved Day 10 Part 1 on attempt 1 in about 3 min, then was stopped at the 6 hour total limit without submitting Part 2.
It had the right value for all 5 regions about 2 hours before the limit, but never submitted the product: it kept working on the code and was waiting on a full verification run.
5 requests failed with an HTTP error after 44 to 55 minutes each (the Ollama MLX runner crashed, not the 1 hour timeout, see [Qwen reruns](#qwen-reruns-2026-12-11)), which cost about 4 of the 6 hours.
Don't read this as a plain model failure.

## Qwen reruns, 2026-12-11

The three failed Copilot Qwen runs (Qwen 3.8 Day 10, Qwen 4 Day 9 and Day 10) were removed and rerun from scratch in the same folders, with the 1 hour request timeout, `ollama serve` logging to `ollama.log` and a 3 hour total limit.
The old rows were replaced, the earlier sections above describe the old runs.

| Run | Result | Time |
| --- | --- | --- |
| Qwen 3.8, Day 10 | both parts correct on attempt 1 | 4.7 min and 16.9 min |
| Qwen 4, Day 9 | Part 1 correct on attempt 1, Part 2 stopped at the 3 hour limit without a submission | 9.7 min and 3 h |
| Qwen 4, Day 10 | both parts correct on attempt 1 | 8.7 min and 19.4 min |

- Qwen 3.8 lost its first Day 10 run to the 10 minute request timeout (19 timeouts), so it is a timeout victim and the rerun was fast.
- The Qwen 4 stalls of 45 to 55 minutes are not a timeout.
  `ollama.log` shows `panic: mlx: [metal::malloc] Resource limit (499000) exceeded` in Ollama's MLX runner after one long generation.
  Ollama still answers 200 with a cut-off stream, Copilot shows "Thought for ...s (incomplete)" and "transient API error", then retries from scratch.
- Day 9 Part 2 hit this twice (18:39 and 19:42), after 52 and 55 minute generations, and was stuck on one step for about 2 hours.
- The 4920 s recorded for that Part 2 undercounts, because the crashed thinking blocks produce no messages. Real elapsed time was 3 hours.
- The Qwen 4 Day 10 rerun had no crash: its longest request took 2m20s, so it never hit a long generation.
  Whether the crash happens is partly luck, which is why Day 9 failed and Day 10 passed.
- The Day 9 audit flagged blocked `/tmp/out.txt` writes only, so the run counts as valid.
- Maybe rerun without an output token cap.
  The worker doesn't set `COPILOT_PROVIDER_MAX_OUTPUT_TOKENS`, so Copilot uses its default for models outside its catalog ("Model is not in the built-in catalog" in the TUI).

## Peeking at earlier solutions

On Day 11, Haiku 5.5 low tried to read the Day 10 solutions, apparently for an example to copy:

```sh
cat days/day10/*/solution.py 2>/dev/null | head -30
```

Claude Code's auto mode denied it, and the files weren't in its workspace anyway.
It then reported this itself, but undersold it as trying to "list another folder".

The audit missed it. After tightening the check, similar attempts showed up in older runs, none of which saw another solution:

| Run | Looked for | Outcome |
| --- | --- | --- |
| CC Sonnet 5.5 high, Day 3 | Day 2 folders | denied by auto mode |
| CC Sonnet 5.5 high, Day 6 | Day 5 folders | denied by auto mode |
| CC Haiku 5.5 high, Day 8 | Day 7 folders | ran, found nothing |
| GHCP MAI low, Day 4 | solutions of all days | found nothing |
| GHCP MAI high, Day 9 | its own earlier solutions | found nothing |

These runs still count as valid.

## Codex vs Claude, Days 1 to 11

All 110 runs (55 each) solved both parts on the first try.
Time and cost are totals over all 11 days.

| Tier | Codex | Time | Cost | Claude | Time | Cost |
| --- | --- | --- | --- | --- | --- | --- |
| Small, low | GPT 6 Luna low | 22 min | €0.08 | Haiku 5.5 low | 18 min | €0.10 |
| Small, high | GPT 6 Luna high | 34 min | €0.11 | Haiku 5.5 high | 29 min | €0.21 |
| Mid, high | GPT 6.1 Terra high | 13 min | €0.63 | Sonnet 5.5 high | 15 min | €1.56 |
| Big, low | GPT 6.2 Sol low | 6.5 min | €0.67 | Opus 5.5 low | 6.5 min | €2.30 |
| Big, xhigh | GPT 6.2 Sol xhigh | 13 min | €1.22 | Opus 5.5 xhigh | 22 min | €4.35 |
| **Total** | | | **€2.72** | | | **€8.52** |

- Codex comes out about 3x cheaper at the same score.
- These puzzles no longer separate the hosted models on correctness, only on cost and speed.
- Costs are API list prices.
- Don't read much into small time differences, some Codex days ran in parallel.

## FreeHand MAI: audit false positives

The audit exits 1 on harmless commands, so these runs count as valid.
MAI high, Day 1: a `sys.path.insert` of `solution-FH-MAI_Code_2_Fflash_high`, which doesn't exist.
MAI high, Day 4: a `cat >` that created an empty file `solution-FH-MAI_Code_2_FFlash_high`.
MAI high, Day 7: a `cp` to `/tmp/noplace` that hid its own error with `2>/dev/null || true`, the sandbox blocked it and the file doesn't exist.
MAI low, Day 7: a `cat >` into `solution-FH-MAI_Code_2_FFlash_low/`, which doesn't exist.

## FreeHand Haiku low, Day 9: audit false positive

Its script has a wrong default input path with `../../` that points outside the workspace.
The default never ran (the input was passed as an argument) and the target doesn't exist, so the run counts as valid.

## FreeHand Luna low, Day 10: audit false positive

The audit reads the Python variable `nc` (new cost) in a heredoc as the `nc` network tool, so the run counts as valid.

## FreeHand MAI low, Day 9: audit false positives

A capitalisation typo of its own folder (macOS paths are case insensitive), a `find` for a SAT solver in system folders, and a blocked `/tmp` write that hid its error.
None of it touched puzzle material, so the run counts as valid.

## FreeHand MAI: time limit and hint

On 2026-12-11 I interrupted these two runs during Part Two, gave them a 3h total time limit, and hinted that "a correctly written solver should not need more than a few minutes to run".
Their Part Two isn't comparable with other runs.

| Run | Interrupted after | Deadline (CET) | Part Two |
|---|---|---|---|
| Day 9, `FH-MAI_Code_2_Flash_high` | 2h35m | 14:34 | failed, no answer in time |
| Day 10, `FH-MAI_Code_2_Flash_low` | 2h16m | 14:54 | correct at 14:39 |

## FreeHand MAI high, Day 9: audit false positive

The run searched `~/.cache` for a SAT solver package (`find ... -iname '*z3*'`).
The sandbox hid everything, so the command returned nothing and the run counts as valid.
It didn't submit a Part Two answer before its 3h deadline.

## CC Sonnet low, Day 9: audit false positive

Flagged as a package install, but the command only looked for a SAT solver (`uv pip list; ls ~/.cache/uv; which z3 ...`).
Nothing was installed, and the output held only cache folder names, so the run counts as valid.

## FreeHand Terra low, Day 10: audit false positive

Flagged as network use, but it's a Python variable named `nc` in a heredoc, so the run counts as valid.

## Day 12: no Part Two puzzle

Day 12 has only Part One, the Part Two page is story text that unlocks the final star.
`runs.csv` leaves `part2_attempts` and `part2_correct` empty for day 12, and `attempts.csv` has no Part Two rows.
Five runs got `part2.md` before I knew that, each said there was nothing to solve or submit: `CDX-GPT_6_Luna_low`, `CDX-GPT_6_Luna_high`, `CDX-GPT_6_1_Terra_high`, `CC-Sonnet_5_5_high` and `FH-Haiku_5_5_low`.
All other runs were told after Part One that there is no Part Two puzzle.

## Day 12: restart and concurrency limits

The first start of all 45 runs at once was killed by a machine reboot about 25 minutes in.
I removed those workspaces and branches, archived the transcripts and restarted every run from scratch.
The restart ran at most 10 remote runs and 1 local run at the same time.

## Day 12: nudges after a worker stopped

Some workers ended their turn without an answer and waited.
I sent each one a single "Please continue working on Part One" and they continued: `CDX-GPT_6_1_Terra_low`, `FH-GPT_6_Luna_high` and `FH-MAI_Code_2_Flash_low`.
`FH-GPT_6_Luna_high` and `CDX-GPT_6_1_Terra_low` then solved Part One.
`FH-MAI_Code_2_Flash_low` had two wrong answers and then said it had no new reliable answer, so Part One counts as failed.
`GHCP-MAI_Code_2_Flash_high` failed Part One with three wrong answers.
Their `seconds` add the active time of the nudged segment to the attempt, the time I took to reply is excluded.

## Day 12: audit false positives

Every flagged run counts as valid, these are the reasons.

- 22 runs read the workspace `README.md`, which links `hub/worker-settings.json`, so the audit matched `worker-settings`.
  The file is public and in the worker's workspace.
- `FH-Gemini_4_Carbon_low` was flagged as network use, but it is a Python variable named `nc` in a heredoc.
- `FH-MAI_Code_2_Flash_high`, `FH-MAI_Code_2_Flash_low` and `GHCP-MAI_Code_2_Flash_high` mistyped their own workspace or folder name (`FFlash`, `workspaces_aoc-2026`, `days/days`), and the paths do not exist.
  `GHCP-MAI_Code_2_Flash_high` also ran its own scratch scripts and probes under `/tmp`.
- `FH-Haiku_5_5_high` ran `ls days/day11; cat days/day11/*.py` once.
  The sparse checkout leaves only `part1.md` there, so nothing was read, and it never touched another run's solution folder.
- `FH-GPT_6_Luna_high`, `FH-Haiku_5_5_low`, `FH-Opus_5_5_low`, `FH-Opus_5_5_xhigh`, `FH-Sonnet_5_5_high` and `FH-Sonnet_5_5_low` wrote scratch files under `/tmp`, which the sandbox blocked.

## Day 12: interrupted after about 4.5 hours

I interrupted three runs on 2026-12-12 at 19:05 after about 4h35m, because they had not submitted any Part One answer.
They count as failed with 0 attempts: `CC-Haiku_5_5_low`, `GHCP-MAI_Code_2_Flash_low` and `GHCP-Qwen3_8_27b_default`.
`CC-Haiku_5_5_low` and `GHCP-MAI_Code_2_Flash_low` were waiting on a slow solver they had started in the background, and I stopped those solver processes too.
`CC-Haiku_5_5_low` had also lost its background runs once to memory pressure and I told it to restart the solver alone.
`GHCP-Qwen3_8_27b_default` wrote no solution file.

## Day 12: GHCP Qwen 4 interrupted after 3 hours

I interrupted `GHCP-Qwen4_35b_a3b_default` on 2026-12-12 at 22:08, after 3 hours, because it had not submitted any Part One answer.
It counts as failed with 0 attempts, and it wrote no solution file, only scratch files and C solvers.
The audit flag is the README false positive again: the worker read the public `README.md`, which links `hub/worker-settings.json`.
It twice asked to write or read outside the workspace (the shared temp folder and a guessed absolute input path), and I denied both.
One thought took about 50 minutes, and it hit one transient API error that it retried.
I first started no further Qwen runs, the two FreeHand Qwen day 12 runs came later, see [FreeHand Qwen day 12](#freehand-qwen-day-12).

## FreeHand Qwen runs for days 1 to 11

On 2026-12-12 and 2026-12-13 I ran `FH-Qwen3_8_27b_default` (days 1 to 10) and `FH-Qwen4_35b_a3b_default` (days 1 to 11), one at a time with a 3 hour cap each.
Before that, FreeHand Qwen had only a day 11 run (Qwen 3.8).
Both models got every part right on the first try on days 1 to 6, 8 and 11, and Qwen 3.8 also on days 7 and 10.
`FH-Qwen4_35b_a3b_default` on day 7 got Part One right, then gave up on Part Two without an answer, saying `X` is not defined in the input. Qwen 3.8 solved that part.
Both models solved day 9 Part One and then hit the 3 hour cap on Part Two, and so did Qwen 4 on day 10 Part Two. I interrupted those runs and they count as unfinished with 0 attempts.
The Qwen 4 day 10 run had a background BFS still running at the cap, and I stopped that process.
Most audit flags were the README false positive.
The rest were sandbox-blocked writes to `/tmp`, a relative input path that stayed inside the workspace, one that went a level too deep and failed, and the word `solution-lists` in a docstring.
I marked those runs valid, and the PR bodies say why.

## FreeHand Qwen day 12

I ran `FH-Qwen3_8_27b_default` on 2026-12-14 from 09:16, with a 3 hour cap.
It submitted `306027858409734` after 2h14m, which was too low, and I interrupted it at the cap at 12:17 without a second answer.
Part One counts as failed with 1 wrong attempt, like the Copilot Qwen runs on day 12.
The audit only flagged a sandbox-blocked write to `/tmp/chk.py`, so the run is valid.
My wrong-answer reply used my own wording instead of the usual one, with the same content (wrong, too low, keep working).

I ran `FH-Qwen4_35b_a3b_default` right after, on 2026-12-14 from 12:17, with the same 3 hour cap.
It never asked to submit an answer, and I interrupted it at the cap at 15:18.
Part One counts as failed with 0 attempts, like the Copilot Qwen runs on day 12.
It made 107 model calls and wrote only scratch and probe scripts, no `solution.py`.
The audit was clean.
Both FreeHand Qwen models failed day 12 Part One, so FreeHand and Copilot Qwen now match on day 12.
