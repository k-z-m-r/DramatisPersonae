"""The page that manages one kind of item."""

from collections.abc import Callable, Mapping
from functools import partial

import ttkbootstrap as ttk

from dramatispersonae.confirm import confirm_delete
from dramatispersonae.store import Store
from dramatispersonae.style import LARGE
from dramatispersonae.widgets.form import Form
from dramatispersonae.widgets.header import Header
from dramatispersonae.widgets.info import Info
from dramatispersonae.widgets.model import Model
from dramatispersonae.widgets.table import Table


class Page(ttk.Frame):
    """A table, info and form for one kind of item."""

    def show(self, model: Model, store: Store, go_home: Callable[[], None]) -> None:
        """Show the table.

        Args:
            model: The model of the items to manage.
            store: Where the items are kept.
            go_home: Called by the Home button.
        """
        self._model = model
        self._store = store
        self._go_home = go_home
        self.configure(padding=self.winfo_pixels(LARGE))
        self._show_all()

    def _show_all(self) -> None:
        """Show every item in a table."""
        self._clear()

        header = Header(self)
        header.show(
            self._model.title,
            ("Home", self._go_home),
            ("New", self._show_new, "primary"),
        )
        header.pack(fill="x")

        table = Table(self)
        table.show(self._model.fields, self._store.list(), on_open=self._show_info)
        table.pack(expand=True, fill="both")

    def _show_info(self, item_id: int) -> None:
        """Show one item in full.

        Args:
            item_id: The item's id.
        """
        self._clear()

        header = Header(self)
        header.show(
            "",
            ("Back", self._show_all),
            ("Delete", partial(self._delete, item_id), "danger"),
            ("Edit", partial(self._show_edit, item_id), "primary"),
        )
        header.pack(fill="x")

        info = Info(self)
        info.show(self._model.fields, self._store.get(item_id))
        info.pack(expand=True, fill="both")

    def _show_new(self) -> None:
        """Show an empty form that adds an item."""
        self._show_form("New", {}, self._store.create, self._show_all)

    def _show_edit(self, item_id: int) -> None:
        """Show a form that changes an item.

        Args:
            item_id: The item's id.
        """
        self._show_form(
            "Edit",
            self._store.get(item_id),
            partial(self._store.update, item_id),
            partial(self._show_info, item_id),
        )

    def _show_form(
        self,
        title: str,
        values: Mapping[str, str],
        save: Callable[[dict[str, str]], None],
        go_back: Callable[[], None],
    ) -> None:
        """Show a form that goes back once it is saved or cancelled.

        Args:
            title: The title above the form.
            values: The text to start with, by field key.
            save: Called with the text of each field when it is saved.
            go_back: Called to leave the form.
        """

        def save_and_go_back(entered: dict[str, str]) -> None:
            """Save the form, then leave it.

            Args:
                entered: The text of each field, by its key.
            """
            save(entered)
            go_back()

        self._clear()

        header = Header(self)
        header.show(title, ("Back", go_back))
        header.pack(fill="x")

        form = Form(self)
        form.show(
            self._model.fields, values, on_save=save_and_go_back, on_cancel=go_back
        )
        form.pack(anchor="w")

    def _delete(self, item_id: int) -> None:
        """Delete an item if the user confirms it, then show the rest.

        Args:
            item_id: The item's id.
        """
        name = self._model.get_name(self._store.get(item_id))
        if confirm_delete(self, name):
            self._store.delete(item_id)
            self._show_all()

    def _clear(self) -> None:
        """Remove what the page shows."""
        for widget in self.winfo_children():
            widget.destroy()
