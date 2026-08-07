# Mega Monopoly Landing-Frequency Simulator — Project Status

**Last updated:** 2026-08-07
**Branch:** `monopoly-sim` (branched from `main` at `b6178cb`)
**State:** Foundations complete and tested. **The simulator does not run yet** — the engine's
turn logic, the CLI, and the charts are not built. 4 of 15 implementation tasks are done.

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

**Connections:** imported by `engine.py` and (once built) `viz.py`. It imports nothing from
the project. The engine reads cards *only* through `effect` / `target` / `amount` and never
touches `id` or `desc` — that is the seam that lets someone drop in verified Mega Edition
card text later without changing a line of engine code.

#### `engine.py` — 31 lines so far — **the simulation**
Currently holds only the foundations:

- Constants `MAX_CHAIN_DEPTH = 8`, `MAX_JAIL_TURNS = 3`, `BUS_TICKETS_PER_GAME = 16`,
  `UNOWNED = -1`.
- `Deck` — a *physical* deck: shuffled once at construction, drawn from the top with
  `popleft()`, drawn card appended to the back, so a 16-card deck cycles with period 16.
  Draws are deliberately **not** independent samples. It copies the incoming list so it never
  mutates `board.CHANCE_CARDS`.

Still to arrive here (Tasks 5–12): the movement helpers, the `Game` class, the turn loop, and
`simulate_game`.

**Connections:** imports `board`. Will be imported by `main.py`.

#### `tests/test_board.py` — 70 lines, 8 tests
Pins the board's structure: 52 sequential spaces, corner identities, the derived tuples,
group sizes, the 53-slot name split, both decks being 16 cards, every card effect being one
the engine handles, and the speed die's face distribution.

#### `tests/test_engine.py` — 27 lines, 3 tests
Currently covers only `Deck`: that it cycles rather than resamples, that its shuffle is
RNG-determined, and that it doesn't mutate the source list. Grows with every engine task.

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

- `main.py` — **exists but is empty (0 bytes) and is not tracked by git.** It is a leftover
  from before the project started. Task 13 will fill it. Don't be misled by its presence.
- `.venv/`, `__pycache__/`, `.pytest_cache/` — git-ignored.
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
       (not yet built)
```

Data flow at runtime: `main.py` builds one seed per game, fans them across a
`multiprocessing.Pool`, each worker runs `simulate_game(seed, players, turns)` and returns a
`(53,)` int64 count vector, `main.py` sums those vectors, and `viz.py` renders the total into
a printed table, a CSV, and three PNGs.

---

## 3. Progress so far

Tasks refer to `docs/superpowers/plans/2026-08-07-monopoly-landing-frequency.md`. Every task
was implemented by a subagent, then independently reviewed for spec compliance and code
quality before being marked complete. **All 12 tests currently pass.**

| Task | Description | Status | Commit |
|---|---|---|---|
| 1 | Project scaffolding — venv, `requirements.txt`, `pytest.ini`, `.gitignore`, smoke test | Done, review clean | `917bff9` |
| 2 | `board.py` — 52 spaces + derived lookups | Done, review clean | `c7755cc` |
| 3 | `board.py` — both card decks, speed die faces, `KNOWN_EFFECTS` | Done, review clean | `c0e13d4` |
| 4 | `engine.py` — `Deck` cycling + constants | Done, review clean | `1654f2d` |
| 5 | Movement primitives | **Not started — next up** | — |
| 6–15 | See section 4 | Not started | — |

Two extra documentation commits sit alongside these: `075756c` added Appendix A to the spec
(the plan told implementers to copy the board data "verbatim from the spec", but the data had
never actually been written into the spec — a defect in the plan), and `a0e2241` repaired a
markdown table that edit had split.

Nothing is half-finished. Task 4 is committed and reviewed; Task 5 has not been started, so
the working tree is clean with respect to this project.

A running ledger of task completions, review outcomes, and deferred minor findings lives at
`../.superpowers/sdd/2026-08-07-monopoly-landing-frequency/progress.md`, alongside each
task's brief, implementer report, and review diff.

---

## 4. What's left to build

In order. Each task ends with its own tests passing and its own commit. Tasks 5–12 all add to
`engine.py`; the plan contains the complete code for every one of them.

| # | Task | What it adds |
|---|---|---|
| 5 | Movement primitives | `move_forward`, `move_back`, `nearest_ahead` — pure functions handling wraparound in both directions. `nearest_ahead` scans forward from `pos + 1`, so it never returns the space you're standing on. |
| 6 | Game state & landing resolution | The `Game` class (positions, jail flags, `owner`, decks, ticket pool, the `(53,)` counter), `send_to_jail`, and `resolve` — which counts a landing, claims the property, and applies the space's effect. Also `tests/conftest.py` with `ScriptedRNG`, the test double that feeds predetermined dice. |
| 7 | Card effects | `_apply_card` handling all five effects, plus the recursion cap that stops a pathological card chain looping forever. |
| 8 | Jail turns | `roll_white`, `roll_speed`, `_take_jail_turn` — white dice only, no speed die, no bonus reroll on the way out, release on the third failed roll. |
| 9 | Main turn loop | `take_turn` — the dice loop, triple detection, the doubles counter, three-doubles-to-jail. Lands `mr_monopoly_hop` / `bus_hop` as `None`-returning stubs so the loop is testable now; Tasks 10 and 11 fill them. |
| 10 | Mr. Monopoly hop | Next unowned purchasable ahead; failing that, the next one ahead owned by a different player; failing that, no hop. |
| 11 | Bus hop | The 50/50 ticket-vs-move coin flip while tickets remain, and the forced move once the pool is empty. |
| 12 | `simulate_game` | The per-game entry point returning a `(53,)` vector, plus determinism and conservation tests. |
| 13 | CLI & multiprocessing | `main.py` — argparse, `Pool.starmap` fan-out, summing the vectors. Needs the `if __name__ == "__main__":` guard or macOS's spawn start method will recurse. |
| 14 | Aggregation, table, CSV | `viz.py` — `slot_rows`, `top_table`, `group_stats` (which reports both group totals *and* mean per property), `write_csv`. |
| 15 | The three charts | Landings per space sorted descending and coloured by group; a two-panel group chart; and a board-shaped heatmap laying the 52 spaces on the perimeter of a 14×14 grid. Wires `viz` into `main.py`. |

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

> **Heads up:** Tasks 13–15 are not built, so `main.py` is still empty and there is nothing to
> run end to end yet. The setup and test commands below work today; the simulation commands
> are what will work once the remaining tasks land.

### Setup

```bash
cd "/Users/pirteeklakhani/Desktop/Yuvraj/Python/Monopoly simulation"

python3 -m venv .venv
.venv/bin/pip install --upgrade pip
.venv/bin/pip install -r requirements.txt
```

Requires Python 3.14 (3.11+ should be fine). Everything runs through `.venv/bin/python` and
`.venv/bin/pytest` — there is no `pip install -e .` and no package to install.

### Run the tests (works now)

```bash
.venv/bin/pytest -v          # all tests
.venv/bin/pytest -q          # quiet; currently "12 passed"
```

### Run the simulation (works after Task 13)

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

### View the output (works after Task 15)

The table and per-group summary print straight to the terminal. Four files land in
`--out-dir` (default `results/`, which is git-ignored):

| File | What it shows |
|---|---|
| `landings.csv` | All 53 slots — slot, name, group, count, percentage. Re-analyse without re-running. |
| `landings_by_space.png` | Every slot sorted descending, bars coloured by colour group, grey for non-property spaces. |
| `landings_by_group.png` | Two panels: raw group totals, and mean per property. **Read both** — Brown and DarkBlue hold 3 properties while the other six hold 4, so raw totals alone answer "best group" wrongly. |
| `board_heatmap.png` | The 52 spaces laid out in their physical ring, shaded by landing density. The "In Jail" count is in the subtitle, since it isn't a board space. |

Open them with `open results/*.png` on macOS.

### Continuing the build

The plan document is the instruction set — work through Tasks 5 to 15 in order. Each task in
it lists its files, the exact test code to write first, the exact implementation code, the
command to run, and the commit to make. Task 5 is next.
