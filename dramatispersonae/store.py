"""The in-memory store."""

from itertools import count


class Store:
    """The values of every item of one kind, by id."""

    def __init__(self) -> None:
        """Start empty."""
        self._items: dict[int, dict[str, str]] = {}
        self._ids = count(1)

    def list(self) -> dict[int, dict[str, str]]:
        """List every item.

        Returns:
            A copy of each item's values, by its id.
        """
        return {item_id: dict(values) for item_id, values in self._items.items()}

    def get(self, item_id: int) -> dict[str, str]:
        """Get one item.

        Args:
            item_id: The item's id.

        Returns:
            A copy of the item's values.
        """
        return dict(self._items[item_id])

    def create(self, values: dict[str, str]) -> None:
        """Add an item.

        Args:
            values: The item's values.
        """
        self._items[next(self._ids)] = dict(values)

    def update(self, item_id: int, values: dict[str, str]) -> None:
        """Replace an item's values.

        Args:
            item_id: The item's id.
            values: The item's new values.
        """
        self._items[item_id] = dict(values)

    def delete(self, item_id: int) -> None:
        """Delete an item.

        Args:
            item_id: The item's id.
        """
        del self._items[item_id]


series = Store()
