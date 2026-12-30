"""The table of items."""

import tkinter as tk
from bisect import bisect_right
from collections.abc import Callable, Mapping, Sequence
from tkinter import font as tkfont
from typing import Any, override

import ttkbootstrap as ttk

from dramatispersonae.schemas.fields import Field


class Table(ttk.Frame):
    """A row for each item and a column for each field, with a scrollbar."""

    @override
    def __init__(self, master: tk.Misc | None = None, **kwargs: Any) -> None:
        """Lay out an empty table and its scrollbar.

        Args:
            master: The widget that holds the table.
            **kwargs: Options passed on to `ttk.Frame`.
        """
        super().__init__(master, **kwargs)

        self._rows: Mapping[int, Mapping[str, str]] = {}
        self._tree = ttk.Treeview(self, show="headings", selectmode="browse")

        scrollbar = ttk.Scrollbar(self, command=self._tree.yview)
        self._tree.configure(yscrollcommand=scrollbar.set)
        scrollbar.pack(side="right", fill="y", padx=("6p", 0))
        self._tree.pack(expand=True, fill="both")

        self._tip = ttk.ToolTip(
            self._tree,
            bootstyle="inverse secondary",
            delay=500,
            wraplength=self.winfo_pixels("360p"),
        )
        for event in ("<Enter>", "<Motion>"):
            self._tree.bind(event, self._hover, add=True)
        for event in (
            "<Button-1>",
            "<Key>",
            "<MouseWheel>",
            "<TouchpadScroll>",
            "<Unmap>",
        ):
            self._tree.bind(event, self._tip.leave)

        # Columns get their new widths just after the table does. The window does the
        # waiting, because the table may be gone by then.
        window = self.winfo_toplevel()
        self._tree.bind("<Configure>", lambda _: window.after_idle(self._draw))

        # Tk has no option to stop columns being resized by dragging their edges.
        for event in ("<Motion>", "<Button-1>"):
            self._tree.bind(event, self._ignore_edges, add=True)

    def show(
        self,
        fields: Sequence[Field],
        rows: Mapping[int, Mapping[str, str]],
        on_open: Callable[[int], None],
    ) -> None:
        """Fill in the table.

        Args:
            fields: The fields to show, from left to right.
            rows: The full text of each row's fields, by the row's id.
            on_open: Called with the id of a row when it is clicked.
        """
        self._rows = rows

        self._tree.configure(columns=[field.key for field in fields])
        for field in fields:
            self._tree.heading(field.key, text=field.label, anchor="w")
            # Long text gets the space that is left.
            width = self.winfo_pixels("165p")
            self._tree.column(field.key, width=width, stretch=field.multiline)

        for row_id in rows:
            self._tree.insert("", "end", iid=str(row_id))

        self._tree.bind("<ButtonRelease-1>", lambda event: self._click(event, on_open))

    def _draw(self) -> None:
        """Fit the text of every cell to the width of its column."""
        if not self.winfo_exists():
            return

        font = tkfont.nametofont("TkDefaultFont")

        for key in self._tree["columns"]:
            # Tk pads each side of a cell by 3 points.
            width = self._tree.column(key, "width") - self.winfo_pixels("6p")
            for row_id, values in self._rows.items():
                line = " ".join(values[key].split())
                self._tree.set(str(row_id), key, _shorten(line, font, width))

    def _hover(self, event: tk.Event) -> None:
        """Show the full text of a cut-off cell once the mouse rests on it."""
        self._tip.leave()

        row = self._tree.identify_row(event.y)
        column = self._tree.identify_column(event.x)

        # On the border there can be a row but no column.
        if row and column and self._tree.set(row, column).endswith("…"):
            key = self._tree.column(column, "id")
            self._tip.configure(text=self._rows[int(row)][key])
            self._tip.schedule()

    def _click(self, event: tk.Event, on_open: Callable[[int], None]) -> str | None:
        """Open a row if the click started and ended on it."""
        row = self._tree.identify_row(event.y)
        on_cell = self._tree.identify_region(event.x, event.y) == "cell"

        if on_cell and row in self._tree.selection():
            on_open(int(row))
            # Opening a row removes the table, so Tk must not go on with the click.
            return "break"

        return None

    def _ignore_edges(self, event: tk.Event) -> str | None:
        """Keep Tk from handling the mouse on the edge of a column."""
        on_edge = self._tree.identify_region(event.x, event.y) == "separator"
        return "break" if on_edge else None


def _shorten(text: str, font: tkfont.Font, width: int) -> str:
    """Fit a line of text in a width, ending it in dots if it is too long."""
    if font.measure(text) <= width:
        return text

    length = bisect_right(
        range(1, len(text)), width, key=lambda end: font.measure(f"{text[:end]}…")
    )
    return f"{text[:length].rstrip()}…"
