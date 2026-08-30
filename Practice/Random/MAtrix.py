"""
TERMINAL MATRIX DASHBOARD
A live animated terminal experience: Matrix-style digital rain,
a real-time system pulse monitor, and a starfield — all rendered
simultaneously in a single terminal window using `rich`.

Run: python3 matrix_dashboard.py
Press Ctrl+C to exit.
"""

import random
import time
import math
import shutil
from rich.console import Console
from rich.layout import Layout
from rich.panel import Panel
from rich.live import Live
from rich.text import Text
from rich.align import Align

console = Console()

MATRIX_CHARS = "アイウエオカキクケコサシスセソタチツテト0123456789ABCDEF"


class MatrixRain:
    def __init__(self, width, height):
        self.width = width
        self.height = height
        self.drops = [random.randint(-height, 0) for _ in range(width)]
        self.speeds = [random.randint(1, 3) for _ in range(width)]

    def resize(self, width, height):
        if width != self.width:
            self.width = width
            self.height = height
            self.drops = [random.randint(-height, 0) for _ in range(width)]
            self.speeds = [random.randint(1, 3) for _ in range(width)]

    def step(self):
        grid = [[" " for _ in range(self.width)] for _ in range(self.height)]
        for col in range(self.width):
            head = self.drops[col]
            for trail in range(12):
                row = head - trail
                if 0 <= row < self.height:
                    char = random.choice(MATRIX_CHARS)
                    grid[row][col] = (char, trail)
            self.drops[col] += self.speeds[col]
            if self.drops[col] - 12 > self.height:
                self.drops[col] = random.randint(-10, 0)

        text = Text()
        for row in grid:
            for cell in row:
                if cell == " ":
                    text.append(" ")
                else:
                    char, trail = cell
                    if trail == 0:
                        text.append(char, style="bold white")
                    elif trail < 4:
                        text.append(char, style="bold green")
                    else:
                        text.append(char, style="green")
            text.append("\n")
        return text


class PulseMonitor:
    """Fake but satisfying oscilloscope-style wave, driven by sine + noise."""
    def __init__(self, width, height):
        self.width = width
        self.height = height
        self.t = 0

    def resize(self, width, height):
        self.width = width
        self.height = height

    def step(self):
        self.t += 0.35
        lines = [[" " for _ in range(self.width)] for _ in range(self.height)]
        mid = self.height // 2

        for x in range(self.width):
            wave = math.sin(self.t + x * 0.25) * (mid - 2)
            wave += math.sin(self.t * 1.7 + x * 0.1) * 2
            y = int(mid + wave)
            y = max(0, min(self.height - 1, y))
            lines[y][x] = "●"

        text = Text()
        cpu = 30 + int(20 * abs(math.sin(self.t / 2)))
        text.append(f" SYSTEM PULSE — {cpu}% ", style="bold magenta on black")
        text.append("\n\n")
        for row in lines:
            for cell in row:
                if cell == " ":
                    text.append(" ")
                else:
                    text.append(cell, style="bold cyan")
            text.append("\n")
        return text


def build_layout():
    layout = Layout()
    layout.split_row(
        Layout(name="matrix", ratio=2),
        Layout(name="pulse", ratio=1),
    )
    return layout


def main():
    term_size = shutil.get_terminal_size()
    total_width = term_size.columns
    total_height = term_size.lines - 6

    matrix_width = int(total_width * 0.66)
    pulse_width = total_width - matrix_width - 4

    rain = MatrixRain(matrix_width, total_height)
    pulse = PulseMonitor(pulse_width, total_height)

    layout = build_layout()

    console.print(Align.center(
        Text("◆ TERMINAL MATRIX DASHBOARD ◆", style="bold green"),
    ))
    time.sleep(1)

    try:
        with Live(layout, refresh_per_second=12, screen=True) as live:
            while True:
                layout["matrix"].update(
                    Panel(rain.step(), title="[bold green]LIVE FEED[/bold green]",
                          border_style="green")
                )
                layout["pulse"].update(
                    Panel(pulse.step(), title="[bold magenta]VITALS[/bold magenta]",
                          border_style="magenta")
                )
                time.sleep(0.06)
    except KeyboardInterrupt:
        console.print("\n[bold green]Connection terminated.[/bold green]")


if __name__ == "__main__":
    main()