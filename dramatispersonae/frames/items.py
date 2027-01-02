"""The page that manages one kind of item."""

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
from dramatispersonae.style import LARGE, PAGE
from dramatispersonae.widgets.confirm import confirm_delete
from dramatispersonae.widgets.form import Form
from dramatispersonae.widgets.header import Header
from dramatispersonae.widgets.info import Info
from dramatispersonae.widgets.table import Table

# Every kind of item that the page can manage.
type Item = Series | Book | Character


class Items(ttk.Frame):
    """A table, info and form for one kind of item."""

    def show(
        self,
        title: str,
        model: type[Item],
        session: Session,
        go_home: Callable[[], None],
    ) -> None:
        """Show the table.

        Args:
            title: The title of the page.
            model: The model of the items.
            session: The session of the database that holds them.
            go_home: Called by the Home button.
        """
        self._title = title
        self._model = model
        self._session = session
        self._fields = parse_schema(model)
        self._go_home = go_home
        self.configure(padding=self.winfo_pixels(LARGE), bootstyle=PAGE)
        self._show_table()

    def _show_table(self) -> None:
        """Show every item in a table."""
        self._clear()

        header = Header(self)
        header.show(
            self._title,
            ("Home", "house-door-fill", self._go_home),
            ("New", "plus-lg", self._show_form, "primary"),
        )
        header.pack(fill="x")

        card = ttk.Frame(self, style="Card.TFrame", padding=self.winfo_pixels("10p"))
        card.pack(expand=True, fill="both")

        table = Table(card)

        # Every item gets a row, from the oldest to the newest.
        items = self._session.exec(select(self._model).order_by(col(self._model.id)))
        choices = self._list_choices()
        rows = {item.id: self._describe(item, choices) for item in items}

        table.show(self._fields, rows, on_open=self._show_info)
        table.pack(expand=True, fill="both")

    def _show_info(self, item_id: UUID) -> None:
        """Show one item in full.

        Args:
            item_id: The item's id.
        """
        self._clear()

        header = Header(self)
        header.show(
            "",
            ("Back", "arrow-left", self._show_table),
            ("Delete", "trash3-fill", partial(self._delete, item_id), "danger"),
            ("Edit", "pencil-fill", partial(self._show_form, item_id), "primary"),
        )
        header.pack(fill="x")

        card = ttk.Frame(self, style="Card.TFrame", padding=self.winfo_pixels("15p"))
        card.pack(expand=True, fill="both")

        info = Info(card)
        item = self._session.get_one(self._model, item_id)
        info.show(self._fields, self._describe(item, self._list_choices()))
        info.pack(expand=True, fill="both")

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

        self._clear()

        header = Header(self)
        header.show(title, ("Back", "arrow-left", go_back))
        header.pack(fill="x")

        # A form can be taller than the window.
        card = ttk.Frame(self, style="Card.TFrame", padding=self.winfo_pixels("24p"))
        card.pack(expand=True, fill="both")
        scroller = ttk.ScrolledFrame(card)
        scroller.pack(expand=True, fill="both")

        form = Form(scroller)
        form.show(
            self._model,
            values,
            self._list_choices(),
            partial(self._save, item_id),
            go_back,
        )
        form.pack(anchor="w")

    def _save(self, item_id: UUID | None, entered: dict[str, Any]) -> None:
        """Check an item with Pydantic, save it, then leave the form.

        Args:
            item_id: The id of the item to change, or `None` to add one.
            entered: What was entered, by the field's name.
        """
        # The form shows what is wrong if Pydantic refuses it.
        item = self._model.model_validate(entered)

        # The form only knows the ids of the books, so look up the books.
        if isinstance(item, Character):
            chosen = col(Book.id).in_(entered["book_ids"])
            item.books = [*self._session.exec(select(Book).where(chosen))]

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

        # Go back to where the form was opened from.
        if item_id is None:
            self._show_table()
        else:
            self._show_info(item_id)

    def _delete(self, item_id: UUID) -> None:
        """Delete an item if the user confirms it, then show the rest.

        Args:
            item_id: The item's id.
        """
        item = self._session.get_one(self._model, item_id)

        if confirm_delete(self, item.name):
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
                Messagebox.show_error(str(problem.orig), "Delete", parent=self)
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

    def _clear(self) -> None:
        """Remove what the page shows."""
        for widget in self.winfo_children():
            widget.destroy()
