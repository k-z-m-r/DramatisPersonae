"""The pages for one kind of item."""

import tkinter as tk
from collections.abc import Callable, Mapping
from functools import partial
from typing import Any
from uuid import UUID

import ttkbootstrap as ttk
from sqlalchemy import Engine
from sqlalchemy.exc import DBAPIError
from sqlmodel import Session
from ttkbootstrap.dialogs import Messagebox

from dramatispersonae.models import Item, ItemNew
from dramatispersonae.schema import parse_schema
from dramatispersonae.widgets.form import Form
from dramatispersonae.widgets.info import add_info
from dramatispersonae.widgets.page import Page
from dramatispersonae.widgets.table import Table


class Catalog:
    """The table, info and form for one kind of item, each on a page of its own."""

    def __init__(
        self,
        window: tk.Misc,
        title: str,
        model: type[Item],
        new_model: type[ItemNew],
        engine: Engine,
        go_home: Callable[[], None],
    ) -> None:
        """Show the table.

        Args:
            window: The app's main window.
            title: The title of the table.
            model: The model of the saved items.
            new_model: The model that the form fills in.
            engine: The engine of the database that holds them.
            go_home: Called by the Home button.
        """
        self._window = window
        self._title = title
        self._model = model
        self._new_model = new_model
        self._engine = engine

        # The table and the info page show the same fields as the form.
        self._fields = parse_schema(new_model)

        self._go_home = go_home
        self._show_table()

    def _show_table(self) -> None:
        """Show every item in a table."""
        with Session(self._engine) as session:
            labels = self._model.load_labels(session)
            rows = [item.describe(labels) for item in self._model.load(session)]

        page = Page(self._window)
        page.add_header(
            self._title,
            ("Home", "house-door-fill", self._go_home),
            ("New", "plus-lg", self._show_form, "primary"),
        )

        card = ttk.Frame(page, style="Card.TFrame", padding=page.winfo_pixels("10p"))
        card.pack(expand=True, fill="both")

        rows_by_id = {row["id"]: row for row in rows}
        Table(card, self._fields, rows_by_id, on_open=self._show_info)

    def _show_info(self, item_id: UUID) -> None:
        """Show one item in full.

        Args:
            item_id: The item's id.
        """
        with Session(self._engine) as session:
            item = session.get_one(self._model, item_id)
            values = item.describe(self._model.load_labels(session))

        delete = partial(self._delete, item_id, values["name"])

        page = Page(self._window)
        page.add_header(
            "",
            ("Back", "arrow-left", self._show_table),
            ("Delete", "trash3-fill", delete, "danger"),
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
        with Session(self._engine) as session:
            labels = self._model.load_labels(session)

            if item_id is None:
                title = f"New {self._model.__name__}"

                # The form starts empty, and Pydantic fills in any defaults on save.
                values = {}

                go_back = self._show_table
            else:
                title = f"Edit {self._model.__name__}"
                item = session.get_one(self._model, item_id)

                # A dump leaves out relationships, so add the items they hold.
                values = item.model_dump(exclude_none=True)
                values |= {key: getattr(item, key) for key in labels}

                go_back = partial(self._show_info, item_id)

        page = Page(self._window)
        page.add_header(title, ("Back", "arrow-left", go_back))

        card = ttk.Frame(page, style="Card.TFrame", padding=page.winfo_pixels("24p"))
        card.pack(expand=True, fill="both")

        # A form can be taller than the window.
        scroller = ttk.ScrolledFrame(card)
        scroller.pack(expand=True, fill="both")

        save = partial(self._save, item_id)
        form = Form(scroller, self._new_model, values, labels, save, go_back)
        form.pack(anchor="w")

    def _save(self, item_id: UUID | None, entered: Mapping[str, Any]) -> None:
        """Check what was entered with Pydantic, then save it.

        Args:
            item_id: The id of the item to change, or `None` to add one.
            entered: What was entered, by the field's name.
        """
        # An edited item keeps its id, so that it replaces the saved one.
        values = entered if item_id is None else {**entered, "id": item_id}
        new = self._new_model.model_validate(values)

        # This saves everything at the end, or nothing if there is an error.
        with Session(self._engine) as session, session.begin():
            # Saving an item that another copy of the app deleted would bring it back.
            if item_id is not None:
                session.get_one(self._model, item_id)

            new.create(session)

    def _delete(self, item_id: UUID, name: str) -> None:
        """Delete an item if the user confirms it, then show the rest.

        Args:
            item_id: The item's id.
            name: What the item is called.
        """
        answer = Messagebox.yesno(
            f"Are you sure you want to delete {name}?",
            "Delete",
            parent=self._window,
            buttons=["No", "Yes"],
            default="No",
            icon="exclamation-triangle",
            # Otherwise the answer is in the language of the computer.
            localize=False,
        )

        if answer != "Yes":
            return

        try:
            with Session(self._engine) as session, session.begin():
                session.get_one(self._model, item_id).delete(session)
        except DBAPIError as problem:
            # Nothing was deleted, so stay on the item and say why.
            Messagebox.show_error(str(problem.orig), "Delete", parent=self._window)
            return

        self._show_table()
