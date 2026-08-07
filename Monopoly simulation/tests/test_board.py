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
