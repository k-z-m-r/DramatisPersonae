"""The input for one field."""

import tkinter as tk
from collections.abc import Mapping
from uuid import UUID

import ttkbootstrap as ttk
from pydantic import BaseModel, ValidationError

from dramatispersonae.errors import explain
from dramatispersonae.schema import parse_schema
from dramatispersonae.style import ERROR, LABEL_FONT, SMALL
from dramatispersonae.widgets.boxes import make_box
from dramatispersonae.widgets.caption import Caption


class Input(ttk.Frame):
    """A box to fill in, with a caption above and room for an error below."""

    def show(
        self,
        model: type[BaseModel],
        key: str,
        value: object,
        choices: Mapping[UUID, str] | None,
    ) -> None:
        """Lay out the caption, box and error.

        Args:
            model: The model that the field belongs to.
            key: The field's name.
            value: The value to start with.
            choices: The names to choose from, by id, if the field refers to others.
        """
        self._model = model
        self._key = key

        field = parse_schema(model)[key]

        caption = Caption(self)
        caption.show(field)
        caption.pack(anchor="w")

        self._box = make_box(self, field, value, choices)
        self._box.pack(fill="x", pady=(SMALL, 0))

        # Opening a dropdown's list counts as leaving it, so check again after a choice.
        for sequence in ("<FocusOut>", "<<ComboboxSelected>>"):
            self._box.bind(sequence, self._check)

        self._error = ttk.Label(self, bootstyle=ERROR, font=LABEL_FONT)
        self._error.pack(anchor="w", pady=(0, SMALL))

    def read(self) -> str | UUID | list[UUID]:
        """Read what was entered.

        Returns:
            The text without any space around it, an id, or a list of ids.
        """
        return self._box.read()

    def show_error(self, message: str) -> None:
        """Show an error below the box.

        Args:
            message: What is wrong, or nothing to clear it.
        """
        self._error.configure(text=message)

    def _check(self, _: tk.Event) -> None:
        """Show what the model finds wrong with what was entered, if anything."""
        value = self.read()

        try:
            self._model.model_validate({} if value == "" else {self._key: value})
        except ValidationError as invalid:
            # The other fields are missing here, so only look at this one.
            self.show_error(explain(invalid).get(self._key, ""))
        else:
            self.show_error("")
