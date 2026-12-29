"""The series page."""

import tkinter as tk
from tkinter import ttk
from typing import Any, override

from dramatispersonae import store
from dramatispersonae.frames.fields import Field, Form, Table

FIELDS = (
    Field("name", "Name", width=200, required=True),
    Field("description", "Description", width=560, multiline=True),
)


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

        self._tabs = ttk.Notebook(self)
        self._tabs.pack(expand=True, fill="both", pady=(16, 0))

        self._table = Table(self._tabs, fields=FIELDS)
        self._table.fill(store.list_series())
        self._tabs.add(self._table, text="All series")

        create = ttk.Frame(self._tabs, padding=16)
        self._form = Form(create, fields=FIELDS)
        self._form.pack(fill="x")
        ttk.Button(create, text="Create", command=self._create).pack(anchor="e")
        self._tabs.add(create, text="Create")

    def _create(self) -> None:
        """Add the series in the form, then show it in the table."""
        values = self._form.read()

        if values is None:
            return

        store.create_series(values)
        self._form.clear()
        self._table.fill(store.list_series())
        self._tabs.select(self._table)
