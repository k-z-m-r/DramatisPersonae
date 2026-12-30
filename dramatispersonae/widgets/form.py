"""The form for entering values."""

from collections.abc import Callable, Mapping
from typing import Any

import ttkbootstrap as ttk
from pydantic import ValidationError
from pydantic.json_schema import JsonSchemaValue

from dramatispersonae.style import SMALL
from dramatispersonae.widgets.input import Input


class Form(ttk.Frame):
    """An input for each field, with Save and Cancel."""

    def show(
        self,
        schema: JsonSchemaValue,
        values: Mapping[str, Any],
        on_save: Callable[[dict[str, str]], None],
        on_cancel: Callable[[], None],
    ) -> None:
        """Lay out the inputs and buttons.

        Args:
            schema: The JSON schema of the item to fill in.
            values: The values to start with, by the field's name.
            on_save: Called with what was entered, once the form finds nothing wrong. It
                can still refuse with a `ValidationError`.
            on_cancel: Called by the Cancel button.
        """
        # The schema leaves this out when nothing is required.
        required = schema.get("required", [])
        inputs: dict[str, Input] = {}
        for key, field in schema["properties"].items():
            inputs[key] = Input(self)
            inputs[key].show(field, key in required, values.get(key, ""))
            inputs[key].pack(fill="x")

        def save() -> None:
            """Hand over what was entered, or show what is wrong under each input."""
            # Check every input first, so that all the errors show at once.
            checks = [box.check() for box in inputs.values()]
            if not all(checks):
                return

            # Without the empty inputs, their fields get their defaults.
            entered = {key: text for key, box in inputs.items() if (text := box.read())}
            try:
                on_save(entered)
            except ValidationError as error:
                for problem in error.errors():
                    inputs[str(problem["loc"][0])].show_error(problem["msg"])

        for text, command, style in (
            ("Save", save, "primary"),
            ("Cancel", on_cancel, "neutral outline"),
        ):
            button = ttk.Button(self, text=text, command=command, bootstyle=style)
            button.pack(side="left", padx=(0, SMALL))
