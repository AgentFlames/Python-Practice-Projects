# Mega Monopoly Landing-Frequency Simulator — Design

**Date:** 2026-08-07
**Status:** Approved, ready for planning

## Goal

Simulate Monopoly: The Mega Edition *movement only* — dice, speed die, jail, and cards —
across many independent games of 4 players each, and measure which spaces, properties, and
colour groups get landed on most often by chance. Output three charts, a ranked table, and a
CSV dump.

Explicitly out of scope: money, rent, bankruptcy, trading, building, auctions as an economic
event, and any modelling of player judgement. The only economic state tracked is a single
ownership flag per purchasable space, which exists solely so Mr. Monopoly's movement rule can
be evaluated.

## Configuration

| Parameter | Default | Notes |
|---|---|---|
| `--games` | 100 | Scales to 1000+ |
| `--turns` | 200 | Fixed; no bankruptcy termination |
| `--players` | 4 | |
| `--seed` | 42 | Game *i* uses `seed + i` |
| `--workers` | auto | `multiprocessing.Pool`, `os.cpu_count()` |
| `--out-dir` | `results/` | Charts + CSV |

## Architecture

```
board.py   BOARD, CHANCE_CARDS, COMMUNITY_CHEST_CARDS  (pure data, no logic)
           + derived lookups built once at import:
             RAILROADS, UTILITIES, PURCHASABLE, CARD_SPACES, GROUP_OF, SLOT_NAMES
engine.py  Game class (per-game state) + simulate_game(seed) -> np.int64[53]
viz.py     aggregate(), top_n_table(), three matplotlib figures
main.py    argparse CLI, multiprocessing.Pool, orchestration
tests/test_engine.py
```

`board.py` is the only file to touch when swapping in verified Mega Edition card text.
`engine.py` reads decks exclusively through their `effect` / `target` / `amount` fields and
never hardcodes a specific card.

Data flow: `main` fans out one seed per game to the pool, each worker returns a `(53,)` count
vector, the vectors are summed, and `viz` renders from the total.

### Board data

52 spaces, indices 0–51, movement 0 -> 51 -> wraps to 0. The board and both 16-card decks are
reproduced verbatim from the source spec at the top of `board.py`. The decks are
**approximated from standard Monopoly, not verified Mega Edition text** — this is recorded in
a comment block in the file.

Derived composition: 30 streets (Brown 3, LightBlue 4, Pink 4, Orange 4, Red 4, Yellow 4,
Green 4, DarkBlue 3), 4 railroads, 3 utilities = **37 purchasable spaces**.

### Card decks

Decks behave like physical decks, not independent samples: shuffled once at game start, held
in a `collections.deque`, drawn with `popleft()`, and the drawn card is immediately appended
to the back. A 16-card deck therefore cycles with period 16.

## State

The landing counter has **53 slots**, not 52:

- Slots 0–51 — the board spaces.
- Slot 13 — **"Just Visiting" only**, i.e. arrived at idx 13 by ordinary movement.
- Slot 52 — **"In Jail (sent)"**, i.e. forcibly jailed by the Go To Jail space, a card, or
  three doubles.

Per-game state:

| Field | Type | Purpose |
|---|---|---|
| `positions` | `int[players]` | Current space |
| `in_jail` | `bool[players]` | |
| `jail_turns` | `int[players]` | Consecutive failed jail rolls |
| `owner` | `int8[52]`, `-1` = unowned | Stores the **player id**, not a bool — a bool cannot express "rent owed to someone else" |
| `chance`, `chest` | `deque[16]` | Shuffled at game start |
| `bus_tickets_left` | `int`, starts 16 | Per-game pool |
| `counts` | `int64[53]` | Output |

**Ownership rule:** the first player to come to rest on any purchasable space claims it. This
is assigned in exactly one place — inside `resolve`, on every landing — so that ordinary
landings and Mr. Monopoly hops can never diverge. No price is paid and no rent is charged;
ownership exists solely to make assumption 4 evaluable.

### Determinism

Game *i* is driven by its own `random.Random(base_seed + i)`. Results are byte-identical
regardless of worker count or scheduling order, so a run can be reproduced exactly from the
seed alone.

## Turn algorithm

Entry point per player per turn is `take_turn(player)`. Every landing is funnelled through
`resolve(pos, depth)`, and the turn loop always enters at `depth=0`.

```
def take_turn(player):
    if in_jail[player]:
        w1, w2 = roll_white()              # no speed die while in jail
        jail_turns[player] += 1
        if w1 == w2 or jail_turns[player] == 3:
            in_jail[player] = False
            jail_turns[player] = 0
            move_forward(player, w1 + w2)
            resolve(player, positions[player], depth=0)   # no bonus reroll
        return                             # failed roll: no landing counted

    doubles = 0
    while True:
        w1, w2 = roll_white()
        s      = roll_speed()              # 1 | 2 | 3 | BUS | MR_M | MR_M

        # --- triple is checked FIRST, before the doubles counter ---
        if w1 == w2 == s and s in (1, 2, 3):
            positions[player] = rng.randrange(52)
            resolve(player, positions[player], depth=0)
            return                         # triple always ends the turn

        if w1 == w2:
            doubles += 1
            if doubles == 3:
                send_to_jail(player)       # jailed BEFORE moving
                return

        if s in (1, 2, 3):
            move_forward(player, w1 + w2 + s)
            resolve(player, positions[player], depth=0)
        elif s == MR_M:
            move_forward(player, w1 + w2)
            resolve(player, positions[player], depth=0)
            mr_monopoly_hop(player)        # may be a no-op
            resolve(player, positions[player], depth=0)
        elif s == BUS:
            move_forward(player, w1 + w2)
            resolve(player, positions[player], depth=0)
            bus_hop(player)                # may be a no-op
            resolve(player, positions[player], depth=0)

        if in_jail[player] or w1 != w2:
            return                         # jailed mid-resolve, or no doubles
```

`resolve` takes `player` explicitly so that `send_to_jail` and card effects that move the
token always act on a named player rather than on ambient state:

```
def resolve(player, pos, depth):
    counts[slot_for(player, pos)] += 1    # slot 52 if sent to jail, else pos
    if depth >= 8:  return                # chain cap, cannot loop forever
    kind = BOARD[pos]["type"]
    if kind in ("chance", "community_chest"):
        card = draw(kind)                 # deque: popleft, then append to back
        new_pos = apply_effect(player, card)   # None if the card is a no-op
        if new_pos is not None:
            positions[player] = new_pos
            resolve(player, new_pos, depth + 1)
    elif kind == "corner_go_to_jail":
        send_to_jail(player)              # increments slot 52, no recursion
    # every other type: purely a landing, no further effect
```

A "go directly to Jail" **card** routes through `send_to_jail(player)` inside
`apply_effect`, which increments slot 52 and returns `None` — so it does not recurse and
does not also increment slot 13.

`send_to_jail` sets `in_jail=True`, `position=13`, `jail_turns=0`, and increments **slot 52**
— never slot 13.

Speed die faces are `[1, 2, 3, BUS, MR_M, MR_M]` (an assumption; the real Mega layout was not
confirmed against the rulebook). The face list lives in `board.py` and is editable.

## Assumptions

These are places where the source spec was silent or ambiguous and a call was made. Each is
reproduced as a comment at its implementation site.

**1.** The third double sends the player to jail **without moving first** (standard Monopoly).

**2.** A triple means all three dice show the same value and that value is in {1, 2, 3}. It
teleports the player to a uniform random space 0–51, **ends the turn immediately**, and does
**not** increment the doubles counter. Because the triple check runs before the doubles check,
a triple can never be the third double. (The rulebook's "you do not go to Jail if you rolled
doubles twice before rolling triples" rule falls out of this ordering.)

**3.** Every forward search — Mr. Monopoly's hop, the Bus hop, and "nearest railroad/utility"
from a Chance card — scans **forward with wraparound, starting at `pos + 1`**. It can never
select the space the player is already standing on. "Go back 3" wraps backwards, so idx 2 ->
idx 51.

**4.** Mr. Monopoly's hop targets the next unowned purchasable space ahead and marks it owned
by that player. If all 37 purchasables are owned, it targets instead the next space ahead
owned by a **different** player ("rent owed"). If neither exists — every space ahead is owned
by this player — there is **no second hop**, and the turn continues as if the speed die had
shown no bonus move.

**5.** The second hop from Mr. Monopoly or Bus is an ordinary landing. It is counted, and it
draws a card if it lands on Chance/Community Chest. It **cannot** re-trigger Mr. Monopoly or
the Bus — there is at most one bonus hop per roll.

**6.** The 16 bus tickets are a per-game pool.
 - While `bus_tickets_left > 0`: the Bus face triggers a genuine 50/50 coin flip. Heads ->
   take a ticket: decrement `bus_tickets_left` by 1, **no movement** (tickets are not banked
   in this version, so taking one is behaviourally a no-op). Tails -> move to the nearest
   Chance/Community Chest space ahead.
 - Once `bus_tickets_left == 0`: **no coin flip**. The Bus face always moves the player to the
   nearest Chance/Community Chest space ahead.

 *Consequence:* at 4 players x 200 turns with a 1-in-6 Bus face, a game sees roughly 130 Bus
 rolls but only 16 tickets, so the pool empties within the first ~15% of the game. For the
 large majority of turns the Bus face is in its forced-move regime, which inflates Chance/CC
 traffic relative to a version where the coin flip persisted. Expected behaviour, not a bug.

**7.** Passing over a space is never a landing. Only coming to rest counts.

**8.** Jail exit uses white dice only; the speed die is not rolled on any turn that begins in
jail. A failed jail roll produces no landing at all (the jail landing was already counted when
the player was sent).

## Testing

`pytest`, fully deterministic via injected seeded RNGs.

**Board data**
- 52 spaces, indices sequential and matching list position.
- Group sizes: Brown 3, LightBlue 4, Pink 4, Orange 4, Red 4, Yellow 4, Green 4, DarkBlue 3.
- `PURCHASABLE` has 37 members; `RAILROADS` 4; `UTILITIES` 3.

**Decks**
- Drawing 16 cards then a 17th returns the 1st card again — proves cycling, not resampling.
- Both decks have exactly 16 cards; every `effect` value is one the engine handles.

**Movement primitives**
- Forward wrap: 51 + 3 -> 2.
- Backward wrap: "go back 3" from idx 2 -> 51; from idx 9 -> 6; from idx 46 -> 43.
- Nearest railroad from each Chance space: 9 -> 20, 28 -> 33, 46 -> 6 (wrap case).
- Nearest utility from each Chance space: 9 -> 10, 28 -> 36, 46 -> 10 (wrap case).

**Jail**
- `test_three_doubles_goes_to_jail`: doubles x3 -> `in_jail` true, slot 52 incremented,
  slot 13 untouched, and the player did **not** move on the third roll.
- `test_double_double_triple_does_not_jail`: doubles, doubles, then a triple -> `in_jail`
  false, slot 52 unchanged, position equals the teleport target.
- Jail exit on the 3rd failed roll moves by that roll's total.
- Doubles in jail exits and moves without granting a bonus reroll.
- Landing on idx 13 by ordinary movement increments slot 13, not slot 52.

**Mr. Monopoly**
- Unowned mode: hops to the next unowned purchasable ahead and marks it owned.
- All-owned mode: hops to the next space ahead owned by a different player.
- Degenerate mode: player owns everything ahead -> no second hop, no crash.

**Bus**
- With tickets remaining, both coin-flip branches reachable and correct.
- With `bus_tickets_left == 0`, always moves; never flips.

**Integration**
- `resolve` chain-depth cap terminates a synthetic pathological card chain.
- Conservation: `counts.sum() >= games * turns * players`.
- Same seed twice -> identical count vectors; different worker counts -> identical totals.

## Output

**Printed table** — top 10 slots by count, with count and % of all landings.

**Chart 1** — landings per space, sorted descending, bars coloured by colour group, grey for
non-property spaces.

**Chart 2** — per colour group, shown **two ways: total, and mean per property**. Brown and
DarkBlue hold 3 properties while every other group holds 4, so raw totals alone would bias the
"best group" answer toward the larger groups.

**Chart 3** — board-shaped heatmap: the 52 spaces laid out in their physical ring, colour
intensity proportional to landing density.

**`results/landings.csv`** — all 53 rows (slot, name, group, count, percentage) so results can
be re-analysed without re-running the simulation.

Chart styling follows the `dataviz` skill, which must be loaded before any chart code is
written.

## Setup

`.venv` inside the project plus a `requirements.txt` pinning numpy, matplotlib, and pytest.
The simulator runs as `.venv/bin/python main.py`.

## Deferred

- Banking bus tickets across turns and letting players hold/spend them.
- Real Mega Edition card text replacing the approximated decks.
- Cash, rent, and bankruptcy, which would let games end naturally instead of at a fixed 200
  turns.
- numpy vectorisation of the turn loop, if 1000-game runtimes ever become painful.

---

## Appendix A — Authoritative board and card data

This is the source of truth for `board.py`. Reproduce it verbatim.

```python
BOARD = [
    {"idx": 0,  "name": "GO",                   "type": "corner"},
    {"idx": 1,  "name": "Old Kent Road",         "type": "property", "group": "Brown",     "price": 60},
    {"idx": 2,  "name": "Community Chest",       "type": "community_chest"},
    {"idx": 3,  "name": "The Whitechapel",       "type": "property", "group": "Brown",     "price": 60},
    {"idx": 4,  "name": "Elephant And Castle",   "type": "property", "group": "Brown",     "price": 60},
    {"idx": 5,  "name": "Income Tax",            "type": "tax", "amount": 200},
    {"idx": 6,  "name": "King's Cross Station",  "type": "railroad"},
    {"idx": 7,  "name": "The Angel Islington",   "type": "property", "group": "LightBlue", "price": 100},
    {"idx": 8,  "name": "Euston Road",           "type": "property", "group": "LightBlue", "price": 100},
    {"idx": 9,  "name": "Chance",                "type": "chance"},
    {"idx": 10, "name": "Gas Company",           "type": "utility"},
    {"idx": 11, "name": "Pentonville",           "type": "property", "group": "LightBlue", "price": 120},
    {"idx": 12, "name": "Edgware Road",          "type": "property", "group": "LightBlue", "price": 120},
    {"idx": 13, "name": "In Jail/Just Visiting", "type": "corner_jail"},
    {"idx": 14, "name": "Auction",               "type": "special_auction"},
    {"idx": 15, "name": "Pall Mall",             "type": "property", "group": "Pink",      "price": 140},
    {"idx": 16, "name": "Whitehall",             "type": "property", "group": "Pink",      "price": 140},
    {"idx": 17, "name": "Electric Company",      "type": "utility"},
    {"idx": 18, "name": "Northumberland Avenue", "type": "property", "group": "Pink",      "price": 160},
    {"idx": 19, "name": "Downing Street",        "type": "property", "group": "Pink",      "price": 160},
    {"idx": 20, "name": "Marylebone Station",    "type": "railroad"},
    {"idx": 21, "name": "Bow Street",            "type": "property", "group": "Orange",    "price": 180},
    {"idx": 22, "name": "Community Chest",       "type": "community_chest"},
    {"idx": 23, "name": "Marlborough Street",    "type": "property", "group": "Orange",    "price": 180},
    {"idx": 24, "name": "Vine Street",           "type": "property", "group": "Orange",    "price": 200},
    {"idx": 25, "name": "High Holborn",          "type": "property", "group": "Orange",    "price": 200},
    {"idx": 26, "name": "Free Parking",          "type": "corner"},
    {"idx": 27, "name": "Strand",                "type": "property", "group": "Red",       "price": 220},
    {"idx": 28, "name": "Chance",                "type": "chance"},
    {"idx": 29, "name": "Fleet Street",          "type": "property", "group": "Red",       "price": 220},
    {"idx": 30, "name": "Trafalgar Square",      "type": "property", "group": "Red",       "price": 240},
    {"idx": 31, "name": "Aldwych",               "type": "property", "group": "Red",       "price": 240},
    {"idx": 32, "name": "Bus Ticket",            "type": "special_bus_ticket"},
    {"idx": 33, "name": "Fenchurch St Station",  "type": "railroad"},
    {"idx": 34, "name": "Leicester Square",      "type": "property", "group": "Yellow",    "price": 260},
    {"idx": 35, "name": "Coventry Street",       "type": "property", "group": "Yellow",    "price": 260},
    {"idx": 36, "name": "Water Works",           "type": "utility"},
    {"idx": 37, "name": "Piccadilly",            "type": "property", "group": "Yellow",    "price": 280},
    {"idx": 38, "name": "Shaftesbury Avenue",    "type": "property", "group": "Yellow",    "price": 280},
    {"idx": 39, "name": "Go To Jail",            "type": "corner_go_to_jail"},
    {"idx": 40, "name": "Regent Street",         "type": "property", "group": "Green",     "price": 300},
    {"idx": 41, "name": "Oxford Street",         "type": "property", "group": "Green",     "price": 300},
    {"idx": 42, "name": "Bond Street",           "type": "property", "group": "Green",     "price": 300},
    {"idx": 43, "name": "Community Chest",       "type": "community_chest"},
    {"idx": 44, "name": "Savile Row",            "type": "property", "group": "Green",     "price": 320},
    {"idx": 45, "name": "Liverpool St Station",  "type": "railroad"},
    {"idx": 46, "name": "Chance",                "type": "chance"},
    {"idx": 47, "name": "Birthday Gift",         "type": "special_birthday"},
    {"idx": 48, "name": "Park Lane",             "type": "property", "group": "DarkBlue",  "price": 350},
    {"idx": 49, "name": "Mayfair",               "type": "property", "group": "DarkBlue",  "price": 350},
    {"idx": 50, "name": "Bank Deposit",          "type": "special_bank_deposit", "amount": 100},
    {"idx": 51, "name": "Knightsbridge",         "type": "property", "group": "DarkBlue",  "price": 400},
]
```

```python
CHANCE_CARDS = [
    {"id": 1,  "desc": "Advance to GO (collect £200)",                  "effect": "advance_to", "target": 0},
    {"id": 2,  "desc": "Advance to Mayfair",                            "effect": "advance_to", "target": 49},
    {"id": 3,  "desc": "Advance to Trafalgar Square",                   "effect": "advance_to", "target": 30},
    {"id": 4,  "desc": "Advance to nearest Railroad (1)",               "effect": "advance_to_nearest", "target": "railroad"},
    {"id": 5,  "desc": "Advance to nearest Railroad (2)",               "effect": "advance_to_nearest", "target": "railroad"},
    {"id": 6,  "desc": "Advance to nearest Utility",                    "effect": "advance_to_nearest", "target": "utility"},
    {"id": 7,  "desc": "Go back 3 spaces",                              "effect": "go_back", "amount": 3},
    {"id": 8,  "desc": "Go directly to Jail",                           "effect": "go_to_jail"},
    {"id": 9,  "desc": "Get Out of Jail Free",                          "effect": "noop"},
    {"id": 10, "desc": "Take a trip to King's Cross Station",           "effect": "advance_to", "target": 6},
    {"id": 11, "desc": "Take a walk on the Strand",                     "effect": "advance_to", "target": 27},
    {"id": 12, "desc": "Bank pays you dividend of £50",                 "effect": "noop"},
    {"id": 13, "desc": "Pay poor tax of £15",                           "effect": "noop"},
    {"id": 14, "desc": "You have been elected Chairman — pay each player £50", "effect": "noop"},
    {"id": 15, "desc": "Your building loan matures — collect £150",     "effect": "noop"},
    {"id": 16, "desc": "All Tickets Expire",                            "effect": "noop"},
]

COMMUNITY_CHEST_CARDS = [
    {"id": 1,  "desc": "Advance to GO (collect £200)",                  "effect": "advance_to", "target": 0},
    {"id": 2,  "desc": "Bank error in your favour — collect £200",      "effect": "noop"},
    {"id": 3,  "desc": "Doctor's fees — pay £50",                       "effect": "noop"},
    {"id": 4,  "desc": "Go directly to Jail",                           "effect": "go_to_jail"},
    {"id": 5,  "desc": "Holiday fund matures — collect £100",           "effect": "noop"},
    {"id": 6,  "desc": "Income tax refund — collect £20",               "effect": "noop"},
    {"id": 7,  "desc": "It's your birthday — collect £10 from each player", "effect": "noop"},
    {"id": 8,  "desc": "Life insurance matures — collect £100",         "effect": "noop"},
    {"id": 9,  "desc": "Pay hospital fees of £100",                     "effect": "noop"},
    {"id": 10, "desc": "Pay school fees of £50",                        "effect": "noop"},
    {"id": 11, "desc": "Receive £25 consultancy fee",                   "effect": "noop"},
    {"id": 12, "desc": "You are assessed for street repairs",           "effect": "noop"},
    {"id": 13, "desc": "You have won second prize in a beauty contest — collect £10", "effect": "noop"},
    {"id": 14, "desc": "You inherit £100",                              "effect": "noop"},
    {"id": 15, "desc": "Get Out of Jail Free",                          "effect": "noop"},
    {"id": 16, "desc": "All Tickets Expire",                            "effect": "noop"},
]
```
