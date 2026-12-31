"""The caption above an input."""

import ttkbootstrap as ttk

from dramatispersonae.schema import FieldSchema
from dramatispersonae.style import LABEL_FONT, SMALL


class Caption(ttk.Frame):
    """A field's title, with a star if it is required and an icon with its hint."""

    def show(self, field: FieldSchema) -> None:
        """Lay out the title, star and icon.

        Args:
            field: The schema of the field.
        """
        title = ttk.Label(
            self, text=field.title, bootstyle="secondary", font=LABEL_FONT
        )
        title.pack(side="left")

        if field.required:
            star = ttk.Label(self, text="*", bootstyle="danger", font=LABEL_FONT)
            star.pack(side="left")

        if field.description:
            # The icon takes the label's color, so it follows the theme.
            icon = ttk.Label(self, bootstyle="secondary")
            ttk.apply_icon(icon, "info-circle", size=12)
            icon.pack(side="left", padx=(SMALL, 0))

            ttk.ToolTip(icon, text=field.description, bootstyle="inverse secondary")
