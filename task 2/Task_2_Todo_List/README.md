# Smart To-Do List Manager

A polished Windows desktop task manager built with Python, Tkinter, and JSON.
It uses only the Python standard library.

## Requirements

- Python 3.8 or newer
- Tkinter (included with most standard Windows Python installations)

## Run

Open a terminal in this project folder and run:

```powershell
python todo_app.py
```

The application creates `tasks.json` beside `todo_app.py` the first time it
runs. Tasks are saved automatically and are available the next time the app
opens. If the JSON file is malformed, the app opens with an empty list and
displays a warning; the original file is left untouched until a task is saved.

## Features

- Add tasks using the entry field or Enter key; blank tasks are rejected.
- View task numbers, descriptions, pending/completed status, and live counts.
- Mark selected tasks completed or pending.
- Delete a selected task with a confirmation prompt.
- Clear all completed tasks with a confirmation prompt.
- Save tasks immediately to JSON with atomic file replacement.

## Quick feature check

1. Add two tasks, including one with leading/trailing spaces; the saved title
   should be trimmed. Try adding a blank task to see validation.
2. Select a task and mark it completed, then mark it pending again. Check the
   status and summary counts after each change.
3. Delete a selected task and confirm. Add and complete another task, then use
   **Clear Completed Tasks** and confirm.
4. Close and reopen the app to verify that remaining tasks persist.
5. Open `tasks.json` in a text editor to inspect the saved task records.
