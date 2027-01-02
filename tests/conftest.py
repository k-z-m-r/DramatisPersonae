"""Shared test fixtures.

Every test gets an empty database of its own, in a folder that pytest makes for it, so
that none can reach the real one in `data`.
"""

from collections.abc import Generator
from pathlib import Path

import pytest
from sqlalchemy import Engine
from sqlmodel import Session

from dramatispersonae import database
from dramatispersonae.models import Book, Character, Series
from tests.constants import DUNE, HERBERT


@pytest.fixture(autouse=True)
def data(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    """Keep the test's database apart from the real one.

    Args:
        tmp_path: The folder that pytest made for the test.
        monkeypatch: Puts the real path back after the test.
    """
    monkeypatch.setattr(database, "PATH", tmp_path / "test.db")


@pytest.fixture
def engine() -> Engine:
    """Start an empty database.

    Returns:
        Its engine.
    """
    return database.start_database()


@pytest.fixture
def session(engine: Engine) -> Generator[Session]:
    """Open a session of the test's database.

    Args:
        engine: The engine of the test's database.

    Yields:
        The session.
    """
    with Session(engine) as test_session:
        yield test_session


@pytest.fixture
def series(session: Session) -> Series:
    """Save a series called Dune.

    Args:
        session: The test's session.

    Returns:
        The saved series.
    """
    series = Series(name=DUNE)
    session.add(series)
    session.commit()

    return series


@pytest.fixture
def book(session: Session, series: Series) -> Book:
    """Save Dune, as the first book of its series.

    Args:
        session: The test's session.
        series: The series.

    Returns:
        The saved book.
    """
    book = Book(name=DUNE, author=HERBERT, series=series, placement=1)
    session.add(book)
    session.commit()

    return book


@pytest.fixture
def character(session: Session, book: Book) -> Character:
    """Save Paul, who is in the book.

    Args:
        session: The test's session.
        book: The book.

    Returns:
        The saved character.
    """
    character = Character(name="Paul", books=[book])
    session.add(character)
    session.commit()

    return character
