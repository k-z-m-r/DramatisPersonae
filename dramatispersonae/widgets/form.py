"""The form for entering values."""

from collections.abc import Callable, Mapping
from typing import Any

import ttkbootstrap as ttk
from pydantic import ValidationError
from pydantic.json_schema import JsonSchemaValue

from dramatispersonae.style import LABEL_FONT, SMALL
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
            errors = {key: entry.find_error() for key, entry in inputs.items()}

            # Show them all at once, which also clears the ones that were fixed.
            for key, error in errors.items():
                inputs[key].show_error(error)

            message.configure(text="")

            if any(errors.values()):
                return

            # Leave out empty inputs, so that Pydantic fills in their defaults.
            texts = {key: entry.read() for key, entry in inputs.items()}
            entered = {key: text for key, text in texts.items() if text}

            try:
                on_save(entered)
            except ValidationError as error:
                for problem in error.errors():
                    if problem["loc"]:
                        inputs[str(problem["loc"][0])].show_error(problem["msg"])
                    else:
                        message.configure(text=problem["msg"])

        for text, command, style in (
            ("Save", save, "primary"),
            ("Cancel", on_cancel, "neutral outline"),
        ):
            button = ttk.Button(self, text=text, command=command, bootstyle=style)
            button.pack(side="left", padx=(0, SMALL))

        # For rules that no single input breaks, such as two fields that must differ.
        message = ttk.Label(self, bootstyle="danger", font=LABEL_FONT)
        message.pack(side="left")
