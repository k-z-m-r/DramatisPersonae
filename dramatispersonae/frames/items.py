"""The pages that manage one kind of item."""

import tkinter as tk
from collections.abc import Callable, Mapping
from functools import partial
from typing import Any
from uuid import UUID

import ttkbootstrap as ttk
from sqlalchemy.exc import DBAPIError
from sqlmodel import Session, col, select
from ttkbootstrap.dialogs import Messagebox

from dramatispersonae.models.book import Book
from dramatispersonae.models.character import Character
from dramatispersonae.models.series import Series
from dramatispersonae.schema import parse_schema
from dramatispersonae.widgets.form import Form
from dramatispersonae.widgets.info import add_info
from dramatispersonae.widgets.page import Page
from dramatispersonae.widgets.table import Table

# Every kind of item that the pages can manage.
type Item = Series | Book | Character


class Items:
    """The table, info and form for one kind of item, each on a page of its own."""

    def __init__(
        self,
        window: tk.Misc,
        title: str,
        model: type[Item],
        session: Session,
        go_home: Callable[[], None],
    ) -> None:
        """Show the table.

        Args:
            window: The app's main window.
            title: The title of the table.
            model: The model of the items.
            session: The session of the database that holds them.
            go_home: Called by the Home button.
        """
        self._window = window
        self._title = title
        self._model = model
        self._session = session
        self._fields = parse_schema(model)
        self._go_home = go_home
        self._show_table()

    def _show_table(self) -> None:
        """Show every item in a table."""
        # Every item gets a row, from the oldest to the newest.
        items = self._session.exec(select(self._model).order_by(col(self._model.id)))
        choices = self._list_choices()
        rows = {item.id: self._describe(item, choices) for item in items}

        page = Page(self._window)
        page.add_header(
            self._title,
            ("Home", "house-door-fill", self._go_home),
            ("New", "plus-lg", self._show_form, "primary"),
        )

        card = ttk.Frame(page, style="Card.TFrame", padding=page.winfo_pixels("10p"))
        card.pack(expand=True, fill="both")
        Table(card, self._fields, rows, on_open=self._show_info)

    def _show_info(self, item_id: UUID) -> None:
        """Show one item in full.

        Args:
            item_id: The item's id.
        """
        item = self._session.get_one(self._model, item_id)
        values = self._describe(item, self._list_choices())

        page = Page(self._window)
        page.add_header(
            "",
            ("Back", "arrow-left", self._show_table),
            ("Delete", "trash3-fill", partial(self._delete, item_id), "danger"),
            ("Edit", "pencil-fill", partial(self._show_form, item_id), "primary"),
        )

        card = ttk.Frame(page, style="Card.TFrame", padding=page.winfo_pixels("15p"))
        card.pack(expand=True, fill="both")
        add_info(card, self._fields, values)

    def _show_form(self, item_id: UUID | None = None) -> None:
        """Show a form that adds or changes an item.

        Args:
            item_id: The id of the item to change, or `None` to add one.
        """
        if item_id is None:
            title = f"New {self._model.__name__}"
            # The form starts empty, and Pydantic fills in any defaults on save.
            values = {}
            go_back = self._show_table
        else:
            title = f"Edit {self._model.__name__}"
            item = self._session.get_one(self._model, item_id)
            values = item.model_dump(exclude_none=True)
            go_back = partial(self._show_info, item_id)

        page = Page(self._window)
        page.add_header(title, ("Back", "arrow-left", go_back))

        card = ttk.Frame(page, style="Card.TFrame", padding=page.winfo_pixels("24p"))
        card.pack(expand=True, fill="both")

        # A form can be taller than the window.
        scroller = ttk.ScrolledFrame(card)
        scroller.pack(expand=True, fill="both")

        save = partial(self._save, item_id)
        form = Form(scroller, self._model, values, self._list_choices(), save, go_back)
        form.pack(anchor="w")

    def _save(self, item_id: UUID | None, entered: dict[str, Any]) -> None:
        """Check an item with Pydantic, then save it.

        Args:
            item_id: The id of the item to change, or `None` to add one.
            entered: What was entered, by the field's name.
        """
        # The form shows what is wrong if Pydantic refuses it.
        item = self._model.model_validate(entered)

        # The form only knows the ids of the books, so look up the books.
        if isinstance(item, Character):
            ids = entered["book_ids"]
            item.books = [self._session.get_one(Book, book_id) for book_id in ids]

        # An edited item keeps its id, so that `merge` replaces it.
        if item_id is not None:
            item.id = item_id

        # After an error, the session has to be rolled back before it can be used again.
        try:
            self._session.merge(item)
            self._session.commit()
        except DBAPIError:
            self._session.rollback()
            raise

    def _delete(self, item_id: UUID) -> None:
        """Delete an item if the user confirms it, then show the rest.

        Args:
            item_id: The item's id.
        """
        item = self._session.get_one(self._model, item_id)

        answer = Messagebox.yesno(
            f"Are you sure you want to delete {item.name}?",
            "Delete",
            parent=self._window,
            buttons=["No", "Yes"],
            default="No",
            icon="exclamation-triangle",
        )
        if answer != "Yes":
            return

        # Books outlive their series, but not their place in it.
        if isinstance(item, Series):
            for book in item.books:
                book.placement = None

        # Links to it are cleared along with it.
        try:
            self._session.delete(item)
            self._session.commit()
        except DBAPIError as problem:
            # Nothing was deleted, so stay on the item and say why.
            self._session.rollback()
            Messagebox.show_error(str(problem.orig), "Delete", parent=self._window)
            return

        self._show_table()

    def _list_choices(self) -> dict[str, dict[UUID, str]]:
        """List what can be chosen in the fields that refer to other items.

        Returns:
            What to call each item, by the field's name and the item's id.
        """
        # Series go by name.
        series = select(Series).order_by(Series.name)

        # Books go by series and then placement. SQLite puts those without one first.
        books = (
            select(Book)
            .outerjoin(Series)
            .order_by(Series.name, col(Book.placement), Book.name)
        )

        # Each key is the field that offers these choices.
        return {
            "series_id": {each.id: each.name for each in self._session.exec(series)},
            "book_ids": {each.id: each.label for each in self._session.exec(books)},
        }

    def _describe(
        self, item: Item, choices: Mapping[str, Mapping[UUID, str]]
    ) -> dict[str, Any]:
        """Get the values of an item, with names in place of ids.

        Args:
            item: The item.
            choices: The names, from `_list_choices`.

        Returns:
            The values to show, by the field's name.
        """
        values = item.model_dump(exclude_none=True)

        # A field refers to one item or to a list, shown in the order of the dropdown.
        for key in choices.keys() & values.keys():
            ids = values[key] if isinstance(values[key], list) else [values[key]]
            names = choices[key].items()
            values[key] = ", ".join(name for item_id, name in names if item_id in ids)

        return values
