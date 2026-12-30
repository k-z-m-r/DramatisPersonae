"""The model for books."""

from pydantic import BaseModel, ConfigDict, Field

from dramatispersonae.models.series import SeriesId


class Book(BaseModel):
    """A book."""

    model_config = ConfigDict(title="Books")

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
    placement: str = Field(
        default="",
        title="Placement",
        description="Where the book comes in its series, such as 1 or 2.5.",
    )
