"""The model for characters."""

from typing import ClassVar
from uuid import UUID, uuid7

from pydantic import computed_field
from sqlmodel import Field, Relationship

from dramatispersonae.models.book import Book, CharacterBook
from dramatispersonae.models.item import Item


class Character(Item, table=True):
    """A character."""

    references: ClassVar[dict[str, type[Item]]] = {"book_ids": Book}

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

    links: list[CharacterBook] = Relationship(cascade_delete=True)

    @computed_field(title="Books", description="The books the character is in.")
    @property
    def book_ids(self) -> list[UUID]:
        """List the ids of the books, which the form reads and fills in.

        Returns:
            The ids.
        """
        return [link.book_id for link in self.links]

    @book_ids.setter
    def book_ids(self, book_ids: list[UUID]) -> None:
        """Link the character to these books, and no others.

        Args:
            book_ids: The ids.
        """
        self.links = [
            CharacterBook(character_id=self.id, book_id=book_id) for book_id in book_ids
        ]
