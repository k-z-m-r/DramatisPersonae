"""Tests for the database."""

from uuid import uuid7

import pytest
from sqlalchemy.exc import IntegrityError
from sqlmodel import Session

from dramatispersonae.database import start_database
from dramatispersonae.models import Book, BookNew
from tests.constants import DUNE, HERBERT


def test_start_database(book: Book) -> None:
    """Starting again keeps what was saved."""
    with Session(start_database()) as session:
        assert session.get_one(Book, book.id).name == DUNE


def test_missing_link(session: Session) -> None:
    """The database refuses a book whose series doesn't exist."""
    BookNew(name=DUNE, author=HERBERT, series=uuid7()).create(session)

    with pytest.raises(IntegrityError, match="FOREIGN KEY"):
        session.commit()
