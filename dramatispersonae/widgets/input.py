"""The input for one field."""

import math

import ttkbootstrap as ttk
from pydantic.json_schema import JsonSchemaValue

from dramatispersonae.style import LABEL_FONT, SMALL
from dramatispersonae.widgets.boxes import make_box
from dramatispersonae.widgets.caption import Caption


class Input(ttk.Frame):
    """A box to fill in, with a caption above and room for an error below."""

    def show(self, field: JsonSchemaValue, required: bool, value: object) -> None:
        """Lay out the caption, box and error.

        Args:
            field: The JSON schema of the field to ask for.
            required: Whether the box can't be left empty.
            value: The value to start with.
        """
        self._field = field
        self._required = required

        caption = Caption(self)
        caption.show(field, required)
        caption.pack(anchor="w")

        # Text saved before a limit was lowered can be over it, and still has to fit in
        # the box to be shortened.
        text = str(value)
        self._max_length = max(field.get("maxLength", math.inf), len(text))

        self._box = make_box(self, field)
        self._box.show(text, self._accept)
        self._box.pack(fill="x", pady=(SMALL, 0))

        self._error = ttk.Label(self, bootstyle="danger", font=LABEL_FONT)
        self._error.pack(anchor="w", pady=(0, SMALL))

    def read(self) -> str:
        """Read what was entered.

        Returns:
            The text, without any space around it.
        """
        return self._box.read().strip()

    def find_error(self) -> str:
        """Find what is wrong with what was entered.

        Returns:
            The error, or nothing if it can be saved.
        """
        length = len(self.read())
        min_length = self._field.get("minLength", 0)

        if self._required and not length:
            return f"{self._field['title']} is required."

        # An optional field can still be left empty.
        if 0 < length < min_length:
            return f"{self._field['title']} needs at least {min_length} characters."

        return ""

    def show_error(self, error: str) -> None:
        """Show an error below the box.

        Args:
            error: The error, or nothing to clear it.
        """
        self._error.configure(text=error)

    def _accept(self, text: str) -> bool:
        """Accept a change unless it makes the text too long, and show why if not.

        Args:
            text: The text after the change.

        Returns:
            Whether to keep the change.
        """
        if len(text) <= self._max_length:
            self.show_error("")
            return True

        # Name the field's own limit, even if older text made room for more.
        limit = self._field["maxLength"]
        self.show_error(f"{self._field['title']} can't go over {limit} characters.")
        return False
