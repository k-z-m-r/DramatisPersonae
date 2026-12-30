"""The fields that forms, tables and info are built from."""

from typing import NamedTuple


class Field(NamedTuple):
    """One value to ask for in a form and show in a table or info."""

    key: str
    label: str
    required: bool = False
    multiline: bool = False
