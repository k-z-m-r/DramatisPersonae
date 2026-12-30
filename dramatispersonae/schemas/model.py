"""The description of a kind of item."""

from collections.abc import Mapping, Sequence
from typing import NamedTuple

from dramatispersonae.schemas.fields import Field


class Model(NamedTuple):
    """One kind of item, whose first field is its name."""

    title: str
    fields: Sequence[Field]

    def get_name(self, values: Mapping[str, str]) -> str:
        """Get the name of an item.

        Args:
            values: The item's values, by field key.

        Returns:
            The text of the item's first field.
        """
        return values[self.fields[0].key]
