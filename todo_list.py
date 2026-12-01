"""Command-line To-Do List application using OOP and CSV persistence.

Run with: python todo_list.py
The application creates tasks.csv in the same directory automatically.
"""

from __future__ import annotations

import csv
from dataclasses import asdict, dataclass
from pathlib import Path


PRIORITIES = {
    "1": "High",
    "2": "Medium",
    "3": "Low",
}


@dataclass
class Task:
    """Represents a single task."""

    task_id: int
    name: str
    description: str
    priority: str


class ToDoList:
    """Stores tasks and handles CSV file persistence."""

    CSV_FIELDS = ["task_id", "name", "description", "priority"]

    def __init__(self, filename: str = "tasks.csv") -> None:
        self.filename = Path(filename)
        self.tasks: list[Task] = []
        self.load_from_csv()

    def add_task(self, name: str, description: str, priority: str) -> Task:
        """Add a task, save the list, and return the new task."""
        name = name.strip()
        if not name:
            raise ValueError("Task name cannot be empty.")
        if priority not in {"High", "Medium", "Low"}:
            raise ValueError("Priority must be High, Medium, or Low.")

        next_id = max((task.task_id for task in self.tasks), default=0) + 1
        task = Task(next_id, name, description.strip(), priority)
        self.tasks.append(task)
        self.save_to_csv()
        return task

    def remove_task(self, task_id: int) -> bool:
        """Remove a task by its ID. Return True if it was found."""
        for task in self.tasks:
            if task.task_id == task_id:
                self.tasks.remove(task)
                self.save_to_csv()
                return True
        return False

    def show_tasks(self) -> None:
        """Print all tasks in a readable format."""
        if not self.tasks:
            print("\nNo tasks found.\n")
            return

        print("\n" + "=" * 58)
        print("YOUR TO-DO LIST")
        print("=" * 58)
        for task in self.tasks:
            print(f"\nID:          {task.task_id}")
            print(f"Name:        {task.name}")
            print(f"Description: {task.description or '-'}")
            print(f"Priority:    {task.priority}")
            print("-" * 58)
        print()

    def save_to_csv(self) -> None:
        """Save every task to the CSV file."""
        self.filename.parent.mkdir(parents=True, exist_ok=True)
        with self.filename.open("w", newline="", encoding="utf-8") as csv_file:
            writer = csv.DictWriter(csv_file, fieldnames=self.CSV_FIELDS)
            writer.writeheader()
            for task in self.tasks:
                writer.writerow(asdict(task))

    def load_from_csv(self) -> None:
        """Load tasks from CSV. A missing file starts with an empty list."""
        if not self.filename.exists():
            self.tasks = []
            return

        loaded_tasks: list[Task] = []
        try:
            with self.filename.open("r", newline="", encoding="utf-8") as csv_file:
                reader = csv.DictReader(csv_file)
                for row in reader:
                    try:
                        task_id = int(row["task_id"])
                        name = (row.get("name") or "").strip()
                        description = (row.get("description") or "").strip()
                        priority = (row.get("priority") or "Medium").strip().title()
                        if task_id > 0 and name and priority in {"High", "Medium", "Low"}:
                            loaded_tasks.append(
                                Task(task_id, name, description, priority)
                            )
                    except (KeyError, TypeError, ValueError):
                        # Ignore malformed rows instead of stopping the app.
                        continue
        except (OSError, csv.Error) as error:
            print(f"Could not load tasks from {self.filename}: {error}")
            self.tasks = []
            return

        self.tasks = loaded_tasks


def choose_priority() -> str:
    """Ask the user to choose a valid task priority."""
    print("\nChoose priority:")
    print("1. High")
    print("2. Medium")
    print("3. Low")

    while True:
        choice = input("Priority (1-3): ").strip()
        if choice in PRIORITIES:
            return PRIORITIES[choice]
        print("Invalid choice. Please enter 1, 2, or 3.")


def print_menu() -> None:
    print("\n========== TO-DO LIST ==========")
    print("1. Add a task")
    print("2. Remove a task")
    print("3. View all tasks")
    print("4. Save tasks")
    print("5. Exit")
    print("================================")


def main() -> None:
    todo = ToDoList()
    print(f"Loaded {len(todo.tasks)} task(s) from {todo.filename}.")

    while True:
        print_menu()
        choice = input("Choose an option (1-5): ").strip()

        if choice == "1":
            name = input("Task name: ").strip()
            description = input("Description: ").strip()
            priority = choose_priority()
            try:
                task = todo.add_task(name, description, priority)
                print(f"Task #{task.task_id} added and saved successfully.")
            except ValueError as error:
                print(error)

        elif choice == "2":
            if not todo.tasks:
                print("There are no tasks to remove.")
                continue
            todo.show_tasks()
            try:
                task_id = int(input("Enter the ID of the task to remove: ").strip())
                if todo.remove_task(task_id):
                    print("Task removed successfully.")
                else:
                    print("No task was found with that ID.")
            except ValueError:
                print("Please enter a valid numeric ID.")

        elif choice == "3":
            todo.show_tasks()

        elif choice == "4":
            try:
                todo.save_to_csv()
                print(f"Tasks saved to {todo.filename}.")
            except OSError as error:
                print(f"Could not save tasks: {error}")

        elif choice == "5":
            try:
                todo.save_to_csv()
                print("Tasks saved. Goodbye!")
            except OSError as error:
                print(f"Could not save tasks: {error}")
            break

        else:
            print("Invalid option. Please choose a number from 1 to 5.")


if __name__ == "__main__":
    main()
