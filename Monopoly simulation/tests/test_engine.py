import random

import pytest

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
