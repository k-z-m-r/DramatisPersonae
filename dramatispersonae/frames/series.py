"""The series page."""

from dramatispersonae import store
from dramatispersonae.schemas.fields import Field
from dramatispersonae.schemas.page import Page


class Series(Page):
    """The page for browsing and managing series."""

    title = "Series"
    store = store.series
    fields = (
        Field("name", "Name", required=True),
        Field("description", "Description", multiline=True),
    )
