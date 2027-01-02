"""The model for books."""

from typing import TYPE_CHECKING, ClassVar, Self, override
from uuid import UUID, uuid7

from pydantic import FiniteFloat, computed_field, model_validator
from sqlmodel import (
    Field,
    Numeric,
    Relationship,
    Session,
    SQLModel,
    UniqueConstraint,
    col,
    select,
)

from dramatispersonae.models.item import Item
from dramatispersonae.models.series import Series

# `Character` imports this module, so importing it back only works for type checking.
if TYPE_CHECKING:
    from dramatispersonae.models.character import Character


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

    references: ClassVar[dict[str, type[Item]]] = {"series_id": Series}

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
    def load_labels(cls, session: Session) -> dict[UUID, str]:
        """Load the label of every book, by series and then placement.

        Args:
            session: A session of the database.

        Returns:
            The labels, by the book's id.
        """
        # SQLite puts the books without a series or placement first.
        books = session.exec(
            select(cls)
            .outerjoin(Series)
            .order_by(Series.name, col(cls.placement), cls.name)
        )
        return {book.id: book.label for book in books}
