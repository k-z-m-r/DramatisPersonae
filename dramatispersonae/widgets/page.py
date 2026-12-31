"""The page that manages one kind of item."""

from collections.abc import Callable, Mapping
from functools import partial
from typing import Any

import ttkbootstrap as ttk
from pydantic import BaseModel

from dramatispersonae.models.book import write_placement
from dramatispersonae.schema import parse_schema
from dramatispersonae.store import Store
from dramatispersonae.style import LARGE
from dramatispersonae.widgets.boxes import Groups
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
        self._schema = parse_schema(self._store.model)
        self._go_home = go_home
        self.configure(padding=self.winfo_pixels(LARGE))
        self._show_table()

    def _show_table(self) -> None:
        """Show every item in a table."""
        self._clear()

        header = Header(self)
        header.show(
            self._schema.title,
            ("Home", self._go_home),
            ("New", self._show_form, "primary"),
        )
        header.pack(fill="x")

        table = Table(self)
        names = self._list_names()
        rows = {
            key: self._describe(item, names)
            for key, item in self._store.list_items().items()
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
        info.show(self._schema, self._describe(item, self._list_names()))
        info.pack(expand=True, fill="both")

    def _show_form(self, item_id: int | None = None) -> None:
        """Show a form that adds or changes an item.

        Args:
            item_id: The id of the item to change, or `None` to add one.
        """
        if item_id is None:
            title = f"New {self._store.model.__name__}"
            # A new item starts with only its defaults.
            item = self._store.model.model_construct()
            go_back = self._show_table
        else:
            title = f"Edit {self._store.model.__name__}"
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
        groups = {
            key: self._list_groups(field.reference)
            for key, field in self._schema.fields.items()
            if field.reference in self._stores
        }
        form.show(
            self._store.model, values, groups, partial(self._save, item_id), go_back
        )
        form.pack(anchor="w")

    def _save(self, item_id: int | None, entered: dict[str, str | list[str]]) -> None:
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
        name = self._store.list_names()[item_id]

        if confirm_delete(self, name):
            self._store.delete(item_id)
            self._show_table()

    def _list_names(self) -> dict[str, dict[int, str]]:
        """List the names of the items that each field can refer to.

        Returns:
            The names, by the field's name and the other item's id.
        """
        return {
            key: self._list_books()
            if field.reference == "Books"
            else self._stores[field.reference].list_names()
            for key, field in self._schema.fields.items()
            if field.reference in self._stores
        }

    def _list_books(self) -> dict[int, str]:
        """List every book with its series, such as "Golden Son (Red Rising #2)".

        Returns:
            What to call each book, by its id, sorted by series and then placement.
        """
        books: dict[int, Any] = self._stores["Books"].list_items()
        all_series = self._stores["Series"].list_names()

        rows = []
        for book_id, book in books.items():
            label = book.name
            # Not every book has a series, and it may have been deleted.
            series = all_series.get(book.series, "")
            if series and book.placement is not None:
                label += f" ({series} #{write_placement(book.placement)})"
            elif series:
                label += f" ({series})"
            rows.append((series, book.placement or 0, label, book_id))

        return {book_id: label for _, _, label, book_id in sorted(rows)}

    def _list_groups(self, title: str) -> Groups:
        """Group items by the first thing they refer to, such as books by their series.

        Args:
            title: The title of the items' model.

        Returns:
            The names of the items in each group. Items without one come first.
        """
        store = self._stores[title]
        names = store.list_names()

        fields = parse_schema(store.model).fields
        links = (
            key
            for key, field in fields.items()
            if field.reference in self._stores and field.type != "array"
        )
        link = next(links, None)
        if link is None:
            return {"": names}

        group_names = self._stores[fields[link].reference].list_names()
        no_group = f"No {fields[link].title.lower()}"

        groups = {name: {} for name in (no_group, *group_names.values())}
        for item_id, item in store.list_items().items():
            # The group may have been deleted.
            group = group_names.get(getattr(item, link), no_group)
            groups[group][item_id] = names[item_id]

        return groups

    def _describe(
        self, item: BaseModel, names: Mapping[str, Mapping[int, str]]
    ) -> dict[str, Any]:
        """Get the values of an item, with names in place of ids.

        Args:
            item: The item.
            names: The names of the items it can refer to, from `_list_names`.

        Returns:
            The values to show, by the field's name.
        """
        values = item.model_dump(mode="json", exclude_none=True)
        for key in names.keys() & values.keys():
            is_list = self._schema.fields[key].type == "array"
            ids = values[key] if is_list else [values[key]]
            # What it refers to may have been deleted.
            found = [names[key][each] for each in ids if each in names[key]]
            values[key] = ", ".join(found)

        return values

    def _clear(self) -> None:
        """Remove what the page shows."""
        for widget in self.winfo_children():
            widget.destroy()
