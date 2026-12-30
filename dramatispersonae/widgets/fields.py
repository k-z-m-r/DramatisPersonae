"""The fields that forms, tables and info are built from."""

from collections.abc import Mapping, Sequence
from typing import NamedTuple


class Field(NamedTuple):
    """One value to ask for in a form and show in a table or info."""

    key: str
    label: str
    required: bool = False
    multiline: bool = False


def find_errors(fields: Sequence[Field], values: Mapping[str, str]) -> dict[str, str]:
    """Check the values entered for some fields.

    Args:
        fields: The fields to check.
        values: The text of each field, by its key.

    Returns:
        What is wrong with each field that has a problem, by its key.
    """
    return {
        field.key: f"{field.label} is required."
        for field in fields
        if field.required and not values[field.key]
    }
