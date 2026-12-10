# Smart Password Generator

A lightweight Windows desktop app for creating one or more customizable passwords. It uses Python's built-in Tkinter interface and standard-library modules only; passwords are generated locally and are not saved by the app.

## Features

- Choose a password length from 1 to 256 characters.
- Generate 1 to 50 passwords at a time.
- Choose uppercase letters, lowercase letters, numbers, and/or special symbols.
- Every generated password includes at least one character from each selected type.
- Copy all displayed passwords to the clipboard, generate another set, or clear the results.
- Friendly validation for invalid settings and selections.

## Requirements

- Python 3.8 or newer
- Tkinter (included with the standard Windows Python installer)

No third-party packages are required. `requirements.txt` is intentionally empty.

## Run on Windows

Open PowerShell or Command Prompt in this folder and run:

```powershell
py password_generator.py
```

If the Python launcher is unavailable, use:

```powershell
python password_generator.py
```

## How to use

1. Enter a password length and how many passwords to generate.
2. Select at least one character type.
3. Choose **Generate Passwords**. **Generate Again** creates a fresh set with the same settings.
4. Choose **Copy** to copy every displayed password, one per line.
5. Choose **Clear** to remove the displayed passwords without changing your settings.

The password length must be at least the number of selected character types so each selected type can be included.
