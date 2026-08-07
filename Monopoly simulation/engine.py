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
