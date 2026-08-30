import numpy as np

import analysis
import board
import engine


def test_per_game_matrix_has_one_row_per_game():
    matrix = analysis.per_game_matrix(games=5, turns=20, players=4, seed=42,
                                      workers=1)
    assert matrix.shape == (5, board.NUM_SLOTS)


def test_per_game_matrix_rows_match_simulate_game():
    """Row i must be exactly game i, not a reordering."""
    matrix = analysis.per_game_matrix(games=3, turns=20, players=4, seed=42,
                                      workers=1)
    for i in range(3):
        expected = engine.simulate_game(42 + i, 4, 20)
        assert np.array_equal(matrix[i], expected), i


def test_per_game_matrix_is_worker_count_independent():
    single = analysis.per_game_matrix(4, 20, 4, 42, workers=1)
    parallel = analysis.per_game_matrix(4, 20, 4, 42, workers=2)
    assert np.array_equal(single, parallel)


def fake_matrix():
    """Three games. Slot 24 varies, slot 13 is constant, the rest are zero."""
    matrix = np.zeros((3, board.NUM_SLOTS), dtype=np.int64)
    matrix[:, 24] = [10, 20, 30]
    matrix[:, 13] = [7, 7, 7]
    return matrix


def test_slot_stats_reports_mean_total_and_interval():
    rows = {row["slot"]: row for row in analysis.slot_stats(fake_matrix())}
    vine = rows[24]
    assert vine["name"] == "Vine Street"
    assert vine["total"] == 60
    assert vine["mean"] == 20.0
    # sample sd of (10, 20, 30) is 10, so the standard error is 10/sqrt(3)
    assert round(vine["se"], 6) == round(10 / np.sqrt(3), 6)
    assert vine["ci_low"] < 20.0 < vine["ci_high"]


def test_a_slot_that_never_varies_has_a_zero_width_interval():
    rows = {row["slot"]: row for row in analysis.slot_stats(fake_matrix())}
    just_visiting = rows[13]
    assert just_visiting["se"] == 0.0
    assert just_visiting["ci_low"] == just_visiting["ci_high"] == 7.0


def test_group_per_property_divides_by_the_group_size():
    matrix = np.zeros((2, board.NUM_SLOTS), dtype=np.int64)
    for idx in board.GROUP_MEMBERS["Orange"]:      # 4 properties
        matrix[:, idx] = 100
    for idx in board.GROUP_MEMBERS["Brown"]:       # 3 properties
        matrix[:, idx] = 100
    per_property = analysis.group_per_property(matrix)
    orange = board.GROUP_ORDER.index("Orange")
    brown = board.GROUP_ORDER.index("Brown")
    # Same per-property rate despite different group sizes.
    assert per_property[:, orange].tolist() == [100.0, 100.0]
    assert per_property[:, brown].tolist() == [100.0, 100.0]


def test_group_stats_covers_every_group_in_board_order():
    stats = analysis.group_stats(fake_matrix())
    assert [row["group"] for row in stats] == list(board.GROUP_ORDER)


def test_paired_gap_is_significant_when_one_group_always_leads():
    """Pairing per game is what makes a consistent lead detectable."""
    matrix = np.zeros((30, board.NUM_SLOTS), dtype=np.int64)
    for game in range(30):
        noise = game * 10            # a shared, game-level swing
        for idx in board.GROUP_MEMBERS["Red"]:
            matrix[game, idx] = 200 + noise
        for idx in board.GROUP_MEMBERS["Green"]:
            matrix[game, idx] = 100 + noise
    gap = analysis.paired_gap(matrix, "Red", "Green")
    assert gap["mean_diff"] == 100.0
    assert gap["significant"] is True
    assert gap["ci_low"] > 0


def test_paired_gap_is_not_significant_when_the_groups_are_identical():
    matrix = np.zeros((30, board.NUM_SLOTS), dtype=np.int64)
    for game in range(30):
        for idx in board.GROUP_MEMBERS["Red"] + board.GROUP_MEMBERS["Green"]:
            matrix[game, idx] = 100 + (game % 5)
    gap = analysis.paired_gap(matrix, "Red", "Green")
    assert gap["mean_diff"] == 0.0
    assert gap["significant"] is False
