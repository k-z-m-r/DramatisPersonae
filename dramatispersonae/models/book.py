"""The model for books."""

from typing import Self
from uuid import UUID, uuid7

from pydantic import FiniteFloat, computed_field, model_validator
from sqlmodel import Field, Numeric, Relationship, SQLModel, UniqueConstraint

from dramatispersonae.models.series import Series


class Book(SQLModel, table=True):
    """A book."""

    # Empty values never count as duplicates, so many books can have no placement.
    __table_args__ = (
        UniqueConstraint(
            "name",
            "author",
            info={
                "title": "Name and author",
                "description": "An author has only one book with each name.",
            },
        ),
        UniqueConstraint(
            "series_id",
            "placement",
            info={
                "title": "Series and placement",
                "description": "A series has only one book in each place.",
            },
        ),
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

    series: Series | None = Relationship(
        back_populates="books",
        sa_relationship_kwargs={
            "info": {
                "title": "Series",
                "description": "The series that `series_id` refers to.",
            }
        },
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
