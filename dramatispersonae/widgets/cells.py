"""The text in the cells of a table."""

import tkinter as tk
from bisect import bisect_right
from collections.abc import Mapping
from tkinter import font as tkfont
from typing import Any
from uuid import UUID

import ttkbootstrap as ttk

from dramatispersonae.style import SMALL


class Cells:
    """Text that is cut to fit its cells, and shown in full on hover."""

    def __init__(
        self, tree: ttk.Treeview, rows: Mapping[UUID, Mapping[str, Any]]
    ) -> None:
        """Fill in the cells when the table appears, and whenever it changes size.

        Args:
            tree: The table, which already has its rows and columns.
            rows: The values in each row, by the row's id and the column's.
        """
        self._tree = tree
        self._rows = rows

        # Columns get their new widths just after the table does. The window does the
        # waiting, because the table may be gone by then.
        window = tree.winfo_toplevel()
        tree.bind("<Configure>", lambda _: window.after_idle(self._fit))

        self._tip = ttk.ToolTip(
            tree,
            bootstyle="inverse secondary",
            delay=500,
            wraplength=tree.winfo_pixels("360p"),
        )
        for sequence in ("<Enter>", "<Motion>"):
            tree.bind(sequence, self._hover, add=True)

        # Hide it once the text may no longer be under the mouse.
        for sequence in (
            "<Button-1>",
            "<Key>",
            "<MouseWheel>",
            "<TouchpadScroll>",
            "<Unmap>",  # The window was minimized.
        ):
            tree.bind(sequence, self._tip.leave, add=True)

    def _fit(self) -> None:
        """Cut the text of every cell to the width of its column."""
        if not self._tree.winfo_exists():
            return

        font = tkfont.nametofont("TkDefaultFont")

        for key in self._tree["columns"]:
            # `apply_style` pads each side of a cell.
            sides = 2 * self._tree.winfo_pixels(SMALL)
            width = self._tree.column(key, "width") - sides
            for row_id, values in self._rows.items():
                # A cell only has room for one line.
                line = " ".join(str(values.get(key, "")).split())
                self._tree.set(str(row_id), key, _shorten(line, font, width))

    def _hover(self, event: tk.Event) -> None:
        """Show the full text of a cut-off cell once the mouse rests on it.

        Args:
            event: The mouse movement.
        """
        self._tip.leave()

        row = self._tree.identify_row(event.y)
        column = self._tree.identify_column(event.x)

        # On the border there can be a row but no column.
        if row and column and self._tree.set(row, column).endswith("…"):
            key = self._tree.column(column, "id")
            self._tip.configure(text=self._rows[UUID(row)][key])
            self._tip.schedule()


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
