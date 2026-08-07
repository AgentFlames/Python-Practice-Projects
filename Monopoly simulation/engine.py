"""Movement-only simulation of Monopoly: The Mega Edition.

Rule assumptions are numbered to match the Assumptions section of
docs/superpowers/specs/2026-08-07-monopoly-landing-frequency-design.md
"""

import random
from collections import deque

import numpy as np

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
