"""Aggregation, table, CSV, and charts for the landing-frequency simulator."""

import csv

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
