"""Tests for the parser for JSON schemas."""

from dramatispersonae.models import BookNew, CharacterNew
from dramatispersonae.schema import FieldSchema, parse_schema


def test_parse_schema() -> None:
    """Every field that the user fills in is there, with what the app uses of it."""
    fields = parse_schema(CharacterNew)

    assert fields == {
        "name": FieldSchema(
            "Name", "What the character is called.", "string", True, 63
        ),
        "description": FieldSchema(
            "Description", "Who the character is.", "string", False, 511
        ),
        "books": FieldSchema(
            "Books", "The books the character is in.", "array", False, None
        ),
    }


def test_parse_schema_order() -> None:
    """The fields keep the order of the form."""
    assert list(parse_schema(BookNew)) == [
        "name",
        "description",
        "author",
        "series",
        "placement",
    ]
