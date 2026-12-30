"""The table of items."""

import tkinter as tk
from collections.abc import Callable, Mapping
from typing import Any

import ttkbootstrap as ttk
from pydantic.json_schema import JsonSchemaValue

from dramatispersonae.style import SMALL
from dramatispersonae.widgets.cells import Cells


class Table(ttk.Frame):
    """A row for each item and a column for each field, with a scrollbar."""

    def show(
        self,
        schema: JsonSchemaValue,
        rows: Mapping[int, Mapping[str, Any]],
        on_open: Callable[[int], None],
    ) -> None:
        """Lay out the table and its scrollbar.

        Args:
            schema: The JSON schema of the items.
            rows: The values of each item, by the item's id and the field's name.
            on_open: Called with the id of an item when its row is clicked.
        """
        fields = schema["properties"]

        self._tree = tree = ttk.Treeview(
            self,
            columns=list(fields),
            show="headings",
            selectmode="browse",
        )

        scrollbar = ttk.Scrollbar(self, command=tree.yview)
        tree.configure(yscrollcommand=scrollbar.set)
        scrollbar.pack(side="right", fill="y", padx=(SMALL, 0))
        tree.pack(expand=True, fill="both")

        for key, field in fields.items():
            tree.heading(key, text=field["title"], anchor="w")
            # Columns grow to fill the table but never shrink to fit it, so start small.
            tree.column(key, width=1)

        # The first column names the item, and the others share the space that is left.
        tree.column("#1", width=self.winfo_pixels("165p"), stretch=False)

        # The rows start out empty, and `Cells` fills them in.
        for item_id in rows:
            tree.insert("", "end", iid=item_id)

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

    def _open_row(self, event: tk.Event, on_open: Callable[[int], None]) -> str | None:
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
