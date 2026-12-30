"""The model for series."""

from typing import Annotated

from pydantic import BaseModel, Field

# The id of a series, for models that refer to one. Its title has to match the title of
# `Series`, which is how the app finds what to choose from.
type SeriesId = Annotated[int, Field(title="Series")]


class Series(BaseModel):
    """A book series."""

    name: str = Field(
        title="Name",
        description="What the series is called.",
        min_length=1,
        max_length=63,
    )
    description: str = Field(
        default="",
        title="Description",
        description="What the series is about.",
        max_length=511,
    )
