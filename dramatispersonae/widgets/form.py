"""The form for entering values."""

from collections.abc import Callable, Mapping
from typing import Any
from uuid import UUID

import ttkbootstrap as ttk
from pydantic import BaseModel, ValidationError
from sqlalchemy.exc import IntegrityError

from dramatispersonae.errors import explain
from dramatispersonae.schema import parse_schema
from dramatispersonae.style import ERROR, LABEL_FONT, SMALL
from dramatispersonae.widgets.input import Input


class Form(ttk.Frame):
    """An input for each field, with Save and Cancel."""

    def show(
        self,
        model: type[BaseModel],
        values: Mapping[str, Any],
        choices: Mapping[str, Mapping[UUID, str]],
        on_save: Callable[[dict[str, Any]], None],
        on_cancel: Callable[[], None],
    ) -> None:
        """Lay out the inputs and buttons.

        Args:
            model: The model of the item to fill in.
            values: The values to start with, by the field's name.
            choices: The names to choose from in fields that refer to others, by the
                field's name and the item's id.
            on_save: Called with what was entered. It can refuse with a
                `ValidationError` or an `IntegrityError`.
            on_cancel: Called by the Cancel button.
        """
        self._on_save = on_save

        self._inputs: dict[str, Input] = {}
        for key in parse_schema(model):
            self._inputs[key] = Input(self)
            self._inputs[key].show(model, key, values.get(key, ""), choices.get(key))
            self._inputs[key].pack(fill="x")

        for text, command, style in (
            ("Save", self._save, "primary"),
            ("Cancel", on_cancel, "neutral"),
        ):
            button = ttk.Button(self, text=text, command=command, bootstyle=style)
            button.pack(side="left", padx=(0, SMALL))

        # For rules that no single input breaks, such as two fields that must differ. It
        # also points out the other errors, which may be scrolled out of sight.
        self._error = ttk.Label(self, bootstyle=ERROR, font=LABEL_FONT)
        self._error.pack(side="left")

    def _save(self) -> None:
        """Hand over what was entered, or show what is wrong with it."""
        # Leave out empty inputs, so that Pydantic fills in their defaults. An empty
        # list stays, because it was chosen.
        values = {key: entry.read() for key, entry in self._inputs.items()}
        entered = {key: value for key, value in values.items() if value != ""}

        try:
            self._on_save(entered)
        except (ValidationError, IntegrityError) as invalid:
            messages = explain(invalid)
            self._error.configure(text=messages.get("", "Check the fields above."))
            for key, entry in self._inputs.items():
                entry.show_error(messages.get(key, ""))
