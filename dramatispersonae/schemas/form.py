"""The form for entering values."""

from collections.abc import Callable, Mapping, Sequence

import ttkbootstrap as ttk

from dramatispersonae.schemas.fields import Field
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
            on_save: Called with the text of each field, once none are missing.
            on_cancel: Called by the Cancel button.
        """
        inputs = {}
        errors = {}

        for field in fields:
            ttk.Label(
                self, text=field.label, bootstyle="secondary", font="TkHeadingFont"
            ).pack(anchor="w")
            inputs[field.key] = self._add_input(field, values.get(field.key, ""))
            errors[field.key] = ttk.Label(
                self, bootstyle="danger", font="TkHeadingFont"
            )
            errors[field.key].pack(anchor="w", pady=(0, SMALL))

        def save() -> None:
            """Hand over the values, or show an error under each missing one."""
            entered = {key: read().strip() for key, read in inputs.items()}
            missing = [f for f in fields if f.required and not entered[f.key]]

            for field in fields:
                error = f"{field.label} is required." if field in missing else ""
                errors[field.key].configure(text=error)

            if not missing:
                on_save(entered)

        ttk.Button(self, text="Save", command=save, bootstyle="primary").pack(
            side="left"
        )
        ttk.Button(
            self, text="Cancel", command=on_cancel, bootstyle="neutral outline"
        ).pack(side="left", padx=SMALL)

    def _add_input(self, field: Field, value: str) -> Callable[[], str]:
        """Add the input for a field, and give back what reads its text."""
        if not field.multiline:
            entry = ttk.Entry(self, width=64)
            entry.insert(0, value)
            entry.pack(fill="x", pady=(SMALL, 0))
            return entry.get

        text = ttk.Text(self, width=64, height=6, wrap="word")
        text.insert("1.0", value)
        text.pack(fill="x", pady=(SMALL, 0))

        return lambda: text.get("1.0", "end")
