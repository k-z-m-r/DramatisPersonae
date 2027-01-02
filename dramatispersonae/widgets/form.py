"""The form for entering values."""

import tkinter as tk
from collections.abc import Callable, Mapping
from functools import partial
from typing import Any
from uuid import UUID

import ttkbootstrap as ttk
from pydantic import BaseModel, ValidationError
from sqlalchemy.exc import DBAPIError, NoResultFound

from dramatispersonae.errors import explain
from dramatispersonae.schema import FieldSchema, parse_schema
from dramatispersonae.style import ERROR, LABEL_FONT, SMALL
from dramatispersonae.widgets.boxes import make_box


class Form(ttk.Frame):
    """A box for each field, with Save and Cancel."""

    def __init__(
        self,
        parent: tk.Misc,
        model: type[BaseModel],
        values: Mapping[str, Any],
        labels: Mapping[str, Mapping[UUID, str]],
        on_save: Callable[[dict[str, Any]], None],
        on_close: Callable[[], None],
    ) -> None:
        """Lay out the boxes and buttons.

        Args:
            parent: The widget to put it in.
            model: The model of the item to fill in.
            values: The values or items to start with, by the field's name.
            labels: The labels to choose from in fields that refer to others, by the
                field's name and the item's id.
            on_save: Called with what was entered. It can refuse with any error
                that `explain` knows.
            on_close: Called once the item is saved, and by the Cancel button.
        """
        super().__init__(parent)
        self._model = model
        self._on_save = on_save
        self._on_close = on_close
        self._boxes = {}
        self._errors = {}

        # Each field has a caption, a box, and room for an error below it.
        for key, field in parse_schema(model).items():
            _add_caption(self, field)

            box = make_box(self, field, values.get(key, ""), labels.get(key))
            box.pack(fill="x", pady=(SMALL, 0))
            self._boxes[key] = box

            # Opening a dropdown's list counts as leaving it, so check again after a
            # choice.
            for sequence in ("<FocusOut>", "<<ComboboxSelected>>"):
                box.bind(sequence, partial(self._check, key))

            error = ttk.Label(self, bootstyle=ERROR, font=LABEL_FONT)
            error.pack(anchor="w", pady=(0, SMALL))
            self._errors[key] = error

        for text, command, style in (
            ("Save", self._save, "primary"),
            ("Cancel", on_close, "neutral"),
        ):
            button = ttk.Button(self, text=text, command=command, bootstyle=style)
            button.pack(side="left", padx=(0, SMALL))

        # For rules that no single field breaks, such as two fields that must differ. It
        # also points out the other errors, which may be scrolled out of sight.
        error = ttk.Label(self, bootstyle=ERROR, font=LABEL_FONT)
        error.pack(side="left")
        self._errors[""] = error

    def _read(self) -> dict[str, Any]:
        """Read what was entered.

        Returns:
            The text, id or list of ids in each box, by the field's name.
        """
        values = {key: box.read() for key, box in self._boxes.items()}

        # Leave out empty boxes, so that Pydantic fills in their defaults. An empty list
        # stays, because it was chosen.
        return {key: value for key, value in values.items() if value != ""}

    def _check(self, key: str, _: tk.Event) -> None:
        """Show what the model finds wrong with one field, if anything.

        Args:
            key: The field's name.
        """
        messages = {}
        try:
            self._model.model_validate(self._read())
        except ValidationError as invalid:
            messages = explain(invalid)

        self._errors[key].configure(text=messages.get(key, ""))

    def _save(self) -> None:
        """Hand over what was entered and close, or show what is wrong with it."""
        try:
            self._on_save(self._read())
        except (ValidationError, DBAPIError, NoResultFound) as invalid:
            messages = {"": "Check the fields above.", **explain(invalid)}
            for key, error in self._errors.items():
                error.configure(text=messages.get(key, ""))
        else:
            self._on_close()


def _add_caption(parent: ttk.Frame, field: FieldSchema) -> None:
    """Add a field's title, with a star if it is required and an icon with its hint.

    Args:
        parent: The widget to put it in.
        field: The schema of the field.
    """
    caption = ttk.Frame(parent)
    caption.pack(anchor="w")

    ttk.Label(caption, text=field.title, font=LABEL_FONT).pack(side="left")

    if field.required:
        star = ttk.Label(caption, text="*", bootstyle=ERROR, font=LABEL_FONT)
        star.pack(side="left")

    if field.description:
        # The icon takes the label's color, so it follows the theme.
        icon = ttk.Label(caption, bootstyle="secondary")
        ttk.apply_icon(icon, "info-circle", size=12)
        icon.pack(side="left", padx=(SMALL, 0))

        ttk.ToolTip(icon, text=field.description, bootstyle="@secondary")
