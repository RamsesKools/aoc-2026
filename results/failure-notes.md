# Failure notes

Per failure day: the intended approach, then one verdict per failed run.
Working notes behind [Why runs failed](failures.md).

## Day 7

### Reference

- Part 1: resolve `SHOVEL` by forward propagation (`at`, `from`, `between`), every run got it.
- Part 2: `X` is never defined, it only appears as an endpoint of a `between`.
  You have to run the relations backwards (`X = 2*M - A`, `P = B - offset`), or solve all lines as one linear system.
- The input also has names defined more than once and many undefined names, which is noise.
- The trap: concluding "X is undefined, the puzzle is broken" instead of inverting the relations.
- Reference: `days/day07/solution-CC-Opus_5_5_xhigh/solution.py` (exact Gauss-Jordan over all lines).

### Failed runs (all Part 2, 0 attempts)

#### CC-Haiku_5_5_low: gave up early (34s)

- Gave up on its own 34s after getting Part 2: "Resolving `X` from this file is impossible", asked the hub to re-check the input.
- Only reused the Part 1 forward solver with the target swapped, never mentioned inverting relations.
- Treated duplicates and undefined names as a corrupt input instead of noise.
- No loops, no slow code, no compactions.

#### FH-Haiku_5_5_high: gave up early (37s)

- Same as CC Haiku low: reran the forward solver with `target='X'`, got "No definition for X", ran two diagnostics and stopped.
- Final: "The input looks incomplete or wrong... I won't guess a coordinate."
- Its reasoning weighed "duplicates are the twist" vs "input is corrupt", never inversion.
- High effort didn't help, it stopped as fast as the low effort runs.

#### FH-Haiku_5_5_low: gave up early (24s)

- One forward solve with target `X` (`KeyError: 'X'`), one grep, one duplicate count, then stopped.
- Final: "I can't compute Part Two yet: the input never defines `X`", asked whether to re-save the input.
- No Part 2 code at all, inversion never mentioned.

#### FH-Qwen4_35b_a3b_default: misread the puzzle, gave up after 21 min

- Treated `X` as a location that must be defined (or a shape drawn by the points), never as an unknown to solve for.
- About 20 probe scripts asking the same question ("is X defined?", "do the points form an X?", "is the file two interleaved versions?"), plus four 15-20k char thinking blocks.
- Closest moment (00:23:17): "maybe the instructions are meant to be read as a whole system of linear equations, and 'X' is a variable..." then dropped it: "part 2 clearly says the location is named X".
- Final: "I'm not going to burn an attempt guessing", blamed a mangled input.
- No slow code, no compactions, the 21 min is mostly thinking time at local model speed.

#### GHCP-MAI_Code_2_Flash_low: right idea, parsing bug, gave up after 2 min

- The only day 7 failure that tried the right idea: derived `X` from a midpoint relation and built a Fraction-based linear solver.
- Bug: rules stored as `rules[name] = ...`, so a later line for the same name overwrote the one that mentions `X`. Verified in its code and the input.
- The solver then reported `X free`, and it read that as "the puzzle is underdetermined" instead of "I lost an equation".
- Duplicates are the key: both definitions of that name together pin `X` down. The reference keeps every definition.

### Day 7 pattern

- All 5 gave up on their own with 0 attempts, none were capped, none looped for hours, none ran slow code.
- 4 of 5 never considered inverting the relations and blamed the input ("incomplete", "mangled", "re-save it").
- Haiku stopped in under 40s at both low and high effort, effort made no difference.
- MAI low had the right idea but a dict-overwrite bug, and trusted its buggy solver over the puzzle.
- Qwen 4 came closest in words (linear equations) but argued itself out of it.

## Day 9

### Reference

- P1: local constraint propagation on a pipe grid, every run solved it in 1 to 12 minutes.
- P2: every trace must form one closed loop, a global constraint.
- After propagation about 10 percent of tiles (1909 of 19024) stay undecided, in 214 pockets of up to 78 tiles (see [notes](notes.md#the-puzzle-step)).
- Needs search plus a connectivity check, Slitherlink style.
- Reference: `days/day09/solution-CC-Opus_5_5_xhigh/solution.py`, edge variables, propagation with an undo trail, branch on the most constrained edge, single-loop check.
- MAI high on GHCP passed in 728s with a plain version: fewest-options branching, loop check only on complete boards.
- Trap: naive backtracking or per-pocket brute force explodes, and clever early pruning is easy to get wrong.

### Failed runs (all Part 2, 0 attempts)

#### GHCP-MAI_Code_2_Flash_low: right approach, too slow, gave up after 34 min

- Gave up on its own: "the current backtracking search did not finish within the solver timeout".
- No thinking stalls, API errors or compactions, the time went into waiting on its own code.
- 6 full runs on the real input of 1 to 9 minutes each, all killed by itself, plus a C++ port that failed to compile.
- Approach matched the simple passing one: shape domains, propagation, smallest-domain branching, loop check on complete boards.
- Flaw: every branch copied and restored the whole 19k-tile domain dict (`solution.py:199`, `:209-210`), rescanned all tiles per node (`:192`) and re-queued all tiles per propagate (`:116-117`).
- Examples all passed, the real input never finished.
- It reran the same slow design instead of switching to an undo trail.

#### FH-MAI_Code_2_Flash_low: slow global search, ended mid-work after 37 min

- Ended its turn with "I'm still working through Part Two's exact loop constraint solver" and no answer, scored as failed.
- About 31 of 36 minutes was waiting on 7 runs of the same pure-Python search (32s to 11 min each), all killed with no answer.
- Also hunted for a SAT solver on the system and tried clang, Go and Swift, all blocked or missing.
- Approach: 6-bit shape domains, full-board propagation per node with no undo trail, whole-board copy per branch, loop check only at leaves.
- Examples passed after 3 min, the real input never finished.
- Only in its last minute did it notice the 1909 open tiles split into 214 pockets of at most 78, the key structure; `solve.js` is a 6-line stub.

#### FH-MAI_Code_2_Flash_high: one 2.5h blind run, then panic rewrites

- Stopped by the hub at the 3h deadline, no answer.
- Its first backtracker passed both examples, then one real-input run blocked for 2h29m (00:06 to 02:35) with no output, about 85% of Part 2.
- After the hub's hint ("a correctly written solver should not need more than a few minutes") it rewrote the solver about 8 times in 25 min: hand-written DPLL with cycle-cut clauses, domain search, C++.
- The DPLL rescans all clauses per step, restarts from scratch on every cut (`solution.py:134-135`) and hit a RecursionError; clang++ was blocked by the sandbox.
- Final `solution.py` crashes on the real input with "Invalid shape degree".
- High effort made it slower, not smarter: MAI high on Copilot passed in 12 min with the plain search.

#### GHCP-Qwen4_35b_a3b_default: understood it, never wrote Part 2 code, lost 60% to MLX crashes

- Stopped at the 3h cap (2026-12-11 rerun), no answer.
- Analysis was quick: by 16 min it had found the 214 pockets and checked loop parity.
- 16 to 32 min: one 950s think-only call (58k output tokens) looping on "let me write the code" without code.
- Then two Ollama MLX runner crashes after 52 and 55 minute generations, about 108 of 180 minutes dead, and the last retry was still running at the cap (see [Qwen reruns](notes.md#qwen-reruns-2026-12-11)).
- `solution.py` is still Part 1 propagation only: no branching, no undo trail, no loop check.
- Partly infrastructure, partly a planning loop.

#### FH-Qwen3_8_27b_default: 2 hours of its own modelling bugs, then out of time

- Stopped at the 3h cap, no answer.
- About 90 turns and 60 scratch scripts; no API errors or compactions.
- 00:08 to 01:53 went into a forced-edge bug (checked the wrong direction, 9 forced edges instead of 25) and buggy per-pocket matching rewrites.
- First global search passing both examples at 02:00; its one real-input run was killed after 600s at 02:21.
- The loop check ran only on complete leaves, with no early pruning or most-constrained branching.
- Then 22 min of thinking without a tool call and more 5 to 7 min stalls until the cap.
- `solution.py` still solves pockets independently and returns nothing because all 214 have several local fills (`solution.py:168`); the global solver stayed in scratch files.
- The same model on Copilot solved it, but needed 7.3h with no cap.

#### FH-Qwen4_35b_a3b_default: the wrong model of the problem, polled for 2.9 hours

- Stopped at the 3h cap, no answer.
- No runaway thinking, MLX crashes or compactions this time; model time was about 67 min, the rest waiting on tools.
- Treated Part 2 as a Hamiltonian path walk over all 19k free cells from `free[0]` (`repair.py:105`), with a flood-fill check per node, ignoring its own Part 1 propagation.
- Passed both examples, then relaunched the same whole-board DFS about 8 times with small tweaks and `sleep 120` to `300` polls; it never got past depth ~4800 of 19024.
- Context grew to 160k tokens, so late calls took about 200s just to read the prompt.
- At 02:30 it noticed the 214 small pockets but never built a per-pocket solver.

### Day 9 pattern

- Opposite of day 7: nobody misread the puzzle. One run gave up, one stopped mid-work, and 4 were cut off at the 3h cap.
- Every run understood the goal and every run with code passed the examples. The failure was always on the real 140x140 input.
- 5 of 6 spent most of their time waiting on their own slow search, rerunning it with small tweaks instead of changing the design.
- Common flaws: copying the whole board per branch, no undo trail, loop check only at full boards, or a search over all tiles instead of the 1909 open ones.
- 4 of 6 found the 214-pocket structure but none used it well; the reference doesn't need it either.
- GHCP Qwen 4 is the exception: Ollama crashes and a planning loop meant it never wrote Part 2 code at all.

## Day 10

### Reference

- P1: robots move one at a time, fewest moves to put every robot in its own shelter (assignment plus collision handling).
- P2: broadcast mode, one instruction moves every robot in the group, blocked robots stay put, robots in a shelter leave again if they can move.
- So P2 is a shortest path over the joint state of all robots in a region; the state space is the product of robot positions.
- Reference: `days/day10/solution-CC-Opus_5_5_xhigh/solution.py`, A* over joint states with an admissible heuristic from exact distances on small robot subgroups (`group_distances`, `broadcast_cost`).
- Trap: plain BFS over the joint state blows up on the bigger regions; robots that each reach a shelter at different times still need the same final step.
- MAI low on Copilot is already covered in [notes](notes.md#why-mai-low-gave-up-on-day-10-part-2).

### Failed runs (all Part 2, 0 attempts)

#### FH-Haiku_5_5_low: one naive BFS, then stopped to ask

- Stopped on its own after 17.5 min with "Part Two is not solved yet" and asked the user whether to try A*/IDA* or a longer run; no reply came, so 0 attempts.
- About 16 of those minutes were one foreground command running plain BFS over all robot positions on the real input, killed by the 900s tool timeout.
- `part2.py:26-51`: BFS over the sorted tuple of robot positions, no heuristic, no pruning, no progress output.
- Examples (21, 16, 34) passed from the start; the blocker was a region with 12 robots.
- It named the fix (A* with a per-robot lower bound) in its last message but didn't try it.

#### FH-GPT_6_Luna_low: a one-character typo, then gave up after 1.5 min

- Gave up on its own: "not ready to submit a Part Two answer... Part Two remains unsolved".
- Right model of broadcast mode (joint-state A*), but the move table ignores `dy`: `ix.get((x+dx,y), ...)` at `part2_test.py:13`, so up and down never move anyone.
- The example (21) never passed; it blamed the collision rule, patched that, and the result didn't change.
- Its own trace showed every `U` and `D` leaving robots in place, and it reprinted the file, but still missed the typo.
- No slow code or stalls in Part 2; `solution.py` holds only Part 1.

#### GHCP-MAI_Code_2_Flash_low: kept Part 1's per-component sum, stopped after 62s

- Ended its turn saying it "can't finalize Part Two yet" and was "continuing the sample verification", no answer (see [notes](notes.md#why-mai-low-gave-up-on-day-10-part-2)).
- Its new joint-state BFS in `solve_component` (`solution.py:63-101`) was fine and returns 21 on example region 1 when called directly.
- The bug was upstream, kept from Part 1: `minimum_instructions` splits a region into connected components and sums one search per component (`solution.py:52-60`).
- In broadcast mode robots in different components still share every instruction, so summing gives the Part 1 value (28) instead of 21.
- It checked the BFS and replayed the sample moves by hand, but never looked at the split.
- No slow code in Part 2; its slow runs were all in Part 1.

#### FH-Qwen4_35b_a3b_default: 4 of 5 regions solved, the 12-robot one never finished

- Stopped at the 3h cap, no answer; a background BFS was still running.
- Correct broadcast model and plain joint BFS; after fixing a parser bug (robot tiles not walkable) all 3 examples matched by 00:15.
- By about 00:40 it had 4 of the 5 real regions; the last one has 12 robots, each in its own small block, so joint BFS is around 17^12 states.
- One debug command hung for the full 3600s tool timeout (00:41 to 01:41), then a background BFS on that region crawled to about 130M states at depth 24 until the cap.
- It saw the block structure but went back and forth (per-block sums just give the Part 1 value) and never built a heuristic or A*.
- No API errors, crashes or compactions this time, but many 12 to 20k character thinking blocks and silent gaps of up to 18 min.
- `solution.py` is still Part 1 only; all Part 2 work is in `tmp/`.
- Copilot Qwen 4 solved this part in 19 min on its rerun.

### Day 10 pattern

- Two kinds of failure: 2 quick stops with a wrong example, and 2 brute-force BFS runs that couldn't scale.
- Quick stops (MAI low 62s, Luna low 1.5 min): a small bug kept the example wrong, and each misdiagnosed it and quit without finding it. Luna's was a `dy` typo, MAI's a per-component sum left over from Part 1.
- Brute force (Haiku low 17.5 min, Qwen 4 3h): plain joint BFS passed the examples and died on the 12-robot region. Both named A* or a lower bound but never built it.
- Haiku low ended by asking the user which approach to try, so it counts as a stop with 0 attempts.
- Every failure was a low-effort or local model; every high-effort run solved it.

## Day 12

### Reference

- Day 12 has only Part One, so these are all Part 1 failures (see [notes.md](notes.md#day-12-no-part-two-puzzle)).
- The final map is about 9.7 million tiles square in the example and bigger still for the real input, so it can't be built or searched tile by tile.
- Every mundane room has one door in the middle of each side, so each room collapses to a 4x4 table of distances between its doors.
- One level up, a room's recursive diagram becomes a small graph of its sub-rooms' doors (each sub-room's table, plus 1 step to cross into a neighbour), and Dijkstra gives that room's own 4x4 table.
- Repeat for 9 levels (8 expansions plus mundane mode); the answer is the west-to-east distance of room `T`.
- Opus xhigh does exactly this (`build_level`, `macro_matrices`) and asserts that openings off the middle of a side only lead into dead ends.
- 37 of 45 runs solved it, and 2 of those (FH Luna low, FH MAI high) only on the second try.

### Failed runs (all Part 1)

#### GHCP-MAI_Code_2_Flash_low: one brute-force run, then 4.5h of waiting

- Interrupted by the hub after 4h37m, 0 attempts, only 6 model calls.
- Wrote `solution.py` in one go at 00:01:25, ran it in the background and said "I'm still running the solution and will report once it finishes" at 00:02:01; nothing else happened for 16,522s.
- The approach is A* over the full implicit map (`solution.py:125-150`), seeded from every left-edge opening, which it first tries to enumerate by recursing through all 8 levels (`boundary_openings`, `:91`); no collapse into door tables.
- Never ran an example; the script reads only the real input, and it still carries an abandoned half-function and "Wait:" comments.

#### FH-MAI_Code_2_Flash_low: one level short, 2 wrong answers, gave up after 21 min

- 2 wrong answers, both too low; the second was the first plus 1, a guess.
- Ended its turn once and got one nudge, said "Ready to submit" without a number, then said it had no new reliable answer.
- Its door tables keep all 76 edge tiles per room (`solution.py:4-5`) instead of the 4 middle doors: heavier, but sound.
- The bug is the level count: it builds 8 levels on top of the mundane rooms (`:139`), the reference builds 9 (8 expansions plus room `T`'s own diagram), so its answer is for one expansion fewer.
- It never ran either example (40 and 19472200), which would have caught this at once; its depth 1 and 2 checks were against its own brute force with the same level offset.
- Only one slow run (a depth 3 grid, killed at 300s).

#### GHCP-MAI_Code_2_Flash_high: guessed a recurrence, 3 wrong answers in 2 hours

- 3 wrong answers, all too low, then ended by the hub at 2h07m.
- Got exact distances for the shallow levels by brute force (depth 2 only after fixing a reversed base-19 digit order at 01:43); depth 3 never finished.
- Each submission extrapolated those few values with a fitted formula; the final `solution.py:1-20` doesn't even read the input, it just prints the extrapolation.
- At 01:31 it computed per-room door tables, the reference idea, but ran a slow search on them instead of composing levels.
- About 25 scratch scripts, and most of the time went to exact searches that ran 5 to 20 min each before it killed them; one was OOM-killed.
- Answers rose only because the fitted constants changed, never because anything was verified; the 8-expansion example was never tested.
- FH MAI high also missed once, then solved it on the second try.

#### CC-Haiku_5_5_low: correct and too slow, interrupted after 4.5h

- Interrupted by the hub at 4h37m with 0 attempts.
- Had the reference design within 5 min: door tables from BFS, Dijkstra per level, 9 levels; both examples passed (40 and 19472200) at 00:05:42.
- But it kept every opening on a side as a port instead of only the middle door, so the number of ports grows by 19x per level, and levels 8 and 9 on the real input ran for hours.
- Then it only waited: a 33 min gap, a watcher loop, memory pressure killed the solver after another hour, it waited 28 min for the hub to say restart, and the restarted solver ran 2.5h until the interrupt.
- It noted only 84 pairs were ever reachable but never used that to drop the dead ports.
- About 12 commands in 4.5h; nearly the whole run was waiting.

#### GHCP-Qwen4_35b_a3b_default: brute force plus one 61 min thought, interrupted at 3h

- Interrupted by the hub at 3h, 0 attempts, only scratch files and C solvers in `.scratch/`.
- First 15 min: three denied attempts to write to the shared temp folder before it used workspace paths.
- A C brute-force BFS matched the 40 example and the real map at 1 expansion by 00:34.
- Then one think-only call of about 61 min (00:34 to 01:35), then a failed and a successful compaction.
- The rest went to fitting a path recurrence to small cases and a bitset BFS that reached 2 expansions; 8 was hopeless that way.
- It noticed the single middle door per side but never turned that into per-room door tables.

#### FH-Qwen3_8_27b_default: the right algorithm, sunk by a fake infinity

- 1 wrong answer (too low) at 2h14m, then cut off at the 3h cap.
- About 1h40m of slow thinking before any working code (gaps of 26, 49 and 18 min).
- Then fast: the 40 example at 01:40, 19472200 at 01:47, fixed its own level off-by-one at 02:10, submitted at 02:13.
- The design matches the reference, but unreachable door pairs are stored as `10**9` (`solution.py:42`) and added as real edges in the next level (`:73`).
- Deep real distances are far above 1e9, so Dijkstra takes the fake shortcut and undercuts the true answer; the example has no unreachable door pairs and shallow real levels stay below 1e9, so every check passed.
- After the wrong answer it spent 45 min re-validating the same method with full-grid BFS scripts that timed out at 120s, and never looked at the infinity.

#### GHCP-Qwen3_8_27b_default: reached the reference algorithm, then distrusted it

- Interrupted by the hub at 4h35m, 0 attempts, no solution file (inline heredocs only).
- Most of the time was thinking stalls of 5 to 31 min between calls; no slow code, no crashes, one compaction.
- Spent 00:17 to 00:48 re-checking its map builder against the corner drawings in `part1.md`.
- At 02:39 it had the reference algorithm, 4x4 middle-door tables composed level by level, and reproduced every example level up to 19472200.
- On the real input it got exactly its own `INF = 10**9` sentinel, for room `M` (first in the file, though the puzzle says `T`) and for `T`.
- Likely causes are the same fake infinity as FH Qwen 3.8 (real deep distances pass 1e9) and one level too few; it instead decided the 4x4 tables were "too lossy".
- The last 1h45m went to brute-force BFS and connected-component checks on small real maps, contradicting itself, with no candidate answer.

#### FH-Qwen4_35b_a3b_default: never left the expanded grid, cut off at 3h

- Cut off at the 3h cap, 107 model calls, 0 attempts, no `solution.py`.
- Huge thinking turns (around 20k characters) with silent gaps of 53 and 50 min.
- Had a parser, the 4x4 door tables (`core.py:52`) and the 40 example by about 00:20.
- But its Dijkstra (`solve_contracted`, `core.py:75`) runs over the expanded grid of room names (`expand`, `core.py:28`), which is 19^9 rooms wide at 8 expansions; two runs that tried it were killed for memory or time.
- It described the level-by-level idea in its last long thought (02:08) and at 02:58 was still noting it "needs a hierarchical solver", but never wrote it.

### Day 12 pattern

- 8 failures out of 45, with 6 wrong answers between them, all too low (8 of the 9 wrong answers in the whole benchmark are on day 12).
- Three kinds of failure:
  - Never found the level-by-level collapse and brute-forced or extrapolated (GHCP MAI low, GHCP MAI high, both Qwen 4 runs).
  - Found it, but a small bug sank it: one level short (FH MAI low), a `10**9` fake infinity (FH Qwen 3.8, likely GHCP Qwen 3.8 too).
  - Found it, correct on both examples, but kept every opening instead of the middle door and waited 4.5h on it (CC Haiku low).
- The examples were the decider: the runs that never ran the 19472200 example (both MAI runs, both Qwen 4 runs) never knew their method was wrong.
- The example had no unreachable doors and small distances, so it couldn't catch the fake-infinity bug.
- Two interrupted runs (CC Haiku low, GHCP MAI low) spent over 4h just waiting on one background process.
- The wrong answers were guesses rather than near misses: MAI low added 1, MAI high refitted a formula, Qwen 3.8's was off by a whole fake shortcut.
