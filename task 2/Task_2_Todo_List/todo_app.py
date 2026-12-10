"""Smart To-Do List Manager: a lightweight desktop task manager."""

import json
import os
import tempfile
import tkinter as tk
from dataclasses import asdict, dataclass
from datetime import datetime
from tkinter import messagebox, ttk
from typing import List, Optional
from uuid import uuid4


APP_TITLE = "SMART TO-DO LIST MANAGER"
DATA_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "tasks.json")


@dataclass
class Task:
    task_id: str
    title: str
    completed: bool = False
    created_at: str = ""


class TaskStore:
    """Loads and saves tasks in a JSON file."""

    def __init__(self, path: str = DATA_FILE):
        self.path = path
        self.tasks: List[Task] = []
        self.load_warning: Optional[str] = None
        self.load()

    def load(self) -> None:
        if not os.path.exists(self.path):
            self._write_tasks()
            return

        try:
            with open(self.path, "r", encoding="utf-8") as task_file:
                data = json.load(task_file)
            if not isinstance(data, list):
                raise ValueError("The task data must be a JSON list.")

            loaded_tasks = []
            for item in data:
                if isinstance(item, str):
                    loaded_tasks.append(Task(str(uuid4()), item, False, ""))
                    continue
                if not isinstance(item, dict):
                    raise ValueError("A task entry has an invalid format.")
                title = item.get("title")
                if not isinstance(title, str):
                    raise ValueError("A task is missing its text.")
                loaded_tasks.append(
                    Task(
                        task_id=str(item.get("task_id") or uuid4()),
                        title=title,
                        completed=bool(item.get("completed", False)),
                        created_at=str(item.get("created_at", "")),
                    )
                )
            self.tasks = loaded_tasks
        except (json.JSONDecodeError, UnicodeDecodeError, ValueError) as error:
            self.tasks = []
            self.load_warning = (
                "The task file could not be read, so the app started with an "
                "empty list. The original file has been left unchanged.\n\n"
                + str(error)
            )
        except OSError as error:
            self.tasks = []
            self.load_warning = (
                "The task file could not be opened. The app started with an "
                "empty list, but saving may fail.\n\n" + str(error)
            )

    def add_task(self, title: str) -> Task:
        clean_title = title.strip()
        if not clean_title:
            raise ValueError("Task text cannot be empty.")
        task = Task(
            task_id=str(uuid4()),
            title=clean_title,
            created_at=datetime.now().isoformat(timespec="seconds"),
        )
        self.tasks.append(task)
        try:
            self.save()
        except OSError:
            self.tasks.pop()
            raise
        return task

    def set_completed(self, task_id: str, completed: bool) -> None:
        task = self.get_task(task_id)
        if task is None:
            raise ValueError("The selected task no longer exists.")
        previous_status = task.completed
        task.completed = completed
        try:
            self.save()
        except OSError:
            task.completed = previous_status
            raise

    def delete_task(self, task_id: str) -> None:
        task = self.get_task(task_id)
        if task is None:
            raise ValueError("The selected task no longer exists.")
        index = self.tasks.index(task)
        self.tasks.remove(task)
        try:
            self.save()
        except OSError:
            self.tasks.insert(index, task)
            raise

    def clear_completed(self) -> int:
        remaining = [task for task in self.tasks if not task.completed]
        removed_count = len(self.tasks) - len(remaining)
        if removed_count:
            previous_tasks = self.tasks
            self.tasks = remaining
            try:
                self.save()
            except OSError:
                self.tasks = previous_tasks
                raise
        return removed_count

    def get_task(self, task_id: str) -> Optional[Task]:
        return next((task for task in self.tasks if task.task_id == task_id), None)

    def save(self) -> None:
        directory = os.path.dirname(os.path.abspath(self.path))
        temporary_path = None
        try:
            with tempfile.NamedTemporaryFile(
                mode="w",
                encoding="utf-8",
                dir=directory,
                prefix=".tasks-",
                suffix=".tmp",
                delete=False,
            ) as task_file:
                temporary_path = task_file.name
                json.dump(
                    [asdict(task) for task in self.tasks],
                    task_file,
                    ensure_ascii=False,
                    indent=2,
                )
                task_file.write("\n")
            os.replace(temporary_path, self.path)
            temporary_path = None
        finally:
            if temporary_path and os.path.exists(temporary_path):
                os.remove(temporary_path)

    def _write_tasks(self) -> None:
        self.save()


class TodoApp:
    """Tkinter user interface for the task manager."""

    def __init__(self, root: tk.Tk, store: Optional[TaskStore] = None):
        self.root = root
        self.store = store or TaskStore()
        self.selected_task_id: Optional[str] = None
        self._configure_window()
        self._configure_styles()
        self._build_interface()
        self.refresh_tasks()
        if self.store.load_warning:
            self.root.after(
                150,
                lambda: messagebox.showwarning(
                    "Task file warning", self.store.load_warning, parent=self.root
                ),
            )

    def _configure_window(self) -> None:
        self.root.title(APP_TITLE)
        self.root.geometry("1020x740")
        self.root.minsize(800, 620)
        self.root.configure(bg="#f3f6fb")
        self.root.columnconfigure(0, weight=1)
        self.root.rowconfigure(0, weight=1)

    def _configure_styles(self) -> None:
        style = ttk.Style(self.root)
        style.theme_use("clam")
        style.configure("App.TFrame", background="#f3f6fb")
        style.configure("Card.TFrame", background="#ffffff")
        style.configure(
            "Title.TLabel",
            background="#172554",
            foreground="#ffffff",
            font=("Segoe UI", 22, "bold"),
        )
        style.configure(
            "Subtitle.TLabel",
            background="#172554",
            foreground="#cbd5e1",
            font=("Segoe UI", 10),
        )
        style.configure(
            "Section.TLabel",
            background="#ffffff",
            foreground="#172554",
            font=("Segoe UI", 12, "bold"),
        )
        style.configure(
            "StatValue.TLabel",
            background="#ffffff",
            foreground="#172554",
            font=("Segoe UI", 20, "bold"),
        )
        style.configure(
            "StatCaption.TLabel",
            background="#ffffff",
            foreground="#64748b",
            font=("Segoe UI", 9),
        )
        style.configure(
            "Add.TButton",
            background="#2563eb",
            foreground="#ffffff",
            font=("Segoe UI", 10, "bold"),
            padding=(18, 10),
        )
        style.map("Add.TButton", background=[("active", "#1d4ed8")])
        style.configure(
            "Action.TButton",
            background="#e8eef8",
            foreground="#1e293b",
            font=("Segoe UI", 9, "bold"),
            padding=(12, 9),
        )
        style.map("Action.TButton", background=[("active", "#dbeafe")])
        style.configure(
            "Danger.TButton",
            background="#fff1f2",
            foreground="#be123c",
            font=("Segoe UI", 9, "bold"),
            padding=(12, 9),
        )
        style.map("Danger.TButton", background=[("active", "#ffe4e6")])
        style.configure(
            "Treeview",
            background="#ffffff",
            fieldbackground="#ffffff",
            foreground="#1e293b",
            rowheight=38,
            font=("Segoe UI", 10),
            borderwidth=0,
        )
        style.configure(
            "Treeview.Heading",
            background="#f1f5f9",
            foreground="#475569",
            font=("Segoe UI", 9, "bold"),
            padding=(8, 10),
            relief="flat",
        )
        style.map(
            "Treeview",
            background=[("selected", "#dbeafe")],
            foreground=[("selected", "#172554")],
        )

    def _build_interface(self) -> None:
        page = ttk.Frame(self.root, style="App.TFrame", padding=(28, 22))
        page.grid(row=0, column=0, sticky="nsew")
        page.columnconfigure(0, weight=1)
        page.rowconfigure(3, weight=1)

        header = ttk.Frame(page, style="Card.TFrame", padding=(24, 21))
        header.grid(row=0, column=0, sticky="ew", pady=(0, 18))
        header.configure(style="Card.TFrame")
        header_content = tk.Frame(header, bg="#172554")
        header_content.pack(fill="x")
        tk.Label(
            header_content,
            text=APP_TITLE,
            bg="#172554",
            fg="#ffffff",
            font=("Segoe UI", 22, "bold"),
            anchor="w",
        ).pack(anchor="w")
        tk.Label(
            header_content,
            text="Organize Your Daily Tasks Efficiently",
            bg="#172554",
            fg="#cbd5e1",
            font=("Segoe UI", 10),
            anchor="w",
        ).pack(anchor="w", pady=(4, 0))
        header.configure(style="Card.TFrame")
        header_content.configure(padx=20, pady=17)
        header.configure(padding=0)

        stats = ttk.Frame(page, style="App.TFrame")
        stats.grid(row=1, column=0, sticky="ew", pady=(0, 18))
        for column in range(3):
            stats.columnconfigure(column, weight=1, uniform="stats")
        self.total_value = self._create_stat_card(stats, 0, "TOTAL TASKS", "#2563eb")
        self.pending_value = self._create_stat_card(stats, 1, "PENDING", "#d97706")
        self.completed_value = self._create_stat_card(
            stats, 2, "COMPLETED", "#059669"
        )

        add_card = ttk.Frame(page, style="Card.TFrame", padding=(20, 17))
        add_card.grid(row=2, column=0, sticky="ew", pady=(0, 18))
        add_card.columnconfigure(0, weight=1)
        ttk.Label(add_card, text="Add a new task", style="Section.TLabel").grid(
            row=0, column=0, sticky="w", pady=(0, 10)
        )
        entry_row = ttk.Frame(add_card, style="Card.TFrame")
        entry_row.grid(row=1, column=0, sticky="ew")
        entry_row.columnconfigure(0, weight=1)
        self.task_entry = ttk.Entry(entry_row, font=("Segoe UI", 11))
        self.task_entry.grid(row=0, column=0, sticky="ew", ipady=8, padx=(0, 12))
        self.task_entry.configure(
            style="Task.TEntry"
        )
        ttk.Style(self.root).configure(
            "Task.TEntry", padding=(10, 8), font=("Segoe UI", 11)
        )
        self.task_entry.bind("<Return>", self.add_task)
        ttk.Button(
            entry_row,
            text="＋  Add Task",
            style="Add.TButton",
            command=self.add_task,
        ).grid(row=0, column=1)

        list_card = ttk.Frame(page, style="Card.TFrame", padding=(20, 17))
        list_card.grid(row=3, column=0, sticky="nsew")
        list_card.columnconfigure(0, weight=1)
        list_card.rowconfigure(1, weight=1)
        title_row = ttk.Frame(list_card, style="Card.TFrame")
        title_row.grid(row=0, column=0, sticky="ew", pady=(0, 12))
        title_row.columnconfigure(0, weight=1)
        ttk.Label(title_row, text="Your tasks", style="Section.TLabel").grid(
            row=0, column=0, sticky="w"
        )
        ttk.Label(
            title_row,
            text="Select a task to update or remove it",
            foreground="#64748b",
            background="#ffffff",
            font=("Segoe UI", 9),
        ).grid(row=0, column=1, sticky="e")

        table_frame = ttk.Frame(list_card, style="Card.TFrame")
        table_frame.grid(row=1, column=0, sticky="nsew")
        table_frame.columnconfigure(0, weight=1)
        table_frame.rowconfigure(0, weight=1)
        self.task_tree = ttk.Treeview(
            table_frame,
            columns=("number", "task", "status"),
            show="headings",
            selectmode="browse",
        )
        self.task_tree.heading("number", text="#", anchor="center")
        self.task_tree.heading("task", text="TASK DESCRIPTION", anchor="w")
        self.task_tree.heading("status", text="STATUS", anchor="center")
        self.task_tree.column("number", width=58, minwidth=48, stretch=False, anchor="center")
        self.task_tree.column("task", width=560, minwidth=180, stretch=True, anchor="w")
        self.task_tree.column("status", width=130, minwidth=110, stretch=False, anchor="center")
        self.task_tree.tag_configure("pending", foreground="#334155")
        self.task_tree.tag_configure(
            "completed", foreground="#64748b", font=("Segoe UI", 10, "overstrike")
        )
        self.task_tree.grid(row=0, column=0, sticky="nsew")
        scrollbar = ttk.Scrollbar(
            table_frame, orient="vertical", command=self.task_tree.yview
        )
        scrollbar.grid(row=0, column=1, sticky="ns")
        self.task_tree.configure(yscrollcommand=scrollbar.set)
        self.task_tree.bind("<<TreeviewSelect>>", self._on_selection_changed)
        self.empty_label = ttk.Label(
            table_frame,
            text="No tasks yet. Add your first task above to get started.",
            background="#ffffff",
            foreground="#64748b",
            font=("Segoe UI", 10),
        )

        actions = ttk.Frame(list_card, style="Card.TFrame")
        actions.grid(row=2, column=0, sticky="ew", pady=(15, 0))
        self.complete_button = ttk.Button(
            actions,
            text="✓  Mark Completed",
            style="Action.TButton",
            command=self.mark_completed,
            state="disabled",
        )
        self.complete_button.pack(side="left", padx=(0, 8))
        self.pending_button = ttk.Button(
            actions,
            text="↺  Mark Pending",
            style="Action.TButton",
            command=self.mark_pending,
            state="disabled",
        )
        self.pending_button.pack(side="left", padx=(0, 8))
        self.delete_button = ttk.Button(
            actions,
            text="Delete Task",
            style="Danger.TButton",
            command=self.delete_task,
            state="disabled",
        )
        self.delete_button.pack(side="left")
        ttk.Button(
            actions,
            text="Clear Completed Tasks",
            style="Action.TButton",
            command=self.clear_completed,
        ).pack(side="right")

    def _create_stat_card(
        self, parent: ttk.Frame, column: int, caption: str, accent: str
    ) -> ttk.Label:
        card = ttk.Frame(parent, style="Card.TFrame", padding=(18, 13))
        card.grid(row=0, column=column, sticky="ew", padx=(0 if column == 0 else 8, 8))
        marker = tk.Frame(card, bg=accent, width=4, height=42)
        marker.pack(side="left", fill="y", padx=(0, 12))
        labels = ttk.Frame(card, style="Card.TFrame")
        labels.pack(side="left", fill="both", expand=True)
        value = ttk.Label(labels, text="0", style="StatValue.TLabel")
        value.pack(anchor="w")
        ttk.Label(labels, text=caption, style="StatCaption.TLabel").pack(anchor="w")
        return value

    def add_task(self, _event=None) -> None:
        title = self.task_entry.get()
        if not title.strip():
            messagebox.showwarning(
                "Task required", "Please enter a task before adding it.", parent=self.root
            )
            self.task_entry.focus_set()
            return
        try:
            self.store.add_task(title)
        except (OSError, ValueError) as error:
            messagebox.showerror("Could not save task", str(error), parent=self.root)
            return
        self.task_entry.delete(0, tk.END)
        self.refresh_tasks()
        self.task_entry.focus_set()

    def mark_completed(self) -> None:
        self._set_selected_status(True)

    def mark_pending(self) -> None:
        self._set_selected_status(False)

    def _set_selected_status(self, completed: bool) -> None:
        task_id = self._selected_task_id()
        if task_id is None:
            return
        try:
            self.store.set_completed(task_id, completed)
        except (OSError, ValueError) as error:
            messagebox.showerror("Could not update task", str(error), parent=self.root)
            return
        self.refresh_tasks()

    def delete_task(self) -> None:
        task_id = self._selected_task_id()
        if task_id is None:
            return
        task = self.store.get_task(task_id)
        if task is None:
            return
        if not messagebox.askyesno(
            "Delete task",
            "Are you sure you want to delete this task?\n\n" + task.title,
            parent=self.root,
        ):
            return
        try:
            self.store.delete_task(task_id)
        except (OSError, ValueError) as error:
            messagebox.showerror("Could not delete task", str(error), parent=self.root)
            return
        self.refresh_tasks()

    def clear_completed(self) -> None:
        completed_count = sum(task.completed for task in self.store.tasks)
        if completed_count == 0:
            messagebox.showinfo(
                "Nothing to clear",
                "There are no completed tasks to remove.",
                parent=self.root,
            )
            return
        if not messagebox.askyesno(
            "Clear completed tasks",
            "Remove all {} completed task{}?".format(
                completed_count, "" if completed_count == 1 else "s"
            ),
            parent=self.root,
        ):
            return
        try:
            self.store.clear_completed()
        except OSError as error:
            messagebox.showerror(
                "Could not clear tasks", str(error), parent=self.root
            )
            return
        self.refresh_tasks()

    def refresh_tasks(self) -> None:
        self.selected_task_id = None
        for row in self.task_tree.get_children():
            self.task_tree.delete(row)
        for number, task in enumerate(self.store.tasks, start=1):
            status = "Completed" if task.completed else "Pending"
            tag = "completed" if task.completed else "pending"
            self.task_tree.insert(
                "",
                "end",
                iid=task.task_id,
                values=(number, task.title, status),
                tags=(tag,),
            )

        total = len(self.store.tasks)
        completed = sum(task.completed for task in self.store.tasks)
        self.total_value.configure(text=str(total))
        self.pending_value.configure(text=str(total - completed))
        self.completed_value.configure(text=str(completed))
        if total == 0:
            self.empty_label.place(relx=0.5, rely=0.5, anchor="center")
        else:
            self.empty_label.place_forget()
        self._update_action_buttons(None)

    def _selected_task_id(self) -> Optional[str]:
        selection = self.task_tree.selection()
        if not selection:
            messagebox.showinfo(
                "Select a task",
                "Please select a task from the list first.",
                parent=self.root,
            )
            return None
        return selection[0]

    def _on_selection_changed(self, _event=None) -> None:
        selection = self.task_tree.selection()
        task = self.store.get_task(selection[0]) if selection else None
        self.selected_task_id = task.task_id if task else None
        self._update_action_buttons(task)

    def _update_action_buttons(self, task: Optional[Task]) -> None:
        if task is None:
            self.complete_button.configure(state="disabled")
            self.pending_button.configure(state="disabled")
            self.delete_button.configure(state="disabled")
            return
        self.complete_button.configure(
            state="disabled" if task.completed else "normal"
        )
        self.pending_button.configure(
            state="normal" if task.completed else "disabled"
        )
        self.delete_button.configure(state="normal")


def main() -> None:
    root = tk.Tk()
    TodoApp(root)
    root.mainloop()


if __name__ == "__main__":
    main()
