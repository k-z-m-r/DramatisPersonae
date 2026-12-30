"""The full text of one item."""

from collections.abc import Mapping
from typing import Any

import ttkbootstrap as ttk
from pydantic.json_schema import JsonSchemaValue

from dramatispersonae.style import LABEL_FONT, SMALL, TITLE_FONT


class Info(ttk.ScrolledText):
    """The full text of each field, which scrolls if it is long."""

    def show(self, schema: JsonSchemaValue, values: Mapping[str, Any]) -> None:
        """Show an item, with its first field as the title.

        Args:
            schema: The JSON schema of the item.
            values: The item's values, by the field's name.
        """
        text = self.text
        muted = ttk.Style.get_instance().colors.secondary
        text.tag_configure("title", font=TITLE_FONT, spacing1=SMALL)
        text.tag_configure("label", font=LABEL_FONT, spacing1="18p", spacing3="3p")
        text.tag_configure("muted", foreground=muted)

        fields = schema["properties"]
        first, *rest = fields
        text.insert("end", values.get(first, ""), "title")

        for key in rest:
            label = fields[key]["title"]
            text.insert("end", f"\n{label}\n", ("label", "muted"))

            if value := str(values.get(key, "")):
                text.insert("end", value)
            else:
                text.insert("end", f"No {label.lower()}.", "muted")

        text.configure(state="disabled", wrap="word")
