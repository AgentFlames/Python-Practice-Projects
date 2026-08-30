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


def test_chart_group_intervals_writes_a_png(tmp_path):
    import analysis
    matrix = analysis.per_game_matrix(games=3, turns=20, players=4, seed=1,
                                      workers=1)
    path = tmp_path / "group_ci.png"
    viz.chart_group_intervals(analysis.group_stats(matrix), path)
    assert path.exists()
    assert path.stat().st_size > 5000


def test_chart_group_gaps_writes_a_png(tmp_path):
    import analysis
    matrix = analysis.per_game_matrix(games=5, turns=20, players=4, seed=1,
                                      workers=1)
    path = tmp_path / "group_gaps.png"
    viz.chart_group_gaps(analysis.rank_with_gaps(matrix), path)
    assert path.exists()
    assert path.stat().st_size > 5000


def test_render_all_creates_the_directory_and_all_four_outputs(tmp_path):
    out = tmp_path / "results"
    viz.render_all(fake_total(), out)
    for name in ("landings.csv", "landings_by_space.png",
                 "landings_by_group.png", "board_heatmap.png"):
        assert (out / name).exists(), name
