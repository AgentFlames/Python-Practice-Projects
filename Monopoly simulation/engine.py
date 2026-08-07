"""Movement-only simulation of Monopoly: The Mega Edition.

Rule assumptions are numbered to match the Assumptions section of
docs/superpowers/specs/2026-08-07-monopoly-landing-frequency-design.md
"""

from collections import deque

import board
from board import NUM_SPACES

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
