"""Forms and info built from a list of fields."""

import tkinter as tk
from collections.abc import Mapping, Sequence
from tkinter import font as tkfont
from typing import Any, NamedTuple, override

import ttkbootstrap as ttk


class Field(NamedTuple):
    """One value to ask for in a form and show in a table or info."""

    key: str
    label: str
    required: bool = False
    multiline: bool = False


class Form(ttk.Frame):
    """A label, input and error for each field."""

    @override
    def __init__(
        self,
        master: tk.Misc | None = None,
        *,
        fields: Sequence[Field] = (),
        **kwargs: Any,
    ) -> None:
        """Lay out the fields.

        Args:
            master: The widget that holds the form.
            fields: The fields to ask for, from top to bottom.
            **kwargs: Options passed on to `ttk.Frame`.
        """
        super().__init__(master, **kwargs)

        self._fields = fields
        self._inputs: dict[str, ttk.Entry | tk.Text] = {}
        self._errors: dict[str, ttk.Label] = {}

        self.columnconfigure(1, weight=1)

        for index, field in enumerate(fields):
            row = index * 2

            label = ttk.Label(self, text=field.label)
            label.grid(row=row, column=0, sticky="nw", padx=(0, 16))

            if field.multiline:
                entry = ttk.Text(self, height=6, wrap="word")
            else:
                entry = ttk.Entry(self)
            entry.grid(row=row, column=1, sticky="ew")
            self._inputs[field.key] = entry

            error = ttk.Label(self, foreground="red")
            error.grid(row=row + 1, column=1, sticky="w", pady=(0, 8))
            self._errors[field.key] = error

    def read(self) -> dict[str, str] | None:
        """Read the inputs, showing an error beside each missing value.

        Returns:
            The text of each field by its key, or None if a required one is missing.
        """
        values = {}
        valid = True

        for field in self._fields:
            entry = self._inputs[field.key]
            text = (
                entry.get("1.0", "end") if isinstance(entry, tk.Text) else entry.get()
            )
            values[field.key] = text.strip()

            missing = field.required and not values[field.key]
            error = f"{field.label} is required." if missing else ""
            self._errors[field.key].configure(text=error)
            valid = valid and not missing

        return values if valid else None

    def fill(self, values: Mapping[str, str]) -> None:
        """Replace what is in the inputs.

        Args:
            values: The text of each field, by its key.
        """
        self.clear()

        for key, entry in self._inputs.items():
            entry.insert("end", values[key])

    def clear(self) -> None:
        """Empty the inputs and errors."""
        for entry in self._inputs.values():
            entry.delete("1.0" if isinstance(entry, tk.Text) else 0, "end")

        for error in self._errors.values():
            error.configure(text="")


class Info(ttk.Frame):
    """The full text of each field, which scrolls if it is long."""

    @override
    def __init__(
        self,
        master: tk.Misc | None = None,
        *,
        fields: Sequence[Field] = (),
        **kwargs: Any,
    ) -> None:
        """Lay out the text and its scrollbar.

        Args:
            master: The widget that holds the info.
            fields: The fields to show, from top to bottom.
            **kwargs: Options passed on to `ttk.Frame`.
        """
        super().__init__(master, **kwargs)

        self._fields = fields

        self._label_font = tkfont.Font(self, font="TkTextFont")
        self._label_font.configure(weight="bold")

        scrollbar = ttk.Scrollbar(self)
        scrollbar.pack(side="right", fill="y")

        self._text = tk.Text(
            self,
            font="TkTextFont",
            padx=16,
            pady=16,
            relief="flat",
            state="disabled",
            wrap="word",
            yscrollcommand=scrollbar.set,
        )
        self._text.tag_configure("label", font=self._label_font, spacing3=4)
        self._text.tag_configure("empty", foreground="gray40")
        self._text.pack(expand=True, fill="both")
        scrollbar.configure(command=self._text.yview)

    def show(self, values: Mapping[str, str]) -> None:
        """Replace the text.

        Args:
            values: The text of each field, by its key.
        """
        self._text.configure(state="normal")
        self._text.delete("1.0", "end")

        for index, field in enumerate(self._fields):
            gap = "\n\n" if index else ""
            self._text.insert("end", f"{gap}{field.label}\n", "label")

            if values[field.key]:
                self._text.insert("end", values[field.key])
            else:
                self._text.insert("end", f"No {field.label.lower()}.", "empty")

        self._text.configure(state="disabled")
