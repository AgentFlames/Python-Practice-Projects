import numpy as np

import main


def test_defaults():
    args = main.parse_args([])
    assert args.games == 100
    assert args.turns == 200
    assert args.players == 4
    assert args.seed == 42
    assert args.out_dir == "results"


def test_overrides():
    args = main.parse_args(["--games", "5", "--turns", "10", "--workers", "1"])
    assert args.games == 5
    assert args.turns == 10
    assert args.workers == 1


def test_run_totals_match_the_sum_of_individual_games():
    import engine
    expected = sum(
        engine.simulate_game(42 + i, 4, 20) for i in range(3)
    )
    actual = main.run(games=3, turns=20, players=4, seed=42, workers=1)
    assert np.array_equal(actual, expected)


def test_worker_count_does_not_change_the_result():
    single = main.run(games=4, turns=20, players=4, seed=42, workers=1)
    parallel = main.run(games=4, turns=20, players=4, seed=42, workers=2)
    assert np.array_equal(single, parallel)
