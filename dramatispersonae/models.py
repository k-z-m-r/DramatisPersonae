"""The models for series, books and characters.

Each kind has its fields in a base, which two models share: one that is the table, and
one that is filled in with a form.
"""

from abc import abstractmethod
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
    """A saved item, which loads, describes and deletes itself.

    A model only writes the methods that work differently for it.
    """

    @classmethod
    def load(cls, session: Session) -> Sequence[Self]:
        """Load every item of this kind.

        Args:
            session: A session of the database.

        Returns:
            The items, from the oldest to the newest.
        """
        # An id starts with the time it was made, so this is also the order of age.
        return session.exec(select(cls).order_by("id")).all()

    @classmethod
    def load_labels(cls, session: Session) -> dict[str, dict[UUID, str]]:
        """Load what to call the items that some fields refer to.

        Args:
            session: A session of the database.

        Returns:
            The labels in the order to show them, by the field's name and the id.
        """
        # Models whose fields refer to other items load the labels of those.
        return {}

    def describe(self, labels: Mapping[str, Mapping[UUID, str]]) -> dict[str, Any]:
        """Get the values of the item, with labels for the items it relates to.

        Args:
            labels: What to call the items a field refers to, by the field's name and
                the item's id.

        Returns:
            The values to show, by the field's name.
        """
        # This leaves out relationships, so add those below.
        values = self.model_dump(exclude_none=True)

        for key, choices in labels.items():
            # A relationship holds one item, a list of them, or nothing.
            related = getattr(self, key) or []
            items = related if isinstance(related, list) else [related]

            # Name them in the order of the dropdown.
            ids = {item.id for item in items}
            values[key] = ", ".join(
                label for item_id, label in choices.items() if item_id in ids
            )

        return values

    def delete(self, session: Session) -> None:
        """Delete the item, along with any links to it.

        Args:
            session: The session that loaded the item.
        """
        session.delete(self)


class ItemNew[T: Item](SQLModel):
    """What a form enters for an item, whether it is new or changed."""

    # The type in the brackets is gone once the app runs, so every model has its own
    # version, which names the model it creates.
    @abstractmethod
    def create(self, session: Session) -> T:
        """Save the item, in place of the one with its id if there is one.

        Args:
            session: A session of the database.

        Returns:
            The saved item.
        """


class SeriesFields(SQLModel):
    """The fields of a book series."""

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


class Series(Item, SeriesFields, table=True):
    """A book series."""

    books: list[Book] = Relationship(back_populates="series")

    @override
    def delete(self, session: Session) -> None:
        """Delete the series. Its books outlive it, but not their place in it.

        Args:
            session: The session that loaded the series.
        """
        # Deleting a series only clears the series of each book by itself.
        for book in self.books:
            book.placement = None

        super().delete(session)


class SeriesNew(ItemNew[Series], SeriesFields):
    """What a form enters for a series."""

    @override
    def create(self, session: Session) -> Series:
        """Save the series.

        Args:
            session: A session of the database.

        Returns:
            The saved series.
        """
        # Merging changes the saved series with this id, or adds one if there is none.
        return session.merge(Series(**self.model_dump()))


class CharacterBook(SQLModel, table=True):
    """A link between a character and a book they are in."""

    # Both ids together are the key, so a character can only have a book once.
    # A link goes when either of them is deleted.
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


class BookFields(SQLModel):
    """The fields of a book."""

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


class Book(Item, BookFields, table=True):
    """A book."""

    # Empty values never count as duplicates, so many books can have no placement.
    __table_args__ = (
        UniqueConstraint("name", "author"),
        UniqueConstraint("placement", "series_id"),
    )

    series_id: UUID | None = Field(
        default=None,
        title="Series",
        description="The series the book belongs to.",
        foreign_key="series.id",
        ondelete="SET NULL",
    )

    # As a `Numeric`, a whole number comes back as 1 instead of 1.0.
    placement: float | None = Field(
        default=None,
        title="Placement",
        description="Where the book comes in its series.",
        sa_type=Numeric(asdecimal=False),
    )

    # These aren't columns. They load the items on the other side once they are read.
    series: Series | None = Relationship(back_populates="books")
    characters: list[Character] = Relationship(
        back_populates="books", link_model=CharacterBook
    )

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

        return {"series": {series.id: series.name for series in every_series}}


class BookNew(ItemNew[Book], BookFields):
    """What a form enters for a book."""

    # Named after the relationship, but this is the id of the series that was chosen.
    series: UUID | None = Field(
        default=None, title="Series", description="The series the book belongs to."
    )

    # This isn't in `BookFields`, so that the form shows it after the series. Infinity
    # would get past both rules, so only a `FiniteFloat` will do.
    placement: FiniteFloat | None = Field(
        default=None,
        title="Placement",
        description="Where the book comes in its series, such as 1 or 2.5.",
        ge=0,
        multiple_of=0.1,
    )

    @model_validator(mode="after")
    def _check_placement(self) -> Self:
        """Refuse a placement without a series, since it is a place in one.

        Returns:
            The book.
        """
        if self.placement is not None and self.series is None:
            raise ValueError("Choose a series for this placement, or clear it.")

        return self

    @override
    def create(self, session: Session) -> Book:
        """Save the book.

        Args:
            session: A session of the database.

        Returns:
            The saved book.
        """
        # The table has a column for the id, and its `series` is the relationship.
        values = self.model_dump(exclude={"series"})

        return session.merge(Book(**values, series_id=self.series))


class CharacterFields(SQLModel):
    """The fields of a character."""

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


class Character(Item, CharacterFields, table=True):
    """A character."""

    books: list[Book] = Relationship(
        back_populates="characters", link_model=CharacterBook
    )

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

        return {"books": {book.id: book.label for book in books}}


class CharacterNew(ItemNew[Character], CharacterFields):
    """What a form enters for a character."""

    # Named after the relationship, but these are the ids of the books that were chosen.
    books: list[UUID] = Field(
        default=[], title="Books", description="The books the character is in."
    )

    @override
    def create(self, session: Session) -> Character:
        """Save the character, with links to the chosen books.

        Args:
            session: A session of the database.

        Returns:
            The saved character.
        """
        # The relationship holds books instead of ids, so set it separately.
        values = self.model_dump(exclude={"books"})
        character = session.merge(Character(**values))

        # This also adds and removes links, so that they match what was chosen.
        character.books = [session.get_one(Book, book_id) for book_id in self.books]

        return character
