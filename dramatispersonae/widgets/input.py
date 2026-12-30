"""The input for one field."""

from functools import partial

import ttkbootstrap as ttk

from dramatispersonae.style import LABEL_FONT, SMALL
from dramatispersonae.widgets.fields import Field


class Input(ttk.Frame):
    """A box to type in, with a label above and room for an error below."""

    def show(self, field: Field, value: str) -> None:
        """Lay out the label, box and error.

        Args:
            field: The field to ask for.
            value: The text to start with.
        """
        label = ttk.Label(
            self, text=field.label, bootstyle="secondary", font=LABEL_FONT
        )
        label.pack(anchor="w")

        if field.multiline:
            box = ttk.Text(self, width=64, height=6, wrap="word")
            self._read = partial(box.get, "1.0", "end")
        else:
            box = ttk.Entry(self, width=64)
            self._read = box.get
        box.insert("end", value)
        box.pack(fill="x", pady=(SMALL, 0))

        self._error = ttk.Label(self, bootstyle="danger", font=LABEL_FONT)
        self._error.pack(anchor="w", pady=(0, SMALL))

    def read(self) -> str:
        """Read what was entered.

        Returns:
            The text, without any space around it.
        """
        return self._read().strip()

    def show_error(self, error: str) -> None:
        """Show what is wrong with what was entered.

        Args:
            error: The error, or nothing to clear it.
        """
        self._error.configure(text=error)
