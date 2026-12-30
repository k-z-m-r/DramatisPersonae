"""The model for series."""

from pydantic import BaseModel, Field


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
