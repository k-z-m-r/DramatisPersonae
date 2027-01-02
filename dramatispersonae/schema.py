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
    schema = model.model_json_schema()

    fields = {}
    for key, field in schema["properties"].items():
        # The id is for the app itself, not for the user to see or fill in.
        if key == "id":
            continue

        # An optional field has its type one level down, next to "null".
        options = field.get("anyOf", [field])
        kind = next(option for option in options if option.get("type") != "null")

        fields[key] = FieldSchema(
            title=field["title"],
            description=field.get("description", ""),
            type=kind.get("type", ""),
            required=key in schema["required"],
            max_length=kind.get("maxLength"),
        )

    return fields
