"""The caption above an input."""

import ttkbootstrap as ttk
from pydantic.json_schema import JsonSchemaValue

from dramatispersonae.style import LABEL_FONT, SMALL


class Caption(ttk.Frame):
    """A field's title, with a star if it is required and an icon with its hint."""

    def show(self, field: JsonSchemaValue, required: bool) -> None:
        """Lay out the title, star and icon.

        Args:
            field: The JSON schema of the field.
            required: Whether to show the star.
        """
        title = ttk.Label(
            self, text=field["title"], bootstyle="secondary", font=LABEL_FONT
        )
        title.pack(side="left")

        if required:
            star = ttk.Label(self, text="*", bootstyle="danger", font=LABEL_FONT)
            star.pack(side="left")

        if hint := field.get("description"):
            # The icon takes the label's color, so it follows the theme.
            icon = ttk.Label(self, bootstyle="secondary")
            ttk.apply_icon(icon, "info-circle", size=12)
            icon.pack(side="left", padx=(SMALL, 0))

            ttk.ToolTip(icon, text=hint, bootstyle="inverse secondary")
