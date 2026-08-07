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
