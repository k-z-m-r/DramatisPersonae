"""The model for characters."""

from pydantic import BaseModel, ConfigDict, Field

from dramatispersonae.models.book import BookId


class Character(BaseModel):
    """A character."""

    model_config = ConfigDict(title="Characters")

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
    books: list[BookId] = Field(
        default=[],
        title="Books",
        description="The books the character is in.",
    )
