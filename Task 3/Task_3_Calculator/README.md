# Smart Calculator – Desktop Edition

A polished Windows desktop calculator built with Python and Tkinter. It supports
standard arithmetic, safe expression evaluation, keyboard input, and persistent
calculation history without third-party services or packages.

## Features

- Dark, responsive interface with a large result display and a complete keypad.
- Addition, subtraction, multiplication, division, decimals, percentages, and
  positive/negative values.
- Correct mathematical precedence for complete expressions.
- Live preview as an expression is entered.
- Keyboard controls and a persistent, double-click-to-recall history panel.
- Clear history and calculation results stored locally in `history.json`.
- Safe AST-based evaluation; Python `eval()` is not used.

## Technologies

- Python 3
- Tkinter and ttk (included with most standard Python for Windows installations)
- Python functions, classes, and event handling
- JSON for local calculation history

## Installation

1. Install Python 3 for Windows from [python.org](https://www.python.org/downloads/).
   During installation, enable the option to add Python to `PATH`.
2. Open a terminal in the `Task_3_Calculator` project folder.
3. Tkinter is included with the standard Windows Python installer. No additional
   packages are required. The provided `requirements.txt` is intentionally empty.

## Run

From the project directory:

```powershell
python calculator.py
```

Or, from the parent workspace directory:

```powershell
python .\Task_3_Calculator\calculator.py
```

## Supported operations

| Operation | Input | Example |
|---|---|---|
| Addition | `+` | `12 + 8 = 20` |
| Subtraction | `-` | `12 - 8 = 4` |
| Multiplication | `×` or `*` | `12 × 8 = 96` |
| Division | `÷` or `/` | `12 ÷ 4 = 3` |
| Decimal values | `.` | `2.5 × 4 = 10` |
| Percentage | `%` | `25% = 0.25` |
| Sign toggle | `+/-` | Changes the current number's sign |

Percent converts the current entered number to its decimal fraction by
multiplying it by `0.01`. Expressions follow standard precedence: multiplication
and division are evaluated before addition and subtraction. Parentheses and
other Python operations are not accepted.

## Keyboard shortcuts

| Key | Action |
|---|---|
| `0`–`9` | Enter a digit |
| `+`, `-`, `*`, `/` | Enter an operator |
| `.` | Enter a decimal point |
| `%` | Convert the current number to a percentage |
| `Enter` | Calculate |
| `Backspace` | Delete the last character |
| `Escape` | Clear the current expression |

## Error handling and history

Division by zero, incomplete or malformed expressions, empty calculations,
unsupported syntax, overlong input, and out-of-range results are handled without
crashing the application. A short message appears below the display. History is
saved beside `calculator.py` in `history.json` (up to 100 recent calculations).
Double-click a history row to recall its result. Use **Clear History** to remove
the saved entries. If the history file cannot be read or written, the issue is
shown in the status area and reported in the terminal.
