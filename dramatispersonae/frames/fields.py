"""Forms and tables built from a list of fields."""

import tkinter as tk
from bisect import bisect_right
from collections.abc import Mapping, Sequence
from tkinter import font as tkfont
from tkinter import ttk
from typing import Any, NamedTuple, override


class Field(NamedTuple):
    """One value to ask for in a form and show in a table."""

    key: str
    label: str
    width: int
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
                entry = tk.Text(self, height=6, wrap="word", font="TkTextFont")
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

    def clear(self) -> None:
        """Empty the inputs."""
        for entry in self._inputs.values():
            entry.delete("1.0" if isinstance(entry, tk.Text) else 0, "end")


class Table(ttk.Treeview):
    """A column of fixed width for each field."""

    @override
    def __init__(
        self,
        master: tk.Misc | None = None,
        *,
        fields: Sequence[Field] = (),
        **kwargs: Any,
    ) -> None:
        """Set up the columns.

        Args:
            master: The widget that holds the table.
            fields: The fields to show, from left to right.
            **kwargs: Options passed on to `ttk.Treeview`.
        """
        columns = [field.key for field in fields]
        super().__init__(master, columns=columns, show="headings", **kwargs)

        self._fields = fields
        self._text_font = tkfont.Font(
            self, font=ttk.Style(self).lookup("Treeview", "font")
        )

        for field in fields:
            self.heading(field.key, text=field.label, anchor="w")
            self.column(field.key, width=field.width, stretch=False)

        # Tk has no option to stop columns being resized by dragging their edges.
        self.bind("<Motion>", self._ignore_edges)
        self.bind("<Button-1>", self._ignore_edges)

    def fill(self, rows: Mapping[int, Mapping[str, str]]) -> None:
        """Replace the rows.

        Args:
            rows: The full text of each row's fields, by the row's id.
        """
        self.delete(*self.get_children())

        for row_id, values in rows.items():
            texts = [self._shorten(values[f.key], f.width) for f in self._fields]
            self.insert("", "end", iid=str(row_id), values=texts)

    def _ignore_edges(self, event: tk.Event) -> str | None:
        """Keep Tk from handling the mouse on the edge of a column."""
        on_edge = self.identify_region(event.x, event.y) == "separator"
        return "break" if on_edge else None

    def _shorten(self, text: str, width: int) -> str:
        """Fit text on one line of a column, ending it in dots if it is too long."""
        text = " ".join(text.split())

        # Tk pads each side of a cell by 3 points.
        width -= self.winfo_pixels("6p")

        if self._text_font.measure(text) <= width:
            return text

        length = bisect_right(
            range(1, len(text)),
            width,
            key=lambda end: self._text_font.measure(f"{text[:end]}…"),
        )
        return f"{text[:length].rstrip()}…"
