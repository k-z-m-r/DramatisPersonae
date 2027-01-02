"""The pages that manage one kind of item."""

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

from dramatispersonae.models.item import Item
from dramatispersonae.schema import parse_schema
from dramatispersonae.widgets.form import Form
from dramatispersonae.widgets.info import add_info
from dramatispersonae.widgets.page import Page
from dramatispersonae.widgets.table import Table


class Items:
    """The table, info and form for one kind of item, each on a page of its own."""

    def __init__(
        self,
        window: tk.Misc,
        title: str,
        model: type[Item],
        engine: Engine,
        go_home: Callable[[], None],
    ) -> None:
        """Show the table.

        Args:
            window: The app's main window.
            title: The title of the table.
            model: The model of the items.
            engine: The engine of the database that holds them.
            go_home: Called by the Home button.
        """
        self._window = window
        self._title = title
        self._model = model
        self._engine = engine
        self._fields = parse_schema(model)
        self._go_home = go_home
        self._show_table()

    def _load_labels(self, session: Session) -> dict[str, dict[UUID, str]]:
        """Load what to call the items that some fields refer to.

        Args:
            session: A session of the database.

        Returns:
            The labels, by the field's name and the item's id.
        """
        references = self._model.references.items()
        return {key: model.load_labels(session) for key, model in references}

    def _show_table(self) -> None:
        """Show every item in a table."""
        with Session(self._engine) as session:
            labels = self._load_labels(session)
            rows = {
                item.id: item.describe(labels) for item in self._model.load(session)
            }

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
        with Session(self._engine) as session:
            item = session.get_one(self._model, item_id)
            values = item.describe(self._load_labels(session))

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
        with Session(self._engine) as session:
            labels = self._load_labels(session)

            if item_id is None:
                title = f"New {self._model.__name__}"
                # The form starts empty, and Pydantic fills in any defaults on save.
                values = {}
                go_back = self._show_table
            else:
                title = f"Edit {self._model.__name__}"
                item = session.get_one(self._model, item_id)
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
        form = Form(scroller, self._model, values, labels, save, go_back)
        form.pack(anchor="w")

    def _save(self, item_id: UUID | None, entered: Mapping[str, Any]) -> None:
        """Check what was entered with Pydantic, then save it.

        Args:
            item_id: The id of the item to change, or `None` to add one.
            entered: What was entered, by the field's name.
        """
        item = self._model.model_validate(entered)

        # An edited item keeps its id, so that it replaces the saved one.
        if item_id is not None:
            item.id = item_id

        # Pydantic leaves computed fields out, so set the ones that were filled in.
        for key in self._model.model_computed_fields.keys() & entered.keys():
            setattr(item, key, entered[key])

        # This saves everything at the end, or nothing if there is an error.
        with Session(self._engine) as session, session.begin():
            item.create(session)

    def _delete(self, item_id: UUID) -> None:
        """Delete an item if the user confirms it, then show the rest.

        Args:
            item_id: The item's id.
        """
        with Session(self._engine) as session:
            item = session.get_one(self._model, item_id)

        answer = Messagebox.yesno(
            f"Are you sure you want to delete {item.name}?",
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
