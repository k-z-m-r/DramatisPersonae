"""The full text of one item."""

from collections.abc import Mapping, Sequence

import ttkbootstrap as ttk

from dramatispersonae.schemas.fields import Field
from dramatispersonae.style import LABEL_FONT, SMALL, TITLE_FONT


class Info(ttk.ScrolledText):
    """The full text of each field, which scrolls if it is long."""

    def show(self, fields: Sequence[Field], values: Mapping[str, str]) -> None:
        """Show an item, with its first field as the title.

        Args:
            fields: The fields to show, from top to bottom.
            values: The text of each field, by its key.
        """
        text = self.text
        muted = ttk.Style.get_instance().colors.secondary
        text.tag_configure("title", font=TITLE_FONT, spacing1=SMALL)
        text.tag_configure("label", font=LABEL_FONT, spacing1="18p", spacing3="3p")
        text.tag_configure("muted", foreground=muted)

        title, *rest = fields
        text.insert("end", values[title.key], "title")

        for field in rest:
            text.insert("end", f"\n{field.label}\n", ("label", "muted"))
            if values[field.key]:
                text.insert("end", values[field.key])
            else:
                text.insert("end", f"No {field.label.lower()}.", "muted")

        text.configure(state="disabled", wrap="word")
