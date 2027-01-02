"""The parser for JSON schemas."""

from typing import NamedTuple

from pydantic import BaseModel


class FieldSchema(NamedTuple):
    """What the app needs to know about one field."""

    title: str
    description: str  # Empty if it has none.
    type: str  # Such as "string" or "array". Empty if it has none.
    required: bool
    max_length: int | None


def parse_schema(model: type[BaseModel]) -> dict[str, FieldSchema]:
    """Parse the JSON schema of a model.

    Args:
        model: The model.

    Returns:
        What the app uses of each field, by its name and in the model's order.
    """
    # This mode includes computed fields, such as the books of a character.
    schema = model.model_json_schema(mode="serialization")

    fields = {}
    for key, field in schema["properties"].items():
        # These are for the app itself, not for the user to see or fill in.
        if key in ("id", "label"):
            continue

        # An optional field has its type one level down, next to "null".
        options = field.get("anyOf", [field])
        kind = next(option for option in options if option.get("type") != "null")

        fields[key] = FieldSchema(
            title=field["title"],
            description=field.get("description", ""),
            type=kind.get("type", ""),
            # Pydantic lists computed fields as required, but the user can skip them.
            required=key in schema["required"] and "readOnly" not in field,
            max_length=kind.get("maxLength"),
        )

    return fields
