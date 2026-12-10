"""A small, beginner-friendly desktop password generator."""

import random
import string
import tkinter as tk
from tkinter import messagebox, ttk


class PasswordGeneratorApp:
    """Build and manage the Smart Password Generator interface."""

    BACKGROUND = "#f3f6fb"
    CARD = "#ffffff"
    PRIMARY = "#3157d5"
    PRIMARY_HOVER = "#2445b5"
    TEXT = "#182230"
    MUTED = "#667085"
    BORDER = "#dce3ee"
    SUCCESS = "#18794e"

    MAX_LENGTH = 256
    MAX_COUNT = 50

    def __init__(self, root):
        self.root = root
        self.root.title("Smart Password Generator")
        self.root.geometry("680x700")
        self.root.minsize(540, 620)
        self.root.configure(bg=self.BACKGROUND)

        self.rng = random.SystemRandom()
        self.length_var = tk.StringVar(value="16")
        self.count_var = tk.StringVar(value="1")
        self.uppercase_var = tk.BooleanVar(value=True)
        self.lowercase_var = tk.BooleanVar(value=True)
        self.numbers_var = tk.BooleanVar(value=True)
        self.symbols_var = tk.BooleanVar(value=False)
        self.status_var = tk.StringVar(value="Choose your options, then generate a password.")

        self._configure_styles()
        self._build_interface()
        self.root.bind("<Return>", lambda _event: self.generate_passwords())

    def _configure_styles(self):
        style = ttk.Style(self.root)
        style.theme_use("clam")
        style.configure(
            "App.TFrame",
            background=self.BACKGROUND,
        )
        style.configure(
            "Card.TFrame",
            background=self.CARD,
            relief="flat",
        )
        style.configure(
            "Title.TLabel",
            background=self.BACKGROUND,
            foreground=self.TEXT,
            font=("Segoe UI", 25, "bold"),
        )
        style.configure(
            "Subtitle.TLabel",
            background=self.BACKGROUND,
            foreground=self.MUTED,
            font=("Segoe UI", 10),
        )
        style.configure(
            "Section.TLabel",
            background=self.CARD,
            foreground=self.TEXT,
            font=("Segoe UI", 11, "bold"),
        )
        style.configure(
            "Hint.TLabel",
            background=self.CARD,
            foreground=self.MUTED,
            font=("Segoe UI", 9),
        )
        style.configure(
            "Option.TCheckbutton",
            background=self.CARD,
            foreground=self.TEXT,
            font=("Segoe UI", 10),
            focuscolor=self.CARD,
        )
        style.map(
            "Option.TCheckbutton",
            background=[("active", self.CARD)],
            foreground=[("disabled", self.MUTED)],
        )
        style.configure(
            "Primary.TButton",
            background=self.PRIMARY,
            foreground="#ffffff",
            font=("Segoe UI", 10, "bold"),
            padding=(16, 11),
            borderwidth=0,
        )
        style.map(
            "Primary.TButton",
            background=[("active", self.PRIMARY_HOVER), ("disabled", "#aab8e9")],
            foreground=[("disabled", "#ffffff")],
        )
        style.configure(
            "Secondary.TButton",
            background="#eef2ff",
            foreground=self.PRIMARY,
            font=("Segoe UI", 10, "bold"),
            padding=(14, 10),
            borderwidth=0,
        )
        style.map(
            "Secondary.TButton",
            background=[("active", "#e0e7ff")],
        )
        style.configure(
            "Clear.TButton",
            background=self.CARD,
            foreground=self.MUTED,
            font=("Segoe UI", 10),
            padding=(12, 9),
            borderwidth=1,
            relief="solid",
        )
        style.map(
            "Clear.TButton",
            background=[("active", "#f8fafc")],
        )

    def _build_interface(self):
        outer = ttk.Frame(self.root, style="App.TFrame", padding=(24, 18, 24, 16))
        outer.pack(fill="both", expand=True)
        outer.columnconfigure(0, weight=1)
        outer.rowconfigure(2, weight=1)

        ttk.Label(outer, text="Smart Password Generator", style="Title.TLabel").grid(
            row=0, column=0, sticky="w"
        )
        ttk.Label(
            outer,
            text="Create strong, custom passwords in seconds.",
            style="Subtitle.TLabel",
        ).grid(row=1, column=0, sticky="w", pady=(3, 12))

        card = ttk.Frame(outer, style="Card.TFrame", padding=18)
        card.grid(row=2, column=0, sticky="nsew")
        card.columnconfigure(0, weight=1)
        card.rowconfigure(7, weight=1)

        ttk.Label(card, text="Password settings", style="Section.TLabel").grid(
            row=0, column=0, sticky="w"
        )
        ttk.Label(
            card,
            text="Set a length and choose the character types to include.",
            style="Hint.TLabel",
        ).grid(row=1, column=0, sticky="w", pady=(3, 10))

        fields = ttk.Frame(card, style="Card.TFrame")
        fields.grid(row=2, column=0, sticky="ew")
        fields.columnconfigure(0, weight=1)
        fields.columnconfigure(1, weight=1)
        self._add_labeled_entry(fields, "Password length", self.length_var, 0)
        self._add_labeled_entry(fields, "Number to generate", self.count_var, 1)

        ttk.Label(card, text="Character types", style="Section.TLabel").grid(
            row=3, column=0, sticky="w", pady=(14, 5)
        )

        options = ttk.Frame(card, style="Card.TFrame")
        options.grid(row=4, column=0, sticky="ew")
        options.columnconfigure(0, weight=1)
        options.columnconfigure(1, weight=1)
        self._add_option(options, "Uppercase letters  (A–Z)", self.uppercase_var, 0, 0)
        self._add_option(options, "Lowercase letters  (a–z)", self.lowercase_var, 0, 1)
        self._add_option(options, "Numbers  (0–9)", self.numbers_var, 1, 0)
        self._add_option(options, "Special symbols  (!@#…)", self.symbols_var, 1, 1)

        ttk.Button(
            card,
            text="Generate Password",
            style="Primary.TButton",
            command=self.generate_passwords,
        ).grid(row=5, column=0, sticky="ew", pady=(10, 0))

        ttk.Label(card, text="Your passwords", style="Section.TLabel").grid(
            row=6, column=0, sticky="w", pady=(14, 6)
        )

        output_frame = tk.Frame(
            card,
            bg="#f8faff",
            highlightbackground=self.BORDER,
            highlightthickness=1,
            bd=0,
        )
        output_frame.grid(row=7, column=0, sticky="nsew")
        output_frame.columnconfigure(0, weight=1)
        output_frame.rowconfigure(0, weight=1)
        self.output = tk.Text(
            output_frame,
            height=4,
            wrap="char",
            font=("Consolas", 12),
            bg="#f8faff",
            fg=self.TEXT,
            insertbackground=self.TEXT,
            selectbackground="#c7d2fe",
            selectforeground=self.TEXT,
            relief="flat",
            padx=14,
            pady=12,
            state="disabled",
            undo=False,
        )
        self.output.grid(row=0, column=0, sticky="nsew")
        scrollbar = ttk.Scrollbar(output_frame, orient="vertical", command=self.output.yview)
        scrollbar.grid(row=0, column=1, sticky="ns")
        self.output.configure(yscrollcommand=scrollbar.set)

        self.status_label = ttk.Label(
            card,
            textvariable=self.status_var,
            style="Hint.TLabel",
            wraplength=500,
        )
        self.status_label.grid(row=8, column=0, sticky="w", pady=(7, 0))

        actions = ttk.Frame(card, style="Card.TFrame")
        actions.grid(row=9, column=0, sticky="ew", pady=(10, 0))
        for column in range(3):
            actions.columnconfigure(column, weight=1, uniform="actions")
        ttk.Button(
            actions,
            text="Copy All",
            style="Secondary.TButton",
            command=self.copy_passwords,
        ).grid(row=0, column=0, sticky="ew", padx=(0, 4))
        ttk.Button(
            actions,
            text="Generate Again",
            style="Secondary.TButton",
            command=self.generate_passwords,
        ).grid(row=0, column=1, sticky="ew", padx=4)
        ttk.Button(
            actions,
            text="Clear Results",
            style="Clear.TButton",
            command=self.clear_passwords,
        ).grid(row=0, column=2, sticky="ew", padx=(4, 0))

        ttk.Label(
            outer,
            text="Your passwords are generated locally and are not saved.",
            style="Subtitle.TLabel",
        ).grid(row=3, column=0, sticky="w", pady=(10, 0))

    def _add_labeled_entry(self, parent, label, variable, column):
        field = ttk.Frame(parent, style="Card.TFrame")
        field.grid(row=0, column=column, sticky="ew", padx=(0, 12) if column == 0 else (12, 0))
        field.columnconfigure(0, weight=1)
        ttk.Label(field, text=label, style="Hint.TLabel").grid(
            row=0, column=0, sticky="w", pady=(0, 6)
        )
        entry = tk.Entry(
            field,
            textvariable=variable,
            font=("Segoe UI", 11),
            bg="#ffffff",
            fg=self.TEXT,
            insertbackground=self.TEXT,
            relief="solid",
            bd=1,
            highlightthickness=1,
            highlightbackground=self.BORDER,
            highlightcolor=self.PRIMARY,
        )
        entry.grid(row=1, column=0, sticky="ew", ipady=8, ipadx=9)

    @staticmethod
    def _add_option(parent, text, variable, row, column):
        ttk.Checkbutton(
            parent,
            text=text,
            variable=variable,
            style="Option.TCheckbutton",
        ).grid(row=row, column=column, sticky="w", pady=5)

    @staticmethod
    def _parse_positive_integer(value, label, maximum):
        try:
            number = int(value.strip())
        except (AttributeError, ValueError):
            raise ValueError("{} must be a whole number.".format(label))
        if number < 1:
            raise ValueError("{} must be at least 1.".format(label))
        if number > maximum:
            raise ValueError("{} cannot be greater than {}.".format(label, maximum))
        return number

    def _selected_character_sets(self):
        selected = []
        if self.uppercase_var.get():
            selected.append(string.ascii_uppercase)
        if self.lowercase_var.get():
            selected.append(string.ascii_lowercase)
        if self.numbers_var.get():
            selected.append(string.digits)
        if self.symbols_var.get():
            selected.append(string.punctuation)
        return selected

    def _create_password(self, length, character_sets):
        characters = [self.rng.choice(characters) for characters in character_sets]
        pool = "".join(character_sets)
        characters.extend(self.rng.choice(pool) for _ in range(length - len(characters)))
        self.rng.shuffle(characters)
        return "".join(characters)

    def generate_passwords(self):
        try:
            length = self._parse_positive_integer(
                self.length_var.get(), "Password length", self.MAX_LENGTH
            )
            count = self._parse_positive_integer(
                self.count_var.get(), "Number to generate", self.MAX_COUNT
            )
            character_sets = self._selected_character_sets()
            if not character_sets:
                raise ValueError("Select at least one character type.")
            if length < len(character_sets):
                raise ValueError(
                    "Password length must be at least {} to include every selected "
                    "character type.".format(len(character_sets))
                )

            passwords = [
                self._create_password(length, character_sets) for _ in range(count)
            ]
            self._set_output("\n".join(passwords))
            self.status_var.set(
                "Generated {} password{} successfully.".format(
                    count, "" if count == 1 else "s"
                )
            )
            self.status_label.configure(foreground=self.SUCCESS)
        except ValueError as error:
            self.status_var.set(str(error))
            self.status_label.configure(foreground="#b42318")
            messagebox.showerror("Check your settings", str(error), parent=self.root)

    def _set_output(self, text):
        self.output.configure(state="normal")
        self.output.delete("1.0", "end")
        self.output.insert("1.0", text)
        self.output.configure(state="disabled")

    def copy_passwords(self):
        passwords = self.output.get("1.0", "end-1c")
        if not passwords:
            self.status_var.set("Generate a password before copying.")
            self.status_label.configure(foreground="#b42318")
            return
        try:
            self.root.clipboard_clear()
            self.root.clipboard_append(passwords)
            self.root.update()
        except tk.TclError as error:
            self.status_var.set("Could not access the clipboard: {}".format(error))
            self.status_label.configure(foreground="#b42318")
            return
        self.status_var.set("Copied {} password{} to the clipboard.".format(
            passwords.count("\n") + 1,
            "" if "\n" not in passwords else "s",
        ))
        self.status_label.configure(foreground=self.SUCCESS)

    def clear_passwords(self):
        self._set_output("")
        self.status_var.set("Passwords cleared. Your settings have been kept.")
        self.status_label.configure(foreground=self.MUTED)


def main():
    """Start the application."""
    root = tk.Tk()
    PasswordGeneratorApp(root)
    root.mainloop()


if __name__ == "__main__":
    main()
