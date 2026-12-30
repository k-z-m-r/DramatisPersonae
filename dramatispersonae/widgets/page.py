"""The page that manages one kind of item."""

from collections.abc import Callable, Mapping
from functools import partial
from typing import Any

import ttkbootstrap as ttk
from pydantic import BaseModel

from dramatispersonae.store import Store
from dramatispersonae.style import LARGE
from dramatispersonae.widgets.confirm import confirm_delete
from dramatispersonae.widgets.form import Form
from dramatispersonae.widgets.header import Header
from dramatispersonae.widgets.info import Info
from dramatispersonae.widgets.table import Table


class Page(ttk.Frame):
    """A table, info and form for one kind of item."""

    def show(
        self, title: str, stores: Mapping[str, Store], go_home: Callable[[], None]
    ) -> None:
        """Show the table.

        Args:
            title: The title of the items' model.
            stores: Where the items of every model are kept, by the model's title.
            go_home: Called by the Home button.
        """
        self._stores = stores
        self._store = stores[title]
        self._schema = self._store.model.model_json_schema()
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
        choices = self._list_choices()
        rows = {
            key: self._describe(item, choices)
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
        info.show(self._schema, self._describe(item, self._list_choices()))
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
        form.show(
            self._store.model,
            values,
            self._list_choices(),
            partial(self._save, item_id),
            go_back,
        )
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

    def _list_choices(self) -> dict[str, dict[int, str]]:
        """List what can be chosen in each field that refers to another item.

        Returns:
            The names to choose from, by the field's name and the other item's id.
        """
        choices = {}
        for key, field in self._schema["properties"].items():
            # An optional field has its reference one level down.
            for kind in field.get("anyOf", [field]):
                name = kind.get("$ref", "").removeprefix("#/$defs/")
                title = self._schema.get("$defs", {}).get(name, {}).get("title")
                if title in self._stores:
                    choices[key] = self._stores[title].list_names()

        return choices

    def _describe(
        self, item: BaseModel, choices: Mapping[str, Mapping[int, str]]
    ) -> dict[str, Any]:
        """Get the values of an item, with names in place of ids.

        Args:
            item: The item.
            choices: The names of the items it can refer to, from `_list_choices`.

        Returns:
            The values to show, by the field's name.
        """
        values = item.model_dump(mode="json", exclude_none=True)
        for key in choices.keys() & values.keys():
            # What it refers to may have been deleted.
            values[key] = choices[key].get(values[key], "")

        return values

    def _clear(self) -> None:
        """Remove what the page shows."""
        for widget in self.winfo_children():
            widget.destroy()
