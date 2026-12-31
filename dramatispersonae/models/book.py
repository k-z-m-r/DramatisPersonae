"""The model for books."""

from typing import Annotated, Self

from pydantic import BaseModel, ConfigDict, Field, PlainSerializer, model_validator

from dramatispersonae.models.series import SeriesId

# The id of a book, for models that refer to one. Its title has to match the title of
# `Book`, which is how the app finds what to choose from.
type BookId = Annotated[int, Field(title="Books")]


def write_placement(placement: float) -> str:
    """Write a placement the way people do, such as 1 instead of 1.0.

    Args:
        placement: The placement.

    Returns:
        The placement as text.
    """
    return f"{placement:.1f}".removesuffix(".0")


# A placement that is shown the way people write it.
Placement = Annotated[
    float, PlainSerializer(write_placement, when_used="json-unless-none")
]


class Book(BaseModel):
    """A book."""

    model_config = ConfigDict(title="Books", allow_inf_nan=False)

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
    series: SeriesId | None = Field(
        default=None,
        title="Series",
        description="The series the book belongs to.",
    )
    placement: Placement | None = Field(
        default=None,
        title="Placement",
        description="Where the book comes in its series, such as 1 or 2.5.",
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
