"""Smart Calculator - a safe, keyboard-friendly Tkinter desktop calculator."""

from __future__ import annotations

import ast
import json
import math
import operator
import tkinter as tk
from pathlib import Path
from tkinter import ttk
from typing import Callable


APP_TITLE = "SMART CALCULATOR"
HISTORY_FILE = Path(__file__).with_name("history.json")
MAX_EXPRESSION_LENGTH = 256
MAX_HISTORY_ITEMS = 100

BACKGROUND = "#111827"
PANEL = "#1F2937"
PANEL_LIGHT = "#273449"
TEXT = "#F3F4F6"
MUTED = "#9CA3AF"
ACCENT = "#38BDF8"
ACCENT_DARK = "#0284C7"
OPERATOR = "#334155"
DANGER = "#7F1D1D"


class ExpressionError(ValueError):
    """Raised when an expression is unsafe or cannot be evaluated."""


class SafeEvaluator:
    """Evaluate only numeric literals and explicitly supported arithmetic."""

    _binary_operations: dict[type[ast.operator], Callable[[float, float], float]] = {
        ast.Add: operator.add,
        ast.Sub: operator.sub,
        ast.Mult: operator.mul,
        ast.Div: operator.truediv,
    }
    _unary_operations: dict[type[ast.unaryop], Callable[[float], float]] = {
        ast.UAdd: operator.pos,
        ast.USub: operator.neg,
    }

    @classmethod
    def evaluate(cls, expression: str) -> float:
        if not expression.strip():
            raise ExpressionError("Enter an expression.")
        if len(expression) > MAX_EXPRESSION_LENGTH:
            raise ExpressionError("Expression is too long.")

        try:
            tree = ast.parse(expression, mode="eval")
            result = cls._visit(tree.body)
        except ZeroDivisionError as exc:
            raise ExpressionError("Cannot divide by zero.") from exc
        except (SyntaxError, TypeError, OverflowError, ValueError) as exc:
            if isinstance(exc, ExpressionError):
                raise
            raise ExpressionError("Invalid expression.") from exc

        if not math.isfinite(result):
            raise ExpressionError("Result is outside the supported range.")
        return result

    @classmethod
    def _visit(cls, node: ast.AST) -> float:
        if isinstance(node, ast.Constant) and type(node.value) in (int, float):
            value = float(node.value)
            if not math.isfinite(value):
                raise ExpressionError("Number is outside the supported range.")
            return value

        if isinstance(node, ast.BinOp) and type(node.op) in cls._binary_operations:
            left = cls._visit(node.left)
            right = cls._visit(node.right)
            return cls._binary_operations[type(node.op)](left, right)

        if isinstance(node, ast.UnaryOp) and type(node.op) in cls._unary_operations:
            return cls._unary_operations[type(node.op)](cls._visit(node.operand))

        raise ExpressionError("Only basic arithmetic is supported.")


def format_number(value: float) -> str:
    """Return a readable decimal without floating-point noise."""
    if value == 0:
        return "0"
    if value.is_integer() and abs(value) < 1e16:
        return str(int(value))
    return format(value, ".12g")


class SmartCalculator:
    def __init__(self, root: tk.Tk) -> None:
        self.root = root
        self.root.title(APP_TITLE)
        self.root.configure(bg=BACKGROUND)
        self.root.minsize(360, 650)
        self.root.geometry("440x790")

        self.expression = ""
        self.just_calculated = False
        self.history: list[dict[str, str]] = []
        self.expression_var = tk.StringVar(value="Ready")
        self.result_var = tk.StringVar(value="0")
        self.status_var = tk.StringVar(value="Enter an expression or use the keypad.")

        self._configure_styles()
        self._build_interface()
        self._load_history()
        self._bind_keyboard()

    def _configure_styles(self) -> None:
        style = ttk.Style(self.root)
        style.theme_use("clam")
        style.configure(
            "Calc.TButton",
            font=("Segoe UI", 15, "bold"),
            foreground=TEXT,
            background=PANEL_LIGHT,
            borderwidth=0,
            padding=(8, 12),
        )
        style.map(
            "Calc.TButton",
            background=[("active", "#3B4B62"), ("pressed", "#475569")],
        )
        style.configure(
            "Operator.TButton",
            font=("Segoe UI", 15, "bold"),
            foreground=ACCENT,
            background=OPERATOR,
            borderwidth=0,
            padding=(8, 12),
        )
        style.map("Operator.TButton", background=[("active", "#40536B")])
        style.configure(
            "Clear.TButton",
            font=("Segoe UI", 13, "bold"),
            foreground="#FCA5A5",
            background=DANGER,
            borderwidth=0,
            padding=(8, 12),
        )
        style.map("Clear.TButton", background=[("active", "#991B1B")])
        style.configure(
            "Equals.TButton",
            font=("Segoe UI", 16, "bold"),
            foreground="#082F49",
            background=ACCENT,
            borderwidth=0,
            padding=(8, 12),
        )
        style.map("Equals.TButton", background=[("active", "#7DD3FC")])
        style.configure(
            "History.TButton",
            font=("Segoe UI", 9, "bold"),
            foreground=TEXT,
            background=OPERATOR,
            borderwidth=0,
            padding=(8, 5),
        )
        style.map("History.TButton", background=[("active", "#40536B")])

    def _build_interface(self) -> None:
        self.root.columnconfigure(0, weight=1)
        self.root.rowconfigure(2, weight=1)

        header = tk.Frame(self.root, bg=BACKGROUND, padx=20, pady=14)
        header.grid(row=0, column=0, sticky="ew")
        header.columnconfigure(0, weight=1)
        tk.Label(
            header,
            text=APP_TITLE,
            bg=BACKGROUND,
            fg=TEXT,
            font=("Segoe UI", 19, "bold"),
        ).grid(row=0, column=0, sticky="w")
        tk.Label(
            header,
            text="Simple • Fast • Accurate",
            bg=BACKGROUND,
            fg=ACCENT,
            font=("Segoe UI", 10),
        ).grid(row=1, column=0, sticky="w", pady=(2, 0))

        display = tk.Frame(self.root, bg=PANEL, padx=18, pady=14)
        display.grid(row=1, column=0, sticky="ew", padx=16, pady=(0, 12))
        display.columnconfigure(0, weight=1)
        self.expression_label = tk.Label(
            display,
            textvariable=self.expression_var,
            bg=PANEL,
            fg=MUTED,
            font=("Segoe UI", 12),
            anchor="e",
        )
        self.expression_label.grid(row=0, column=0, sticky="ew")
        self.result_label = tk.Label(
            display,
            textvariable=self.result_var,
            bg=PANEL,
            fg=TEXT,
            font=("Segoe UI", 32, "bold"),
            anchor="e",
        )
        self.result_label.grid(row=1, column=0, sticky="ew", pady=(4, 2))
        self.status_label = tk.Label(
            display,
            textvariable=self.status_var,
            bg=PANEL,
            fg=MUTED,
            font=("Segoe UI", 9),
            anchor="e",
        )
        self.status_label.grid(row=2, column=0, sticky="ew")

        keypad = tk.Frame(self.root, bg=BACKGROUND, padx=16, pady=2)
        keypad.grid(row=2, column=0, sticky="nsew")
        for column in range(4):
            keypad.columnconfigure(column, weight=1, uniform="key")
        for row in range(5):
            keypad.rowconfigure(row, weight=1, uniform="key")

        buttons = [
            ("C", self.clear, "Clear.TButton"),
            ("⌫", self.backspace, "Operator.TButton"),
            ("%", self.percentage, "Operator.TButton"),
            ("÷", lambda: self.input_operator("/"), "Operator.TButton"),
            ("7", lambda: self.input_digit("7"), "Calc.TButton"),
            ("8", lambda: self.input_digit("8"), "Calc.TButton"),
            ("9", lambda: self.input_digit("9"), "Calc.TButton"),
            ("×", lambda: self.input_operator("*"), "Operator.TButton"),
            ("4", lambda: self.input_digit("4"), "Calc.TButton"),
            ("5", lambda: self.input_digit("5"), "Calc.TButton"),
            ("6", lambda: self.input_digit("6"), "Calc.TButton"),
            ("−", lambda: self.input_operator("-"), "Operator.TButton"),
            ("1", lambda: self.input_digit("1"), "Calc.TButton"),
            ("2", lambda: self.input_digit("2"), "Calc.TButton"),
            ("3", lambda: self.input_digit("3"), "Calc.TButton"),
            ("+", lambda: self.input_operator("+"), "Operator.TButton"),
            ("+/-", self.toggle_sign, "Operator.TButton"),
            ("0", lambda: self.input_digit("0"), "Calc.TButton"),
            (".", self.input_decimal, "Calc.TButton"),
            ("=", self.calculate, "Equals.TButton"),
        ]
        for index, (label, command, style) in enumerate(buttons):
            button = ttk.Button(keypad, text=label, command=command, style=style)
            button.grid(
                row=index // 4,
                column=index % 4,
                sticky="nsew",
                padx=4,
                pady=4,
            )

        history_panel = tk.Frame(self.root, bg=BACKGROUND, padx=20, pady=7)
        history_panel.grid(row=3, column=0, sticky="nsew")
        history_panel.columnconfigure(0, weight=1)
        history_panel.rowconfigure(1, weight=1)
        title_row = tk.Frame(history_panel, bg=BACKGROUND)
        title_row.grid(row=0, column=0, sticky="ew", pady=(0, 5))
        title_row.columnconfigure(0, weight=1)
        tk.Label(
            title_row,
            text="HISTORY",
            bg=BACKGROUND,
            fg=MUTED,
            font=("Segoe UI", 9, "bold"),
        ).grid(row=0, column=0, sticky="w")
        ttk.Button(
            title_row,
            text="CLEAR HISTORY",
            command=self.clear_history,
            style="History.TButton",
        ).grid(row=0, column=1, sticky="e")

        history_frame = tk.Frame(history_panel, bg=PANEL, padx=7, pady=5)
        history_frame.grid(row=1, column=0, sticky="nsew")
        history_frame.columnconfigure(0, weight=1)
        history_frame.rowconfigure(0, weight=1)
        self.history_list = tk.Listbox(
            history_frame,
            bg=PANEL,
            fg=TEXT,
            selectbackground=ACCENT_DARK,
            selectforeground="white",
            borderwidth=0,
            highlightthickness=0,
            font=("Segoe UI", 10),
            activestyle="none",
            height=4,
        )
        self.history_list.grid(row=0, column=0, sticky="nsew")
        scrollbar = ttk.Scrollbar(
            history_frame, orient="vertical", command=self.history_list.yview
        )
        scrollbar.grid(row=0, column=1, sticky="ns")
        self.history_list.configure(yscrollcommand=scrollbar.set)
        self.history_list.bind("<Double-Button-1>", self.recall_history)

    def _bind_keyboard(self) -> None:
        self.root.bind("<Key>", self.handle_key)
        self.root.bind("<Return>", lambda _event: self.calculate())
        self.root.bind("<KP_Enter>", lambda _event: self.calculate())
        self.root.bind("<BackSpace>", lambda _event: self.backspace())
        self.root.bind("<Escape>", lambda _event: self.clear())

    def _refresh(self, message: str = " ") -> None:
        shown = self.expression.replace("*", "×").replace("/", "÷")
        self.expression_var.set(shown or "Ready")
        self.status_var.set(message)
        self.status_label.configure(fg="#FCA5A5" if message.strip() else MUTED)
        if not self.expression:
            self.result_var.set("0")
            return
        try:
            result = SafeEvaluator.evaluate(self.expression)
        except ExpressionError:
            self.result_var.set(" ")
        else:
            self.result_var.set(format_number(result))

    def input_digit(self, digit: str) -> None:
        if self.just_calculated:
            self.expression = ""
            self.just_calculated = False
        if len(self.expression) >= MAX_EXPRESSION_LENGTH:
            self._refresh("Expression is too long.")
            return
        self.expression += digit
        self._refresh()

    def input_operator(self, symbol: str) -> None:
        if self.just_calculated:
            self.just_calculated = False
        if not self.expression:
            if symbol == "-":
                self.expression = "-"
                self._refresh()
            return
        if self.expression[-1] in "+-*/":
            if symbol == "-" and self.expression[-1] in "*/":
                self.expression += symbol
            else:
                self.expression = self.expression[:-1] + symbol
        else:
            self.expression += symbol
        self._refresh()

    def input_decimal(self) -> None:
        if self.just_calculated:
            self.expression = ""
            self.just_calculated = False
        if len(self.expression) >= MAX_EXPRESSION_LENGTH:
            self._refresh("Expression is too long.")
            return
        current = self.expression
        token = current
        for symbol in "+-*/":
            token = token.rsplit(symbol, 1)[-1]
        if "." not in token:
            if not token:
                self.expression += "0."
            else:
                self.expression += "."
        self._refresh()

    def percentage(self) -> None:
        if self.just_calculated:
            self.expression = format_number(
                SafeEvaluator.evaluate(self.expression)
            )
            self.just_calculated = False
        if not self.expression or self.expression[-1] in "+-*/.":
            self._refresh("Enter a number before using percentage.")
            return
        if len(self.expression) + 5 > MAX_EXPRESSION_LENGTH:
            self._refresh("Expression is too long.")
            return
        self.expression += "*0.01"
        self._refresh()

    def toggle_sign(self) -> None:
        if self.just_calculated:
            self.expression = format_number(
                -SafeEvaluator.evaluate(self.expression)
            )
            self.just_calculated = False
            self._refresh()
            return
        if not self.expression:
            self.expression = "-"
            self._refresh()
            return
        start = len(self.expression)
        while start > 0 and self.expression[start - 1] in "0123456789.":
            start -= 1

        if start == len(self.expression):
            if self.expression[-1] == "-" and (
                start == 1 or self.expression[-2] in "+-*/"
            ):
                self.expression = self.expression[:-1]
            else:
                self.expression += "-"
        elif start > 0 and self.expression[start - 1] == "-" and (
            start == 1 or self.expression[start - 2] in "+-*/"
        ):
            self.expression = self.expression[: start - 1] + self.expression[start:]
        else:
            self.expression = self.expression[:start] + "-" + self.expression[start:]
        self._refresh()

    def backspace(self) -> None:
        if self.just_calculated:
            self.just_calculated = False
        self.expression = self.expression[:-1]
        self._refresh()

    def clear(self) -> None:
        self.expression = ""
        self.just_calculated = False
        self._refresh()

    def calculate(self) -> None:
        try:
            result = SafeEvaluator.evaluate(self.expression)
        except ExpressionError as exc:
            self._refresh(str(exc))
            return

        original = self.expression
        formatted = format_number(result)
        history_saved = self._add_history(original, formatted)
        self.expression = formatted
        self.just_calculated = True
        self.expression_var.set(original.replace("*", "×").replace("/", "÷") + " =")
        self.result_var.set(formatted)
        if history_saved:
            self.status_var.set(" ")
            self.status_label.configure(fg=MUTED)

    def _load_history(self) -> None:
        try:
            with HISTORY_FILE.open("r", encoding="utf-8") as file:
                data = json.load(file)
            if not isinstance(data, list):
                raise ValueError("History file must contain a list.")
            self.history = [
                {"expression": item["expression"], "result": item["result"]}
                for item in data[-MAX_HISTORY_ITEMS:]
                if isinstance(item, dict)
                and isinstance(item.get("expression"), str)
                and isinstance(item.get("result"), str)
            ]
        except FileNotFoundError:
            self.history = []
        except (OSError, json.JSONDecodeError, ValueError, KeyError) as exc:
            self.history = []
            self.status_var.set("Could not read saved history.")
            self.status_label.configure(fg="#FCA5A5")
            print("Could not load calculator history:", exc)
        self._render_history()

    def _save_history(self) -> bool:
        try:
            with HISTORY_FILE.open("w", encoding="utf-8") as file:
                json.dump(self.history, file, indent=2, ensure_ascii=False)
        except OSError as exc:
            self.status_var.set("Could not save history.")
            self.status_label.configure(fg="#FCA5A5")
            print("Could not save calculator history:", exc)
            return False
        return True

    def _add_history(self, expression: str, result: str) -> bool:
        self.history.append({"expression": expression, "result": result})
        self.history = self.history[-MAX_HISTORY_ITEMS:]
        self._render_history()
        return self._save_history()

    def _render_history(self) -> None:
        self.history_list.delete(0, tk.END)
        for item in reversed(self.history):
            shown_expression = item["expression"].replace("*", "×").replace("/", "÷")
            self.history_list.insert(
                tk.END, "{}  =  {}".format(shown_expression, item["result"])
            )

    def clear_history(self) -> None:
        self.history = []
        self._render_history()
        if self._save_history():
            self.status_var.set("History cleared.")
            self.status_label.configure(fg=MUTED)

    def recall_history(self, _event: tk.Event) -> None:
        selection = self.history_list.curselection()
        if not selection:
            return
        item = list(reversed(self.history))[selection[0]]
        self.expression = item["result"]
        self.just_calculated = True
        self.result_var.set(item["result"])
        self.expression_var.set(item["expression"].replace("*", "×").replace("/", "÷"))
        self.status_var.set("Previous result recalled.")
        self.status_label.configure(fg=MUTED)

    def handle_key(self, event: tk.Event) -> str | None:
        char = event.char
        if char in "0123456789" and char:
            self.input_digit(char)
            return "break"
        if char in "+-*/" and char:
            self.input_operator(char)
            return "break"
        if char == ".":
            self.input_decimal()
            return "break"
        if char == "%":
            self.percentage()
            return "break"
        return None


def main() -> None:
    root = tk.Tk()
    SmartCalculator(root)
    root.mainloop()


if __name__ == "__main__":
    main()
