"""The form for entering values."""

from collections.abc import Callable, Mapping
from typing import Any

import ttkbootstrap as ttk
from pydantic import BaseModel, ValidationError

from dramatispersonae.errors import explain
from dramatispersonae.style import LABEL_FONT, SMALL
from dramatispersonae.widgets.input import Input


class Form(ttk.Frame):
    """An input for each field, with Save and Cancel."""

    def show(
        self,
        model: type[BaseModel],
        values: Mapping[str, Any],
        on_save: Callable[[dict[str, str]], None],
        on_cancel: Callable[[], None],
    ) -> None:
        """Lay out the inputs and buttons.

        Args:
            model: The model of the item to fill in.
            values: The values to start with, by the field's name.
            on_save: Called with what was entered. It can refuse with a
                `ValidationError`.
            on_cancel: Called by the Cancel button.
        """
        self._on_save = on_save

        self._inputs: dict[str, Input] = {}
        for key in model.model_json_schema()["properties"]:
            self._inputs[key] = Input(self)
            self._inputs[key].show(model, key, values.get(key, ""))
            self._inputs[key].pack(fill="x")

        for text, command, style in (
            ("Save", self._save, "primary"),
            ("Cancel", on_cancel, "neutral outline"),
        ):
            button = ttk.Button(self, text=text, command=command, bootstyle=style)
            button.pack(side="left", padx=(0, SMALL))

        # For rules that no single input breaks, such as two fields that must differ.
        self._error = ttk.Label(self, bootstyle="danger", font=LABEL_FONT)
        self._error.pack(side="left")

    def _save(self) -> None:
        """Hand over what was entered, or show what is wrong with it."""
        # Clear the errors from the last try.
        self._error.configure(text="")
        for entry in self._inputs.values():
            entry.show_error("")

        # Leave out empty inputs, so that Pydantic fills in their defaults.
        texts = {key: entry.read() for key, entry in self._inputs.items()}
        entered = {key: text for key, text in texts.items() if text}

        try:
            self._on_save(entered)
        except ValidationError as invalid:
            for error in invalid.errors():
                if error["loc"]:
                    self._inputs[str(error["loc"][0])].show_error(explain(error))
                else:
                    self._error.configure(text=explain(error))
