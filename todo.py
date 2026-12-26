
import json
import os
from datetime import datetime

FILE_NAME = "tasks.json"


def load_tasks():
    """Load tasks from JSON file. Start empty if file is missing or damaged."""
    if not os.path.exists(FILE_NAME):
        return []

    try:
        with open(FILE_NAME, "r") as file:
            tasks = json.load(file)

        if not isinstance(tasks, list):
            raise ValueError("Invalid task data")

        for task in tasks:
            if not isinstance(task, dict):
                raise ValueError("Invalid task entry")
            if not all(key in task for key in ("id", "title", "due_date", "done")):
                raise ValueError("Missing task fields")
            if not isinstance(task["id"], int) or isinstance(task["id"], bool):
                raise ValueError("Invalid task ID")
            if not isinstance(task["title"], str) or not task["title"].strip():
                raise ValueError("Invalid task title")
            if not isinstance(task["done"], bool):
                raise ValueError("Invalid done status")
            if task["due_date"] is not None:
                datetime.strptime(task["due_date"], "%Y-%m-%d")

        return tasks

    except (json.JSONDecodeError, ValueError, TypeError, KeyError, OSError):
        print("Warning: Tasks file is missing or damaged. Starting with an empty list.")
        return []


def save_tasks(tasks):
    """Save all tasks to the JSON file."""
    with open(FILE_NAME, "w") as file:
        json.dump(tasks, file, indent=4)


def add_task(tasks):
    """Add a new task with an optional due date."""
    title = input("Enter task title: ").strip()

    if not title:
        print("Task title cannot be empty.")
        return

    due_date = input("Enter due date (YYYY-MM-DD) or press Enter to skip: ").strip()

    if due_date:
        try:
            datetime.strptime(due_date, "%Y-%m-%d")
        except ValueError:
            print("Invalid date! Use YYYY-MM-DD.")
            return
    else:
        due_date = None

    new_id = max((task["id"] for task in tasks), default=0) + 1

    task = {
        "id": new_id,
        "title": title,
        "due_date": due_date,
        "done": False
    }

    tasks.append(task)
    save_tasks(tasks)

    print(f"Task added successfully! ID: {new_id}")


def list_tasks(tasks):
    """Display tasks sorted by pending status and due date."""
    if not tasks:
        print("No tasks found.")
        return

    sorted_tasks = sorted(
        tasks,
        key=lambda task: (
            task["done"],
            task["due_date"] is None,
            task["due_date"] or ""
        )
    )

    print("\n========== YOUR TASKS ==========")

    for task in sorted_tasks:
        status = "Done" if task["done"] else "Pending"
        date = task["due_date"] or "No due date"

        print(
            f"ID: {task['id']} | "
            f"Title: {task['title']} | "
            f"Due: {date} | "
            f"Status: {status}"
        )

    print("================================")


def mark_done(tasks, task_id):
    """Mark a task as completed using its ID."""
    for task in tasks:
        if task["id"] == task_id:
            if task["done"]:
                print("This task is already completed.")
            else:
                task["done"] = True
                save_tasks(tasks)
                print("Task marked as completed!")
            return

    print(f"Task with ID {task_id} does not exist.")


def delete_task(tasks, task_id):
    """Delete a task using its ID."""
    for task in tasks:
        if task["id"] == task_id:
            tasks.remove(task)
            save_tasks(tasks)
            print("Task deleted successfully!")
            return

    print(f"Task with ID {task_id} does not exist.")


def main():
    """Run the interactive To-Do Manager."""
    tasks = load_tasks()

    print("\n===== TO-DO MANAGER =====")
    print("Commands: add, list, done <id>, delete <id>, quit")

    while True:
        try:
            command = input("\nEnter command: ").strip().lower().split()

            if not command:
                continue

            action = command[0]

            if action == "add" and len(command) == 1:
                add_task(tasks)

            elif action == "list" and len(command) == 1:
                list_tasks(tasks)

            elif action == "done" and len(command) == 2:
                try:
                    task_id = int(command[1])
                    mark_done(tasks, task_id)
                except ValueError:
                    print("Please enter a valid task ID.")

            elif action == "delete" and len(command) == 2:
                try:
                    task_id = int(command[1])
                    delete_task(tasks, task_id)
                except ValueError:
                    print("Please enter a valid task ID.")

            elif action == "quit" and len(command) == 1:
                print("Tasks saved. Goodbye!")
                break

            else:
                print("Invalid command. Try: add, list, done <id>, delete <id>, quit")

        except (EOFError, KeyboardInterrupt):
            print("\nGoodbye!")
            break


if __name__ == "__main__":
    main()
