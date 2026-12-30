"""The form for entering values."""

from collections.abc import Callable, Mapping, Sequence

import ttkbootstrap as ttk

from dramatispersonae.schemas.fields import Field, find_errors
from dramatispersonae.schemas.input import Input
from dramatispersonae.style import SMALL


class Form(ttk.Frame):
    """An input for each field, with Save and Cancel."""

    def show(
        self,
        fields: Sequence[Field],
        values: Mapping[str, str],
        on_save: Callable[[dict[str, str]], None],
        on_cancel: Callable[[], None],
    ) -> None:
        """Lay out the fields and buttons.

        Args:
            fields: The fields to ask for, from top to bottom.
            values: The text to start with, by field key.
            on_save: Called with the text of each field, once nothing is wrong.
            on_cancel: Called by the Cancel button.
        """
        inputs = {}
        for field in fields:
            inputs[field.key] = Input(self)
            inputs[field.key].show(field, values.get(field.key, ""))
            inputs[field.key].pack(fill="x")

        def save() -> None:
            """Hand over the values, or show what is wrong under each input."""
            entered = {key: box.read() for key, box in inputs.items()}
            errors = find_errors(fields, entered)

            for key, box in inputs.items():
                box.show_error(errors.get(key, ""))

            if not errors:
                on_save(entered)

        for text, command, style in (
            ("Save", save, "primary"),
            ("Cancel", on_cancel, "neutral outline"),
        ):
            button = ttk.Button(self, text=text, command=command, bootstyle=style)
            button.pack(side="left", padx=(0, SMALL))
