"""The table of items."""

import tkinter as tk
from bisect import bisect_right
from collections.abc import Callable, Mapping
from tkinter import font as tkfont
from typing import Any
from uuid import UUID

import ttkbootstrap as ttk

from dramatispersonae.schema import FieldSchema
from dramatispersonae.style import SMALL


class Table(ttk.Treeview):
    """A row for each item and a column for each field, with a scrollbar.

    Text is cut to fit its cell, and shown in full on hover.
    """

    def __init__(
        self,
        parent: ttk.Frame,
        fields: Mapping[str, FieldSchema],
        rows: Mapping[UUID, Mapping[str, Any]],
        on_open: Callable[[UUID], None],
    ) -> None:
        """Fill the parent with the table and its scrollbar.

        Args:
            parent: The widget to fill.
            fields: The schema of each field, by its name.
            rows: The values of each item, by the item's id and the field's name.
            on_open: Called with the id of an item when its row is clicked.
        """
        super().__init__(
            parent, columns=list(fields), show="headings", selectmode="browse"
        )
        self._rows = rows
        self._on_open = on_open

        scrollbar = ttk.Scrollbar(parent, command=self.yview)
        self.configure(yscrollcommand=scrollbar.set)

        # The rows have the same gap on both sides, and the scrollbar is in the right
        # one. A blank piece of header above each gap makes the header reach the edges.
        for column in (0, 2):
            corner = ttk.Label(parent, style="Treeview.Heading")
            corner.grid(row=0, column=column, sticky="ew")

        self.grid(row=0, column=1, rowspan=2, sticky="nsew")
        scrollbar.grid(row=1, column=2, sticky="ns", pady="3p")
        parent.columnconfigure(1, weight=1)
        parent.rowconfigure(1, weight=1)

        for key, field in fields.items():
            self.heading(key, text=field.title, anchor="w")
            # Columns grow to fill the table but never shrink to fit it, so start small.
            self.column(key, width=1)

        # The first column names the item, and the others share the space that is left.
        self.column("#1", width=self.winfo_pixels("165p"), stretch=False)

        # The rows start out empty, and `_fit` fills them in.
        for item_id in rows:
            self.insert("", "end", iid=str(item_id))

        # Columns get their new widths just after the table does. The window does the
        # waiting, because the table may be gone by then.
        window = self.winfo_toplevel()
        self.bind("<Configure>", lambda _: window.after_idle(self._fit))

        self._tip = ttk.ToolTip(
            self,
            bootstyle="@secondary",
            delay=500,
            wraplength=self.winfo_pixels("360p"),
        )
        for sequence in ("<Enter>", "<Motion>"):
            self.bind(sequence, self._hover, add=True)

        # Hide it once the text may no longer be under the mouse. A minimized window is
        # unmapped.
        scrolls = ("<MouseWheel>", "<TouchpadScroll>")
        for sequence in ("<Button-1>", "<Key>", "<Unmap>", *scrolls):
            self.bind(sequence, self._tip.leave, add=True)

        # Tk has no option to stop columns being resized by dragging their edges, so
        # keep it from handling the mouse there.
        for sequence in ("<Motion>", "<Button-1>"):
            self.bind(
                sequence,
                lambda event: (
                    "break"
                    if self.identify_region(event.x, event.y) == "separator"
                    else None
                ),
                add=True,
            )

        self.bind("<ButtonRelease-1>", self._open_row)

    def _fit(self) -> None:
        """Cut the text of every cell to the width of its column."""
        if not self.winfo_exists():
            return

        font = tkfont.nametofont("TkDefaultFont")

        # `apply_style` pads each side of a cell.
        sides = 2 * self.winfo_pixels(SMALL)

        for key in self["columns"]:
            width = self.column(key, "width") - sides
            for item_id, values in self._rows.items():
                # A cell only has room for one line.
                line = " ".join(str(values.get(key, "")).split())
                self.set(str(item_id), key, _shorten(line, font, width))

    def _hover(self, event: tk.Event) -> None:
        """Show the full text of a cut-off cell once the mouse rests on it.

        Args:
            event: The mouse movement.
        """
        self._tip.leave()

        row = self.identify_row(event.y)
        column = self.identify_column(event.x)

        # On the border there can be a row but no column.
        if row and column and self.set(row, column).endswith("…"):
            key = self.column(column, "id")
            self._tip.configure(text=self._rows[UUID(row)][key])
            self._tip.schedule()

    def _open_row(self, event: tk.Event) -> str | None:
        """Open a row if the click started and ended on it.

        Args:
            event: The release of the mouse button.

        Returns:
            "break" to stop Tk from handling the click, or `None`.
        """
        row = self.identify_row(event.y)
        on_cell = self.identify_region(event.x, event.y) == "cell"

        if on_cell and row in self.selection():
            self._on_open(UUID(row))
            # Opening a row removes the table, so Tk must not go on with the click.
            return "break"

        return None


def _shorten(text: str, font: tkfont.Font, width: int) -> str:
    """Fit a line of text in a width, ending it in dots if it is too long.

    Args:
        text: The line of text.
        font: The font it is shown in.
        width: The width to fit, in pixels.

    Returns:
        The text, cut off if it is too long.
    """
    if font.measure(text) <= width:
        return text

    length = bisect_right(
        range(1, len(text)), width, key=lambda end: font.measure(f"{text[:end]}…")
    )
    return f"{text[:length].rstrip()}…"
