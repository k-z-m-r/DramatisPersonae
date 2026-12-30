"""The form for entering values."""

from collections.abc import Callable, Mapping, Sequence
from functools import partial

import ttkbootstrap as ttk

from dramatispersonae.schemas.fields import Field, find_errors
from dramatispersonae.style import SMALL


class Form(ttk.Frame):
    """A label, input and error for each field, with Save and Cancel."""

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
        error_labels = {}

        for field in fields:
            name = ttk.Label(
                self, text=field.label, bootstyle="secondary", font="TkHeadingFont"
            )
            name.pack(anchor="w")

            inputs[field.key] = self._add_input(field, values.get(field.key, ""))

            error = ttk.Label(self, bootstyle="danger", font="TkHeadingFont")
            error.pack(anchor="w", pady=(0, SMALL))
            error_labels[field.key] = error

        def save() -> None:
            """Hand over the values, or show what is wrong under each input."""
            entered = {key: read().strip() for key, read in inputs.items()}
            errors = find_errors(fields, entered)

            for key, label in error_labels.items():
                label.configure(text=errors.get(key, ""))

            if not errors:
                on_save(entered)

        for text, command, style in (
            ("Save", save, "primary"),
            ("Cancel", on_cancel, "neutral outline"),
        ):
            button = ttk.Button(self, text=text, command=command, bootstyle=style)
            button.pack(side="left", padx=(0, SMALL))

    def _add_input(self, field: Field, value: str) -> Callable[[], str]:
        """Add the input for a field.

        Args:
            field: The field to ask for.
            value: The text to start with.

        Returns:
            A function that reads the text in the input.
        """
        if field.multiline:
            box = ttk.Text(self, width=64, height=6, wrap="word")
            read = partial(box.get, "1.0", "end")
        else:
            box = ttk.Entry(self, width=64)
            read = box.get

        box.insert("end", value)
        box.pack(fill="x", pady=(SMALL, 0))
        return read
