# Mega Monopoly Landing-Frequency Simulator — Project Status

**Last updated:** 2026-08-07
**Branch:** `monopoly-sim` (branched from `main` at `b6178cb`)
**State:** **Complete.** All 15 implementation tasks are done and committed, all 78 tests pass,
and the simulator runs end to end: `.venv/bin/python main.py --games 1000 --turns 200` prints a
ranked table and writes a CSV plus three charts in about 4 seconds.

---

## 1. Project overview

This project simulates the *movement* of Monopoly: The Mega Edition — dice, the speed die,
jail, and Chance/Community Chest cards — across many independent 4-player games, in order to
answer one question: **which spaces and colour groups get landed on most often by chance?**
The output is a ranked table, a CSV, and three charts. Deliberately out of scope is
everything economic: money, rent, bankruptcy, trading, building, auctions. The only economic
state tracked is a single ownership flag per purchasable space, which exists purely so the
speed die's "Mr. Monopoly" face — *advance to the next unowned property* — can be evaluated
at all. Three design decisions shape the codebase. **(a) Movement-only:** landings are
counted, nothing is paid, and games run a fixed 200 turns rather than ending in bankruptcy.
**(b) Pure Python + multiprocessing, not numpy vectorisation:** the original brief asked for
vectorised `[games, players]` arrays, but the branchy Mega logic — variable-length doubles
chains, per-game deck pointers, Mr. Monopoly's forward scans — turns that into masked
while-loops that are both slow to write and easy to get subtly wrong; at roughly 1M dice
resolutions for a 1000-game run, single-threaded Python is a few seconds, so the complexity
buys nothing. numpy is still used for the count vectors and the charts. **(c) A 53-slot
counter, not 52:** space 13 is split into "Just Visiting" (slot 13, arrived by ordinary
movement) and "In Jail" (slot 52, forcibly sent by the Go To Jail corner, a card, or three
doubles). Merging them is what makes classic Monopoly frequency charts misleading, so they
are counted separately throughout.

---

## 2. File-by-file breakdown

### Tracked source files

#### `board.py` — 154 lines — **pure data, no logic**
All the game's data plus the lookups derived from it. Contains:

- `BOARD` — the 52 spaces, indices 0–51, each a dict with `idx`, `name`, `type`, and where
  applicable `group`, `price`, `amount`. Corners fall on 0 (GO), 13 (Jail), 26 (Free
  Parking), 39 (Go To Jail).
- `CHANCE_CARDS`, `COMMUNITY_CHEST_CARDS` — 16 cards each. Each card has `id`, `desc`,
  `effect`, and optionally `target` / `amount`.
- `SPEED_DIE_FACES` = `[1, 2, 3, BUS, MR_M, MR_M]`, with `BUS` and `MR_M` string sentinels.
- `KNOWN_EFFECTS` — the closed set of five effects the engine handles: `noop`, `go_to_jail`,
  `advance_to`, `advance_to_nearest`, `go_back`.
- Derived at import (never hand-edited): `NUM_SPACES` (52), `NUM_SLOTS` (53), `JAIL_IDX`
  (13), `GO_TO_JAIL_IDX` (39), `IN_JAIL_SLOT` (52), `STREETS` (30), `RAILROADS`
  `(6, 20, 33, 45)`, `UTILITIES` `(10, 17, 36)`, `PURCHASABLE` (37 spaces), `CARD_SPACES`
  `(2, 9, 22, 28, 43, 46)`, frozenset variants of each for O(1) membership, `GROUP_OF`,
  `GROUP_ORDER`, `GROUP_MEMBERS`, and `SLOT_NAMES` (53 entries, with `[13] = "Just Visiting"`
  and `[52] = "In Jail (sent)"`).

**Responsibility:** be the single file anyone edits to change the game. It contains no
functions and no classes, on purpose.

**Connections:** imported by `engine.py`, `main.py`, and `viz.py`. It imports nothing from
the project. The engine reads cards *only* through `effect` / `target` / `amount` and never
touches `id` or `desc` — that is the seam that lets someone drop in verified Mega Edition
card text later without changing a line of engine code.

#### `engine.py` — 247 lines — **the simulation**
Everything that moves a player:

- Constants `MAX_CHAIN_DEPTH = 8`, `MAX_JAIL_TURNS = 3`, `BUS_TICKETS_PER_GAME = 16`,
  `UNOWNED = -1`.
- `Deck` — a *physical* deck: shuffled once at construction, drawn from the top with
  `popleft()`, drawn card appended to the back, so a 16-card deck cycles with period 16.
  Draws are deliberately **not** independent samples. It copies the incoming list so it never
  mutates `board.CHANCE_CARDS`.
- `move_forward`, `move_back`, `nearest_ahead` — pure module-level functions handling
  wraparound in both directions. `nearest_ahead` scans from `pos + 1`, so it never returns the
  space the player is standing on.
- `Game` — per-game state (`positions`, `in_jail`, `jail_turns`, `owner`, both decks, the
  ticket pool, the `(53,)` counter) plus `send_to_jail`, `resolve`, `_apply_card`,
  `roll_white`, `roll_speed`, `_take_jail_turn`, `mr_monopoly_hop`, `bus_hop`, `take_turn`.
  `resolve` is the single place a landing is counted and a property is claimed, so ordinary
  moves and bonus hops can never diverge.
- `simulate_game(seed, num_players=4, num_turns=200)` — the per-game entry point, returning
  the `(53,)` int64 vector. This is the exact signature `main.py` hands to `Pool.starmap`.

**Connections:** imports `board`. Imported by `main.py`.

#### `main.py` — 61 lines — **the CLI**
`parse_args` (argparse, the flags listed in §6), `run` (builds one job per game, fans them
across a `multiprocessing.Pool` or runs them inline when `--workers 1`, sums the vectors), and
`main` (prints the totals, the top-10 table, and the eight group lines, then calls
`viz.render_all`). Guarded by `if __name__ == "__main__":` — mandatory on macOS, where the
spawn start method re-imports this module in every worker.

#### `viz.py` — 250 lines — **aggregation and charts**
`slot_rows`, `top_table`, `group_stats`, `write_csv`, then `board_position` (maps a board index
onto the perimeter of a 14×14 grid), the three chart functions, and `render_all`. Group colours
are semantic and must match the physical board; all other colour — surface, ink, hairline grid,
the non-property grey, and the heatmap's single-hue blue ramp — comes from the `dataviz`
skill's palette. Uses the `Agg` backend, so it never needs a display.

#### `tests/test_board.py` — 70 lines, 8 tests
Pins the board's structure: 52 sequential spaces, corner identities, the derived tuples,
group sizes, the 53-slot name split, both decks being 16 cards, every card effect being one
the engine handles, and the speed die's face distribution.

#### `tests/test_engine.py` — 57 tests
The bulk of the suite. `Deck` cycling, the movement primitives, initial state, landing
resolution and the jail-slot split, ownership, all five card effects plus the chain-depth cap,
jail turns, the turn loop (doubles, triples, three-doubles-to-jail), both bonus hops, and
`simulate_game`'s determinism and conservation properties.

#### `tests/conftest.py` — `ScriptedRNG`
The test double that makes the turn logic testable exactly: it hands back predetermined white
dice, speed faces, `random()` values, and `randrange()` values in order, and its `shuffle` is a
deliberate no-op so decks stay in `board.py` order.

#### `tests/test_main.py` — 4 tests
Argument defaults and overrides, that `run` equals the sum of the individual games, and that
the worker count does not change the result.

#### `tests/test_viz.py` — 8 tests
The aggregation rows, the ranked table, group stats, a CSV round-trip, the ring geometry, and
that each chart writes a non-trivial PNG. Charts are verified as "produced a real file", not by
pixel comparison.

#### `tests/test_smoke.py` — 7 lines, 1 test
Confirms numpy and matplotlib import — a scaffolding check that the venv is real.

#### `pytest.ini`
`pythonpath = .` (lets `tests/` do `import board` with no package install) and
`testpaths = tests`.

#### `requirements.txt`
`numpy==2.5.1`, `matplotlib==3.11.1`, `pytest==9.1.1` — the versions actually installed.

#### `.gitignore`
`.venv/`, `__pycache__/`, `*.pyc`, `results/`, `.pytest_cache/`.

### Documentation

#### `docs/superpowers/specs/2026-08-07-monopoly-landing-frequency-design.md`
The approved design. Architecture, per-game state table, the full turn algorithm in
pseudocode, the eight numbered rule assumptions, the test strategy, and the output spec.
**Appendix A is the authoritative board and card data** — `board.py` was generated from it
programmatically and verified byte-identical, so if the two ever disagree, the appendix wins.

#### `docs/superpowers/plans/2026-08-07-monopoly-landing-frequency.md`
The 15-task implementation plan. Every task lists exact file paths, the interfaces it
consumes and produces, complete test code, complete implementation code, the command to run,
and the commit. This is the document to work from — **it contains the actual code for every
remaining task**, so the remaining work is closer to transcription-and-verification than
design.

### Untracked / not part of the project

- `.venv/`, `__pycache__/`, `.pytest_cache/`, `results/` — git-ignored.
- `../Practive/`, `../Practice/` — unrelated practice projects belonging to the repo owner,
  sitting in the parent directory with uncommitted changes. **Not part of this project.** The
  git repo root is the parent `Python/` folder, not this project folder, so always `git add`
  specific paths — never `git add -A` or `git add .`.

### How it all connects

```
board.py  (data only, imports nothing)
    |
    +---> engine.py  (Deck, Game, take_turn, simulate_game)
    |         |
    |         +---> main.py   (argparse CLI, multiprocessing.Pool -> simulate_game)
    |                   |
    +-------> viz.py <--+      (aggregation, table, CSV, three charts)
```

Data flow at runtime: `main.py` builds one seed per game, fans them across a
`multiprocessing.Pool`, each worker runs `simulate_game(seed, players, turns)` and returns a
`(53,)` int64 count vector, `main.py` sums those vectors, and `viz.py` renders the total into
a printed table, a CSV, and three PNGs.

---

## 3. Progress so far

Tasks refer to `docs/superpowers/plans/2026-08-07-monopoly-landing-frequency.md`. Tasks 1–4
were implemented by a subagent and independently reviewed; Tasks 5–15 were implemented
test-first in a single session, each one ending with its own tests passing and its own commit.
**All 78 tests pass.**

| Task | Description | Status | Commit |
|---|---|---|---|
| 1 | Project scaffolding — venv, `requirements.txt`, `pytest.ini`, `.gitignore`, smoke test | Done, review clean | `917bff9` |
| 2 | `board.py` — 52 spaces + derived lookups | Done, review clean | `c7755cc` |
| 3 | `board.py` — both card decks, speed die faces, `KNOWN_EFFECTS` | Done, review clean | `c0e13d4` |
| 4 | `engine.py` — `Deck` cycling + constants | Done, review clean | `1654f2d` |
| 5 | Movement primitives | Done | `308572e` |
| 6 | Game state, landing resolution, ownership, jail slots | Done | `06e8399` |
| 7 | Card effects + chain-depth cap | Done | `d3a0646` |
| 8 | Jail turns | Done | `ec81e1e` |
| 9 | Main turn loop | Done | `8b7bc54` |
| 10 | Mr. Monopoly hop | Done | `5329ab0` |
| 11 | Bus hop | Done | `d35b7b7` |
| 12 | `simulate_game`, determinism, conservation | Done | `73b9ec5` |
| 13 | CLI and multiprocessing | Done | `b49d5ee` |
| 14 | Aggregation, ranked table, CSV | Done | `8ea3210` |
| 15 | The three charts, wired into the CLI | Done | `6830fe9` |

Two extra documentation commits sit alongside these: `075756c` added Appendix A to the spec
(the plan told implementers to copy the board data "verbatim from the spec", but the data had
never actually been written into the spec — a defect in the plan), and `a0e2241` repaired a
markdown table that edit had split.

Nothing is half-finished, and the working tree is clean with respect to this project.

One deliberate deviation from the plan's literal code, in Task 15: the plan's heatmap used
matplotlib's `magma`, a multi-hue ramp, which the `dataviz` skill (which the plan's own Step 1
requires) rules out for sequential encoding. It was replaced with a single-hue blue ramp from
that skill's palette, and the chart chrome — surface, ink, hairline grid, non-property grey —
came from the same source. The heatmap's cell labels flip between dark and light ink at 60% of
the normalised colour scale so they stay legible at both ends of the ramp.

A running ledger of task completions, review outcomes, and deferred minor findings lives at
`../.superpowers/sdd/2026-08-07-monopoly-landing-frequency/progress.md`, alongside each
task's brief, implementer report, and review diff.

---

## 4. First results

From `.venv/bin/python main.py --games 1000 --turns 200` (seed 42, 4 players) —
1,350,847 landings. Top of the table:

| # | Slot | Name | Group | Count | % |
|---|---|---|---|---|---|
| 1 | 43 | Community Chest | — | 51,558 | 3.82 |
| 2 | 22 | Community Chest | — | 45,661 | 3.38 |
| 3 | 27 | Strand | Red | 34,437 | 2.55 |
| 4 | 6 | King's Cross Station | — | 34,345 | 2.54 |
| 5 | 28 | Chance | — | 34,262 | 2.54 |
| 6 | 9 | Chance | — | 34,110 | 2.53 |
| 7 | 52 | In Jail (sent) | — | 32,784 | 2.43 |
| 8 | 30 | Trafalgar Square | Red | 32,619 | 2.41 |

By colour group, **Red wins on both measures** — 122,875 landings total and 30,719 per
property, roughly 20% clear of the next group. Orange and DarkBlue follow on the per-property
measure (25,370 and 25,844); Green is last (22,344). Brown and DarkBlue hold 3 properties to
everyone else's 4, which is exactly why the group chart shows both panels.

Read the card-space dominance with assumption 8 in mind (§5): the Bus ticket pool empties early
and then forces a move to the nearest card space on every Bus face, which inflates slots 43, 22,
28, 9, and 2 well above what a real game would produce. The relative ordering of the *streets*
is the trustworthy part of this output.

## 4b. Possible next work

None of this is required — the project as specified is finished.

- **Swap in verified Mega Edition card text and speed-die faces.** `board.py` alone; the engine
  reads only `effect` / `target` / `amount`. This is the single change that would most improve
  the numbers' fidelity.
- **Bank bus tickets properly** (assumption 8), which would stop the card spaces from being
  inflated.
- **Confidence intervals.** Every game is independent, so per-game vectors could be kept rather
  than summed, giving error bars on each slot instead of a single point estimate.

---

## 5. Known assumptions and limitations

**Nothing here has been verified against an actual Mega Edition rulebook.** The board layout
came from the project owner; the rest is reasoned from standard Monopoly. Everything below is
a deliberate, documented call, and each one is reproduced as a numbered comment at its
implementation site in `engine.py`.

**Data that is approximated, not authoritative:**

1. **The Chance and Community Chest decks are standard-Monopoly cards, not Mega Edition
   text.** They are 16 cards each with plausible effects. Only movement-relevant cards matter
   to the results; the rest are no-ops. Swapping in real text means editing `board.py` alone —
   the engine reads only `effect` / `target` / `amount`.
2. **The speed die face layout `[1, 2, 3, Bus, Mr.M, Mr.M]` is an assumption.** Two Mr.
   Monopoly faces and one Bus is a guess at the real distribution.

**Rules resolved by judgement (the eight numbered assumptions in the spec):**

3. The third double sends you to jail **without moving first**.
4. A **triple** (all three dice showing the same value in {1,2,3}) teleports to a uniformly
   random space and ends the turn. The real rule lets the player choose any space; random is
   the no-judgement proxy. The triple is checked *before* the doubles counter, which is what
   implements the rulebook's "doubles twice then a triple does not send you to Jail" rule.
5. Every forward search — Mr. Monopoly, Bus, nearest railroad/utility — scans forward from
   `pos + 1` with wraparound, and never selects the current space. "Go back 3" wraps backwards.
6. Mr. Monopoly targets all **37 purchasables** (streets, stations *and* utilities), not
   streets only. With everything owned it targets the next space ahead owned by someone else.
7. A bonus hop is an ordinary landing that can draw a card, but cannot re-trigger Mr.
   Monopoly or the Bus. At most one bonus hop per roll.
8. **Bus tickets are not banked.** While the 16-ticket pool lasts, the Bus face is a 50/50
   flip between taking a ticket (which decrements the pool and moves nobody) and advancing to
   the nearest Chance/Community Chest ahead. Once the pool is empty there is no flip — the Bus
   always moves. *Consequence worth knowing:* a 4-player 200-turn game sees ~130 Bus rolls but
   only 16 tickets, so the pool empties in roughly the first 15% of the game and the Bus
   spends most of the game in its forced-move regime. That inflates card-space traffic. It is
   expected behaviour, not a bug. Banking tickets properly is deferred.
9. Passing over a space is never a landing — only coming to rest counts.
10. Jail turns roll white dice only; a failed jail roll produces no landing at all.

**Structural limitations:**

- No money, rent, bankruptcy, trading, or building. Games run a fixed 200 turns and no player
  ever leaves.
- "Ownership" means only *the first player to land here claimed it*. Nothing is paid, no rent
  is charged, and property is never traded or released.
- Because there is no bankruptcy, results describe an idealised game that never ends, which is
  the right model for a pure landing-frequency question but not for strategy advice.

---

## 6. How to run it

### Setup

```bash
cd "/Users/pirteeklakhani/Desktop/Yuvraj/Python/Monopoly simulation"

python3 -m venv .venv
.venv/bin/pip install --upgrade pip
.venv/bin/pip install -r requirements.txt
```

Requires Python 3.14 (3.11+ should be fine). Everything runs through `.venv/bin/python` and
`.venv/bin/pytest` — there is no `pip install -e .` and no package to install.

### Run the tests

```bash
.venv/bin/pytest -v          # all tests
.venv/bin/pytest -q          # quiet; currently "78 passed"
```

### Run the simulation

```bash
.venv/bin/python main.py                              # defaults: 100 games, 200 turns, 4 players
.venv/bin/python main.py --games 1000 --turns 200     # a full run
.venv/bin/python main.py --games 1000 --workers 1     # single-process, for debugging
.venv/bin/python main.py --seed 7 --out-dir results/  # reproducible; same seed = same numbers
```

Flags: `--games` (default 100), `--turns` (200), `--players` (4), `--seed` (42), `--workers`
(0 = use every CPU; 1 = single-process), `--out-dir` (`results`).

Runs are fully reproducible: game *i* uses `seed + i`, so the totals are byte-identical no
matter how many worker processes are used.

### View the output

The table and per-group summary print straight to the terminal. Four files land in
`--out-dir` (default `results/`, which is git-ignored):

| File | What it shows |
|---|---|
| `landings.csv` | All 53 slots — slot, name, group, count, percentage. Re-analyse without re-running. |
| `landings_by_space.png` | Every slot sorted descending, bars coloured by colour group, grey for non-property spaces. |
| `landings_by_group.png` | Two panels: raw group totals, and mean per property. **Read both** — Brown and DarkBlue hold 3 properties while the other six hold 4, so raw totals alone answer "best group" wrongly. |
| `board_heatmap.png` | The 52 spaces laid out in their physical ring, shaded by landing density. The "In Jail" count is in the subtitle, since it isn't a board space. |

Open them with `open results/*.png` on macOS.

### Changing it

The build is finished, so the plan document is now history rather than an instruction set. For
changes, the seams are: `board.py` for anything about the game itself (spaces, cards, speed
die), `engine.py` for the rules, `viz.py` for the output. The eight numbered assumptions in
§5 each appear as a comment at their implementation site, so grepping for `Assumption` in
`engine.py` finds every judgement call in one pass.
