"""The input for one field."""

import ttkbootstrap as ttk
from pydantic import BaseModel, ValidationError

from dramatispersonae.errors import explain
from dramatispersonae.style import LABEL_FONT, SMALL
from dramatispersonae.widgets.boxes import make_box
from dramatispersonae.widgets.caption import Caption


class Input(ttk.Frame):
    """A box to fill in, with a caption above and room for an error below."""

    def show(self, model: type[BaseModel], key: str, value: object) -> None:
        """Lay out the caption, box and error.

        Args:
            model: The model that the field belongs to.
            key: The field's name.
            value: The value to start with.
        """
        self._model = model
        self._key = key

        schema = model.model_json_schema()
        field = schema["properties"][key]

        caption = Caption(self)
        # The schema leaves out "required" when nothing is.
        caption.show(field, key in schema.get("required", []))
        caption.pack(anchor="w")

        self._box = make_box(self, field)
        self._box.show(str(value), self._accept)
        self._box.pack(fill="x", pady=(SMALL, 0))

        self._error = ttk.Label(self, bootstyle="danger", font=LABEL_FONT)
        self._error.pack(anchor="w", pady=(0, SMALL))

    def read(self) -> str:
        """Read what was entered.

        Returns:
            The text, without any space around it.
        """
        return self._box.read().strip()

    def show_error(self, message: str) -> None:
        """Show an error below the box.

        Args:
            message: What is wrong, or nothing to clear it.
        """
        self._error.configure(text=message)

    def _accept(self, text: str) -> bool:
        """Accept a change unless the model says it makes the text too long.

        Args:
            text: The text after the change.

        Returns:
            Whether to keep the change.
        """
        self.show_error("")

        try:
            self._model.model_validate({self._key: text})
        except ValidationError as invalid:
            for error in invalid.errors():
                # Typing more can still fix any other error, so those wait until Save.
                if error["loc"] == (self._key,) and error["type"] == "string_too_long":
                    self.show_error(explain(error))
                    return False

        return True
