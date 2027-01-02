"""The table of items."""

import tkinter as tk
from collections.abc import Callable, Mapping
from typing import Any
from uuid import UUID

import ttkbootstrap as ttk

from dramatispersonae.schema import FieldSchema
from dramatispersonae.widgets.cells import Cells


class Table(ttk.Frame):
    """A row for each item and a column for each field, with a scrollbar."""

    def show(
        self,
        fields: Mapping[str, FieldSchema],
        rows: Mapping[UUID, Mapping[str, Any]],
        on_open: Callable[[UUID], None],
    ) -> None:
        """Lay out the table and its scrollbar.

        Args:
            fields: The schema of each field, by its name.
            rows: The values of each item, by the item's id and the field's name.
            on_open: Called with the id of an item when its row is clicked.
        """
        self._tree = tree = ttk.Treeview(
            self,
            columns=list(fields),
            show="headings",
            selectmode="browse",
        )

        scrollbar = ttk.Scrollbar(self, command=tree.yview)
        tree.configure(yscrollcommand=scrollbar.set)

        # The rows have the same gap on both sides, and the scrollbar is in the right
        # one. A blank piece of header above each gap makes the header reach the edges.
        for column in (0, 2):
            corner = ttk.Label(self, style="Treeview.Heading")
            corner.grid(row=0, column=column, sticky="ew")

        tree.grid(row=0, column=1, rowspan=2, sticky="nsew")
        scrollbar.grid(row=1, column=2, sticky="ns", pady="3p")
        self.columnconfigure(1, weight=1)
        self.rowconfigure(1, weight=1)

        for key, field in fields.items():
            tree.heading(key, text=field.title, anchor="w")
            # Columns grow to fill the table but never shrink to fit it, so start small.
            tree.column(key, width=1)

        # The first column names the item, and the others share the space that is left.
        tree.column("#1", width=self.winfo_pixels("165p"), stretch=False)

        # The rows start out empty, and `Cells` fills them in.
        for item_id in rows:
            tree.insert("", "end", iid=str(item_id))

        Cells(tree, rows)

        # Tk has no option to stop columns being resized by dragging their edges, so
        # keep it from handling the mouse there.
        for sequence in ("<Motion>", "<Button-1>"):
            tree.bind(
                sequence,
                lambda event: (
                    "break"
                    if tree.identify_region(event.x, event.y) == "separator"
                    else None
                ),
                add=True,
            )

        tree.bind("<ButtonRelease-1>", lambda event: self._open_row(event, on_open))

    def _open_row(self, event: tk.Event, on_open: Callable[[UUID], None]) -> str | None:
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
            on_open(UUID(row))
            # Opening a row removes the table, so Tk must not go on with the click.
            return "break"

        return None
