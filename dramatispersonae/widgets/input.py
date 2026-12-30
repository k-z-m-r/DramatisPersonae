"""The input for one field."""

from functools import partial

import ttkbootstrap as ttk
from pydantic.json_schema import JsonSchemaValue

from dramatispersonae.style import LABEL_FONT, SMALL

# A field that can hold more characters than this gets several lines.
LONG = 200


class Input(ttk.Frame):
    """A box to type in, with a label above and room for an error below."""

    def show(self, field: JsonSchemaValue, required: bool, value: object) -> None:
        """Lay out the label, box and error.

        Args:
            field: The JSON schema of the field to ask for.
            required: Whether the box can't be left empty.
            value: The value to start with.
        """
        self._field = field
        self._required = required

        title = f"{field['title']} *" if required else field["title"]
        label = ttk.Label(self, text=title, bootstyle="secondary", font=LABEL_FONT)
        label.pack(anchor="w")

        if field.get("maxLength", 0) > LONG:
            box = ttk.Text(self, width=64, height=6, wrap="word")
            box.insert("end", str(value))
            self._read = partial(box.get, "1.0", "end-1c")
        else:
            box = ttk.Entry(self, width=64)
            box.insert("end", str(value))
            self._read = box.get
        box.pack(fill="x", pady=(SMALL, 0))

        self._error = ttk.Label(self, bootstyle="danger", font=LABEL_FONT)
        self._error.pack(anchor="w", pady=(0, SMALL))

    def read(self) -> str:
        """Read what was entered.

        Returns:
            The text, without any space around it.
        """
        return self._read().strip()

    def check(self) -> bool:
        """Check that nothing required is missing, and show an error if not.

        Returns:
            Whether nothing is wrong.
        """
        missing = self._required and not self.read()
        self.show_error(f"{self._field['title']} is required." if missing else "")
        return not missing

    def show_error(self, error: str) -> None:
        """Show what is wrong with what was entered.

        Args:
            error: The error, or nothing to clear it.
        """
        self._error.configure(text=error)
