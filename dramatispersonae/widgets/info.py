"""The full text of one item."""

from collections.abc import Mapping
from typing import Any

import ttkbootstrap as ttk

from dramatispersonae.schema import FieldSchema
from dramatispersonae.style import LABEL_FONT, SMALL, TITLE, TITLE_FONT


def add_info(
    parent: ttk.Frame, fields: Mapping[str, FieldSchema], values: Mapping[str, Any]
) -> None:
    """Fill a widget with the text of an item, which scrolls if it is long.

    Args:
        parent: The widget to fill.
        fields: The schema of each field, by its name. The first one is the title.
        values: The item's values, by the field's name.
    """
    info = ttk.ScrolledText(parent, wrap="word")
    info.pack(expand=True, fill="both")

    text = info.text

    # Text in this widget gets its look from tags.
    colors = ttk.Style.get_instance().colors
    text.tag_configure(
        "title", font=TITLE_FONT, foreground=colors.get(TITLE), spacing1=SMALL
    )
    text.tag_configure("label", font=LABEL_FONT, spacing1="18p", spacing3="3p")
    text.tag_configure("muted", foreground=colors.secondary)

    first, *rest = fields
    text.insert("end", values.get(first, ""), "title")

    for key in rest:
        label = fields[key].title
        text.insert("end", f"\n{label}\n", "label")

        if value := str(values.get(key, "")):
            text.insert("end", value)
        else:
            text.insert("end", f"No {label.lower()}.", "muted")

    text.configure(state="disabled")
