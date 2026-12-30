"""What a page needs to know about the items it manages."""

from collections.abc import Sequence
from typing import NamedTuple

from dramatispersonae.schemas.fields import Field
from dramatispersonae.store import Store


class Model(NamedTuple):
    """One kind of item to manage. Its first field names the item."""

    title: str
    fields: Sequence[Field]
    store: Store
