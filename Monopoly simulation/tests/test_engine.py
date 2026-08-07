import random

import numpy as np
import pytest

import board
import engine
from conftest import ScriptedRNG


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
