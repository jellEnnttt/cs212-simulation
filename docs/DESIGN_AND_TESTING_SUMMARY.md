# Design and Testing Summary
**CS 212 - Introduction to Computational Science, 1st Sem AY 2026-2027**
**Project:** Cellular Automata Simulator (Game of Life)
**Members and contributions:** *(fill in: name - what each person did, e.g. engine, GUI, testing, manual, video)*

## 1. Modeling question
How do initial density, starting pattern, rule and edge treatment affect the number of live cells over time and the final outcome (extinction, stable pattern, oscillation, or ongoing change) of a 2D cellular automaton?

## 2. Model
- **Entities/states:** N x N grid of cells; state 0 (dead) or 1 (alive).
- **Variables:** grid size N, initial density p, random seed, rule (B, S sets), wrap flag, generation t, population P(t).
- **Time step:** one generation; all cells update simultaneously from the previous grid.
- **Neighbourhood:** Moore, 8 neighbours. k = number of live neighbours.
- **Rule (Bx/Sy):**
  - dead cell: next state = 1 if k in B, else 0
  - live cell: next state = 1 if k in S, else 0
  - Default Conway B3/S23: a live cell survives with 2 or 3 neighbours; a dead cell is born with exactly 3.
- **Initial condition:** Random: each cell alive with probability p using `random.Random(seed)`; or a fixed pattern.
- **Edges:** wrap-around (torus, index mod N) or dead outside.
- **Stopping:** extinction, no change in a generation, or max generations.
- **Outputs:** generation, live cells, density %, births and deaths in last step, population-vs-generation graph.

## 3. Flowchart
```
Start -> read and validate inputs -> invalid? -> show message, stop
                                   -> valid -> build generation 0 (seeded random or pattern)
   -> draw grid, results, graph
   -> [Start/Step pressed] -> for every cell: count 8 neighbours -> apply B/S rule into NEW grid
   -> replace old grid with new, generation += 1, record population
   -> draw -> extinct? / no change? / max generation? -> yes: stop (Reset available)
                                                       -> no: wait (1/speed s) and repeat
Pause freezes the repeat; Resume continues; Reset returns to the "build generation 0" step.
```

## 4. Test inputs, expected vs actual (model)
| # | Test | Expected (worked by hand) | Actual |
|---|---|---|---|
| 1 | 5x5, no wrap, horizontal blinker at row 2, cols 1-3; step once | Cells (1,2),(2,2),(3,2): ends and middle each have 2 or 3 neighbours as per B3/S23, so it becomes vertical | Matches; step 2 returns to horizontal |
| 2 | Block 2x2 | Each cell has 3 neighbours, survives; no birth anywhere, so unchanged | Unchanged, `step()` reports no change |
| 3 | Single live cell | 0 neighbours, dies; population 0 | Population 0, deaths = 1 |
| 4 | Glider on 10x10 torus, 4 steps | Same shape shifted +1 row, +1 column | Matches |
| 5 | Cell (4,4) on 5x5 with live cell (0,0) | wrap: 1 neighbour; no wrap: 0 | 1 and 0 |
| 6 | Same seed twice / different seed | Identical grids / different grids | As expected |
| 7 | Density 0% and 100% on 10x10 | Population 0 and 100 | 0 and 100 |

All 19 automated tests in `test_engine.py` pass (`python test_engine.py`).

## 5. Test inputs (interface)
| Test | Expected | Result |
|---|---|---|
| Empty, "abc", "40.5" as grid size; size 5 or 101; density -1 or 100.1; seed -3; max gen 0 | Warning box with a clear message, no run | Messages produced by `parse_params` (unit-tested) |
| Press Start twice / Start while running | Second press ignored, button disabled | Button disabled while running |
| Pause then Resume; Step while paused | Freezes, then continues from same generation | Works |
| Reset mid-run | Back to generation 0, graph and counters cleared, inputs unlocked | Works |
| Close and reopen the app | Starts at defaults (size 40, 30%, seed 42) | Works |

*Please re-run these GUI checks on your own computer before recording the video and tick them off.*

## 6. Comparison of two parameter settings
Grid 40x40, Conway B3/S23, wrap on, seed 42, 100 generations:

| Setting | Initial live cells | Peak | After 100 generations |
|---|---|---|---|
| Density 10% | 155 | 155 | 17 |
| Density 50% | 779 | 779 | 211 |

(Density 30% for reference: 467 initially, peak 538, 139 at generation 100.)

**Explanation:** with 10% density most cells are isolated (fewer than 2 neighbours) and die in the first steps (underpopulation), leaving few small stable or oscillating groups. At 50% density many cells are overcrowded (more than 3 neighbours) and die immediately, so the population drops sharply, then settles to a lower level of stable and oscillating patterns. Density therefore changes the speed of collapse and the final population, but does not lead to unlimited growth.

**Randomness check (30%, seed 1, 2, 3, 42):** after 100 generations the populations were 197, 142, 141 and 139. Different seeds give different outcomes, so one random run is not a guaranteed result.

## 7. Limitations
Two states only; fixed 8-cell neighbourhood; synchronous discrete time; finite grid so edges affect results (torus vs dead border); not a model of real populations; Python speed limits large grids at high speed.

## 8. References
- Gardner, M. (1970). The fantastic combinations of John Conway's new solitaire game "life". *Scientific American*, 223(4).
- LifeWiki (patterns such as the Gosper glider gun and rule definitions): https://conwaylife.com/wiki
- Python `tkinter` and `random` standard library documentation.

## 9. AI-use statement
*(Edit to match what your group actually did.)* Claude (Anthropic) was used to plan the model, generate the initial Python code (engine, Tkinter GUI, tests) and draft the manual and this summary. We verified the output by reading and understanding the code, running the automated tests, hand-checking the blinker, block and glider cases, running the app and trying invalid inputs, and comparing results across settings. All members can explain and modify the code.

## 10. Member contributions
*(fill in)*
