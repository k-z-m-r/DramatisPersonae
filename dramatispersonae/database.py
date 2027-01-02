"""The database, kept in a file."""

from pathlib import Path

from sqlalchemy import event
from sqlmodel import Session, SQLModel, create_engine

PATH = Path(__file__).parents[1] / "data" / "dramatispersonae.db"


def open_database() -> Session:
    """Open the database, and add any tables it doesn't have yet.

    Returns:
        The session that reads and writes items.
    """
    engine = create_engine(f"sqlite:///{PATH}")

    # SQLite only follows links between tables if asked to, on every connection.
    event.listen(
        engine,
        "connect",
        lambda connection, _: connection.execute("PRAGMA foreign_keys = ON"),
    )

    # This never changes a table that already exists.
    SQLModel.metadata.create_all(engine)

    return Session(engine)
