"""The series page."""

import tkinter as tk
from tkinter import ttk
from typing import Any, override

from dramatispersonae import store


class Series(ttk.Frame):
    """The page for browsing and managing series."""

    @override
    def __init__(self, master: tk.Misc | None = None, **kwargs: Any) -> None:
        """Lay out the Home button, heading and tabs.

        Args:
            master: The widget that holds the page.
            **kwargs: Options passed on to `ttk.Frame`.
        """
        super().__init__(master, **kwargs)

        ttk.Button(
            self, text="Home", command=lambda: self.event_generate("<<GoHome>>")
        ).pack(anchor="w")

        ttk.Label(self, text="Series", font=("Georgia", 24)).pack(pady=(16, 0))

        tabs = ttk.Notebook(self)
        tabs.pack(expand=True, fill="both", pady=(16, 0))

        self._table = ttk.Treeview(
            tabs, columns=("name", "description"), show="headings"
        )
        self._table.heading("name", text="Name", anchor="w")
        self._table.heading("description", text="Description", anchor="w")
        self._table.column("name", width=200, stretch=False)
        self._table.column("description", width=500)
        tabs.add(self._table, text="All series")

        self._fill_table()

    def _fill_table(self) -> None:
        """Add a row to the table for each series in the store."""
        for series_id, values in store.list_series().items():
            # Rows are one line high, so a line break would hide what follows it.
            description = " ".join(values["description"].split())

            self._table.insert(
                "", "end", iid=str(series_id), values=(values["name"], description)
            )
