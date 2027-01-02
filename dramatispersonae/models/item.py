"""The base of every model for items."""

from collections.abc import Mapping, Sequence
from typing import TYPE_CHECKING, Any, ClassVar, Self
from uuid import UUID

from sqlmodel import Session, SQLModel, col, select


class Item(SQLModel):
    """An item that creates, loads and deletes itself.

    A model only writes the methods that work differently for it.
    """

    # The models that some fields choose from, by the field's name.
    references: ClassVar[dict[str, type[Item]]] = {}

    # Every model defines these itself, so this only tells the type checker about them.
    if TYPE_CHECKING:
        id: UUID
        name: str

    def create(self, session: Session) -> None:
        """Save the item, in place of the one with its id if there is one.

        Args:
            session: A session of the database.
        """
        session.merge(self)

    @classmethod
    def load(cls, session: Session) -> Sequence[Self]:
        """Load every item of this kind.

        Args:
            session: A session of the database.

        Returns:
            The items, from the oldest to the newest.
        """
        return session.exec(select(cls).order_by(col(cls.id))).all()

    @classmethod
    def load_labels(cls, session: Session) -> dict[UUID, str]:
        """Load what to call each item of this kind, for a field that chooses from them.

        Args:
            session: A session of the database.

        Returns:
            The labels, by the item's id and in the order to show them.
        """
        items = session.exec(select(cls).order_by(cls.name))
        return {item.id: item.name for item in items}

    def describe(self, labels: Mapping[str, Mapping[UUID, str]]) -> dict[str, Any]:
        """Get the values of the item, with labels in place of ids.

        Args:
            labels: What to call the items a field refers to, by the field's name and
                the item's id.

        Returns:
            The values to show, by the field's name.
        """
        values = self.model_dump(exclude_none=True)

        # A field refers to one item or to a list, shown in the order of the dropdown.
        for key in labels.keys() & values.keys():
            ids = values[key] if isinstance(values[key], list) else [values[key]]
            names = labels[key].items()
            values[key] = ", ".join(name for item_id, name in names if item_id in ids)

        return values

    def delete(self, session: Session) -> None:
        """Delete the item, along with any links to it.

        Args:
            session: The session that loaded the item.
        """
        session.delete(self)
