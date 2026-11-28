from dataclasses import dataclass
from datetime import datetime
from .errors import InvalidEntityError

@dataclass
class Entity:
    room_id: str
    name: str
    cat: str
    date: int
    capacity: int
    building: str
    has_projector: bool = False
    def __post_init__(self):
        if not isinstance(self.room_id, str) or not self.room_id.strip():
            raise InvalidEntityError
        if not isinstance(self.name, str) or not self.name.strip():
            raise InvalidEntityError
        if not isinstance(self.cat, str) or not self.cat.strip():
            raise InvalidEntityError
        if not isinstance(self.date, int) or isinstance(self.date, bool) or self.date <= 0 or self.date > datetime.now().year:
            raise InvalidEntityError
        if not isinstance(self.capacity, int) or isinstance(self.capacity, bool) or self.capacity <= 0:
            raise InvalidEntityError
        if not isinstance(self.building, str) or not self.building.strip():
            raise InvalidEntityError
        if not isinstance(self.has_projector, bool):
            raise InvalidEntityError