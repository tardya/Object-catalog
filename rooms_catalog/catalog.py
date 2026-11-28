from .errors import InvalidEntityError, DuplicateIDError, NotFoundObjectError, CatalogError
from .models import Entity
from typing import Iterator

class Catalog:
    def  __init__(self):
        self._items : dict[str, Entity] = {}

    def add(self, item: Entity) -> None:
        if not isinstance(item, Entity):
            raise InvalidEntityError
        if item.room_id in self._items:
            raise DuplicateIDError
        self._items[item.room_id] = item
        return None

    def get(self, item_id: str) -> Entity:
        if item_id not in self._items:
            raise NotFoundObjectError
        return self._items[item_id]

    def remove(self, item_id: str) -> None:
        if item_id not in self._items:
            raise NotFoundObjectError
        self._items.pop(item_id)
        return None

    def find_by_category(self, category: str) -> list[Entity]:
        cats = []
        for item in self._items.values():
            if item.cat == category:
                cats.append(item)
        return cats

    def find_by_name(self, query: str) -> list[Entity]:
        if not isinstance(query, str):
            raise CatalogError
        names = []
        for item in self._items.values():
            if query.lower() in item.name.lower():
                names.append(item)
        return names

    def as_view(self) -> "CatalogView":
        return CatalogView(self)

    def __len__(self) -> int:
        return len(self._items)

    def __contains__(self, item_id: str) -> bool:
        return item_id in self._items

    def __iter__(self) -> Iterator[Entity]:
        """Возвращает итератор по значениям словаря в порядке добавления."""
        return iter(self._items.values())

class CatalogView:
    catalog : Catalog
    def __init__(self, catalog: Catalog) -> None:
        self.catalog = catalog

    def get(self, item_id: str) -> Entity:
        return self.catalog.get(item_id)

    def find_by_category(self, category: str) -> list[Entity]:
        return self.catalog.find_by_category(category)

    def find_by_name(self, query: str) -> list[Entity]:
        return self.catalog.find_by_name(query)

    def __len__(self) -> int:
        return len(self.catalog)

    def __contains__(self, item_id: str) -> bool:
        return item_id in self.catalog

    def __iter__(self) -> Iterator[Entity]:
        """Возвращает итератор по значениям словаря в порядке добавления."""
        return iter(self.catalog)

