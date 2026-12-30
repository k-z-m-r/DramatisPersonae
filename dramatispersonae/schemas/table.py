"""The table of items."""

import tkinter as tk
from collections.abc import Callable, Mapping, Sequence

import ttkbootstrap as ttk

from dramatispersonae.schemas.cells import Cells
from dramatispersonae.schemas.fields import Field
from dramatispersonae.style import SMALL


class Table(ttk.Frame):
    """A row for each item and a column for each field, with a scrollbar."""

    def show(
        self,
        fields: Sequence[Field],
        rows: Mapping[int, Mapping[str, str]],
        on_open: Callable[[int], None],
    ) -> None:
        """Lay out the table and its scrollbar.

        Args:
            fields: The fields to show, from left to right.
            rows: The full text of each row's fields, by the row's id.
            on_open: Called with the id of a row when it is clicked.
        """
        self._tree = tree = ttk.Treeview(
            self,
            columns=[field.key for field in fields],
            show="headings",
            selectmode="browse",
        )

        scrollbar = ttk.Scrollbar(self, command=tree.yview)
        tree.configure(yscrollcommand=scrollbar.set)
        scrollbar.pack(side="right", fill="y", padx=(SMALL, 0))
        tree.pack(expand=True, fill="both")

        width = self.winfo_pixels("165p")
        for field in fields:
            tree.heading(field.key, text=field.label, anchor="w")
            # Long text gets the space that is left.
            tree.column(field.key, width=width, stretch=field.multiline)

        for row_id in rows:
            tree.insert("", "end", iid=row_id)

        Cells(tree, rows)

        # Tk has no option to stop columns being resized by dragging their edges.
        for event in ("<Motion>", "<Button-1>"):
            tree.bind(event, self._ignore_edges, add=True)

        tree.bind("<ButtonRelease-1>", lambda event: self._click(event, on_open))

    def _click(self, event: tk.Event, on_open: Callable[[int], None]) -> str | None:
        """Open a row if the click started and ended on it.

        Args:
            event: The release of the mouse button.
            on_open: Called with the row's id.

        Returns:
            "break" to stop Tk from handling the click, or `None`.
        """
        row = self._tree.identify_row(event.y)
        on_cell = self._tree.identify_region(event.x, event.y) == "cell"

        if on_cell and row in self._tree.selection():
            on_open(int(row))
            # Opening a row removes the table, so Tk must not go on with the click.
            return "break"

        return None

    def _ignore_edges(self, event: tk.Event) -> str | None:
        """Keep Tk from handling the mouse on the edge of a column.

        Args:
            event: The mouse movement or click.

        Returns:
            "break" to stop Tk from handling the event, or `None`.
        """
        on_edge = self._tree.identify_region(event.x, event.y) == "separator"
        return "break" if on_edge else None
