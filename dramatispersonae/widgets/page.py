"""The page that manages one kind of item."""

from collections.abc import Callable
from functools import partial

import ttkbootstrap as ttk

from dramatispersonae.store import Store
from dramatispersonae.style import LARGE
from dramatispersonae.widgets.confirm import confirm_delete
from dramatispersonae.widgets.form import Form
from dramatispersonae.widgets.header import Header
from dramatispersonae.widgets.info import Info
from dramatispersonae.widgets.table import Table


class Page(ttk.Frame):
    """A table, info and form for one kind of item."""

    def show(self, store: Store, go_home: Callable[[], None]) -> None:
        """Show the table.

        Args:
            store: Where the items are kept.
            go_home: Called by the Home button.
        """
        self._store = store
        self._schema = store.model.model_json_schema()
        self._go_home = go_home
        self.configure(padding=self.winfo_pixels(LARGE))
        self._show_table()

    def _show_table(self) -> None:
        """Show every item in a table."""
        self._clear()

        header = Header(self)
        header.show(
            self._schema["title"],
            ("Home", self._go_home),
            ("New", self._show_form, "primary"),
        )
        header.pack(fill="x")

        table = Table(self)
        rows = {
            key: item.model_dump(mode="json", exclude_none=True)
            for key, item in self._store.list().items()
        }
        table.show(self._schema, rows, on_open=self._show_info)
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
            ("Back", self._show_table),
            ("Delete", partial(self._delete, item_id), "danger"),
            ("Edit", partial(self._show_form, item_id), "primary"),
        )
        header.pack(fill="x")

        info = Info(self)
        item = self._store.get(item_id)
        info.show(self._schema, item.model_dump(mode="json", exclude_none=True))
        info.pack(expand=True, fill="both")

    def _show_form(self, item_id: int | None = None) -> None:
        """Show a form that adds or changes an item.

        Args:
            item_id: The id of the item to change, or `None` to add one.
        """
        if item_id is None:
            title = "New"
            # A new item starts with only its defaults.
            item = self._store.model.model_construct()
            go_back = self._show_table
        else:
            title = "Edit"
            item = self._store.get(item_id)
            go_back = partial(self._show_info, item_id)

        self._clear()

        header = Header(self)
        header.show(title, ("Back", go_back))
        header.pack(fill="x")

        # A form can be taller than the window.
        scroller = ttk.ScrolledFrame(self)
        scroller.pack(expand=True, fill="both")

        form = Form(scroller)
        values = item.model_dump(mode="json", exclude_none=True)
        form.show(self._store.model, values, partial(self._save, item_id), go_back)
        form.pack(anchor="w")

    def _save(self, item_id: int | None, entered: dict[str, str]) -> None:
        """Check an item with Pydantic, save it, then leave the form.

        Args:
            item_id: The id of the item to change, or `None` to add one.
            entered: What was entered, by the field's name.
        """
        item = self._store.model.model_validate(entered)

        if item_id is None:
            self._store.create(item)
            self._show_table()
        else:
            self._store.update(item_id, item)
            self._show_info(item_id)

    def _delete(self, item_id: int) -> None:
        """Delete an item if the user confirms it, then show the rest.

        Args:
            item_id: The item's id.
        """
        # The first field names the item.
        _, name = next(iter(self._store.get(item_id)))

        if confirm_delete(self, str(name)):
            self._store.delete(item_id)
            self._show_table()

    def _clear(self) -> None:
        """Remove what the page shows."""
        for widget in self.winfo_children():
            widget.destroy()
