"""The models for series, books and characters."""

from collections.abc import Mapping, Sequence
from typing import Any, Self, override
from uuid import UUID, uuid7

from pydantic import FiniteFloat, computed_field, model_validator
from sqlmodel import (
    Field,
    Numeric,
    Relationship,
    Session,
    SQLModel,
    UniqueConstraint,
    select,
)


class Item(SQLModel):
    """An item that creates, loads and deletes itself.

    A model only writes the methods that work differently for it.
    """

    def create(self, session: Session) -> None:
        """Save the item, in place of the one with its id if there is one.

        Args:
            session: A session of the database.
        """
        session.merge(self)

    @classmethod
    def load(cls, session: Session) -> Sequence[Self]:
        """Load every item of this kind.

        Args:
            session: A session of the database.

        Returns:
            The items, from the oldest to the newest.
        """
        return session.exec(select(cls).order_by("id")).all()

    @classmethod
    def load_labels(cls, session: Session) -> dict[str, dict[UUID, str]]:
        """Load what to call the items that some fields refer to.

        Args:
            session: A session of the database.

        Returns:
            The labels in the order to show them, by the field's name and the id.
        """
        return {}

    def describe(self, labels: Mapping[str, Mapping[UUID, str]]) -> dict[str, Any]:
        """Get the values of the item, with labels in place of ids.

        Args:
            labels: What to call the items a field refers to, by the field's name and
                the item's id.

        Returns:
            The values to show, by the field's name.
        """
        values = self.model_dump(exclude_none=True)

        # A field refers to one item or to a list, shown in the order of the dropdown.
        for key in labels.keys() & values.keys():
            ids = values[key] if isinstance(values[key], list) else [values[key]]
            values[key] = ", ".join(
                label for item_id, label in labels[key].items() if item_id in ids
            )

        return values

    def delete(self, session: Session) -> None:
        """Delete the item, along with any links to it.

        Args:
            session: The session that loaded the item.
        """
        session.delete(self)


class Series(Item, table=True):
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

    books: list[Book] = Relationship(back_populates="series")

    @override
    def delete(self, session: Session) -> None:
        """Delete the series. Its books outlive it, but not their place in it.

        Args:
            session: The session that loaded the series.
        """
        for book in self.books:
            book.placement = None

        super().delete(session)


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


class Book(Item, table=True):
    """A book."""

    # Empty values never count as duplicates, so many books can have no placement.
    __table_args__ = (
        UniqueConstraint("name", "author"),
        UniqueConstraint("placement", "series_id"),
    )

    id: UUID = Field(
        default_factory=uuid7,
        title="ID",
        description="What identifies the book.",
        primary_key=True,
    )
    name: str = Field(
        title="Name",
        description="What the book is called.",
        min_length=1,
        max_length=63,
    )
    description: str = Field(
        default="",
        title="Description",
        description="What the book is about.",
        max_length=511,
    )
    author: str = Field(
        title="Author",
        description="Who wrote the book.",
        min_length=1,
        max_length=63,
    )
    series_id: UUID | None = Field(
        default=None,
        title="Series",
        description="The series the book belongs to.",
        foreign_key="series.id",
        ondelete="SET NULL",
    )
    # As a `Numeric`, a whole number comes back as 1 instead of 1.0.
    placement: FiniteFloat | None = Field(
        default=None,
        title="Placement",
        description="Where the book comes in its series, such as 1 or 2.5.",
        multiple_of=0.1,
        sa_type=Numeric(asdecimal=False),
    )

    series: Series | None = Relationship(back_populates="books")

    # Only for reading, since a character saves the links to their books.
    characters: list[Character] = Relationship(
        link_model=CharacterBook, sa_relationship_kwargs={"viewonly": True}
    )

    @model_validator(mode="after")
    def _check_placement(self) -> Self:
        """Refuse a placement without a series, since it is a place in one.

        Returns:
            The book.
        """
        if self.placement is not None and self.series_id is None:
            raise ValueError("Choose a series for this placement, or clear it.")
        return self

    @computed_field(
        title="Label",
        description='The name with its series, such as "Golden Son (Red Rising #2)".',
    )
    @property
    def label(self) -> str:
        """Name the book together with its series.

        Returns:
            The label.
        """
        # Not every book has a series, or a place in it.
        if self.series is None:
            return self.name

        if self.placement is None:
            return f"{self.name} ({self.series.name})"

        return f"{self.name} ({self.series.name} #{self.placement})"

    @override
    @classmethod
    def load_labels(cls, session: Session) -> dict[str, dict[UUID, str]]:
        """Load what to call each series.

        Args:
            session: A session of the database.

        Returns:
            The labels in the order to show them, by the field's name and the id.
        """
        every_series = session.exec(select(Series).order_by(Series.name))
        return {"series_id": {series.id: series.name for series in every_series}}


class Character(Item, table=True):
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

    @override
    @classmethod
    def load_labels(cls, session: Session) -> dict[str, dict[UUID, str]]:
        """Load what to call each book.

        Args:
            session: A session of the database.

        Returns:
            The labels in the order to show them, by the field's name and the id.
        """
        # SQLite puts the books without a series or placement first.
        books = session.exec(
            select(Book).outerjoin(Series).order_by(Series.name, "placement", Book.name)
        )
        return {"book_ids": {book.id: book.label for book in books}}
