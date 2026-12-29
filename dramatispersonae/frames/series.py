"""The series page."""

import tkinter as tk
from tkinter import ttk
from typing import Any, override

from dramatispersonae import store
from dramatispersonae.frames.fields import Field, Form, Info, Table

FIELDS = (
    Field("name", "Name", width=200, required=True),
    Field("description", "Description", width=560, multiline=True),
)


class Series(ttk.Frame):
    """The page for browsing and managing series."""

    @override
    def __init__(self, master: tk.Misc | None = None, **kwargs: Any) -> None:
        """Lay out the Home button, heading, tabs and info.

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
        self._table.bind("<<RowClick>>", self._show_info)
        self._tabs.add(self._table, text="All series")

        create = ttk.Frame(self._tabs, padding=16)
        self._form = Form(create, fields=FIELDS)
        self._form.pack(fill="x")
        ttk.Button(create, text="Create", command=self._create).pack(anchor="e")
        self._tabs.add(create, text="Create")

        # Takes the place of the tabs while a series is open.
        self._info_page = ttk.Frame(self)
        ttk.Button(
            self._info_page, text="Back to all series", command=self._show_tabs
        ).pack(anchor="w")
        self._info = Info(self._info_page, fields=FIELDS)
        self._info.pack(expand=True, fill="both", pady=(16, 0))

    def _show_info(self, _event: tk.Event) -> None:
        """Swap the tabs for the selected series' info."""
        series_id = int(self._table.selection()[0])
        self._info.show(store.get_series(series_id))

        self._tabs.pack_forget()
        self._info_page.pack(expand=True, fill="both", pady=(16, 0))

    def _show_tabs(self) -> None:
        """Swap the info for the tabs."""
        self._info_page.pack_forget()
        self._tabs.pack(expand=True, fill="both", pady=(16, 0))

    def _create(self) -> None:
        """Add the series in the form, then show it in the table."""
        values = self._form.read()

        if values is None:
            return

        store.create_series(values)
        self._form.clear()
        self._table.fill(store.list_series())
        self._tabs.select(self._table)
