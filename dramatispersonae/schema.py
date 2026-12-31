"""The parser for JSON schemas."""

from typing import NamedTuple

from pydantic import BaseModel


class FieldSchema(NamedTuple):
    """What the app needs to know about one field."""

    title: str
    description: str  # Empty if it has none.
    type: str  # Such as "string" or "array". Empty if it has none.
    required: bool
    min_length: int | None
    max_length: int | None
    reference: str  # The title of what it refers to, or empty.


class ModelSchema(NamedTuple):
    """What the app needs to know about a model."""

    title: str
    fields: dict[str, FieldSchema]  # By the field's name, in the model's order.


def parse_schema(model: type[BaseModel]) -> ModelSchema:
    """Parse the JSON schema of a model.

    Args:
        model: The model.

    Returns:
        The parts of its schema that the app uses.
    """
    schema = model.model_json_schema()

    fields = {}
    for key, field in schema["properties"].items():
        # An optional field has its type one level down, next to "null".
        options = field.get("anyOf", [field])
        kind = next(option for option in options if option.get("type") != "null")

        # A list has the type of its items one level down.
        item = kind["items"] if kind.get("type") == "array" else kind

        # A type with its own name is described in "$defs".
        name = item.get("$ref", "").removeprefix("#/$defs/")
        target = schema.get("$defs", {}).get(name, {})

        # What the field says about itself comes last, so that it wins.
        merged = {**target, **kind, **field}
        fields[key] = FieldSchema(
            title=merged["title"],
            description=merged.get("description", ""),
            type=merged.get("type", ""),
            required=key in schema.get("required", []),
            min_length=merged.get("minLength"),
            max_length=merged.get("maxLength"),
            reference=target.get("title", ""),
        )

    return ModelSchema(schema["title"], fields)
