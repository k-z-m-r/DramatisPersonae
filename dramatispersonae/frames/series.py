"""The series page."""

import tkinter as tk
from typing import Any, override

import ttkbootstrap as ttk

from dramatispersonae import store
from dramatispersonae.confirm import confirm_delete
from dramatispersonae.frames.fields import Field, Form, Info, Table

FIELDS = (
    Field("name", "Name", width=200, required=True),
    Field("description", "Description", width=560, multiline=True),
)


class Series(ttk.Frame):
    """The page for browsing and managing series."""

    @override
    def __init__(self, master: tk.Misc | None = None, **kwargs: Any) -> None:
        """Lay out the Home button, heading, tabs, info and edit form.

        Args:
            master: The widget that holds the page.
            **kwargs: Options passed on to `ttk.Frame`.
        """
        super().__init__(master, **kwargs)

        ttk.Button(
            self, text="Home", command=lambda: self.event_generate("<<GoHome>>")
        ).pack(anchor="w")

        ttk.Label(self, text="Series", font="TkCaptionFont").pack(pady=(16, 0))

        self._tabs = ttk.Notebook(self)

        self._table = Table(self._tabs, fields=FIELDS)
        self._table.fill(store.list_series())
        self._table.bind("<<RowClick>>", self._open)
        self._tabs.add(self._table, text="All series")

        create = ttk.Frame(self._tabs, padding=16)
        self._create_form = Form(create, fields=FIELDS)
        self._create_form.pack(fill="x")
        ttk.Button(create, text="Create", command=self._create).pack(anchor="e")
        self._tabs.add(create, text="Create")

        self._info_page = ttk.Frame(self)
        buttons = ttk.Frame(self._info_page)
        buttons.pack(fill="x", pady=(0, 16))
        ttk.Button(
            buttons, text="Back to all series", command=lambda: self._show(self._tabs)
        ).pack(side="left")
        for text, command in (("Delete", self._delete), ("Edit", self._edit)):
            ttk.Button(buttons, text=text, command=command).pack(
                side="right", padx=(8, 0)
            )
        self._info = Info(self._info_page, fields=FIELDS)
        self._info.pack(expand=True, fill="both")

        self._edit_page = ttk.Frame(self, padding=16)
        self._edit_form = Form(self._edit_page, fields=FIELDS)
        self._edit_form.pack(fill="x")
        for text, command in (("Cancel", self._show_info), ("Save", self._save)):
            ttk.Button(self._edit_page, text=text, command=command).pack(
                side="right", anchor="n", padx=(8, 0)
            )

        self._series_id = 0
        self._shown: tk.Widget = self._tabs
        self._show(self._tabs)

    def _show(self, part: tk.Widget) -> None:
        """Swap the tabs, info or edit form for another of them."""
        self._shown.pack_forget()
        self._shown = part
        part.pack(expand=True, fill="both", pady=(16, 0))

    def _create(self) -> None:
        """Add the series in the form, then show it in the table."""
        values = self._create_form.read()

        if values is None:
            return

        store.create_series(values)
        self._create_form.clear()
        self._table.fill(store.list_series())
        self._tabs.select(self._table)

    def _open(self, _event: tk.Event) -> None:
        """Show the info of the series that was clicked in the table."""
        self._series_id = int(self._table.selection()[0])
        self._show_info()

    def _show_info(self) -> None:
        """Show the open series' info."""
        self._info.show(store.get_series(self._series_id))
        self._show(self._info_page)

    def _edit(self) -> None:
        """Show the open series in the edit form."""
        self._edit_form.fill(store.get_series(self._series_id))
        self._show(self._edit_page)

    def _save(self) -> None:
        """Update the open series from the edit form, then show its info."""
        values = self._edit_form.read()

        if values is None:
            return

        store.update_series(self._series_id, values)
        self._table.fill(store.list_series())
        self._show_info()

    def _delete(self) -> None:
        """Delete the open series if the user confirms it, then show the table."""
        name = store.get_series(self._series_id)["name"]

        if confirm_delete(self, name):
            store.delete_series(self._series_id)
            self._table.fill(store.list_series())
            self._show(self._tabs)
