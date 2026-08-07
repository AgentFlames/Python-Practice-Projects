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
