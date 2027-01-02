"""Shared test fixtures.

Every test gets an empty database and default preferences of its own, in a folder that
pytest makes for it, so that none can reach the real ones in `data`. Tests of windows
use the `app` fixture, whose window can't be seen.
"""

from collections.abc import Generator
from pathlib import Path

import pytest
from sqlalchemy import Engine
from sqlmodel import Session

from dramatispersonae import database
from dramatispersonae.app import App
from dramatispersonae.frames import preferences
from dramatispersonae.models import Book, Character, Series
from tests.constants import DUNE, HERBERT


@pytest.fixture(autouse=True)
def data(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    """Keep the test's files apart from the real ones.

    Args:
        tmp_path: The folder that pytest made for the test.
        monkeypatch: Puts the real paths back after the test.
    """
    monkeypatch.setattr(database, "PATH", tmp_path / "test.db")
    monkeypatch.setattr(preferences, "PATH", tmp_path / "preferences.json")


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


@pytest.fixture
def app() -> Generator[App]:
    """Start the app on its landing page, in a window that can't be seen.

    Yields:
        The app.
    """
    app = App()

    # Tkinter only prints the errors in what buttons and events call, so collect them.
    errors = []
    app.report_callback_exception = lambda *error: errors.append(error[1])

    # Tk only lays out a window that is shown, so make it see-through instead of hiding
    # it. Without a border, it isn't in the taskbar either.
    app.attributes("-alpha", 0)
    app.overrideredirect(True)
    app.update()

    yield app

    app.destroy()
    assert not errors
