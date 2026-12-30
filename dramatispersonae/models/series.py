"""The model for series."""

from dramatispersonae.schemas.fields import Field
from dramatispersonae.schemas.model import Model

SERIES = Model(
    title="Series",
    fields=(
        Field("name", "Name", required=True),
        Field("description", "Description", multiline=True),
    ),
)
