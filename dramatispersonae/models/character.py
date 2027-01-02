"""The model for characters."""

from uuid import UUID, uuid7

from pydantic import computed_field
from sqlmodel import Field, Relationship, SQLModel

from dramatispersonae.models.book import Book


class CharacterBook(SQLModel, table=True):
    """A link between a character and a book they are in."""

    # Both ids together are the key, so a character can only have a book once.
    character_id: UUID = Field(
        title="Character",
        description="The character who is in the book.",
        foreign_key="character.id",
        primary_key=True,
        ondelete="CASCADE",
    )
    book_id: UUID = Field(
        title="Book",
        description="The book the character is in.",
        foreign_key="book.id",
        primary_key=True,
        ondelete="CASCADE",
    )


class Character(SQLModel, table=True):
    """A character."""

    id: UUID = Field(
        default_factory=uuid7,
        title="ID",
        description="What identifies the character.",
        primary_key=True,
    )
    name: str = Field(
        title="Name",
        description="What the character is called.",
        min_length=1,
        max_length=63,
    )
    description: str = Field(
        default="",
        title="Description",
        description="Who the character is.",
        max_length=511,
    )

    books: list[Book] = Relationship(
        link_model=CharacterBook,
        sa_relationship_kwargs={
            "info": {"title": "Books", "description": "The books the character is in."}
        },
    )

    @computed_field(title="Books", description="The books the character is in.")
    @property
    def book_ids(self) -> list[UUID]:
        """List the ids of the books, which the form reads and fills in.

        Returns:
            The ids.
        """
        return [book.id for book in self.books]
