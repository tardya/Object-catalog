import json
from dataclasses import asdict
from pathlib import Path

from .catalog import Catalog
from .errors import BrokenFileError, NotSupportedFormatError
from .models import Entity


class Storage:
    def __init__(self, path: Path | str, format_version: int = 2) -> None:
        self.path = Path(path)
        self.format_version = format_version

    def save(self, catalog: Catalog) -> None:
        payload = {
            "format_version": self.format_version,
            "rooms": [asdict(item) for item in catalog],
        }
        with open(self.path, "w", encoding="utf-8") as f:
            json.dump(payload, f, ensure_ascii=False, indent=4)

    def load(self) -> Catalog:
        try:
            with open(self.path, "r", encoding="utf-8") as f:
                data = json.load(f)
        except (OSError, UnicodeDecodeError, json.JSONDecodeError) as exc:
            raise BrokenFileError from exc

        if not isinstance(data, dict):
            raise BrokenFileError

        version = data.get("format_version")
        if isinstance(version, bool) or not isinstance(version, int):
            raise NotSupportedFormatError

        if version == 1 and self.format_version == 2:
            data = self._migrate_v1_to_v2(data)
            version = data["format_version"]

        if version != self.format_version:
            raise NotSupportedFormatError

        result = Catalog()
        rooms = data.get("rooms")
        if not isinstance(rooms, list):
            raise BrokenFileError

        for room_data in rooms:
            if not isinstance(room_data, dict):
                raise BrokenFileError
            entity = Entity(**room_data)
            result.add(entity)

        return result

    def _migrate_v1_to_v2(self, data: dict) -> dict:
        rooms = data.get("rooms")
        if not isinstance(rooms, list):
            raise BrokenFileError

        migrated_rooms = []
        for room in rooms:
            if not isinstance(room, dict):
                raise BrokenFileError
            updated_room = dict(room)
            updated_room.setdefault("has_projector", False)
            migrated_rooms.append(updated_room)

        return {
            "format_version": 2,
            "rooms": migrated_rooms,
        }