"""The model for series."""

from dramatispersonae.widgets.fields import Field
from dramatispersonae.widgets.model import Model

SERIES = Model(
    title="Series",
    fields=(
        Field("name", "Name", required=True),
        Field("description", "Description", multiline=True),
    ),
)
