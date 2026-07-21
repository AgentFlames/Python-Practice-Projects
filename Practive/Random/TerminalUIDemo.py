"""
Terminal UI Demo — rich + questionary
Run with: python3 terminal_ui_demo.py
"""

from rich.console import Console
from rich.table import Table
from rich.panel import Panel
import questionary

console = Console()

# Sample data (like what you'd pull from your School Management System JSON)
students = [
    {"name": "Aarav", "subject": "Math", "grade": "A"},
    {"name": "Priya", "subject": "Science", "grade": "B+"},
    {"name": "Yuvraj", "subject": "History", "grade": "A-"},
]


def show_table():
    table = Table(title="Student Records")
    table.add_column("Name", style="cyan")
    table.add_column("Subject", style="magenta")
    table.add_column("Grade", style="green")

    for s in students:
        table.add_row(s["name"], s["subject"], s["grade"])

    console.print(table)


def main_menu():
    console.print(Panel.fit("[bold cyan]School Management System[/bold cyan]", border_style="cyan"))

    while True:
        choice = questionary.select(
            "What would you like to do?",
            choices=["View students", "Add a student", "Exit"]
        ).ask()

        if choice == "View students":
            show_table()

        elif choice == "Add a student":
            name = questionary.text("Student name:").ask()
            subject = questionary.text("Subject:").ask()
            grade = questionary.text("Grade:").ask()
            students.append({"name": name, "subject": subject, "grade": grade})
            console.print(f"[green]Added {name}![/green]")

        elif choice == "Exit":
            console.print("[yellow]Goodbye![/yellow]")
            break


if __name__ == "__main__":
    main_menu()