"""The in-memory store."""

from itertools import count

from pydantic import BaseModel


class Store:
    """Every item of one model, by id."""

    def __init__(self, model: type[BaseModel]) -> None:
        """Start empty.

        Args:
            model: The model of the items.
        """
        self.model = model
        self._items: dict[int, BaseModel] = {}
        self._ids = count(1)

    def list_items(self) -> dict[int, BaseModel]:
        """List every item.

        Returns:
            A copy of each item, by its id.
        """
        # A database would also return new items each time.
        return {
            item_id: item.model_copy(deep=True) for item_id, item in self._items.items()
        }

    def list_names(self) -> dict[int, str]:
        """List what every item is called.

        Returns:
            The first field of each item, by the item's id.
        """
        return {
            item_id: str(next(iter(item))[1]) for item_id, item in self._items.items()
        }

    def get(self, item_id: int) -> BaseModel:
        """Get one item.

        Args:
            item_id: The item's id.

        Returns:
            A copy of the item.
        """
        return self._items[item_id].model_copy(deep=True)

    def create(self, item: BaseModel) -> None:
        """Add an item.

        Args:
            item: The new item.
        """
        self._items[next(self._ids)] = item

    def update(self, item_id: int, item: BaseModel) -> None:
        """Replace an item.

        Args:
            item_id: The item's id.
            item: What replaces it.
        """
        self._items[item_id] = item

    def delete(self, item_id: int) -> None:
        """Delete an item.

        Args:
            item_id: The item's id.
        """
        del self._items[item_id]
