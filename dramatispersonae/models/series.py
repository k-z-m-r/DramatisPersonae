"""The model for series."""

from typing import TYPE_CHECKING
from uuid import UUID, uuid7

from sqlmodel import Field, Relationship, SQLModel

# `Book` imports this module, so importing it back only works for type checking.
if TYPE_CHECKING:
    from dramatispersonae.models.book import Book


class Series(SQLModel, table=True):
    """A book series."""

    id: UUID = Field(
        default_factory=uuid7,
        title="ID",
        description="What identifies the series.",
        primary_key=True,
    )
    name: str = Field(
        title="Name",
        description="What the series is called.",
        min_length=1,
        max_length=63,
        unique=True,
    )
    description: str = Field(
        default="",
        title="Description",
        description="What the series is about.",
        max_length=511,
    )

    books: list[Book] = Relationship(
        back_populates="series",
        sa_relationship_kwargs={
            "info": {"title": "Books", "description": "The books in the series."}
        },
    )
