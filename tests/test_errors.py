"""Tests for the wording of errors."""

from typing import Any

import pytest
from pydantic import ValidationError
from sqlalchemy.exc import DBAPIError, NoResultFound

from dramatispersonae.errors import explain
from dramatispersonae.models import BookNew
from tests.constants import DUNE, HERBERT


@pytest.mark.parametrize(
    ("values", "key", "message"),
    [
        ({"name": None}, "name", "Input should be a valid string"),  # Pydantic's own.
        ({"name": "x" * 64}, "name", "Use at most 63 characters."),
        ({"placement": "first"}, "placement", "Enter a number."),
        ({"placement": 1.25}, "placement", "Use a multiple of 0.1."),
        ({"placement": -1}, "placement", "Use 0 or more."),
        # About no single field.
        ({"placement": 1}, "", "Choose a series for this placement, or clear it."),
    ],
)
def test_explain(values: dict[str, Any], key: str, message: str) -> None:
    """Each rule that a value breaks has its own wording."""
    with pytest.raises(ValidationError) as caught:
        BookNew.model_validate({"name": DUNE, "author": HERBERT, **values})

    assert explain(caught.value) == {key: message}


def test_explain_missing() -> None:
    """Every field that is missing gets a message."""
    with pytest.raises(ValidationError) as caught:
        BookNew.model_validate({})

    required = "This is required."
    assert explain(caught.value) == {"name": required, "author": required}


@pytest.mark.parametrize(
    ("problem", "messages"),
    [
        (
            "UNIQUE constraint failed: book.placement, book.series_id",
            {"placement": "Another book already has this placement and series."},
        ),
        ("database is locked", {"": "database is locked"}),
    ],
)
def test_explain_database(problem: str, messages: dict[str, str]) -> None:
    """Duplicates are explained, and other problems keep the database's wording."""
    assert explain(DBAPIError(None, None, Exception(problem))) == messages


@pytest.mark.parametrize(
    "error",
    [
        NoResultFound(),
        DBAPIError(None, None, Exception("FOREIGN KEY constraint failed")),
    ],
)
def test_explain_deleted(error: NoResultFound | DBAPIError) -> None:
    """An item that is gone gets the same message, whoever notices it."""
    message = "This item, or one chosen above, was deleted."
    assert explain(error) == {"": message}
