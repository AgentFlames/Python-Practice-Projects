"""Per-game statistics for the landing-frequency simulator.

`main.py` sums the per-game count vectors and throws the individual games
away, which gives a point estimate and no sense of how much of the gap
between two spaces is real. This module keeps the individual games instead,
so every figure can carry a standard error and a confidence interval.

Every game is independent -- its own seed, its own RNG, its own decks -- so
the games are a genuine random sample and the usual normal-approximation
interval applies.
"""

import os
from multiprocessing import Pool

import numpy as np

import board
from engine import simulate_game

# Normal approximation. Valid here because a run is thousands of independent
# games, far into the regime where the t distribution and the normal agree.
Z_95 = 1.959963984540054


def per_game_matrix(games, turns, players, seed, workers=0):
    """Simulate `games` games and return their counts as a (games, 53) array.

    Row i is game i, seeded `seed + i` -- the same seeding main.py uses, so
    this reproduces a main.py run exactly rather than resampling it.
    """
    jobs = [(seed + i, players, turns) for i in range(games)]
    if workers == 1:
        results = [simulate_game(*job) for job in jobs]
    else:
        processes = workers if workers > 0 else (os.cpu_count() or 1)
        with Pool(processes) as pool:
            results = pool.starmap(simulate_game, jobs)
    return np.array(results, dtype=np.int64)


def _interval(samples):
    """Mean, standard error, and 95% interval for one column of games."""
    n = len(samples)
    mean = float(samples.mean())
    # ddof=1: these games are a sample, not the whole population.
    se = float(samples.std(ddof=1) / np.sqrt(n)) if n > 1 else 0.0
    margin = Z_95 * se
    return mean, se, mean - margin, mean + margin


def slot_stats(matrix):
    """Per counter slot: total, per-game mean, standard error, 95% interval."""
    grand_total = int(matrix.sum())
    rows = []
    for slot in range(board.NUM_SLOTS):
        mean, se, low, high = _interval(matrix[:, slot])
        total = int(matrix[:, slot].sum())
        rows.append({
            "slot": slot,
            "name": board.SLOT_NAMES[slot],
            "group": board.GROUP_OF.get(slot) if slot < board.NUM_SPACES else None,
            "total": total,
            "mean": mean,
            "se": se,
            "ci_low": low,
            "ci_high": high,
            "pct": 100.0 * total / grand_total if grand_total else 0.0,
        })
    return rows


def group_per_property(matrix):
    """Reduce a (games, 53) matrix to (games, 8) mean-landings-per-property.

    Dividing by group size is what makes Brown and DarkBlue (3 properties)
    comparable with the six 4-property groups.
    """
    columns = []
    for group in board.GROUP_ORDER:
        members = list(board.GROUP_MEMBERS[group])
        columns.append(matrix[:, members].sum(axis=1) / len(members))
    return np.column_stack(columns)


def group_stats(matrix):
    """Per colour group: per-game mean per property, with a 95% interval."""
    per_property = group_per_property(matrix)
    stats = []
    for position, group in enumerate(board.GROUP_ORDER):
        mean, se, low, high = _interval(per_property[:, position])
        members = board.GROUP_MEMBERS[group]
        stats.append({
            "group": group,
            "size": len(members),
            "total": int(matrix[:, list(members)].sum()),
            "mean_per_property": mean,
            "se": se,
            "ci_low": low,
            "ci_high": high,
        })
    return stats


def paired_gap(matrix, group_a, group_b):
    """Is group_a's lead over group_b real, or is it sampling noise?

    Paired on the game, not compared as two independent samples: both groups
    are measured inside the same game, so a game that happens to run hot
    lifts both. Differencing within the game cancels that shared swing and
    leaves only the gap, which is a much tighter test of the same question.
    """
    per_property = group_per_property(matrix)
    index_a = board.GROUP_ORDER.index(group_a)
    index_b = board.GROUP_ORDER.index(group_b)
    differences = per_property[:, index_a] - per_property[:, index_b]
    mean, se, low, high = _interval(differences)
    return {
        "group_a": group_a,
        "group_b": group_b,
        "mean_diff": mean,
        "se": se,
        "ci_low": low,
        "ci_high": high,
        # An interval clear of zero means the direction of the gap is settled.
        "significant": bool(low > 0 or high < 0),
    }


def rank_with_gaps(matrix):
    """Groups best to worst, each with the paired test against the next one.

    Answers "is this ranking real?" rung by rung: a rung whose interval
    straddles zero is a tie the data cannot separate.
    """
    ordered = sorted(group_stats(matrix),
                     key=lambda row: row["mean_per_property"], reverse=True)
    for position, row in enumerate(ordered[:-1]):
        row["gap_to_next"] = paired_gap(
            matrix, row["group"], ordered[position + 1]["group"]
        )
    ordered[-1]["gap_to_next"] = None
    return ordered
