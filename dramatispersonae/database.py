"""The database, kept in a file."""

from pathlib import Path

from sqlalchemy import Engine, NullPool, event
from sqlmodel import SQLModel, create_engine

PATH = Path(__file__).parents[1] / "data" / "dramatispersonae.db"


def start_database() -> Engine:
    """Get the database ready when the app starts, adding any tables it lacks.

    Returns:
        The engine, for sessions to connect with.
    """
    # Without a pool, a connection closes as soon as its session does.
    engine = create_engine(f"sqlite:///{PATH}", poolclass=NullPool)

    # SQLite only follows links between tables if asked to, on every connection.
    event.listen(
        engine,
        "connect",
        lambda connection, _: connection.execute("PRAGMA foreign_keys = ON"),
    )

    # This never changes a table that already exists.
    SQLModel.metadata.create_all(engine)

    return engine
