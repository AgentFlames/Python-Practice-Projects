# Mega Monopoly Landing-Frequency Simulator Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Simulate movement-only Monopoly: The Mega Edition across many 4-player games and report which spaces and colour groups get landed on most often by chance.

**Architecture:** Four flat modules in the project root. `board.py` is pure data (board, two 16-card decks, speed die faces) plus lookups derived at import. `engine.py` holds stateless movement helpers, a `Deck` class, and a `Game` class whose `take_turn` implements the dice/jail/card rules; `simulate_game(seed, players, turns)` returns a `(53,)` count vector. `main.py` fans seeds across a `multiprocessing.Pool` and sums the vectors. `viz.py` renders a table, a CSV, and three matplotlib figures.

**Tech Stack:** Python 3.14, numpy, matplotlib, pytest. Standard library `random`, `collections.deque`, `multiprocessing`, `argparse`.

## Global Constraints

- Project root is `/Users/pirteeklakhani/Desktop/Yuvraj/Python/Monopoly simulation`. All module paths below are relative to it.
- All work happens inside a project-local `.venv`. Every command below runs as `.venv/bin/python` or `.venv/bin/pytest`.
- The counter is **53 slots**: 0–51 are board spaces, slot 13 counts **Just Visiting only**, slot 52 counts **In Jail (sent)**. Never merge them.
- `board.py` contains **no logic** — data and derived lookups only. `engine.py` must read cards only via their `effect` / `target` / `amount` fields, never by `id` or `desc`. This is what lets the user swap in real Mega card text later.
- The board is 52 spaces. Corners are idx 0 (GO), 13 (Jail), 26 (Free Parking), 39 (Go To Jail).
- 37 purchasable spaces: 30 streets + 4 railroads + 3 utilities.
- Every game is driven by its own `random.Random(seed + game_index)`. Results must be byte-identical regardless of worker count.
- macOS uses the `spawn` start method, so `main.py` **must** guard its entry point with `if __name__ == "__main__":` or the Pool will recursively re-import and hang.
- Constants: `MAX_CHAIN_DEPTH = 8`, `MAX_JAIL_TURNS = 3`, `BUS_TICKETS_PER_GAME = 16`, `UNOWNED = -1`.
- The eight numbered assumptions in `docs/superpowers/specs/2026-08-07-monopoly-landing-frequency-design.md` §Assumptions are binding. Each must appear as a comment at its implementation site, referenced by number.

---

### Task 1: Project scaffolding

**Files:**
- Create: `requirements.txt`, `pytest.ini`, `.gitignore`, `tests/test_smoke.py`

**Interfaces:**
- Consumes: nothing
- Produces: a working `.venv/bin/pytest` that discovers tests in `tests/` and can import modules from the project root.

- [ ] **Step 1: Create the virtualenv and install dependencies**

```bash
cd "/Users/pirteeklakhani/Desktop/Yuvraj/Python/Monopoly simulation"
python3 -m venv .venv
.venv/bin/pip install --upgrade pip
.venv/bin/pip install numpy matplotlib pytest
```

- [ ] **Step 2: Write `requirements.txt`**

Pin to whatever `.venv/bin/pip freeze | grep -Ei '^(numpy|matplotlib|pytest)='` reports. The file should look like this, with the real installed versions substituted:

```
numpy==2.3.4
matplotlib==3.10.7
pytest==8.4.2
```

- [ ] **Step 3: Write `pytest.ini`**

`pythonpath = .` is what lets `tests/test_engine.py` do `from engine import Game` without a package install.

```ini
[pytest]
pythonpath = .
testpaths = tests
```

- [ ] **Step 4: Write `.gitignore`**

```
.venv/
__pycache__/
*.pyc
results/
.pytest_cache/
```

- [ ] **Step 5: Write the smoke test**

```python
# tests/test_smoke.py
import numpy
import matplotlib


def test_dependencies_import():
    assert numpy.__version__
    assert matplotlib.__version__
```

- [ ] **Step 6: Run it**

Run: `.venv/bin/pytest -v`
Expected: PASS, 1 test.

- [ ] **Step 7: Commit**

```bash
git add requirements.txt pytest.ini .gitignore tests/test_smoke.py
git commit -m "chore: project scaffolding, venv deps, pytest config"
```

---

### Task 2: Board data and derived lookups

**Files:**
- Create: `board.py`
- Test: `tests/test_board.py`

**Interfaces:**
- Consumes: nothing
- Produces: `BOARD` (list of 52 dicts), `NUM_SPACES=52`, `NUM_SLOTS=53`, `JAIL_IDX=13`, `GO_TO_JAIL_IDX=39`, `IN_JAIL_SLOT=52`, `RAILROADS`, `UTILITIES`, `STREETS`, `PURCHASABLE`, `CARD_SPACES` (tuples of int, ascending), `RAILROAD_SET`, `UTILITY_SET`, `PURCHASABLE_SET`, `CARD_SPACE_SET` (frozensets), `GROUP_OF` (dict idx -> group name or None), `GROUP_ORDER` (tuple of 8 names), `GROUP_MEMBERS` (dict group -> tuple of idx), `SLOT_NAMES` (list of 53 strings).

- [ ] **Step 1: Write the failing test**

```python
# tests/test_board.py
import board


def test_board_has_52_sequential_spaces():
    assert len(board.BOARD) == 52
    assert board.NUM_SPACES == 52
    assert board.NUM_SLOTS == 53
    for position, space in enumerate(board.BOARD):
        assert space["idx"] == position


def test_corner_indices():
    assert board.BOARD[0]["name"] == "GO"
    assert board.JAIL_IDX == 13
    assert board.BOARD[26]["name"] == "Free Parking"
    assert board.GO_TO_JAIL_IDX == 39
    assert board.BOARD[39]["type"] == "corner_go_to_jail"
    assert board.IN_JAIL_SLOT == 52


def test_derived_space_sets():
    assert board.RAILROADS == (6, 20, 33, 45)
    assert board.UTILITIES == (10, 17, 36)
    assert board.CARD_SPACES == (2, 9, 22, 28, 43, 46)
    assert len(board.STREETS) == 30
    assert len(board.PURCHASABLE) == 37
    assert board.PURCHASABLE_SET == frozenset(board.PURCHASABLE)
    assert board.CARD_SPACE_SET == frozenset(board.CARD_SPACES)


def test_group_sizes():
    expected = {
        "Brown": 3, "LightBlue": 4, "Pink": 4, "Orange": 4,
        "Red": 4, "Yellow": 4, "Green": 4, "DarkBlue": 3,
    }
    assert set(board.GROUP_ORDER) == set(expected)
    for group, size in expected.items():
        assert len(board.GROUP_MEMBERS[group]) == size, group
    assert sum(expected.values()) == 30


def test_slot_names_split_jail():
    assert len(board.SLOT_NAMES) == 53
    assert board.SLOT_NAMES[13] == "Just Visiting"
    assert board.SLOT_NAMES[52] == "In Jail (sent)"
```

- [ ] **Step 2: Run test to verify it fails**

Run: `.venv/bin/pytest tests/test_board.py -v`
Expected: FAIL — `ModuleNotFoundError: No module named 'board'`.

- [ ] **Step 3: Write `board.py`**

Copy the 52-entry `BOARD` list verbatim from the spec's Board Data section (`docs/superpowers/specs/2026-08-07-monopoly-landing-frequency-design.md` references it; the authoritative copy is in the original request and must be reproduced exactly — all 52 dicts, in order, with `idx`, `name`, `type`, and where present `group`, `price`, `amount`).

Then append the derived section:

```python
# ---------------------------------------------------------------------------
# Derived lookups. Built once at import. Do not edit by hand -- these follow
# from BOARD above, so editing BOARD is enough.
# ---------------------------------------------------------------------------

NUM_SPACES = len(BOARD)                 # 52
JAIL_IDX = 13
GO_TO_JAIL_IDX = 39
IN_JAIL_SLOT = NUM_SPACES               # slot 52: forcibly jailed
NUM_SLOTS = NUM_SPACES + 1              # 53

STREETS = tuple(s["idx"] for s in BOARD if s["type"] == "property")
RAILROADS = tuple(s["idx"] for s in BOARD if s["type"] == "railroad")
UTILITIES = tuple(s["idx"] for s in BOARD if s["type"] == "utility")
PURCHASABLE = tuple(sorted(STREETS + RAILROADS + UTILITIES))
CARD_SPACES = tuple(
    s["idx"] for s in BOARD if s["type"] in ("chance", "community_chest")
)

RAILROAD_SET = frozenset(RAILROADS)
UTILITY_SET = frozenset(UTILITIES)
PURCHASABLE_SET = frozenset(PURCHASABLE)
CARD_SPACE_SET = frozenset(CARD_SPACES)

GROUP_OF = {s["idx"]: s.get("group") for s in BOARD}
GROUP_ORDER = (
    "Brown", "LightBlue", "Pink", "Orange",
    "Red", "Yellow", "Green", "DarkBlue",
)
GROUP_MEMBERS = {
    group: tuple(idx for idx in STREETS if GROUP_OF[idx] == group)
    for group in GROUP_ORDER
}

# Slot 13 counts Just Visiting only; forcible jailings land in slot 52.
SLOT_NAMES = [s["name"] for s in BOARD] + ["In Jail (sent)"]
SLOT_NAMES[JAIL_IDX] = "Just Visiting"
```

- [ ] **Step 4: Run tests to verify they pass**

Run: `.venv/bin/pytest tests/test_board.py -v`
Expected: PASS, 5 tests.

- [ ] **Step 5: Commit**

```bash
git add board.py tests/test_board.py
git commit -m "feat: board data and derived space lookups"
```

---

### Task 3: Card decks and speed die faces

**Files:**
- Modify: `board.py` (append data + a module docstring)
- Test: `tests/test_board.py` (append)

**Interfaces:**
- Consumes: `board.BOARD` from Task 2.
- Produces: `CHANCE_CARDS`, `COMMUNITY_CHEST_CARDS` (lists of 16 dicts with keys `id`, `desc`, `effect`, and optionally `target` / `amount`), `SPEED_DIE_FACES` (list of 6), sentinels `BUS = "BUS"` and `MR_M = "MR_M"`, and `KNOWN_EFFECTS` (frozenset of the five effect names the engine handles).

- [ ] **Step 1: Write the failing test**

```python
# tests/test_board.py  (append)
def test_decks_have_16_cards_each():
    assert len(board.CHANCE_CARDS) == 16
    assert len(board.COMMUNITY_CHEST_CARDS) == 16


def test_every_card_effect_is_one_the_engine_handles():
    for deck in (board.CHANCE_CARDS, board.COMMUNITY_CHEST_CARDS):
        for card in deck:
            assert card["effect"] in board.KNOWN_EFFECTS, card
            if card["effect"] == "advance_to":
                assert 0 <= card["target"] < board.NUM_SPACES, card
            if card["effect"] == "advance_to_nearest":
                assert card["target"] in ("railroad", "utility"), card
            if card["effect"] == "go_back":
                assert card["amount"] > 0, card


def test_speed_die_has_six_faces():
    assert len(board.SPEED_DIE_FACES) == 6
    assert board.SPEED_DIE_FACES.count(board.MR_M) == 2
    assert board.SPEED_DIE_FACES.count(board.BUS) == 1
    assert sorted(f for f in board.SPEED_DIE_FACES if isinstance(f, int)) == [1, 2, 3]
```

- [ ] **Step 2: Run test to verify it fails**

Run: `.venv/bin/pytest tests/test_board.py -v`
Expected: FAIL — `AttributeError: module 'board' has no attribute 'CHANCE_CARDS'`.

- [ ] **Step 3: Add the data to `board.py`**

Put this docstring at the very top of the file:

```python
"""Board and card data for Monopoly: The Mega Edition.

THIS IS THE ONLY FILE TO EDIT when swapping in verified card text or
adjusting the board. engine.py reads cards purely through their
"effect" / "target" / "amount" fields and never looks at "id" or "desc",
so replacing a deck wholesale requires no engine changes.

CAVEAT: the Chance and Community Chest decks below are APPROXIMATED from
standard Monopoly. They are NOT verified Mega Edition text. The speed die
face layout is likewise an assumption.
"""
```

Then append, after the derived lookups, the two 16-card decks copied verbatim from the spec, plus:

```python
# Speed die. ASSUMPTION: face layout not confirmed against the Mega rulebook.
BUS = "BUS"
MR_M = "MR_M"
SPEED_DIE_FACES = [1, 2, 3, BUS, MR_M, MR_M]

# The complete set of effects engine.py knows how to apply. If a new card
# introduces an effect that is not in here, the engine raises rather than
# silently ignoring it.
KNOWN_EFFECTS = frozenset(
    {"noop", "go_to_jail", "advance_to", "advance_to_nearest", "go_back"}
)
```

- [ ] **Step 4: Run tests to verify they pass**

Run: `.venv/bin/pytest tests/test_board.py -v`
Expected: PASS, 8 tests.

- [ ] **Step 5: Commit**

```bash
git add board.py tests/test_board.py
git commit -m "feat: chance and community chest decks, speed die faces"
```

---

### Task 4: Deck cycling

**Files:**
- Create: `engine.py`
- Test: `tests/test_engine.py`

**Interfaces:**
- Consumes: `board.CHANCE_CARDS`.
- Produces: `engine.Deck(cards, rng)` with `.draw() -> dict` and `__len__`. Constants `MAX_CHAIN_DEPTH = 8`, `MAX_JAIL_TURNS = 3`, `BUS_TICKETS_PER_GAME = 16`, `UNOWNED = -1`.

- [ ] **Step 1: Write the failing test**

```python
# tests/test_engine.py
import random

import board
import engine


def test_deck_cycles_rather_than_resampling():
    """A physical deck: draw from the top, discard to the bottom, period 16."""
    deck = engine.Deck(board.CHANCE_CARDS, random.Random(1))
    first_pass = [deck.draw()["id"] for _ in range(16)]
    second_pass = [deck.draw()["id"] for _ in range(16)]
    assert first_pass == second_pass
    assert sorted(first_pass) == sorted(c["id"] for c in board.CHANCE_CARDS)


def test_deck_shuffle_depends_on_rng():
    a = engine.Deck(board.CHANCE_CARDS, random.Random(1))
    b = engine.Deck(board.CHANCE_CARDS, random.Random(1))
    c = engine.Deck(board.CHANCE_CARDS, random.Random(2))
    assert [a.draw()["id"] for _ in range(16)] == [b.draw()["id"] for _ in range(16)]
    assert [a.draw()["id"] for _ in range(16)] != [c.draw()["id"] for _ in range(16)]


def test_deck_does_not_mutate_source_list():
    original = list(board.CHANCE_CARDS)
    engine.Deck(board.CHANCE_CARDS, random.Random(1))
    assert board.CHANCE_CARDS == original
```

- [ ] **Step 2: Run test to verify it fails**

Run: `.venv/bin/pytest tests/test_engine.py -v`
Expected: FAIL — `ModuleNotFoundError: No module named 'engine'`.

- [ ] **Step 3: Write the minimal `engine.py`**

```python
"""Movement-only simulation of Monopoly: The Mega Edition.

Rule assumptions are numbered to match the Assumptions section of
docs/superpowers/specs/2026-08-07-monopoly-landing-frequency-design.md
"""

from collections import deque

MAX_CHAIN_DEPTH = 8
MAX_JAIL_TURNS = 3
BUS_TICKETS_PER_GAME = 16
UNOWNED = -1


class Deck:
    """A physical deck: shuffled once, drawn from the top, discarded to the
    bottom. Period equals the deck size -- draws are NOT independent samples.
    """

    def __init__(self, cards, rng):
        ordered = list(cards)      # copy: never mutate the board.py source
        rng.shuffle(ordered)
        self._cards = deque(ordered)

    def draw(self):
        card = self._cards.popleft()
        self._cards.append(card)
        return card

    def __len__(self):
        return len(self._cards)
```

- [ ] **Step 4: Run tests to verify they pass**

Run: `.venv/bin/pytest tests/test_engine.py -v`
Expected: PASS, 3 tests.

- [ ] **Step 5: Commit**

```bash
git add engine.py tests/test_engine.py
git commit -m "feat: cycling card deck"
```

---

### Task 5: Movement primitives

**Files:**
- Modify: `engine.py`
- Test: `tests/test_engine.py` (append)

**Interfaces:**
- Consumes: `board.NUM_SPACES`, `board.RAILROAD_SET`, `board.UTILITY_SET`.
- Produces: `move_forward(pos, steps) -> int`, `move_back(pos, steps) -> int`, `nearest_ahead(pos, targets) -> int | None` where `targets` is a frozenset of indices. All three are module-level pure functions.

- [ ] **Step 1: Write the failing test**

```python
# tests/test_engine.py  (append)
import pytest


def test_move_forward_wraps_past_go():
    assert engine.move_forward(0, 7) == 7
    assert engine.move_forward(51, 3) == 2
    assert engine.move_forward(50, 2) == 0


def test_move_back_wraps_backwards():
    assert engine.move_back(9, 3) == 6      # Chance -> King's Cross Station
    assert engine.move_back(28, 3) == 25    # Chance -> High Holborn
    assert engine.move_back(46, 3) == 43    # Chance -> Community Chest
    assert engine.move_back(2, 3) == 51     # wraps backwards past GO


@pytest.mark.parametrize("start,expected", [(9, 20), (28, 33), (46, 6)])
def test_nearest_railroad_ahead(start, expected):
    """From idx 46 the only railroad ahead is reached by wrapping past GO."""
    assert engine.nearest_ahead(start, board.RAILROAD_SET) == expected


@pytest.mark.parametrize("start,expected", [(9, 10), (28, 36), (46, 10)])
def test_nearest_utility_ahead(start, expected):
    assert engine.nearest_ahead(start, board.UTILITY_SET) == expected


def test_nearest_ahead_never_returns_the_current_space():
    """Assumption 3: forward searches start at pos + 1."""
    assert engine.nearest_ahead(6, board.RAILROAD_SET) == 20
    assert engine.nearest_ahead(10, board.UTILITY_SET) == 17


def test_nearest_ahead_returns_none_when_no_targets():
    assert engine.nearest_ahead(0, frozenset()) is None
```

- [ ] **Step 2: Run test to verify it fails**

Run: `.venv/bin/pytest tests/test_engine.py -v`
Expected: FAIL — `AttributeError: module 'engine' has no attribute 'move_forward'`.

- [ ] **Step 3: Add the primitives to `engine.py`**

Add `import board` and `from board import NUM_SPACES` to the imports, then:

```python
def move_forward(pos, steps):
    """Advance `steps` spaces, wrapping past GO."""
    return (pos + steps) % NUM_SPACES


def move_back(pos, steps):
    """Retreat `steps` spaces, wrapping backwards past GO (idx 2 -> 51)."""
    return (pos - steps) % NUM_SPACES


def nearest_ahead(pos, targets):
    """First index in `targets` strictly ahead of `pos`, wrapping past GO.

    Assumption 3: the scan starts at pos + 1, so the space the player is
    already standing on is never selected. Returns None if `targets` is empty.
    """
    for offset in range(1, NUM_SPACES + 1):
        candidate = (pos + offset) % NUM_SPACES
        if candidate in targets:
            return candidate
    return None
```

- [ ] **Step 4: Run tests to verify they pass**

Run: `.venv/bin/pytest tests/test_engine.py -v`
Expected: PASS. 10 new tests in this task (the two `parametrize` decorators
contribute 3 cases each); the whole file green.

- [ ] **Step 5: Commit**

```bash
git add engine.py tests/test_engine.py
git commit -m "feat: movement primitives with wraparound"
```

---

### Task 6: Game state, landing resolution, ownership, and jail slots

**Files:**
- Modify: `engine.py`
- Create: `tests/conftest.py`
- Test: `tests/test_engine.py` (append)

**Interfaces:**
- Consumes: `Deck`, `move_forward`, `board.*`.
- Produces: `engine.Game(seed=None, num_players=4, rng=None)` exposing `positions` (list[int]), `in_jail` (list[bool]), `jail_turns` (list[int]), `owner` (list[int], length 52), `bus_tickets_left` (int), `counts` (`np.int64[53]`), `chance` / `chest` (Deck); methods `send_to_jail(player)` and `resolve(player, pos, depth=0)`.
- Produces: `tests/conftest.py` exposing the `ScriptedRNG` class used by every later test.

`Game.__init__` must accept an `rng` override so tests can inject scripted dice. When `rng` is None it builds `random.Random(seed)`.

- [ ] **Step 1: Write the scripted RNG test double**

```python
# tests/conftest.py
"""Test doubles shared across engine tests."""


class ScriptedRNG:
    """Feeds predetermined dice to Game so turn logic can be tested exactly.

    `shuffle` is a deliberate no-op, which leaves decks in board.py order and
    makes card draws predictable.
    """

    def __init__(self, whites=(), speeds=(), randoms=(), randranges=()):
        self.whites = list(whites)          # individual die faces, in order
        self.speeds = list(speeds)          # speed die faces, in order
        self.randoms = list(randoms)        # values for random() coin flips
        self.randranges = list(randranges)  # values for randrange() teleports

    def randint(self, a, b):
        return self.whites.pop(0)

    def choice(self, seq):
        return self.speeds.pop(0)

    def random(self):
        return self.randoms.pop(0)

    def randrange(self, n):
        return self.randranges.pop(0)

    def shuffle(self, seq):
        pass
```

- [ ] **Step 2: Write the failing test**

```python
# tests/test_engine.py  (append)
from conftest import ScriptedRNG


def new_game(**kwargs):
    return engine.Game(seed=0, num_players=4, rng=ScriptedRNG(**kwargs))


def test_initial_state():
    game = new_game()
    assert game.positions == [0, 0, 0, 0]
    assert game.in_jail == [False] * 4
    assert game.jail_turns == [0] * 4
    assert game.owner == [engine.UNOWNED] * 52
    assert game.bus_tickets_left == 16
    assert game.counts.shape == (53,)
    assert game.counts.sum() == 0


def test_resolve_counts_the_landing_and_sets_position():
    game = new_game()
    game.resolve(0, 24)
    assert game.positions[0] == 24
    assert game.counts[24] == 1
    assert game.counts.sum() == 1


def test_landing_on_jail_normally_is_just_visiting():
    """Slot 13, not slot 52."""
    game = new_game()
    game.resolve(0, 13)
    assert game.counts[13] == 1
    assert game.counts[52] == 0
    assert game.in_jail[0] is False


def test_send_to_jail_uses_slot_52_only():
    game = new_game()
    game.send_to_jail(2)
    assert game.in_jail[2] is True
    assert game.positions[2] == 13
    assert game.jail_turns[2] == 0
    assert game.counts[52] == 1
    assert game.counts[13] == 0


def test_landing_on_go_to_jail_counts_both_slots():
    """Landing on idx 39 is a real landing AND a jailing."""
    game = new_game()
    game.resolve(0, 39)
    assert game.counts[39] == 1
    assert game.counts[52] == 1
    assert game.in_jail[0] is True
    assert game.positions[0] == 13


def test_first_player_to_land_claims_the_property():
    game = new_game()
    game.resolve(1, 24)     # Vine Street
    assert game.owner[24] == 1
    game.resolve(3, 24)     # a later visitor does not take it over
    assert game.owner[24] == 1


def test_non_purchasable_spaces_are_never_owned():
    game = new_game()
    for idx in (0, 5, 13, 26, 14, 47, 50):
        game.resolve(0, idx)
        assert game.owner[idx] == engine.UNOWNED, idx
```

- [ ] **Step 3: Run test to verify it fails**

Run: `.venv/bin/pytest tests/test_engine.py -v`
Expected: FAIL — `AttributeError: module 'engine' has no attribute 'Game'`.

- [ ] **Step 4: Add `Game` to `engine.py`**

Add `import random` and `import numpy as np` to the imports, plus the board names used below.

```python
class Game:
    """One independent game. All state is per-game; nothing is shared."""

    def __init__(self, seed=None, num_players=4, rng=None):
        self.rng = rng if rng is not None else random.Random(seed)
        self.num_players = num_players
        self.positions = [0] * num_players
        self.in_jail = [False] * num_players
        self.jail_turns = [0] * num_players
        # owner[idx] holds a PLAYER ID, not a bool: "rent is owed" means
        # owned by somebody other than the mover (assumption 4).
        self.owner = [UNOWNED] * board.NUM_SPACES
        self.chance = Deck(board.CHANCE_CARDS, self.rng)
        self.chest = Deck(board.COMMUNITY_CHEST_CARDS, self.rng)
        self.bus_tickets_left = BUS_TICKETS_PER_GAME
        self.counts = np.zeros(board.NUM_SLOTS, dtype=np.int64)

    def send_to_jail(self, player):
        """Forcible jailing. Increments slot 52 and never slot 13."""
        self.positions[player] = board.JAIL_IDX
        self.in_jail[player] = True
        self.jail_turns[player] = 0
        self.counts[board.IN_JAIL_SLOT] += 1

    def resolve(self, player, pos, depth=0):
        """Come to rest on `pos`: count it, claim it, apply its effect.

        Assumption 7: only coming to rest counts; passing over never does.
        Ownership is assigned here and nowhere else, so ordinary landings and
        Mr. Monopoly hops can never diverge.
        """
        self.positions[player] = pos
        self.counts[pos] += 1
        if pos in board.PURCHASABLE_SET and self.owner[pos] == UNOWNED:
            self.owner[pos] = player
        if depth >= MAX_CHAIN_DEPTH:
            return
        kind = board.BOARD[pos]["type"]
        if kind == "chance":
            self._apply_card(player, self.chance.draw(), depth)
        elif kind == "community_chest":
            self._apply_card(player, self.chest.draw(), depth)
        elif kind == "corner_go_to_jail":
            self.send_to_jail(player)

    def _apply_card(self, player, card, depth):
        raise NotImplementedError   # Task 7
```

- [ ] **Step 5: Run tests to verify they pass**

Run: `.venv/bin/pytest tests/test_engine.py -v`
Expected: PASS. 7 new tests in this task; the whole file green. (No test in this task lands on a Chance or Community Chest space, so the `NotImplementedError` stub is never reached.)

- [ ] **Step 6: Commit**

```bash
git add engine.py tests/conftest.py tests/test_engine.py
git commit -m "feat: game state, landing resolution, ownership, jail slot split"
```

---

### Task 7: Card effects and the chain-depth cap

**Files:**
- Modify: `engine.py` (replace the `_apply_card` stub)
- Test: `tests/test_engine.py` (append)

**Interfaces:**
- Consumes: `Game.resolve`, `Game.send_to_jail`, `nearest_ahead`, `move_back`.
- Produces: a working `Game._apply_card(player, card, depth)` handling all five effects in `board.KNOWN_EFFECTS` and raising `ValueError` on anything else.

- [ ] **Step 1: Write the failing test**

```python
# tests/test_engine.py  (append)
def test_noop_card_leaves_the_player_where_they_landed():
    game = new_game()
    game._apply_card(0, {"effect": "noop"}, depth=0)
    assert game.positions[0] == 0
    assert game.counts.sum() == 0


def test_advance_to_card_moves_and_counts():
    game = new_game()
    game.positions[0] = 9
    game._apply_card(0, {"effect": "advance_to", "target": 30}, depth=0)
    assert game.positions[0] == 30
    assert game.counts[30] == 1


def test_advance_to_nearest_railroad_from_each_chance_space():
    for start, expected in [(9, 20), (28, 33), (46, 6)]:
        game = new_game()
        game.positions[0] = start
        card = {"effect": "advance_to_nearest", "target": "railroad"}
        game._apply_card(0, card, depth=0)
        assert game.positions[0] == expected, start


def test_advance_to_nearest_utility_from_each_chance_space():
    for start, expected in [(9, 10), (28, 36), (46, 10)]:
        game = new_game()
        game.positions[0] = start
        card = {"effect": "advance_to_nearest", "target": "utility"}
        game._apply_card(0, card, depth=0)
        assert game.positions[0] == expected, start


def test_go_to_jail_card_uses_slot_52_and_does_not_recurse():
    game = new_game()
    game.positions[0] = 22
    game._apply_card(0, {"effect": "go_to_jail"}, depth=0)
    assert game.in_jail[0] is True
    assert game.counts[52] == 1
    assert game.counts[13] == 0


def test_go_back_3_from_chance_46_chains_into_a_community_chest_draw():
    """idx 46 - 3 = 43, a Community Chest space, which must itself draw."""
    game = new_game()
    game.positions[0] = 46
    game._apply_card(0, {"effect": "go_back", "amount": 3}, depth=0)
    assert game.counts[43] == 1


def test_unknown_effect_raises_rather_than_silently_passing():
    game = new_game()
    with pytest.raises(ValueError, match="unknown card effect"):
        game._apply_card(0, {"effect": "teleport_to_moon"}, depth=0)


def test_chain_depth_cap_terminates_a_pathological_loop(monkeypatch):
    """A deck of nothing but 'advance to a Chance space' would loop forever
    without the cap. Depth 8 means at most 9 landings are recorded.
    """
    game = new_game()
    loop_card = {"effect": "advance_to", "target": 9}   # 9 is a Chance space
    monkeypatch.setattr(game.chance, "draw", lambda: loop_card)
    game.resolve(0, 9, depth=0)
    assert game.counts.sum() == engine.MAX_CHAIN_DEPTH + 1
```

- [ ] **Step 2: Run test to verify it fails**

Run: `.venv/bin/pytest tests/test_engine.py -v`
Expected: FAIL — `NotImplementedError`.

- [ ] **Step 3: Replace the `_apply_card` stub**

```python
    def _apply_card(self, player, card, depth):
        """Apply a drawn card. Reads only `effect` / `target` / `amount`, so
        swapping in real Mega card text needs no engine change.

        Assumption 2 note: a jailing card returns without recursing, so it
        increments slot 52 and never also slot 13.
        """
        effect = card["effect"]
        if effect == "noop":
            return
        if effect == "go_to_jail":
            self.send_to_jail(player)
            return
        if effect == "advance_to":
            destination = card["target"]
        elif effect == "advance_to_nearest":
            targets = (board.RAILROAD_SET if card["target"] == "railroad"
                       else board.UTILITY_SET)
            destination = nearest_ahead(self.positions[player], targets)
        elif effect == "go_back":
            destination = move_back(self.positions[player], card["amount"])
        else:
            raise ValueError(f"unknown card effect: {effect!r}")
        self.resolve(player, destination, depth + 1)
```

- [ ] **Step 4: Run tests to verify they pass**

Run: `.venv/bin/pytest tests/test_engine.py -v`
Expected: PASS. 8 new tests in this task; the whole file green.

- [ ] **Step 5: Commit**

```bash
git add engine.py tests/test_engine.py
git commit -m "feat: card effects with chain-depth cap"
```

---

### Task 8: Jail turns

**Files:**
- Modify: `engine.py`
- Test: `tests/test_engine.py` (append)

**Interfaces:**
- Consumes: `Game.resolve`, `move_forward`.
- Produces: `Game.roll_white() -> tuple[int, int]`, `Game.roll_speed()`, `Game._take_jail_turn(player)`.

- [ ] **Step 1: Write the failing test**

```python
# tests/test_engine.py  (append)
def jailed_game(**kwargs):
    game = new_game(**kwargs)
    game.send_to_jail(0)
    game.counts[:] = 0          # clear the jailing so assertions are clean
    return game


def test_doubles_in_jail_exits_and_moves_without_a_bonus_reroll():
    game = jailed_game(whites=[4, 4])
    game._take_jail_turn(0)
    assert game.in_jail[0] is False
    assert game.jail_turns[0] == 0
    assert game.positions[0] == 21          # 13 + 8
    assert game.counts[21] == 1
    assert game.rng.whites == []            # exactly one roll consumed


def test_failed_jail_roll_records_no_landing():
    game = jailed_game(whites=[2, 5])
    game._take_jail_turn(0)
    assert game.in_jail[0] is True
    assert game.jail_turns[0] == 1
    assert game.positions[0] == 13
    assert game.counts.sum() == 0


def test_third_failed_roll_moves_by_that_roll_anyway():
    game = jailed_game(whites=[2, 5, 1, 3, 6, 2])
    for _ in range(3):
        game._take_jail_turn(0)
    assert game.in_jail[0] is False
    assert game.jail_turns[0] == 0
    assert game.positions[0] == 21          # 13 + 6 + 2, the third roll
    assert game.counts[21] == 1


def test_jail_turns_never_roll_the_speed_die():
    game = jailed_game(whites=[6, 6], speeds=[])
    game._take_jail_turn(0)                 # would IndexError if speed rolled
    assert game.positions[0] == 25
```

- [ ] **Step 2: Run test to verify it fails**

Run: `.venv/bin/pytest tests/test_engine.py -v`
Expected: FAIL — `AttributeError: 'Game' object has no attribute '_take_jail_turn'`.

- [ ] **Step 3: Add the dice and jail methods**

```python
    def roll_white(self):
        return self.rng.randint(1, 6), self.rng.randint(1, 6)

    def roll_speed(self):
        return self.rng.choice(board.SPEED_DIE_FACES)

    def _take_jail_turn(self, player):
        """Assumption 8: white dice only, no speed die, no bonus reroll on
        the way out. A failed roll produces no landing at all -- the jail
        landing was already counted when the player was sent.
        """
        white_one, white_two = self.roll_white()
        self.jail_turns[player] += 1
        got_doubles = white_one == white_two
        served_time = self.jail_turns[player] >= MAX_JAIL_TURNS
        if got_doubles or served_time:
            self.in_jail[player] = False
            self.jail_turns[player] = 0
            destination = move_forward(
                self.positions[player], white_one + white_two
            )
            self.resolve(player, destination)
```

- [ ] **Step 4: Run tests to verify they pass**

Run: `.venv/bin/pytest tests/test_engine.py -v`
Expected: PASS. 4 new tests in this task; the whole file green.

- [ ] **Step 5: Commit**

```bash
git add engine.py tests/test_engine.py
git commit -m "feat: jail turn logic"
```

---

### Task 9: The main turn loop

**Files:**
- Modify: `engine.py`
- Test: `tests/test_engine.py` (append)

**Interfaces:**
- Consumes: everything from Tasks 4–8.
- Produces: `Game.take_turn(player)`. It calls `self.mr_monopoly_hop(player)` and `self.bus_hop(player)`, which arrive in Tasks 10 and 11 — add both as stubs returning `None` in this task so the loop is runnable, and replace them later.

- [ ] **Step 1: Write the failing test**

```python
# tests/test_engine.py  (append)
def test_all_pips_moves_by_the_full_three_dice_sum():
    game = new_game(whites=[3, 5], speeds=[2])
    game.take_turn(0)
    assert game.positions[0] == 10          # 0 + 3 + 5 + 2
    assert game.counts[10] == 1


def test_doubles_grants_another_roll_and_both_landings_count():
    game = new_game(whites=[2, 2, 1, 4], speeds=[1, 3])
    game.take_turn(0)
    assert game.counts[5] == 1              # 0 + 2 + 2 + 1
    assert game.counts[13] == 1             # 5 + 1 + 4 + 3, Just Visiting
    assert game.counts[52] == 0
    assert game.positions[0] == 13


def test_three_doubles_goes_to_jail_without_moving_on_the_third():
    """Assumption 1. The third roll's movement never happens.

    Dice are chosen so no roll is accidentally a TRIPLE: the speed die value
    must differ from the white pair, or the triple branch fires first.
    """
    game = new_game(whites=[4, 4, 5, 5, 6, 6], speeds=[2, 1, 1])
    game.take_turn(0)
    assert game.in_jail[0] is True
    assert game.positions[0] == 13
    assert game.counts[52] == 1
    assert game.counts[13] == 0
    assert game.counts[10] == 1             # first roll:  0 + 4 + 4 + 2
    assert game.counts[21] == 1             # second roll: 10 + 5 + 5 + 1
    assert game.counts.sum() == 3           # two landings plus the jailing


def test_double_double_triple_does_not_jail():
    """Rulebook: rolling doubles twice then a triple does NOT send you to
    Jail. Guaranteed by checking for a triple before the doubles counter
    (assumption 2). Rolls 1 and 2 (4-4-2, 5-5-1) are doubles but not triples;
    roll 3 is 3-3-3, a genuine triple.
    """
    game = new_game(
        whites=[4, 4, 5, 5, 3, 3], speeds=[2, 1, 3], randranges=[44]
    )
    game.take_turn(0)
    assert game.in_jail[0] is False
    assert game.counts[52] == 0
    assert game.positions[0] == 44
    assert game.counts[44] == 1
    assert game.counts[10] == 1             # roll 1 landing still counted
    assert game.counts[21] == 1             # roll 2 landing still counted
    assert game.counts.sum() == 3


def test_triple_teleports_and_ends_the_turn():
    game = new_game(whites=[2, 2], speeds=[2], randranges=[37])
    game.take_turn(0)
    assert game.positions[0] == 37
    assert game.counts[37] == 1
    assert game.counts.sum() == 1
    assert game.rng.whites == []            # no reroll despite the doubles


def test_landing_on_go_to_jail_ends_the_turn_even_on_doubles():
    """Start at 30 so 4 + 4 + 1 reaches idx 39; 4-4-1 is doubles, not a triple."""
    game = new_game(whites=[4, 4], speeds=[1])
    game.positions[0] = 30
    game.take_turn(0)
    assert game.in_jail[0] is True
    assert game.counts[39] == 1
    assert game.counts[52] == 1
    assert game.rng.whites == []            # no reroll


def test_a_jailed_player_takes_a_jail_turn_instead():
    game = new_game(whites=[1, 2])
    game.send_to_jail(0)
    game.take_turn(0)
    assert game.in_jail[0] is True
    assert game.jail_turns[0] == 1
```

- [ ] **Step 2: Run test to verify it fails**

Run: `.venv/bin/pytest tests/test_engine.py -v`
Expected: FAIL — `AttributeError: 'Game' object has no attribute 'take_turn'`.

- [ ] **Step 3: Add `take_turn` plus the two hop stubs**

```python
    def mr_monopoly_hop(self, player):
        return None     # Task 10

    def bus_hop(self, player):
        return None     # Task 11

    def take_turn(self, player):
        if self.in_jail[player]:
            self._take_jail_turn(player)
            return

        doubles = 0
        while True:
            white_one, white_two = self.roll_white()
            speed = self.roll_speed()

            # Assumption 2: the triple check runs BEFORE the doubles counter,
            # so a triple can never be the third double. `speed` is a string
            # sentinel on Bus/Mr.M faces, so this equality can only hold when
            # all three dice show the same value in {1, 2, 3}.
            if white_one == white_two == speed:
                self.resolve(player, self.rng.randrange(board.NUM_SPACES))
                return                       # a triple always ends the turn

            if white_one == white_two:
                doubles += 1
                if doubles == 3:
                    # Assumption 1: jailed BEFORE moving.
                    self.send_to_jail(player)
                    return

            position = self.positions[player]
            if speed in (1, 2, 3):
                self.resolve(
                    player, move_forward(position, white_one + white_two + speed)
                )
            else:
                self.resolve(player, move_forward(position, white_one + white_two))
                if self.in_jail[player]:
                    return                   # jailed on the first hop
                # Assumption 5: at most one bonus hop per roll, and the hop
                # cannot itself re-trigger Mr. Monopoly or the Bus.
                if speed == board.MR_M:
                    destination = self.mr_monopoly_hop(player)
                else:
                    destination = self.bus_hop(player)
                if destination is not None:
                    self.resolve(player, destination)

            if self.in_jail[player] or white_one != white_two:
                return
```

- [ ] **Step 4: Run tests to verify they pass**

Run: `.venv/bin/pytest tests/test_engine.py -v`
Expected: PASS. 7 new tests in this task; the whole file green.

- [ ] **Step 5: Commit**

```bash
git add engine.py tests/test_engine.py
git commit -m "feat: main turn loop with doubles, triples, and jail rules"
```

---

### Task 10: Mr. Monopoly hop

**Files:**
- Modify: `engine.py` (replace the `mr_monopoly_hop` stub)
- Test: `tests/test_engine.py` (append)

**Interfaces:**
- Consumes: `Game.owner`, `board.PURCHASABLE_SET`.
- Produces: `Game.mr_monopoly_hop(player) -> int | None`. It returns a destination index and does **not** move the player or touch `counts` — `take_turn` calls `resolve` with the result, and `resolve` assigns ownership.

- [ ] **Step 1: Write the failing test**

```python
# tests/test_engine.py  (append)
def test_mr_monopoly_finds_the_next_unowned_purchasable_ahead():
    game = new_game()
    game.positions[0] = 0
    assert game.mr_monopoly_hop(0) == 1     # Old Kent Road


def test_mr_monopoly_skips_owned_spaces():
    game = new_game()
    game.positions[0] = 0
    game.owner[1] = 2
    game.owner[3] = 2
    assert game.mr_monopoly_hop(0) == 4     # Elephant And Castle


def test_mr_monopoly_includes_railroads_and_utilities():
    """Assumption: all 37 purchasables are targets, not streets only."""
    game = new_game()
    game.positions[0] = 5                   # Income Tax
    assert game.mr_monopoly_hop(0) == 6     # King's Cross Station, a railroad
    game.positions[0] = 9                   # Chance
    assert game.mr_monopoly_hop(0) == 10    # Gas Company, a utility


def test_mr_monopoly_wraps_past_go():
    game = new_game()
    game.positions[0] = 51
    assert game.mr_monopoly_hop(0) == 1


def test_mr_monopoly_falls_back_to_rent_owed_when_all_are_owned():
    """Assumption 4: next space ahead owned by a DIFFERENT player."""
    game = new_game()
    for idx in board.PURCHASABLE:
        game.owner[idx] = 0
    game.owner[24] = 3                      # only Vine Street owes rent
    game.positions[0] = 0
    assert game.mr_monopoly_hop(0) == 24


def test_mr_monopoly_returns_none_when_the_player_owns_everything():
    game = new_game()
    for idx in board.PURCHASABLE:
        game.owner[idx] = 0
    game.positions[0] = 0
    assert game.mr_monopoly_hop(0) is None


def test_mr_monopoly_hop_does_not_move_or_count_by_itself():
    game = new_game()
    game.positions[0] = 0
    game.mr_monopoly_hop(0)
    assert game.positions[0] == 0
    assert game.counts.sum() == 0
```

- [ ] **Step 2: Run test to verify it fails**

Run: `.venv/bin/pytest tests/test_engine.py -v`
Expected: FAIL — several assertions get `None` from the stub.

- [ ] **Step 3: Replace the stub**

```python
    def mr_monopoly_hop(self, player):
        """Assumption 4: the next unowned purchasable ahead; failing that, the
        next one ahead owned by a DIFFERENT player ("rent owed"). Returns None
        when the player owns everything ahead, in which case there is no hop.

        Returns a destination only -- resolve() does the moving, the counting,
        and the ownership assignment.
        """
        position = self.positions[player]
        for offset in range(1, board.NUM_SPACES + 1):
            candidate = (position + offset) % board.NUM_SPACES
            if (candidate in board.PURCHASABLE_SET
                    and self.owner[candidate] == UNOWNED):
                return candidate
        for offset in range(1, board.NUM_SPACES + 1):
            candidate = (position + offset) % board.NUM_SPACES
            if (candidate in board.PURCHASABLE_SET
                    and self.owner[candidate] != player):
                return candidate
        return None
```

- [ ] **Step 4: Run tests to verify they pass**

Run: `.venv/bin/pytest tests/test_engine.py -v`
Expected: PASS. 7 new tests in this task; the whole file green.

- [ ] **Step 5: Commit**

```bash
git add engine.py tests/test_engine.py
git commit -m "feat: Mr. Monopoly bonus hop"
```

---

### Task 11: Bus hop

**Files:**
- Modify: `engine.py` (replace the `bus_hop` stub)
- Test: `tests/test_engine.py` (append)

**Interfaces:**
- Consumes: `Game.bus_tickets_left`, `nearest_ahead`, `board.CARD_SPACE_SET`.
- Produces: `Game.bus_hop(player) -> int | None`. Decrements `bus_tickets_left` on the take-a-ticket branch.

- [ ] **Step 1: Write the failing test**

```python
# tests/test_engine.py  (append)
def test_bus_take_ticket_branch_decrements_the_pool_and_does_not_move():
    """Assumption 6, heads: tickets are not banked, so taking one is a no-op."""
    game = new_game(randoms=[0.1])
    game.positions[0] = 0
    assert game.bus_hop(0) is None
    assert game.bus_tickets_left == 15
    assert game.positions[0] == 0


def test_bus_move_branch_goes_to_the_nearest_card_space_ahead():
    game = new_game(randoms=[0.9])
    game.positions[0] = 0
    assert game.bus_hop(0) == 2             # Community Chest
    assert game.bus_tickets_left == 16


def test_bus_move_branch_wraps_past_go():
    game = new_game(randoms=[0.9])
    game.positions[0] = 47
    assert game.bus_hop(0) == 2


def test_bus_never_selects_the_card_space_it_is_standing_on():
    game = new_game(randoms=[0.9])
    game.positions[0] = 9                   # a Chance space
    assert game.bus_hop(0) == 22


def test_bus_forces_the_move_once_tickets_run_out():
    """Assumption 6, exhausted: no coin flip at all."""
    game = new_game(randoms=[])             # any random() call would IndexError
    game.bus_tickets_left = 0
    game.positions[0] = 0
    assert game.bus_hop(0) == 2
    assert game.bus_tickets_left == 0


def test_bus_pool_is_per_game_and_depletes_to_zero():
    game = new_game(randoms=[0.1] * 16)
    for _ in range(16):
        game.bus_hop(0)
    assert game.bus_tickets_left == 0
```

- [ ] **Step 2: Run test to verify it fails**

Run: `.venv/bin/pytest tests/test_engine.py -v`
Expected: FAIL — the stub returns `None` and never touches `bus_tickets_left`.

- [ ] **Step 3: Replace the stub**

```python
    def bus_hop(self, player):
        """Assumption 6.

        While tickets remain, a genuine 50/50 flip: heads takes a ticket
        (pool decrements, NO movement, because tickets are not banked in this
        version), tails moves to the nearest card space ahead. Once the pool
        is empty there is no flip at all -- the Bus always moves.
        """
        if self.bus_tickets_left > 0 and self.rng.random() < 0.5:
            self.bus_tickets_left -= 1
            return None
        return nearest_ahead(self.positions[player], board.CARD_SPACE_SET)
```

- [ ] **Step 4: Run tests to verify they pass**

Run: `.venv/bin/pytest tests/test_engine.py -v`
Expected: PASS. 6 new tests in this task; the whole file green.

- [ ] **Step 5: Commit**

```bash
git add engine.py tests/test_engine.py
git commit -m "feat: bus hop with per-game ticket pool"
```

---

### Task 12: `simulate_game`, determinism, and conservation

**Files:**
- Modify: `engine.py`
- Test: `tests/test_engine.py` (append)

**Interfaces:**
- Consumes: `Game`.
- Produces: `engine.simulate_game(seed, num_players=4, num_turns=200) -> np.ndarray` of shape `(53,)`, dtype `int64`. This is the exact signature `main.py` passes to `Pool.starmap`.

- [ ] **Step 1: Write the failing test**

```python
# tests/test_engine.py  (append)
import numpy as np


def test_simulate_game_returns_a_53_slot_int64_vector():
    counts = engine.simulate_game(seed=7, num_players=4, num_turns=50)
    assert counts.shape == (53,)
    assert counts.dtype == np.int64


def test_same_seed_gives_identical_results():
    a = engine.simulate_game(seed=7, num_players=4, num_turns=50)
    b = engine.simulate_game(seed=7, num_players=4, num_turns=50)
    assert np.array_equal(a, b)


def test_different_seeds_give_different_results():
    a = engine.simulate_game(seed=7, num_players=4, num_turns=50)
    b = engine.simulate_game(seed=8, num_players=4, num_turns=50)
    assert not np.array_equal(a, b)


def test_conservation_every_turn_produces_at_least_one_landing_or_jailing():
    turns, players = 200, 4
    counts = engine.simulate_game(seed=3, num_players=players, num_turns=turns)
    # Only a failed jail roll produces no count, so this is a lower bound that
    # holds comfortably in practice rather than an exact identity.
    assert counts.sum() >= turns * players * 0.8


def test_a_full_game_touches_every_slot_including_in_jail():
    """A 200-turn 4-player game averages ~20 landings per space, so full
    coverage is overwhelmingly likely -- but it is a property of this seed,
    not a rule. If it fails, confirm the counts look sane and pick another
    seed rather than weakening the engine.
    """
    counts = engine.simulate_game(seed=11, num_players=4, num_turns=200)
    assert counts[52] > 0                   # players do get jailed
    assert counts[13] > 0                   # and do just-visit
    assert (counts[:52] > 0).all()          # every board space gets hit
```

- [ ] **Step 2: Run test to verify it fails**

Run: `.venv/bin/pytest tests/test_engine.py -v`
Expected: FAIL — `AttributeError: module 'engine' has no attribute 'simulate_game'`.

- [ ] **Step 3: Add `simulate_game`**

```python
def simulate_game(seed, num_players=4, num_turns=200):
    """Run one independent game and return its (53,) landing counts.

    Seeded per game so results are byte-identical regardless of how the work
    is distributed across worker processes.
    """
    game = Game(seed=seed, num_players=num_players)
    for _ in range(num_turns):
        for player in range(num_players):
            game.take_turn(player)
    return game.counts
```

- [ ] **Step 4: Run tests to verify they pass**

Run: `.venv/bin/pytest -v`
Expected: PASS. 5 new tests in this task; every file green.

- [ ] **Step 5: Commit**

```bash
git add engine.py tests/test_engine.py
git commit -m "feat: simulate_game entry point, determinism and conservation tests"
```

---

### Task 13: CLI and multiprocessing

**Files:**
- Create: `main.py`
- Test: `tests/test_main.py`

**Interfaces:**
- Consumes: `engine.simulate_game`, `board.NUM_SLOTS`.
- Produces: `main.parse_args(argv=None)`, `main.run(games, turns, players, seed, workers) -> np.ndarray[53]`.
- Task 15 adds the `viz` calls to `main()`; keep `main()` a thin wrapper so that edit is small.

- [ ] **Step 1: Write the failing test**

```python
# tests/test_main.py
import numpy as np

import main


def test_defaults():
    args = main.parse_args([])
    assert args.games == 100
    assert args.turns == 200
    assert args.players == 4
    assert args.seed == 42
    assert args.out_dir == "results"


def test_overrides():
    args = main.parse_args(["--games", "5", "--turns", "10", "--workers", "1"])
    assert args.games == 5
    assert args.turns == 10
    assert args.workers == 1


def test_run_totals_match_the_sum_of_individual_games():
    import engine
    expected = sum(
        engine.simulate_game(42 + i, 4, 20) for i in range(3)
    )
    actual = main.run(games=3, turns=20, players=4, seed=42, workers=1)
    assert np.array_equal(actual, expected)


def test_worker_count_does_not_change_the_result():
    single = main.run(games=4, turns=20, players=4, seed=42, workers=1)
    parallel = main.run(games=4, turns=20, players=4, seed=42, workers=2)
    assert np.array_equal(single, parallel)
```

- [ ] **Step 2: Run test to verify it fails**

Run: `.venv/bin/pytest tests/test_main.py -v`
Expected: FAIL — `ModuleNotFoundError: No module named 'main'`.

- [ ] **Step 3: Write `main.py`**

The `if __name__ == "__main__":` guard is mandatory: macOS uses the `spawn`
start method, so each worker re-imports this module, and an unguarded call
would recurse.

```python
"""CLI entry point for the Mega Monopoly landing-frequency simulator."""

import argparse
import os
from multiprocessing import Pool

import numpy as np

import board
from engine import simulate_game


def parse_args(argv=None):
    parser = argparse.ArgumentParser(
        description="Simulate Mega Monopoly movement and rank landing frequency."
    )
    parser.add_argument("--games", type=int, default=100)
    parser.add_argument("--turns", type=int, default=200)
    parser.add_argument("--players", type=int, default=4)
    parser.add_argument("--seed", type=int, default=42)
    parser.add_argument(
        "--workers", type=int, default=0,
        help="0 (default) uses every CPU; 1 runs single-process.",
    )
    parser.add_argument("--out-dir", default="results")
    return parser.parse_args(argv)


def run(games, turns, players, seed, workers):
    """Simulate `games` independent games and return summed (53,) counts."""
    jobs = [(seed + i, players, turns) for i in range(games)]
    if workers == 1:
        results = [simulate_game(*job) for job in jobs]
    else:
        processes = workers if workers > 0 else (os.cpu_count() or 1)
        with Pool(processes) as pool:
            results = pool.starmap(simulate_game, jobs)
    total = np.zeros(board.NUM_SLOTS, dtype=np.int64)
    for result in results:
        total += result
    return total


def main():
    args = parse_args()
    total = run(args.games, args.turns, args.players, args.seed, args.workers)
    print(f"{total.sum():,} landings over {args.games:,} games "
          f"x {args.turns} turns x {args.players} players")
    return total


if __name__ == "__main__":
    main()
```

- [ ] **Step 4: Run tests to verify they pass**

Run: `.venv/bin/pytest tests/test_main.py -v`
Expected: PASS, 4 tests.

- [ ] **Step 5: Run the simulator end to end**

Run: `.venv/bin/python main.py --games 20 --turns 200`
Expected: a line reporting roughly 20,000+ landings, finishing in a couple of seconds.

- [ ] **Step 6: Commit**

```bash
git add main.py tests/test_main.py
git commit -m "feat: CLI with multiprocessing fan-out"
```

---

### Task 14: Aggregation, ranked table, and CSV

**Files:**
- Create: `viz.py`
- Test: `tests/test_viz.py`

**Interfaces:**
- Consumes: `board.SLOT_NAMES`, `board.GROUP_OF`, `board.GROUP_ORDER`, `board.GROUP_MEMBERS`.
- Produces: `viz.slot_rows(total) -> list[dict]` with keys `slot`, `name`, `group`, `count`, `pct`; `viz.top_table(total, n=10) -> str`; `viz.write_csv(total, path) -> None`; `viz.group_stats(total) -> list[dict]` with keys `group`, `total`, `mean_per_property`, `size`.

- [ ] **Step 1: Write the failing test**

```python
# tests/test_viz.py
import csv

import numpy as np

import board
import viz


def fake_total():
    total = np.zeros(board.NUM_SLOTS, dtype=np.int64)
    total[24] = 500     # Vine Street, Orange
    total[13] = 300     # Just Visiting
    total[52] = 200     # In Jail
    return total


def test_slot_rows_cover_every_slot_and_carry_percentages():
    rows = viz.slot_rows(fake_total())
    assert len(rows) == 53
    vine = next(r for r in rows if r["slot"] == 24)
    assert vine["name"] == "Vine Street"
    assert vine["group"] == "Orange"
    assert vine["count"] == 500
    assert vine["pct"] == 50.0
    assert sum(r["pct"] for r in rows) == 100.0


def test_slot_rows_keep_jail_and_just_visiting_separate():
    rows = viz.slot_rows(fake_total())
    assert rows[13]["name"] == "Just Visiting"
    assert rows[13]["count"] == 300
    assert rows[52]["name"] == "In Jail (sent)"
    assert rows[52]["count"] == 200


def test_top_table_is_sorted_and_limited():
    table = viz.top_table(fake_total(), n=2)
    assert "Vine Street" in table
    assert table.index("Vine Street") < table.index("Just Visiting")
    assert "In Jail (sent)" not in table       # rank 3, excluded by n=2


def test_group_stats_reports_size_total_and_mean_per_property():
    stats = {row["group"]: row for row in viz.group_stats(fake_total())}
    assert stats["Orange"]["size"] == 4
    assert stats["Orange"]["total"] == 500
    assert stats["Orange"]["mean_per_property"] == 125.0
    assert stats["Brown"]["size"] == 3
    assert stats["Brown"]["total"] == 0
    assert set(stats) == set(board.GROUP_ORDER)


def test_write_csv_round_trips(tmp_path):
    path = tmp_path / "landings.csv"
    viz.write_csv(fake_total(), path)
    with open(path, newline="") as handle:
        rows = list(csv.DictReader(handle))
    assert len(rows) == 53
    assert rows[24]["name"] == "Vine Street"
    assert rows[24]["count"] == "500"
    assert rows[52]["name"] == "In Jail (sent)"
```

- [ ] **Step 2: Run test to verify it fails**

Run: `.venv/bin/pytest tests/test_viz.py -v`
Expected: FAIL — `ModuleNotFoundError: No module named 'viz'`.

- [ ] **Step 3: Write the aggregation half of `viz.py`**

```python
"""Aggregation, table, CSV, and charts for the landing-frequency simulator."""

import csv

import board


def slot_rows(total):
    """One dict per counter slot, ordered by slot index."""
    grand_total = int(total.sum())
    rows = []
    for slot in range(board.NUM_SLOTS):
        count = int(total[slot])
        rows.append({
            "slot": slot,
            "name": board.SLOT_NAMES[slot],
            # Slot 52 is not a board space, so it has no colour group.
            "group": board.GROUP_OF.get(slot) if slot < board.NUM_SPACES else None,
            "count": count,
            "pct": round(100.0 * count / grand_total, 4) if grand_total else 0.0,
        })
    return rows


def top_table(total, n=10):
    """A plain-text ranked table of the n most-landed-on slots."""
    ranked = sorted(slot_rows(total), key=lambda row: row["count"], reverse=True)[:n]
    lines = [
        f"{'#':>3}  {'Slot':>4}  {'Name':<24} {'Group':<10} {'Count':>10}  {'%':>6}",
        "-" * 66,
    ]
    for rank, row in enumerate(ranked, start=1):
        lines.append(
            f"{rank:>3}  {row['slot']:>4}  {row['name']:<24} "
            f"{(row['group'] or ''):<10} {row['count']:>10,}  {row['pct']:>6.2f}"
        )
    return "\n".join(lines)


def group_stats(total):
    """Per colour group: raw total AND mean per property.

    Brown and DarkBlue hold 3 properties while every other group holds 4, so
    raw totals alone would bias the "best group" answer toward larger groups.
    """
    stats = []
    for group in board.GROUP_ORDER:
        members = board.GROUP_MEMBERS[group]
        group_total = int(sum(total[idx] for idx in members))
        stats.append({
            "group": group,
            "size": len(members),
            "total": group_total,
            "mean_per_property": round(group_total / len(members), 4),
        })
    return stats


def write_csv(total, path):
    fields = ["slot", "name", "group", "count", "pct"]
    with open(path, "w", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=fields)
        writer.writeheader()
        writer.writerows(slot_rows(total))
```

- [ ] **Step 4: Run tests to verify they pass**

Run: `.venv/bin/pytest tests/test_viz.py -v`
Expected: PASS, 5 tests.

- [ ] **Step 5: Commit**

```bash
git add viz.py tests/test_viz.py
git commit -m "feat: landing aggregation, ranked table, CSV export"
```

---

### Task 15: The three charts

**Files:**
- Modify: `viz.py`, `main.py`
- Test: `tests/test_viz.py` (append)

**Interfaces:**
- Consumes: `slot_rows`, `group_stats`, `board.GROUP_ORDER`.
- Produces: `viz.chart_by_space(total, path)`, `viz.chart_by_group(total, path)`, `viz.chart_board_heatmap(total, path)`, `viz.render_all(total, out_dir) -> None`. Each chart function writes a PNG and closes its figure.

- [ ] **Step 1: Load the dataviz skill**

Before writing any chart code, invoke the `dataviz` skill and follow its colour formula, mark specs, and legend/axis rules. The group colours below are semantic (they must match the Monopoly board), but everything else — background, gridlines, type scale, the non-property grey, the heatmap's sequential ramp — comes from the skill's palette.

- [ ] **Step 2: Write the failing test**

Charts are verified by "it produced a non-trivial PNG", not by pixel comparison.

```python
# tests/test_viz.py  (append)
import matplotlib
matplotlib.use("Agg")       # headless backend, no display required


def test_board_position_maps_52_spaces_onto_a_14x14_ring():
    seen = {viz.board_position(idx) for idx in range(52)}
    assert len(seen) == 52
    assert viz.board_position(0) == (13, 13)    # GO, bottom-right
    assert viz.board_position(13) == (13, 0)    # Jail, bottom-left
    assert viz.board_position(26) == (0, 0)     # Free Parking, top-left
    assert viz.board_position(39) == (0, 13)    # Go To Jail, top-right
    for row, col in seen:
        assert row in (0, 13) or col in (0, 13)  # every space is on the ring


def test_each_chart_writes_a_png(tmp_path):
    total = fake_total()
    for name, fn in [
        ("space.png", viz.chart_by_space),
        ("group.png", viz.chart_by_group),
        ("heat.png", viz.chart_board_heatmap),
    ]:
        path = tmp_path / name
        fn(total, path)
        assert path.exists()
        assert path.stat().st_size > 5000


def test_render_all_creates_the_directory_and_all_four_outputs(tmp_path):
    out = tmp_path / "results"
    viz.render_all(fake_total(), out)
    for name in ("landings.csv", "landings_by_space.png",
                 "landings_by_group.png", "board_heatmap.png"):
        assert (out / name).exists(), name
```

- [ ] **Step 3: Run test to verify it fails**

Run: `.venv/bin/pytest tests/test_viz.py -v`
Expected: FAIL — `AttributeError: module 'viz' has no attribute 'board_position'`.

- [ ] **Step 4: Add the chart code to `viz.py`**

Add these imports at the top of `viz.py`:

```python
import os

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
```

The ring geometry: 52 spaces map exactly onto the perimeter of a 14x14 grid
(4 x 14 - 4 = 52), with 13 spaces per side and corners falling precisely on
idx 0, 13, 26, 39. GO sits bottom-right and play runs anticlockwise, matching
a physical board.

```python
RING = 14           # 14x14 grid; its perimeter is exactly 52 cells
SIDE = RING - 1     # 13 spaces per side


def board_position(idx):
    """Map a board index to (row, col) on the 14x14 ring.

    idx  0-13  bottom row, right to left   (GO -> Jail)
    idx 13-26  left column, bottom to top  (Jail -> Free Parking)
    idx 26-39  top row, left to right      (Free Parking -> Go To Jail)
    idx 39-51  right column, top to bottom (Go To Jail -> back to GO)
    """
    if idx <= SIDE:
        return (SIDE, SIDE - idx)
    if idx <= 2 * SIDE:
        return (SIDE - (idx - SIDE), 0)
    if idx <= 3 * SIDE:
        return (0, idx - 2 * SIDE)
    return (idx - 3 * SIDE, SIDE)
```

Then the three chart functions. Use the group colours below for property bars
and heatmap outlines; take every other colour from the `dataviz` palette.

```python
GROUP_COLOURS = {
    "Brown": "#8B5A2B", "LightBlue": "#AAE0FA", "Pink": "#D93A96",
    "Orange": "#F7941D", "Red": "#ED1B24", "Yellow": "#FEF200",
    "Green": "#1FB25A", "DarkBlue": "#0072BB",
}
NON_PROPERTY_COLOUR = "#9AA0A6"     # grey, per the spec


def chart_by_space(total, path):
    """Every slot, sorted descending, bars coloured by colour group."""
    rows = sorted(slot_rows(total), key=lambda r: r["count"], reverse=True)
    labels = [r["name"] for r in rows]
    counts = [r["count"] for r in rows]
    colours = [GROUP_COLOURS.get(r["group"], NON_PROPERTY_COLOUR) for r in rows]
    fig, ax = plt.subplots(figsize=(16, 8))
    ax.bar(range(len(rows)), counts, color=colours)
    ax.set_xticks(range(len(rows)))
    ax.set_xticklabels(labels, rotation=90, fontsize=7)
    ax.set_ylabel("Landings")
    ax.set_title("Landings per space, most to least")
    fig.tight_layout()
    fig.savefig(path, dpi=150)
    plt.close(fig)


def chart_by_group(total, path):
    """Two panels: raw group totals, and mean per property.

    Both are shown because Brown and DarkBlue hold 3 properties while the
    other six hold 4 -- raw totals alone would answer "best group" wrongly.
    """
    stats = group_stats(total)
    groups = [s["group"] for s in stats]
    colours = [GROUP_COLOURS[g] for g in groups]
    fig, (left, right) = plt.subplots(1, 2, figsize=(14, 6))
    left.bar(groups, [s["total"] for s in stats], color=colours)
    left.set_title("Total landings per colour group")
    left.set_ylabel("Landings")
    right.bar(groups, [s["mean_per_property"] for s in stats], color=colours)
    right.set_title("Mean landings per property")
    for ax in (left, right):
        ax.tick_params(axis="x", rotation=45)
    fig.tight_layout()
    fig.savefig(path, dpi=150)
    plt.close(fig)


def chart_board_heatmap(total, path):
    """The 52 spaces in their physical ring, shaded by landing density.

    Slot 52 (In Jail) is not a board space, so it is reported in the subtitle
    rather than shaded onto the Jail corner.
    """
    grid = np.full((RING, RING), np.nan)
    for idx in range(board.NUM_SPACES):
        row, col = board_position(idx)
        grid[row][col] = total[idx]
    fig, ax = plt.subplots(figsize=(10, 10))
    image = ax.imshow(np.ma.masked_invalid(grid), cmap="magma")
    for idx in range(board.NUM_SPACES):
        row, col = board_position(idx)
        ax.text(col, row, str(idx), ha="center", va="center",
                fontsize=6, color="white")
    ax.set_xticks([])
    ax.set_yticks([])
    ax.set_title("Landing density by board position\n"
                 f"(In Jail, counted separately: {int(total[52]):,})")
    fig.colorbar(image, ax=ax, shrink=0.7, label="Landings")
    fig.tight_layout()
    fig.savefig(path, dpi=150)
    plt.close(fig)


def render_all(total, out_dir):
    os.makedirs(out_dir, exist_ok=True)
    write_csv(total, os.path.join(out_dir, "landings.csv"))
    chart_by_space(total, os.path.join(out_dir, "landings_by_space.png"))
    chart_by_group(total, os.path.join(out_dir, "landings_by_group.png"))
    chart_board_heatmap(total, os.path.join(out_dir, "board_heatmap.png"))
```

- [ ] **Step 5: Wire `viz` into `main.py`**

Replace the body of `main()` with:

```python
def main():
    args = parse_args()
    total = run(args.games, args.turns, args.players, args.seed, args.workers)
    print(f"{total.sum():,} landings over {args.games:,} games "
          f"x {args.turns} turns x {args.players} players\n")
    print(viz.top_table(total, n=10))
    print()
    for row in viz.group_stats(total):
        print(f"{row['group']:<10} total {row['total']:>10,}   "
              f"mean/property {row['mean_per_property']:>10,.1f}")
    viz.render_all(total, args.out_dir)
    print(f"\nCharts and CSV written to {args.out_dir}/")
    return total
```

and add `import viz` to the imports.

- [ ] **Step 6: Run the whole suite**

Run: `.venv/bin/pytest -v`
Expected: PASS. Every test in every file green.

- [ ] **Step 7: Run the simulator for real and look at the output**

Run: `.venv/bin/python main.py --games 1000 --turns 200`
Expected: a top-10 table, eight group lines, and four files in `results/`. Open the three PNGs and confirm they are legible — axis labels not clipped, group colours correct, heatmap ring intact.

- [ ] **Step 8: Commit**

```bash
git add viz.py main.py tests/test_viz.py
git commit -m "feat: space, group, and board-heatmap charts wired into the CLI"
```

---

## Self-Review Notes

**Spec coverage** — every section of the design doc maps to a task: board data (2), decks (3, 4), state and 53-slot counter (6), turn algorithm (8, 9), assumptions 1–8 (2 in Task 9, 1 in Task 9, 3 in Task 5, 4 in Task 10, 5 in Task 9, 6 in Task 11, 7 in Task 6, 8 in Task 8), ownership rule (6), determinism (12), all listed tests (2–12), output table/CSV (14), three charts (15), setup (1), deferred items untouched by design.

**Naming consistency** — `resolve(player, pos, depth)`, `send_to_jail(player)`, `mr_monopoly_hop(player)`, `bus_hop(player)`, `take_turn(player)`, `simulate_game(seed, num_players, num_turns)`, `nearest_ahead(pos, targets)` are used identically in every task that references them. The hop methods return a destination or `None` and never move the player in every task that defines or calls them.

**Known ordering dependency** — Task 9 introduces `mr_monopoly_hop` and `bus_hop` as `None`-returning stubs so the turn loop is testable before Tasks 10 and 11 land. Task 9's tests deliberately use only pip speed-die faces, so the stubs are never exercised there.
