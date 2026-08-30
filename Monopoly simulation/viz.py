"""Aggregation, table, CSV, and charts for the landing-frequency simulator."""

import csv
import os

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.colors import LinearSegmentedColormap
from matplotlib.patches import Patch

import board


def slot_rows(total):
    """One dict per counter slot, ordered by slot index."""
    grand_total = int(total.sum())
    rows = []
    for slot in range(board.NUM_SLOTS):
        count = int(total[slot])
        rows.append({
            "slot": slot,
            "name": board.SLOT_NAMES[slot],
            # Slot 52 is not a board space, so it has no colour group.
            "group": board.GROUP_OF.get(slot) if slot < board.NUM_SPACES else None,
            "count": count,
            "pct": round(100.0 * count / grand_total, 4) if grand_total else 0.0,
        })
    return rows


def top_table(total, n=10):
    """A plain-text ranked table of the n most-landed-on slots."""
    ranked = sorted(slot_rows(total), key=lambda row: row["count"], reverse=True)[:n]
    lines = [
        f"{'#':>3}  {'Slot':>4}  {'Name':<24} {'Group':<10} {'Count':>10}  {'%':>6}",
        "-" * 66,
    ]
    for rank, row in enumerate(ranked, start=1):
        lines.append(
            f"{rank:>3}  {row['slot']:>4}  {row['name']:<24} "
            f"{(row['group'] or ''):<10} {row['count']:>10,}  {row['pct']:>6.2f}"
        )
    return "\n".join(lines)


def group_stats(total):
    """Per colour group: raw total AND mean per property.

    Brown and DarkBlue hold 3 properties while every other group holds 4, so
    raw totals alone would bias the "best group" answer toward larger groups.
    """
    stats = []
    for group in board.GROUP_ORDER:
        members = board.GROUP_MEMBERS[group]
        group_total = int(sum(total[idx] for idx in members))
        stats.append({
            "group": group,
            "size": len(members),
            "total": group_total,
            "mean_per_property": round(group_total / len(members), 4),
        })
    return stats


def write_csv(total, path):
    fields = ["slot", "name", "group", "count", "pct"]
    with open(path, "w", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=fields)
        writer.writeheader()
        writer.writerows(slot_rows(total))


# ---------------------------------------------------------------------------
# Charts.
#
# Group colours are semantic -- they must match the physical Monopoly board, so
# they are not drawn from the dataviz palette. Everything else is: the surface,
# the ink, the hairline grid, the non-property grey, and the heatmap's ramp.
# Nine colour classes carry meaning here, above the usual ~7 ceiling; that is
# accepted because the board fixes them, and because every bar is directly
# labelled with its name, so colour is redundant rather than load-bearing.
# Yellow and LightBlue sit below 3:1 against the surface, which is the same
# trade -- the direct labels and landings.csv are the relief.
# ---------------------------------------------------------------------------

GROUP_COLOURS = {
    "Brown": "#8B5A2B", "LightBlue": "#AAE0FA", "Pink": "#D93A96",
    "Orange": "#F7941D", "Red": "#ED1B24", "Yellow": "#FEF200",
    "Green": "#1FB25A", "DarkBlue": "#0072BB",
}

# dataviz palette: chart chrome and ink, light mode.
SURFACE = "#fcfcfb"
PRIMARY_INK = "#0b0b0b"
SECONDARY_INK = "#52514e"
MUTED_INK = "#898781"
GRIDLINE = "#e1e0d9"
BASELINE = "#c3c2b7"
NON_PROPERTY_COLOUR = MUTED_INK      # grey: not part of any colour group

# dataviz sequential ramp: one hue, light -> dark. Steps 100..700 of blue.
SEQUENTIAL_BLUE = LinearSegmentedColormap.from_list("dataviz_blue", [
    "#cde2fb", "#b7d3f6", "#9ec5f4", "#86b6ef", "#6da7ec", "#5598e7",
    "#3987e5", "#2a78d6", "#256abf", "#1c5cab", "#184f95", "#104281",
    "#0d366b",
])

RING = 14           # 14x14 grid; its perimeter is exactly 52 cells
SIDE = RING - 1     # 13 spaces per side


def board_position(idx):
    """Map a board index to (row, col) on the 14x14 ring.

    idx  0-13  bottom row, right to left   (GO -> Jail)
    idx 13-26  left column, bottom to top  (Jail -> Free Parking)
    idx 26-39  top row, left to right      (Free Parking -> Go To Jail)
    idx 39-51  right column, top to bottom (Go To Jail -> back to GO)
    """
    if idx <= SIDE:
        return (SIDE, SIDE - idx)
    if idx <= 2 * SIDE:
        return (SIDE - (idx - SIDE), 0)
    if idx <= 3 * SIDE:
        return (0, idx - 2 * SIDE)
    return (idx - 3 * SIDE, SIDE)


def _style_axes(fig, *axes):
    """Recessive chrome: hairline grid behind the marks, no box, muted ink."""
    fig.patch.set_facecolor(SURFACE)
    for ax in axes:
        ax.set_facecolor(SURFACE)
        ax.set_axisbelow(True)
        ax.yaxis.grid(True, color=GRIDLINE, linewidth=0.8)
        ax.xaxis.grid(False)
        for side in ("top", "right"):
            ax.spines[side].set_visible(False)
        for side in ("left", "bottom"):
            ax.spines[side].set_color(BASELINE)
            ax.spines[side].set_linewidth(0.8)
        ax.tick_params(colors=MUTED_INK, labelcolor=MUTED_INK, length=0)


def chart_by_space(total, path):
    """Every slot, sorted descending, bars coloured by colour group."""
    rows = sorted(slot_rows(total), key=lambda r: r["count"], reverse=True)
    labels = [r["name"] for r in rows]
    counts = [r["count"] for r in rows]
    colours = [GROUP_COLOURS.get(r["group"], NON_PROPERTY_COLOUR) for r in rows]
    fig, ax = plt.subplots(figsize=(16, 8))
    _style_axes(fig, ax)
    # width < 1 leaves a surface gap between adjacent bars rather than a border.
    ax.bar(range(len(rows)), counts, width=0.78, color=colours)
    ax.set_xticks(range(len(rows)))
    ax.set_xticklabels(labels, rotation=90, fontsize=7)
    ax.set_xlim(-1, len(rows))
    ax.set_ylabel("Landings", color=SECONDARY_INK)
    ax.set_title("Landings per space, most to least",
                 color=PRIMARY_INK, fontsize=14, pad=12, loc="left")
    handles = [Patch(facecolor=GROUP_COLOURS[g], label=g)
               for g in board.GROUP_ORDER]
    handles.append(Patch(facecolor=NON_PROPERTY_COLOUR, label="Not a property"))
    legend = ax.legend(handles=handles, ncol=9, frameon=False, fontsize=8,
                       loc="upper right", labelcolor=SECONDARY_INK)
    legend.set_title(None)
    fig.tight_layout()
    fig.savefig(path, dpi=150, facecolor=SURFACE)
    plt.close(fig)


def chart_by_group(total, path):
    """Two panels: raw group totals, and mean per property.

    Both are shown because Brown and DarkBlue hold 3 properties while the
    other six hold 4 -- raw totals alone would answer "best group" wrongly.

    This chart answers "how big"; it deliberately carries no error bars. Over
    thousands of games the intervals are a fraction of a percent of the bar
    height and would render as invisible ticks. chart_group_intervals is the
    chart that answers "is the ranking real".
    """
    stats = group_stats(total)
    groups = [s["group"] for s in stats]
    colours = [GROUP_COLOURS[g] for g in groups]
    fig, (left, right) = plt.subplots(1, 2, figsize=(14, 6))
    _style_axes(fig, left, right)
    left.bar(groups, [s["total"] for s in stats], width=0.7, color=colours)
    left.set_title("Total landings per colour group",
                   color=PRIMARY_INK, fontsize=13, pad=10, loc="left")
    left.set_ylabel("Landings", color=SECONDARY_INK)
    right.bar(groups, [s["mean_per_property"] for s in stats],
              width=0.7, color=colours)
    right.set_title("Mean landings per property",
                    color=PRIMARY_INK, fontsize=13, pad=10, loc="left")
    right.set_ylabel("Landings per property", color=SECONDARY_INK)
    for ax in (left, right):
        ax.tick_params(axis="x", rotation=45)
    fig.tight_layout()
    fig.savefig(path, dpi=150, facecolor=SURFACE)
    plt.close(fig)


def chart_group_intervals(stats, path):
    """Each group's mean landings per property with its 95% interval.

    Takes analysis.group_stats output (per-game means, not run totals) and
    plots dots with whiskers rather than bars, so the y-axis is free to zoom
    to the range the estimates actually occupy. That zoom is the whole point:
    over thousands of games the intervals are far too small to see against a
    zero-based bar, and it is exactly at this magnification that a genuine
    gap becomes visibly distinct from a tie.

    A dot plot may leave zero out; a bar chart may not, because bar LENGTH
    encodes the value. Here position encodes it and length encodes only the
    uncertainty, so the truncated axis is honest.
    """
    ordered = sorted(stats, key=lambda row: row["mean_per_property"])
    labels = [row["group"] for row in ordered]
    means = [row["mean_per_property"] for row in ordered]
    low = [row["mean_per_property"] - row["ci_low"] for row in ordered]
    high = [row["ci_high"] - row["mean_per_property"] for row in ordered]
    positions = range(len(ordered))
    fig, ax = plt.subplots(figsize=(10, 6))
    _style_axes(fig, ax)
    ax.xaxis.grid(True, color=GRIDLINE, linewidth=0.8)
    ax.yaxis.grid(False)
    for position, row in zip(positions, ordered):
        ax.errorbar(
            row["mean_per_property"], position,
            xerr=[[row["mean_per_property"] - row["ci_low"]],
                  [row["ci_high"] - row["mean_per_property"]]],
            fmt="o", markersize=9, capsize=5,
            color=GROUP_COLOURS[row["group"]],
            ecolor=SECONDARY_INK, elinewidth=1.4,
            # A surface ring keeps the pale groups readable on the surface.
            markeredgecolor=SURFACE, markeredgewidth=1.5,
        )
    ax.set_yticks(list(positions))
    ax.set_yticklabels(labels)
    ax.set_xlabel("Mean landings per property, per game", color=SECONDARY_INK)
    ax.set_title("Which colour group really wins\n"
                 "Dots are the estimate; bars are the 95% interval",
                 color=PRIMARY_INK, fontsize=14, pad=12, loc="left")
    fig.tight_layout()
    fig.savefig(path, dpi=150, facecolor=SURFACE)
    plt.close(fig)


def chart_group_gaps(ranked, path):
    """Each rung of the group ranking, with the interval on the gap itself.

    Takes analysis.rank_with_gaps output. Plotting the gap rather than the two
    estimates is what makes a tie visible: an interval that crosses the zero
    line is a rung the data cannot separate, however confidently the ranking
    above it is ordered. On the estimates chart those same intervals are
    smaller than the marker.
    """
    rungs = [row for row in ranked if row["gap_to_next"] is not None]
    labels = [f"{row['group']} → {row['gap_to_next']['group_b']}"
              for row in rungs]
    gaps = [row["gap_to_next"] for row in rungs]
    positions = list(range(len(rungs)))[::-1]
    fig, ax = plt.subplots(figsize=(10, 6))
    _style_axes(fig, ax)
    ax.xaxis.grid(True, color=GRIDLINE, linewidth=0.8)
    ax.yaxis.grid(False)
    # Zero is the decision line, so it gets weight the gridlines do not.
    ax.axvline(0, color=BASELINE, linewidth=1.4)
    for position, row, gap in zip(positions, rungs, gaps):
        settled = gap["significant"]
        ax.errorbar(
            gap["mean_diff"], position,
            xerr=[[gap["mean_diff"] - gap["ci_low"]],
                  [gap["ci_high"] - gap["mean_diff"]]],
            fmt="o", markersize=7, capsize=5,
            color=GROUP_COLOURS[row["group"]] if settled else MUTED_INK,
            ecolor=SECONDARY_INK if settled else MUTED_INK, elinewidth=1.4,
            markeredgecolor=SURFACE, markeredgewidth=1.2,
        )
        if not settled:
            # Never colour-alone: the tie is labelled in words too.
            ax.annotate("crosses zero — a tie",
                        (gap["ci_high"], position), textcoords="offset points",
                        xytext=(10, 0), va="center", fontsize=9,
                        color=SECONDARY_INK)
    ax.set_yticks(positions)
    ax.set_yticklabels(labels)
    ax.set_xlabel("Lead over the next group, landings per property per game",
                  color=SECONDARY_INK)
    ax.set_title("Is each rung of the ranking real?\n"
                 "Paired per game; 95% interval on the gap",
                 color=PRIMARY_INK, fontsize=14, pad=12, loc="left")
    fig.tight_layout()
    fig.savefig(path, dpi=150, facecolor=SURFACE)
    plt.close(fig)


def chart_board_heatmap(total, path):
    """The 52 spaces in their physical ring, shaded by landing density.

    Slot 52 (In Jail) is not a board space, so it is reported in the subtitle
    rather than shaded onto the Jail corner.
    """
    grid = np.full((RING, RING), np.nan)
    for idx in range(board.NUM_SPACES):
        row, col = board_position(idx)
        grid[row][col] = total[idx]
    # The hollow middle of the ring is masked; paint it as plain surface.
    ramp = SEQUENTIAL_BLUE.with_extremes(bad=SURFACE)
    fig, ax = plt.subplots(figsize=(10, 10))
    fig.patch.set_facecolor(SURFACE)
    ax.set_facecolor(SURFACE)
    image = ax.imshow(np.ma.masked_invalid(grid), cmap=ramp)
    # imshow normalises min..max, so the ink flip has to use the same scale --
    # a cell's darkness is its position in that range, not its raw value.
    floor = int(total[:board.NUM_SPACES].min())
    ceiling = int(total[:board.NUM_SPACES].max())
    span = max(ceiling - floor, 1)
    for idx in range(board.NUM_SPACES):
        row, col = board_position(idx)
        # Flip the label ink on dark cells so it stays legible at both ends.
        # 0.60 is where the ramp passes #2a78d6, ~4.4:1 against either ink.
        shade = SURFACE if (int(total[idx]) - floor) / span > 0.60 else PRIMARY_INK
        ax.text(col, row, str(idx), ha="center", va="center",
                fontsize=7, color=shade)
    ax.set_xticks([])
    ax.set_yticks([])
    for spine in ax.spines.values():
        spine.set_visible(False)
    ax.set_title("Landing density by board position\n"
                 f"(In Jail, counted separately: {int(total[52]):,})",
                 color=PRIMARY_INK, fontsize=14, pad=14)
    bar = fig.colorbar(image, ax=ax, shrink=0.7, label="Landings")
    bar.outline.set_visible(False)
    bar.ax.tick_params(colors=MUTED_INK, labelcolor=MUTED_INK, length=0)
    bar.set_label("Landings", color=SECONDARY_INK)
    fig.tight_layout()
    fig.savefig(path, dpi=150, facecolor=SURFACE)
    plt.close(fig)


def render_all(total, out_dir):
    os.makedirs(out_dir, exist_ok=True)
    write_csv(total, os.path.join(out_dir, "landings.csv"))
    chart_by_space(total, os.path.join(out_dir, "landings_by_space.png"))
    chart_by_group(total, os.path.join(out_dir, "landings_by_group.png"))
    chart_board_heatmap(total, os.path.join(out_dir, "board_heatmap.png"))
