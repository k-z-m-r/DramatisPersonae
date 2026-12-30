"""The input for one field."""

import math

import ttkbootstrap as ttk
from pydantic.json_schema import JsonSchemaValue

from dramatispersonae.style import LABEL_FONT, SMALL
from dramatispersonae.widgets.boxes import make_box


class Input(ttk.Frame):
    """A box that refuses what its field doesn't allow, and says why below."""

    def show(self, field: JsonSchemaValue, required: bool, value: object) -> None:
        """Lay out the label, hint, box and error.

        Args:
            field: The JSON schema of the field to ask for.
            required: Whether the box can't be left empty.
            value: The value to start with.
        """
        self._field = field
        self._required = required

        top = ttk.Frame(self)
        top.pack(anchor="w")

        label = ttk.Label(
            top, text=field["title"], bootstyle="secondary", font=LABEL_FONT
        )
        label.pack(side="left")

        if required:
            star = ttk.Label(top, text="*", bootstyle="danger", font=LABEL_FONT)
            star.pack(side="left")

        if hint := field.get("description"):
            icon = ttk.Label(top, bootstyle="secondary")
            ttk.apply_icon(icon, "info-circle", size=12)
            icon.pack(side="left", padx=(SMALL, 0))
            ttk.ToolTip(icon, text=hint, bootstyle="inverse secondary")

        text = str(value)
        # Saved text can be longer than a limit that was lowered since, and has to fit
        # for it to be shortened.
        self._longest = max(field.get("maxLength", math.inf), len(text))
        self._box = make_box(self, field)
        self._box.show(text, self._fits)
        self._box.pack(fill="x", pady=(SMALL, 0))

        self._error = ttk.Label(self, bootstyle="danger", font=LABEL_FONT)
        self._error.pack(anchor="w", pady=(0, SMALL))

    def read(self) -> str:
        """Read what was entered.

        Returns:
            The text, without any space around it.
        """
        return self._box.read().strip()

    def check(self) -> bool:
        """Check that enough was entered, and show an error if not.

        Returns:
            Whether nothing is wrong.
        """
        length = len(self.read())
        shortest = self._field.get("minLength", 0)

        error = ""
        if self._required and not length:
            error = f"{self._field['title']} is required."
        elif 0 < length < shortest:
            error = f"{self._field['title']} needs at least {shortest} characters."

        self.show_error(error)
        return not error

    def show_error(self, error: str) -> None:
        """Show what is wrong with what was entered.

        Args:
            error: The error, or nothing to clear it.
        """
        self._error.configure(text=error)

    def _fits(self, text: str) -> bool:
        """Check that text is not too long, and show an error if it is.

        Args:
            text: The text the box would hold.

        Returns:
            Whether the box can hold it.
        """
        error = ""
        if len(text) > self._longest:
            longest = self._field["maxLength"]
            error = f"{self._field['title']} can't go over {longest} characters."

        self.show_error(error)
        return not error
